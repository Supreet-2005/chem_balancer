CREATE TABLE IF NOT EXISTS compounds (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    formula TEXT UNIQUE NOT NULL,
    element_counts TEXT NOT NULL            -- JSON, e.g. {"Ca":1,"O":2,"H":2}
);
CREATE TABLE IF NOT EXISTS reactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    equation TEXT NOT NULL,
    matrix_rank INTEGER NOT NULL,
    nullity INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS reaction_compounds (
    reaction_id INTEGER REFERENCES reactions(id),
    compound_id INTEGER REFERENCES compounds(id),
    side TEXT CHECK(side IN ('reactant','product')),
    position INTEGER
);
CREATE TABLE IF NOT EXISTS balanced_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reaction_id INTEGER NOT NULL REFERENCES reactions(id),
    status TEXT NOT NULL,
    coefficients TEXT,                      -- JSON list (coefficients or basis)
    balanced_equation TEXT
);
