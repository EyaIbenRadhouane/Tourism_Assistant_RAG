-- ==========================================
-- INSERTION DES REGIONS
-- ==========================================

INSERT OR IGNORE INTO regions (nom_region) VALUES
('Nord'),
('Centre'),
('Sud');

-- ==========================================
-- INSERTION DES DESTINATIONS
-- ==========================================

INSERT OR IGNORE INTO destinations
(nom_destination, type_tourisme, id_region)
VALUES
('Tunis', 'Culturel', (SELECT id_region FROM regions WHERE nom_region = 'Nord')),
('Sidi Bou Said', 'Culturel', (SELECT id_region FROM regions WHERE nom_region = 'Nord')),
('Tabarka', 'Nature', (SELECT id_region FROM regions WHERE nom_region = 'Nord')),
('Sousse', 'Balnéaire', (SELECT id_region FROM regions WHERE nom_region = 'Centre')),
('Kairouan', 'Culturel', (SELECT id_region FROM regions WHERE nom_region = 'Centre')),
('Hammamet', 'Balnéaire', (SELECT id_region FROM regions WHERE nom_region = 'Centre')),
('Tozeur', 'Saharien', (SELECT id_region FROM regions WHERE nom_region = 'Sud')),
('Douz', 'Saharien', (SELECT id_region FROM regions WHERE nom_region = 'Sud')),
('Djerba', 'Balnéaire', (SELECT id_region FROM regions WHERE nom_region = 'Sud')),
('Tataouine', 'Culturel', (SELECT id_region FROM regions WHERE nom_region = 'Sud'));

-- ==========================================
-- INSERTION DES ACTIVITES
-- ==========================================
INSERT OR IGNORE INTO activites (nom_activite, id_destination)
VALUES
('Visite de la Médina', (SELECT id_destination FROM destinations WHERE nom_destination = 'Tunis')),
('Visite du village', (SELECT id_destination FROM destinations WHERE nom_destination = 'Sidi Bou Said')),
('Plongée et activités nautiques', (SELECT id_destination FROM destinations WHERE nom_destination = 'Tabarka')),
('Visite du musée archéologique', (SELECT id_destination FROM destinations WHERE nom_destination = 'Sousse')),
('Visite de la Grande Mosquée', (SELECT id_destination FROM destinations WHERE nom_destination = 'Kairouan')),
('Activités de plage', (SELECT id_destination FROM destinations WHERE nom_destination = 'Hammamet')),
('Visite des oasis', (SELECT id_destination FROM destinations WHERE nom_destination = 'Tozeur')),
('Excursion dans le désert', (SELECT id_destination FROM destinations WHERE nom_destination = 'Douz')),
('Découverte des plages', (SELECT id_destination FROM destinations WHERE nom_destination = 'Djerba')),
('Découverte des ksour', (SELECT id_destination FROM destinations WHERE nom_destination = 'Tataouine'));