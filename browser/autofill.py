
from playwright.async_api import Error as PlaywrightError


def _match_option(answer, options):
    """
    Find an option using an exact value or label match.
    Matching is case-insensitive and ignores surrounding whitespace.
    Returns None if there is no unique match.
    """

    if not isinstance(answer, str):
        return None

    answer = answer.strip().casefold()

    matches = [
        option for option in options
        if answer in (
            option["value"].strip().casefold(),
            option["label"].strip().casefold()
        )
    ]

    if len(matches) != 1:
        return None

    return matches[0]


async def _get_element(page, extracted):
    """
    Retrieve an element using its original DOM index.
    Verify its form, type, name, ID and disabled status.
    """

    index = extracted.get("index")

    if not isinstance(index, int) or index < 0:
        return None

    locator = page.locator(
        "input, textarea, select"
    ).nth(index)

    if await locator.count() == 0:
        return None

    valid = await locator.evaluate("""
        (el, expected) => {
            const formIndex = Array.from(
                document.forms
            ).indexOf(el.form);

            const type = el.tagName === "TEXTAREA"
                ? "textarea"
                : el.tagName === "SELECT"
                    ? "select"
                    : el.type;

            return (
                formIndex === expected.formIndex &&
                type === expected.type &&
                el.name === expected.name &&
                el.id === expected.id &&
                !el.disabled
            );
        }
    """, {
        "formIndex": extracted.get("formIndex"),
        "type": extracted.get("type"),
        "name": extracted.get("name") or "",
        "id": extracted.get("id") or ""
    })

    if not valid:
        return None

    return locator


async def autofill_questions(page, matches):
    """
    Fill survey fields using matched profile answers.

    Only questions with status == 'matched' are processed.
    Never submits the form.

    Returns:
        {
            "filled": [...],
            "skipped": [...]
        }
    """

    report = {
        "filled": [],
        "skipped": []
    }

    def skip(result, reason):
        report["skipped"].append({
            "question": result.get("extracted", {}).get("question", ""),
            "answer": result.get("answer"),
            "reason": reason
        })

    for result in matches:

        if result.get("status") != "matched":
            skip(result, "Question was not confidently matched.")
            continue

        extracted = result.get("extracted", {})
        answer = result.get("answer")
        field_type = extracted.get("type")

        if answer is None:
            skip(result, "No proposed answer.")
            continue

        try:

            if field_type in ("radio", "checkbox"):

                if isinstance(answer, (list, tuple, set)):
                    answers = list(answer)
                else:
                    answers = [answer]

                if not answers:
                    skip(result, "Empty checkbox/radio answer.")
                    continue

                options = extracted.get("options", [])
                selected_options = []

                for individual_answer in answers:
                    option = _match_option(
                        individual_answer,
                        options
                    )

                    if option is None:
                        selected_options = []
                        break

                    if option not in selected_options:
                        selected_options.append(option)

                if not selected_options:
                    skip(result, "No unique matching option.")
                    continue

                if field_type == "radio" and len(selected_options) != 1:
                    skip(result, "Radio buttons accept only one answer.")
                    continue

                targets = []

                for option in selected_options:

                    option_index = option.get("index")

                    if not isinstance(option_index, int) or option_index < 0:
                        targets = []
                        break

                    locator = page.locator(
                        "input, textarea, select"
                    ).nth(option_index)

                    if await locator.count() == 0:
                        targets = []
                        break

                    valid = await locator.evaluate("""
                        (el, expected) => {
                            const formIndex = Array.from(
                                document.forms
                            ).indexOf(el.form);

                            return (
                                formIndex === expected.formIndex &&
                                el.type === expected.type &&
                                el.value === expected.value &&
                                el.name === expected.name &&
                                !el.disabled
                            );
                        }
                    """, {
                        "formIndex": extracted.get("formIndex"),
                        "type": field_type,
                        "value": option["value"],
                        "name": extracted.get("name") or ""
                    })

                    if not valid:
                        targets = []
                        break

                    targets.append(locator)

                if len(targets) != len(selected_options):
                    skip(result, "Could not safely locate all options.")
                    continue

                for locator in targets:
                    await locator.check()

            else:

                if not isinstance(answer, (str, int, float)):
                    skip(result, "Incompatible answer type.")
                    continue

                locator = await _get_element(page, extracted)

                if locator is None:
                    skip(result, "Could not safely locate field.")
                    continue

                if field_type == "select":

                    option = _match_option(
                        str(answer),
                        extracted.get("options", [])
                    )

                    if option is None:
                        skip(result, "No unique matching dropdown option.")
                        continue

                    await locator.select_option(
                        value=option["value"]
                    )

                elif field_type in (
                    "text", "number", "email", "tel",
                    "url", "search", "date", "textarea"
                ):

                    await locator.fill(str(answer))

                else:
                    skip(result, "Unsupported field type.")
                    continue

            report["filled"].append({
                "question": extracted.get("question", ""),
                "answer": answer,
                "type": field_type
            })

        except (PlaywrightError, ValueError) as error:
            skip(result, f"Browser interaction failed: {error}")

    return report
