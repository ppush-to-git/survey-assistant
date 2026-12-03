
CREATE TABLE IF NOT EXISTS profile (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    category TEXT NOT NULL,
    field TEXT NOT NULL,
    value TEXT NOT NULL,

    data_type TEXT NOT NULL DEFAULT 'text',

    information_type TEXT NOT NULL DEFAULT 'fact',

    last_verified TIMESTAMP,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE(category, field)
);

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
