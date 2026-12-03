
from database.db import get_all_profile_data, get_all_question_aliases
from engine.normalizer import normalize_question, normalize_synonyms


# Known phrases associated with profile fields.
FIELD_ALIASES = {
    ("automotive", "fuel_type"): [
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


def match_question(question: str):
    """
    Match a survey question against stored profile information.

    Returns:
        dict: Matched profile information.
        None: If no reliable match is found.
    """

    normalized_question = normalize_synonyms(normalize_question(question))

    if not normalized_question:
        return None

    # Load existing profile entries.
    profile = get_all_profile_data()

    # Load learned question aliases.
    learned_aliases = get_all_question_aliases()

    # Organize learned aliases by their associated profile field.
    learned_fields = {}

    for question_alias, category, field in learned_aliases:
        key = (category, field)

        if key not in learned_fields:
            learned_fields[key] = []

        learned_fields[key].append(question_alias)

    matches = []

    for record in profile:
        category = record[1]
        field = record[2]
        value = record[3]
        data_type = record[4]
        information_type = record[5]

        # Combine hardcoded and learned aliases.
        aliases = FIELD_ALIASES.get((category, field), [])

        aliases = aliases + learned_fields.get(
            (category, field), []
        )

        # Also allow matching the actual field name.
        aliases = aliases + [field.replace("_", " ")]

        for alias in aliases:
            normalized_alias = normalize_synonyms(normalize_question(alias))

            # Match complete phrases, not partial words.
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
        return None

    # Prefer the longest matching phrase.
    matches.sort(
        key=lambda match: match["score"],
        reverse=True
    )

    best_score = matches[0]["score"]

    # Find all candidates with the same strongest score.
    best_matches = [
        match for match in matches
        if match["score"] == best_score
    ]

    # Avoid guessing if different fields are equally likely.
    unique_fields = {
        (match["category"], match["field"])
        for match in best_matches
    }

    if len(unique_fields) != 1:
        return None

    result = best_matches[0].copy()

    # Internal ranking detail; not needed by the caller.
    result.pop("score")

    return result
