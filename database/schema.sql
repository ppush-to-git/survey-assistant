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