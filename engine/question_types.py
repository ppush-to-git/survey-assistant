
from engine.normalizer import normalize_question


QUESTION_PATTERNS = {
    "boolean": [
        "are you",
        "do you",
        "does your",
        "have you",
        "is your",
        "can you",
        "would you",
        "will you",
    ],

    "number": [
        "how old",
        "how many",
        "how much",
        "how long",
        "what is your age",
        "what is the maximum",
        "what is the minimum",
    ],

    "date": [
        "when did",
        "when was",
        "what date",
        "date of birth",
        "when were you",
    ],

    "choice": [
        "which",
        "select",
        "choose",
        "what type",
        "what kind",
        "what is your preferred",
    ],

}


def identify_question_type(question: str) -> str:
    """
    Identify the expected answer format of a survey question.

    Returns:
        str: boolean, number, date, choice, or text.
    """

    normalized = normalize_question(question)

    if not normalized:
        return "text"

    for question_type, patterns in QUESTION_PATTERNS.items():
        for pattern in patterns:
            normalized_pattern = normalize_question(pattern)

            if normalized.startswith(normalized_pattern):
                return question_type

    return "text"
