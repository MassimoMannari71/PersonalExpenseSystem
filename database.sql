-- Tabella delle categorie
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    CHECK (LENGTH(name) > 0)
);

-- Tabella delle spese
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    category_id INTEGER NOT NULL,
    description TEXT,
    amount REAL NOT NULL CHECK (amount > 0),

    FOREIGN KEY (category_id) REFERENCES categories(id)
);

-- Inserimento categorie di esempio
INSERT INTO categories (name) VALUES
('Casa'),
('Trasporti'),
('Cibo'),
('Svago');

-- Inserimento spese di esempio
INSERT INTO expenses (date, category_id, description, amount) VALUES
('2024-05-01', 1, 'Affitto', 650),
('2024-05-03', 3, 'Spesa supermercato', 45.90),
('2024-05-05', 2, 'Benzina', 20),
('2024-05-06', 4, 'Cinema', 12.50);
