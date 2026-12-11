-- Jeu de donnees pour tester l'application.

USE bibliotheque_db;

-- Repartir de zero : decommenter ces 5 lignes
-- SET FOREIGN_KEY_CHECKS = 0;
-- TRUNCATE TABLE emprunts;
-- TRUNCATE TABLE etudiants;
-- TRUNCATE TABLE livres;
-- SET FOREIGN_KEY_CHECKS = 1;

INSERT INTO livres (id, titre, auteur, isbn, quantite, disponible) VALUES
(1, 'Programmation Python',          'A. Benali',   'TEST-0001', 3, 2),
(2, 'Bases de donnees avancees',     'S. Alaoui',   'TEST-0002', 2, 1),
(3, 'Algorithmique et structures',   'M. Tazi',     'TEST-0003', 4, 4),
(4, 'Programmation orientee objet',  'K. Idrissi',  'TEST-0004', 2, 2),
(5, 'Reseaux informatiques',         'N. Bennani',  'TEST-0005', 1, 1);

INSERT INTO etudiants (id, nom, prenom, email, filiere) VALUES
(1, 'Idrissi', 'Salma',   'salma.idrissi@example.ma',   'LSI'),
(2, 'Bennani', 'Youssef', 'youssef.bennani@example.ma', 'LSI'),
(3, 'Alaoui',  'Imane',   'imane.alaoui@example.ma',    'LSI'),
(4, 'Tazi',    'Omar',    'omar.tazi@example.ma',       'Genie Informatique'),
(5, 'Fassi',   'Hajar',   'hajar.fassi@example.ma',     'Genie Informatique');

INSERT INTO emprunts (id, livre_id, etudiant_id, date_emprunt, date_retour, statut) VALUES
(1, 1, 1, '2026-12-01', NULL,         'En cours'),
(2, 2, 2, '2026-12-03', NULL,         'En cours'),
(3, 3, 1, '2026-11-10', '2026-11-24', 'Retourne'),
(4, 1, 3, '2026-11-15', '2026-11-29', 'Retourne');