DROP TABLE IF EXISTS fact_event;
DROP TABLE IF EXISTS dim_person;
DROP TABLE IF EXISTS dim_item;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_branch;

CREATE TABLE dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year INTEGER NOT NULL,
    month INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    day INTEGER NOT NULL CHECK (day BETWEEN 1 AND 31)
);

CREATE TABLE dim_branch (
    branch_key INTEGER PRIMARY KEY,
    branch_name VARCHAR NOT NULL UNIQUE
);

CREATE TABLE dim_item (
    item_key INTEGER PRIMARY KEY,
    item_id INTEGER NOT NULL UNIQUE,
    title VARCHAR NOT NULL,
    category VARCHAR NOT NULL,
    price DOUBLE NOT NULL CHECK (price >= 0)
);

CREATE TABLE dim_person (
    person_key INTEGER PRIMARY KEY,
    person_id INTEGER NOT NULL,
    name VARCHAR NOT NULL,
    branch VARCHAR NOT NULL,
    plan VARCHAR NOT NULL CHECK (plan IN ('standart', 'premium')),
    effective_from DATE NOT NULL,
    effective_to DATE,
    is_current BOOLEAN NOT NULL,
    UNIQUE(person_id, effective_from)
);

CREATE TABLE fact_event (
    event_id INTEGER PRIMARY KEY,
    person_key INTEGER NOT NULL,
    item_key INTEGER NOT NULL,
    branch_key INTEGER NOT NULL,
    date_key INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    revenue DOUBLE NOT NULL CHECK (revenue >= 0),
    FOREIGN KEY (person_key) REFERENCES dim_person(person_key),
    FOREIGN KEY (item_key) REFERENCES dim_item(item_key),
    FOREIGN KEY (branch_key) REFERENCES dim_branch(branch_key),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);
