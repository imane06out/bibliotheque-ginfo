-- Creation de la base et des 3 tables utilisees 

CREATE DATABASE IF NOT EXISTS bibliotheque_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_general_ci;

USE bibliotheque_db;

-- Livres : "quantite" = nombre d'exemplaires possedes,
--          "disponible" = nombre d'exemplaires actuellement sur l'etagere
CREATE TABLE IF NOT EXISTS livres (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    titre       VARCHAR(255) NOT NULL,
    auteur      VARCHAR(255) NOT NULL,
    isbn        VARCHAR(30),
    quantite    INT NOT NULL DEFAULT 1,
    disponible  INT NOT NULL DEFAULT 1
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS etudiants (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    nom      VARCHAR(100) NOT NULL,
    prenom   VARCHAR(100) NOT NULL,
    email    VARCHAR(255) NOT NULL UNIQUE,
    filiere  VARCHAR(100)
) ENGINE=InnoDB;

-- Emprunts : date_retour reste NULL tant que le livre n'est pas rendu
CREATE TABLE IF NOT EXISTS emprunts (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    livre_id      INT NOT NULL,
    etudiant_id   INT NOT NULL,
    date_emprunt  DATE NOT NULL,
    date_retour   DATE NULL,
    statut        VARCHAR(20) NOT NULL DEFAULT 'En cours',
    CONSTRAINT fk_emprunt_livre    FOREIGN KEY (livre_id)    REFERENCES livres(id),
    CONSTRAINT fk_emprunt_etudiant FOREIGN KEY (etudiant_id) REFERENCES etudiants(id)
) ENGINE=InnoDB;