
async def extract_questions(page):
    """
    Extract survey questions from native HTML and ARIA-based forms.

    Supports:
        - Native inputs, textareas and selects
        - Radio buttons and checkboxes
        - ARIA radio and checkbox controls
        - ARIA textboxes and comboboxes
        - Google Forms-style role=listitem containers

    Locators are scoped to question containers whenever possible.
    Disabled controls are extracted but marked unavailable.
    """

    return await page.evaluate("""
    () => {
        const nativeElements = Array.from(
            document.querySelectorAll("input, textarea, select")
        );

        const containers = Array.from(
            document.querySelectorAll('[role="listitem"]')
        );

        const results = [];

        function getType(el) {
            const role = el.getAttribute("role");

            if (el.getAttribute("aria-label") === "Other response") {
                return null;
            }

            if (role === "radio") return "radio";
            if (role === "checkbox") return "checkbox";
            if (role === "textbox") return "text";
            if (role === "combobox") return "select";

            if (el.tagName === "TEXTAREA") return "textarea";
            if (el.tagName === "SELECT") return "select";
            if (el.isContentEditable) return "text";

            if (el.tagName === "INPUT") {
                const type = (el.type || "text").toLowerCase();

                if ([
                    "text", "number", "email", "tel",
                    "url", "search", "date", "radio", "checkbox"
                ].includes(type)) {
                    return type;
                }
            }

            return null;
        }

        function isEnabled(el) {
            return !el.disabled &&
                el.getAttribute("aria-disabled") !== "true";
        }

        function labelledByText(el) {
            const ids = (
                el.getAttribute("aria-labelledby") || ""
            ).trim().split(/\\s+/).filter(Boolean);

            return ids
                .map(id => document.getElementById(id))
                .filter(Boolean)
                .map(node => node.innerText.trim())
                .filter(Boolean)
                .join(" ")
                .trim();
        }

        function getQuestion(container, control = null) {
            if (container) {
                const heading = container.querySelector(
                    '[role="heading"], legend, h1, h2, h3, h4'
                );

                if (heading && heading.innerText.trim()) {
                    return heading.innerText.trim();
                }
            }

            if (control) {
                const fieldset = control.closest("fieldset");
                const legend = fieldset
                    ? fieldset.querySelector("legend")
                    : null;

                if (legend && legend.innerText.trim()) {
                    return legend.innerText.trim();
                }

                const labelledBy = labelledByText(control);
                if (labelledBy) return labelledBy;

                const ariaLabel = control.getAttribute("aria-label");
                if (ariaLabel) return ariaLabel.trim();

                const labels = Array.from(control.labels || [])
                    .map(label => label.innerText.trim())
                    .filter(Boolean);

                if (labels.length) return labels[0];

                const placeholder = control.getAttribute("placeholder");
                if (placeholder) return placeholder.trim();
            }

            return "";
        }

        function getControlData(el, containerIndex) {
            const type = getType(el);

            if (!type) return null;

            const role = el.getAttribute("role");
            let locator;

            if (containerIndex !== null) {
                const container = containers[containerIndex];

                if (nativeElements.includes(el)) {
                    locator = {
                        kind: "container-native",
                        containerIndex,
                        index: Array.from(
                            container.querySelectorAll(
                                "input, textarea, select"
                            )
                        ).indexOf(el)
                    };
                } else if (role) {
                    locator = {
                        kind: "role",
                        containerIndex,
                        role,
                        index: Array.from(
                            container.querySelectorAll(
                                '[role="' + role + '"]'
                            )
                        ).indexOf(el)
                    };
                } else if (el.isContentEditable) {
                    locator = {
                        kind: "contenteditable",
                        containerIndex,
                        index: Array.from(
                            container.querySelectorAll(
                                '[contenteditable="true"]'
                            )
                        ).indexOf(el)
                    };
                } else {
                    return null;
                }
            } else {
                const nativeIndex = nativeElements.indexOf(el);

                if (nativeIndex === -1) return null;

                locator = {
                    kind: "native",
                    index: nativeIndex
                };
            }

            const labels = Array.from(el.labels || [])
                .map(label => label.innerText.trim())
                .filter(Boolean);

            const label =
                el.getAttribute("aria-label") ||
                labelledByText(el) ||
                el.getAttribute("placeholder") ||
                labels[0] ||
                (el.innerText || "").trim() ||
                el.value ||
                "";

            const options = type === "select"
                ? Array.from(el.options || [])
                    .filter(option => option.value !== "")
                    .map(option => ({
                        label: option.text.trim(),
                        value: option.value,
                        enabled: !option.disabled
                    }))
                : [];

            return {
                type,
                name: el.name || null,
                id: el.id || null,
                label,
                locator,
                value: el.value || "",
                enabled: isEnabled(el),
                required: el.required ||
                    el.getAttribute("aria-required") === "true",
                options
            };
        }

        // Google Forms and other role=listitem-based forms.
        containers.forEach((container, containerIndex) => {
            const question = getQuestion(container);

            const controls = Array.from(
                container.querySelectorAll(
                    'input:not([type="hidden"]), textarea, select, ' +
                    '[role="radio"], [role="checkbox"], ' +
                    '[role="textbox"], [role="combobox"], ' +
                    '[contenteditable="true"]'
                )
            );

            const groups = new Map();

            controls.forEach(el => {
                const control = getControlData(el, containerIndex);

                if (!control) return;

                const controlQuestion =
                    question || getQuestion(null, el);

                if (
                    control.type === "radio" ||
                    control.type === "checkbox"
                ) {
                    const key = control.type + ":" +
                        (control.name || control.type);

                    if (!groups.has(key)) {
                        groups.set(key, {
                            question: controlQuestion,
                            type: control.type,
                            name: control.name,
                            formIndex: -1,
                            containerIndex,
                            required: false,
                            enabled: false,
                            options: []
                        });
                    }

                    const group = groups.get(key);

                    group.options.push({
                        label: control.label,
                        value: control.value || control.label,
                        enabled: control.enabled,
                        locator: control.locator
                    });

                    group.required =
                        group.required || control.required;

                    group.enabled =
                        group.enabled || control.enabled;
                } else {
                    results.push({
                        question: controlQuestion,
                        type: control.type,
                        name: control.name,
                        id: control.id,
                        formIndex: -1,
                        containerIndex,
                        required: control.required,
                        enabled: control.enabled,
                        options: control.options,
                        locator: control.locator,
                        label: control.label
                    });
                }
            });

            groups.forEach(group => results.push(group));
        });

        // Native HTML fallback for pages without listitem containers.
        if (containers.length === 0) {
            const groups = new Map();

            nativeElements.forEach((el, index) => {
                const control = getControlData(el, null);

                if (!control) return;

                // Ignore disabled standalone fields.
                if (
                    control.type !== "radio" &&
                    control.type !== "checkbox" &&
                    !control.enabled
                ) {
                    return;
                }

                const formIndex = el.form
                    ? Array.from(document.forms).indexOf(el.form)
                    : -1;

                if (
                    control.type === "radio" ||
                    control.type === "checkbox"
                ) {
                    const fieldset = el.closest("fieldset");

                    const fieldsetIndex = fieldset
                        ? Array.from(
                            document.querySelectorAll("fieldset")
                        ).indexOf(fieldset)
                        : -1;

                    const groupIdentity = control.name
                        ? (
                            fieldset
                                ? "fieldset:" + fieldsetIndex + ":" + control.name
                                : control.name
                        )
                        : "unnamed:" + index;

                    const key = formIndex + ":" +
                        control.type + ":" + groupIdentity;

                    if (!groups.has(key)) {
                        groups.set(key, {
                            question: getQuestion(null, el),
                            type: control.type,
                            name: control.name,
                            formIndex,
                            required: false,
                            enabled: false,
                            options: []
                        });
                    }

                    const group = groups.get(key);

                    // Exclude disabled options from native groups.
                    if (!control.enabled) return;

                    group.options.push({
                        label: control.label,
                        value: control.value,
                        enabled: true,
                        locator: control.locator
                    });

                    group.required =
                        group.required || control.required;

                    group.enabled = true;
                } else {
                    results.push({
                        question: control.label || getQuestion(null, el),
                        type: control.type,
                        name: control.name,
                        id: control.id,
                        formIndex,
                        required: control.required,
                        enabled: control.enabled,
                        options: control.options,
                        locator: control.locator,
                        label: control.label
                    });
                }
            });

            groups.forEach(group => {
                if (group.options.length > 0) {
                    results.push(group);
                }
            });
        }

        return results;
    }
    """)
