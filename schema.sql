PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year INTEGER NOT NULL CHECK (year >= 2000),
    month INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    day INTEGER NOT NULL CHECK (day BETWEEN 1 AND 31)
);

CREATE TABLE IF NOT EXISTS dim_branch (
    branch_key INTEGER PRIMARY KEY,
    branch_name TEXT NOT NULL UNIQUE CHECK (length(trim(branch_name)) > 0)
);

CREATE TABLE IF NOT EXISTS dim_item (
    item_key INTEGER PRIMARY KEY,
    item_id INTEGER NOT NULL UNIQUE,
    title TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('A', 'B', 'C', 'D')),
    price REAL NOT NULL CHECK (price > 0)
);

CREATE TABLE IF NOT EXISTS dim_person (
    person_key INTEGER PRIMARY KEY,
    person_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    branch TEXT NOT NULL,
    plan TEXT NOT NULL CHECK (plan IN ('standart', 'premium')),
    effective_from DATE NOT NULL,
    effective_to DATE,
    is_current INTEGER NOT NULL CHECK (is_current IN (0, 1))
);

CREATE TABLE IF NOT EXISTS fact_events (
    event_id INTEGER PRIMARY KEY,
    person_key INTEGER NOT NULL REFERENCES dim_person(person_key),
    item_key INTEGER NOT NULL REFERENCES dim_item(item_key),
    branch_key INTEGER NOT NULL REFERENCES dim_branch(branch_key),
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    event_date DATE NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    line_amount REAL NOT NULL CHECK (line_amount >= 0)
);
