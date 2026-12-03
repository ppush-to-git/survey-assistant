CREATE TABLE IF NOT EXISTS question_aliases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    question_alias TEXT NOT NULL UNIQUE,

    category TEXT NOT NULL,
    field TEXT NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (category, field)
        REFERENCES profile(category, field)
        ON DELETE CASCADE
);