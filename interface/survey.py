
from engine.matcher import match_question
from engine.question_types import identify_question_type
from profile_manager.manager import add_information
from database.db import add_question_alias


# Convert detected question types into database data types.
DATA_TYPE_MAP = {
    "text": "text",
    "number": "number",
    "boolean": "boolean",
    "date": "date",
    "choice": "text",
}


def process_question(question, input_func=input, output_func=print):
    """
    Process a survey question.

    1. Search the existing profile.
    2. Return an existing answer if matched.
    3. Otherwise, collect missing information.
    4. Ask permission before saving it.
    5. Optionally remember the question wording as an alias.

    Returns:
        dict: Result describing what happened.
    """

    question = question.strip()

    if not question:
        return {"status": "invalid"}

    # Step 1: Try matching against the existing profile.
    match = match_question(question)

    if match:
        output_func(f"Found answer: {match['value']}")

        return {
            "status": "matched",
            "answer": match["value"],
            "category": match["category"],
            "field": match["field"],
        }

    # Step 2: No match found.
    output_func("I don't have this information yet.")

    # Step 3: Identify expected answer format.
    question_type = identify_question_type(question)

    data_type = DATA_TYPE_MAP[question_type]

    output_func(f"Expected answer type: {question_type}")

    # Step 4: Collect profile metadata.
    category = input_func(
        "Enter category (e.g. automotive): "
    ).strip().lower()

    field = input_func(
        "Enter field (e.g. preferred_brand): "
    ).strip().lower()

    if not category or not field:
        output_func("Category and field cannot be empty.")
        return {"status": "invalid"}

    # Step 5: Collect the answer.
    value = input_func("Enter your answer: ").strip()

    if not value:
        output_func("Answer cannot be empty.")
        return {"status": "invalid"}

    # Step 6: Identify whether this is a fact or preference.
    information_type = input_func(
        "Is this a fact or preference? "
    ).strip().lower()

    if information_type not in ("fact", "preference"):
        output_func("Invalid information type.")
        return {"status": "invalid"}

    # Step 7: Request permission to save.
    confirmation = input_func(
        f"Save '{value}' to your profile? (y/n): "
    ).strip().lower()

    if confirmation not in ("y", "yes"):
        output_func("Information was not saved.")
        return {"status": "not_saved"}

    # Step 8: Save through the existing profile manager.
    saved = add_information(
        category, field, value, data_type, information_type
    )

    if not saved:
        output_func("Could not save information.")
        return {"status": "not_saved"}

    output_func("Information saved successfully.")

    # Step 9: Optionally remember this question's wording.
    alias_confirmation = input_func(
        "Remember this question's wording for future surveys? (y/n): "
    ).strip().lower()

    if alias_confirmation in ("y", "yes"):
        alias_saved = add_question_alias(
            question,
            category,
            field
        )

        if alias_saved:
            output_func("Question wording remembered successfully.")
        else:
            output_func(
                "Could not save question wording. "
                "It may already exist or the profile field may be missing."
            )
    else:
        output_func("Question wording was not remembered.")

    return {
        "status": "saved",
        "category": category,
        "field": field,
        "value": value,
        "data_type": data_type,
        "information_type": information_type,
    }
