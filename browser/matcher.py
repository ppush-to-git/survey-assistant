
from engine.matcher import match_question, match_question_detailed
from engine.question_types import identify_question_type


def match_extracted_questions(questions):
    """
    Match extracted browser questions against stored profile data.

    Returns matched, unmatched, or ambiguous results.
    """

    results = []

    for question in questions:
        question_text = (
            question.get("question")
            or question.get("label")
            or ""
        ).strip()

        question_type = identify_question_type(question_text)

        if not question_text:
            results.append({
                "extracted": question,
                "question_type": question_type,
                "match": None,
                "answer": None,
                "status": "unmatched",
                "candidates": []
            })
            continue

        # Keep this call as the compatibility entry point.
        match = match_question(question_text)

        if match is not None:
            results.append({
                "extracted": question,
                "question_type": question_type,
                "match": match,
                "answer": match["value"],
                "status": "matched",
                "candidates": [match]
            })
            continue

        detailed = match_question_detailed(question_text)

        results.append({
            "extracted": question,
            "question_type": question_type,
            "match": None,
            "answer": None,
            "status": (
                "ambiguous"
                if detailed["status"] == "ambiguous"
                else "unmatched"
            ),
            "candidates": detailed["candidates"]
        })

    return results
