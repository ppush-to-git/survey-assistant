
# Survey Assistant

A Python-based survey assistance tool that maintains
a structured user profile and helps match survey
questions to previously stored information.

The goal is to reduce repetitive manual answering
through profile management, question matching,
interactive learning, and browser integration.

## Features

- SQLite-based profile storage
- Profile CRUD operations
- Command-line profile manager
- Categorized profile information
- Fact and preference classification
- Profile search
- Rule-based question matching (in development)
- Interactive profile learning (planned)
- Browser integration using Playwright (planned)

## Tech Stack

- Python
- SQLite
- Playwright (planned for browser integration)

## Project Structure

survey-assistant/
│
├── app.py
├── config.py
│
├── database/
│   ├── db.py
│   ├── schema.sql
│   └── profile.db
│
├── profile_manager/
│   ├── __init__.py
│   └── manager.py
│
├── engine/
│   ├── __init__.py
│   ├── normalizer.py
│   ├── matcher.py
│   └── question_types.py
│
├── browser/
│   ├── browser.py
│   ├── extractor.py
│   └── autofill.py
│
├── interface/
│   ├── __init__.py
│   └── cli.py
│
├── tests/
│
├── requirements.txt
├── .gitignore
└── README.md

## Setup

1. Clone the repository.

2. Create a virtual environment:

   python -m venv venv

3. Activate it:

   Windows:
   venv\Scripts\activate

4. Install dependencies:

   pip install -r requirements.txt

5. Run the application:

   python app.py

## Profile Data Structure

Each profile entry contains:

| Field | Description |
|---|---|
| category | General information category |
| field | Specific information identifier |
| value | Stored answer |
| data_type | Value format |
| information_type | Fact or preference |

Example:

automotive | fuel_type | Petrol | text | fact

employment | status | Self-employed | text | fact

## Development Roadmap

- [x] M0 - Project setup
- [x] M1 - Database CRUD
- [x] M2 - Profile manager CLI
- [x] M3 - Question matching engine
- [ ] M4 - Interactive profile learning
- [ ] M5 - Playwright integration

## Development Philosophy

- Keep database operations separate from application logic.
- Use modular and reusable components.
- Prefer deterministic matching before introducing AI.
- Validate profile information before using it.
- Keep the user in control of survey responses.

## Disclaimer

This project is intended to assist with organizing
profile information and filling out surveys accurately.

It should not be used to fabricate personal information,
bypass eligibility checks, or circumvent platform
security mechanisms.
