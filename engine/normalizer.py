
import re
import unicodedata


def normalize_question(question: str) -> str:
    """
    Normalize a survey question for matching.

    Operations:
    - Normalize Unicode characters.
    - Convert text to lowercase.
    - Remove punctuation.
    - Replace punctuation with spaces.
    - Remove unnecessary whitespace.

    Returns:
        str: Normalized question.
    """

    if not isinstance(question, str):
        raise TypeError("Question must be a string.")

    # Normalize Unicode representation
    question = unicodedata.normalize("NFKC", question)

    # Convert to lowercase
    question = question.casefold()

    # Remove apostrophes between word characters
    question = re.sub(r"(?<=\w)['’](?=\w)", "", question)

    # Replace punctuation with spaces
    question = re.sub(r"[^\w\s]", " ", question)

    # Treat underscores as separators
    question = question.replace("_", " ")

    # Remove extra whitespace
    question = " ".join(question.split())

    return question
