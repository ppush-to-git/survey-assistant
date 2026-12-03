
async def extract_questions(page):
    """
    Extract supported survey questions and form elements
    from a Playwright page.
    """

    elements = await page.locator(
        "input, textarea, select"
    ).evaluate_all("""
        elements => elements.map((el, index) => {

            const type = el.tagName === "TEXTAREA"
                ? "textarea"
                : el.tagName === "SELECT"
                    ? "select"
                    : (el.type || "text").toLowerCase();

            const supported = [
                "text", "number", "email", "tel",
                "url", "search", "date",
                "radio", "checkbox", "textarea", "select"
            ];

            if (!supported.includes(type) || el.disabled) {
                return null;
            }

            const labels = Array.from(el.labels || [])
                .map(label => label.innerText.trim())
                .filter(Boolean);

            const fieldset = el.closest("fieldset");
            const legend = fieldset?.querySelector("legend");

            const labelledBy = el.getAttribute("aria-labelledby");

            let question = "";

            if (legend) {
                question = legend.innerText.trim();
            } else if (labelledBy) {
                question = labelledBy.split(/\s+/)
                    .map(id => document.getElementById(id)?.innerText || "")
                    .join(" ").trim();
            } else if (el.getAttribute("aria-label")) {
                question = el.getAttribute("aria-label").trim();
            } else {
                const container = el.closest(
                    '[role="group"], [role="radiogroup"], ' +
                    '[data-question], .question, .form-group'
                );

                const heading = container?.querySelector(
                    "legend, h1, h2, h3, h4, label"
                );

                if (heading) {
                    question = heading.innerText.trim();
                } else if (labels.length) {
                    question = labels[0];
                }
            }

            const options = type === "select"
                ? Array.from(el.options)
                    .filter(option => option.value !== "")
                    .map(option => ({
                        label: option.text.trim(),
                        value: option.value
                    }))
                : [];

            const formIndex = Array.from(
                document.forms
            ).indexOf(el.form);

            return {
                index,
                formIndex,
                type,
                name: el.name || null,
                id: el.id || null,
                required: el.required ||
                    el.getAttribute("aria-required") === "true",
                disabled: el.disabled,
                question,
                labels,
                value: el.value,
                options
            };
        })
    """)

    elements = [
        element for element in elements
        if element is not None
    ]

    questions = []
    grouped = {}

    for element in elements:

        element_type = element["type"]

        if element_type in ("radio", "checkbox"):

            group_key = (
                element["formIndex"],
                element_type,
                element["name"] or element["id"] or
                f"unnamed_{element['index']}"
            )

            if group_key not in grouped:

                question = {
                    "question": element["question"],
                    "type": element_type,
                    "name": element["name"],
                    "formIndex": element["formIndex"],
                    "index": element["index"],
                    "required": element["required"],
                    "options": []
                }

                grouped[group_key] = question
                questions.append(question)

            question = grouped[group_key]

            label = (
                element["labels"][0]
                if element["labels"]
                else element["value"]
            )

            question["options"].append({
                "label": label,
                "value": element["value"],
                "index": element["index"]
            })

            question["required"] = (
                question["required"] or element["required"]
            )

        else:

            question = {
                "question": element["question"] or (
                    element["labels"][0]
                    if element["labels"] else ""
                ),
                "type": element_type,
                "name": element["name"],
                "id": element["id"],
                "formIndex": element["formIndex"],
                "index": element["index"],
                "required": element["required"],
                "options": element["options"]
            }

            if element["labels"]:
                question["label"] = element["labels"][0]

            questions.append(question)

    return questions
