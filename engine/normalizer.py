
import re
import unicodedata


# Words that should be treated as equivalent.
SYNONYMS = {
    "car": "vehicle",
    "automobile": "vehicle",
    "auto": "vehicle",
}


def normalize_question(question: str) -> str:
    """
    Normalize a survey question for matching.

    Operations:
    - Normalize Unicode characters.
    - Convert text to lowercase.
    - Remove punctuation.
    - Replace punctuation with spaces.
    - Remove unnecessary whitespace.
    """

    if not isinstance(question, str):
        raise TypeError("Question must be a string.")

    question = unicodedata.normalize("NFKC", question)
    question = question.casefold()

    # Remove apostrophes between word characters.
    question = re.sub(r"(?<=\w)['’](?=\w)", "", question)

    # Replace punctuation with spaces.
    question = re.sub(r"[^\w\s]", " ", question)

    # Treat underscores as separators.
    question = question.replace("_", " ")

    # Remove extra whitespace.
    question = " ".join(question.split())

    return question


def normalize_synonyms(text: str) -> str:
    """
    Replace known synonyms with their canonical terms.

    Example:
        automobile -> vehicle
        car -> vehicle
        auto -> vehicle
    """

    if not isinstance(text, str):
        raise TypeError("Text must be a string.")

    for synonym, canonical in SYNONYMS.items():
        pattern = rf"\b{re.escape(synonym)}\b"

        text = re.sub(pattern, canonical, text)

    return text
