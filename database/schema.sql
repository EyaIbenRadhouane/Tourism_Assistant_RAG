
PRAGMA foreign_keys = ON;

-- Table des régions
CREATE TABLE IF NOT EXISTS regions (
    id_region INTEGER PRIMARY KEY AUTOINCREMENT,
    nom_region TEXT NOT NULL UNIQUE
);

-- Table des destinations
CREATE TABLE IF NOT EXISTS destinations (
    id_destination INTEGER PRIMARY KEY AUTOINCREMENT,
    nom_destination TEXT NOT NULL UNIQUE,
    type_tourisme TEXT NOT NULL,
    id_region INTEGER NOT NULL,
    FOREIGN KEY (id_region)
        REFERENCES regions(id_region)
);

-- Table des activités
CREATE TABLE IF NOT EXISTS activites (
    id_activite INTEGER PRIMARY KEY AUTOINCREMENT,
    nom_activite TEXT NOT NULL,
    id_destination INTEGER NOT NULL,
    FOREIGN KEY (id_destination)
        REFERENCES destinations(id_destination),
    UNIQUE(nom_activite, id_destination)
);
