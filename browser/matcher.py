
from engine.matcher import match_question
from engine.question_types import identify_question_type


def match_extracted_questions(questions):
    """
    Match extracted browser questions against stored profile data.

    Returns a list containing:
        - Original extracted question
        - Identified question type
        - Matching profile information, if found
        - Proposed answer, if found
        - Match status
    """

    results = []

    for question in questions:

        question_text = (
            question.get("question")
            or question.get("label")
            or ""
        ).strip()

        question_type = identify_question_type(question_text)

        match = (
            match_question(question_text)
            if question_text else None
        )

        results.append({
            "extracted": question,
            "question_type": question_type,
            "match": match,
            "answer": match["value"] if match else None,
            "status": "matched" if match else "unmatched"
        })

    return results
