
import asyncio

from browser.browser import BrowserManager
from browser.extractor import extract_questions
from browser.matcher import match_extracted_questions
from browser.autofill import autofill_questions


def answer_has_valid_option(result):
    """Check whether a proposed answer maps to an actual control option."""

    extracted = result.get("extracted", {})
    field_type = extracted.get("type")
    answer = result.get("answer")

    if field_type not in ("radio", "checkbox"):
        return True

    answers = (
        list(answer)
        if isinstance(answer, (list, tuple, set))
        else [answer]
    )

    if not answers:
        return False

    options = extracted.get("options", [])

    for individual_answer in answers:
        target = str(individual_answer).strip().casefold()

        matches = [
            option for option in options
            if (
                target == str(option.get("label") or "").strip().casefold()
                or target == str(option.get("value") or "").strip().casefold()
            )
        ]

        if len(matches) != 1 or not matches[0].get("enabled", True):
            return False

    return True


def display_review(results):
    """Display detected questions and identify safe autofill candidates."""

    print("\n========== SURVEY REVIEW ==========")

    eligible = []

    for index, result in enumerate(results, start=1):
        extracted = result["extracted"]
        question = extracted.get("question") or "(Question unavailable)"

        print(f"\n[{index}] {question}")
        print("Type:", extracted.get("type"))
        print("Status:", result["status"])

        if result["status"] == "matched":
            print("Proposed answer:", result["answer"])

            if not extracted.get("enabled", True):
                print("Not eligible: control is disabled.")

            elif not answer_has_valid_option(result):
                print(
                    "Not eligible: proposed answer does not match "
                    "an available enabled option."
                )

            else:
                print("Eligible for autofill.")
                eligible.append((index, result))

        elif result["status"] == "ambiguous":
            print("Multiple possible profile matches:")

            for candidate in result["candidates"]:
                print(
                    f"  - {candidate['category']}."
                    f"{candidate['field']}: {candidate['value']}"
                )

            print("Not eligible for autofill.")

        else:
            print("No matching profile information.")
            print("Not eligible for autofill.")

    print("\n===================================")

    return eligible


def select_answers_for_autofill(eligible, input_func=input):
    """Request explicit approval for selected questions."""

    if not eligible:
        print("\nNo questions are eligible for autofill.")
        return []

    print("\nEligible question numbers:")

    for index, result in eligible:
        print(f"{index}. {result['extracted'].get('question', '')}")

    selection = input_func(
        "\nEnter question numbers to autofill "
        "(comma-separated), or press Enter to skip: "
    ).strip()

    if not selection:
        return []

    try:
        selected_numbers = {
            int(number.strip())
            for number in selection.split(",")
        }
    except ValueError:
        print("Invalid selection. Nothing will be filled.")
        return []

    eligible_numbers = {index for index, _ in eligible}

    if not selected_numbers.issubset(eligible_numbers):
        print("Selection contains ineligible question numbers.")
        print("Nothing will be filled.")
        return []

    return [
        result
        for index, result in eligible
        if index in selected_numbers
    ]


def display_autofill_report(report):
    """Display the autofill results."""

    print("\n========== AUTOFILL REPORT ==========")

    print(f"\nSuccessfully filled: {len(report['filled'])}")

    for item in report["filled"]:
        print(f"  - {item['question']}: {item['answer']}")

    print(f"\nSkipped: {len(report['skipped'])}")

    for item in report["skipped"]:
        print(f"  - {item['question']}: {item['reason']}")

    print("\nSurvey was NOT submitted.")
    print("=====================================")


async def run_browser_survey():
    """Run the browser survey review and approved autofill workflow."""

    browser_manager = BrowserManager()

    try:
        url = input("\nEnter survey URL: ").strip()

        if not url:
            print("No URL provided.")
            return

        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        await browser_manager.start()

        response = await browser_manager.navigate(url)

        if response is None:
            print("Could not navigate to the survey.")
            return

        print("\nNavigation successful!")
        print("HTTP status:", response.status)
        print("Page title:", await browser_manager.get_title())

        page = browser_manager.page

        input(
            "\nIf the form is fully loaded, press Enter to extract "
            "and review its controls..."
        )

        questions = await extract_questions(page)

        if not questions:
            print("\nNo supported survey questions were detected.")
            input("\nPress Enter to close the browser...")
            return

        print(f"\nDetected {len(questions)} survey questions.")

        matches = match_extracted_questions(questions)

        eligible = display_review(matches)

        approved = select_answers_for_autofill(eligible)

        if not approved:
            print("\nNo answers approved for autofill.")
            input("\nBrowser will remain open. Press Enter to close...")
            return

        print(f"\nApproved {len(approved)} questions.")

        report = await autofill_questions(page, approved)

        display_autofill_report(report)

        input("\nPress Enter to close the browser...")

    except Exception as error:
        print(f"\nSurvey workflow failed: {error}")
        input("\nPress Enter to close the browser...")

    finally:
        await browser_manager.close()
        print("\nBrowser closed.")


if __name__ == "__main__":
    asyncio.run(run_browser_survey())
