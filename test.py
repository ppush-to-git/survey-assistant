
from database.db import add_question_alias, delete_question_alias
from engine.matcher import match_question

question = "Does your car run on petrol or diesel?"

# Save a learned alias.
created = add_question_alias(
    question,
    "automotive",
    "preferred_fuel"
)

print("ALIAS CREATED:", created)

# Match the new question.
result = match_question(question)

print("MATCH RESULT:", result)

# Clean up.
print("ALIAS DELETED:", delete_question_alias(question))
