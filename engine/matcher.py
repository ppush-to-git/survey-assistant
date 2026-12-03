
from database.db import get_all_profile_data, get_all_question_aliases
from engine.normalizer import normalize_question, normalize_synonyms



FIELD_ALIASES = {
    ("automotive", "fuel_type"): [
        "fuel type",
        "type of fuel",
        "what fuel",
        "fuel does your vehicle use",
        "fuel does your car use",
        "vehicle runs on",
    ],

    ("automotive", "preferred_fuel"): [
        "fuel type",
        "type of fuel",
        "what fuel",
        "fuel does your vehicle use",
        "fuel does your car use",
        "vehicle runs on",
    ],

    ("automotive", "preferred_type"): [
        "preferred vehicle type",
        "preferred car type",
        "type of vehicle",
        "type of car",
        "kind of car",
        "kind of vehicle",
        "vehicle do you prefer",
        "car do you prefer",
    ],

    ("employment", "status"): [
        "employment status",
        "current employment",
        "employment situation",
        "are you employed",
        "what do you do for work",
    ],
}



def match_question_detailed(question: str):
    """
    Match a question and distinguish unknown from ambiguous results.

    Returns:
        {
            "status": "matched" | "unknown" | "ambiguous",
            "match": dict | None,
            "candidates": list
        }
    """

    normalized_question = normalize_synonyms(
        normalize_question(question)
    )

    if not normalized_question:
        return {
            "status": "unknown",
            "match": None,
            "candidates": []
        }

    profile = get_all_profile_data()
    learned_aliases = get_all_question_aliases()

    learned_fields = {}

    for question_alias, category, field in learned_aliases:
        key = (category, field)
        learned_fields.setdefault(key, []).append(question_alias)

    matches = []

    for record in profile:
        category = record[1]
        field = record[2]
        value = record[3]
        data_type = record[4]
        information_type = record[5]

        aliases = FIELD_ALIASES.get((category, field), [])

        aliases = aliases + learned_fields.get(
            (category, field), []
        )

        aliases = aliases + [field.replace("_", " ")]

        for alias in aliases:
            normalized_alias = normalize_synonyms(
                normalize_question(alias)
            )

            if f" {normalized_alias} " in f" {normalized_question} ":
                matches.append({
                    "category": category,
                    "field": field,
                    "value": value,
                    "data_type": data_type,
                    "information_type": information_type,
                    "matched_phrase": normalized_alias,
                    "score": len(normalized_alias.split()),
                })

    if not matches:
        return {
            "status": "unknown",
            "match": None,
            "candidates": []
        }

    matches.sort(
        key=lambda match: match["score"],
        reverse=True
    )

    best_score = matches[0]["score"]

    best_matches = [
        match for match in matches
        if match["score"] == best_score
    ]

    unique_fields = {
        (match["category"], match["field"])
        for match in best_matches
    }

    if len(unique_fields) != 1:
        candidates = []

        seen = set()

        for match in best_matches:
            key = (match["category"], match["field"])

            if key not in seen:
                candidate = match.copy()
                candidate.pop("score")
                candidates.append(candidate)
                seen.add(key)

        return {
            "status": "ambiguous",
            "match": None,
            "candidates": candidates
        }

    result = best_matches[0].copy()
    result.pop("score")

    return {
        "status": "matched",
        "match": result,
        "candidates": [result]
    }


def match_question(question: str):
    """
    Backwards-compatible matching interface.

    Returns a matched profile record or None.
    """

    result = match_question_detailed(question)

    if result["status"] != "matched":
        return None

    return result["match"]
