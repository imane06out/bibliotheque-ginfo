# Gestion d'une bibliothèque du Département G.Info

Application de bureau en **Python** (POO) avec interface graphique **Tkinter** et base de données **MySQL**.
Projet du module Programmation Orientée Objet en Python — Cycle ingénieur LSI 1 (projet n°7, Partie II).

**Auteures :** CHIBIBI Nouhaila · OUTAZOULT Imane
**Encadrant :** Pr. EN-NAIMI El Mokhtar

## Fonctionnalités
- **Livres** : ajouter, modifier, supprimer, rechercher par titre.
- **Étudiants** : ajouter, modifier, supprimer, rechercher par nom.
- **Emprunts** : enregistrer un emprunt (contrôle du stock), enregistrer un retour, consulter les emprunts en cours et l'historique.
- **Contrôle des saisies** : champs obligatoires, quantité entière, e-mail, date au format `AAAA-MM-JJ`, messages d'erreur clairs.

## Organisation du projet
```
bibliotheque-ginfo/
├── classes/
│   ├── livre.py            # classe Livre
│   ├── etudiant.py         # classe Etudiant
│   ├── emprunt.py          # classe Emprunt
│   └── bibliotheque.py     # classe Bibliotheque (logique métier + requêtes SQL)
├── database/
│   └── connexion.py        # connexion MySQL (mysql.connector)
├── creation_jeux_de_donnees/
│   ├── bibliotheque_schema.sql   # création de la base et des 3 tables
│   └── bibliotheque_donnees.sql  # jeu de données de test
├── interface_Tkinter.py    # interface graphique (à lancer)
├── ui_helpers.py           # fonctions de vérification des saisies
├── test_interface.py       # fonctions d'accès utilisées par l'interface
├── test_bibliotheque.py    # script de test de la classe Bibliotheque
└── soutenance_bibliotheque.pptx
```

**Architecture en couches :** interface Tkinter → `test_interface.py` → `classes/bibliotheque.py` → `database/connexion.py` → MySQL (`bibliotheque_db`).

## Prérequis
- Python 3.9 ou plus (Tkinter est inclus avec Python ; sous Linux : `sudo apt install python3-tk`).
- MySQL ou MariaDB (par exemple via XAMPP ou WAMP).
- Le connecteur Python pour MySQL :
```
pip install mysql-connector-python
```

## Installation
1. **Démarrer MySQL** (XAMPP : bouton *Start* en face de MySQL).
2. **Créer la base et les tables** : dans phpMyAdmin (`http://localhost/phpmyadmin`), onglet *Importer*, choisir `creation_jeux_de_donnees/bibliotheque_schema.sql`, puis *Exécuter*.
3. **Charger les données de test** : importer de la même façon `creation_jeux_de_donnees/bibliotheque_donnees.sql` (à faire sur des tables vides).
4. Vérifier `database/connexion.py` : par défaut hôte `localhost`, utilisateur `root`, mot de passe vide, base `bibliotheque_db`. Adapter ces valeurs si besoin.

## Lancer l'application
Depuis le dossier du projet (celui qui contient `interface_Tkinter.py`) :
```
python interface_Tkinter.py
```
Une fenêtre à trois onglets s'ouvre : **Livres**, **Étudiants**, **Emprunts**.
Si MySQL n'est pas démarré ou si la base n'existe pas, un message « Connexion impossible » s'affiche.

## Utilisation rapide
1. *Livres* ou *Étudiants* : remplir le formulaire puis **Ajouter** ; cliquer sur une ligne du tableau pour la modifier ou la supprimer.
2. *Emprunts* : choisir un livre disponible et un étudiant, vérifier la date, puis **Emprunter**.
3. Sélectionner un emprunt « En cours » puis **Retourner le livre sélectionné**.
4. Choisir **Historique complet** pour voir tous les emprunts (les retours apparaissent en gris).

## Tests
```
python test_bibliotheque.py
```
Le script déroule une vingtaine d'étapes (ajout, emprunt, retour, livre introuvable ou indisponible, double retour, modification, suppression, recherche) et affiche `SUCCES` ou `ECHEC` pour chacune.

**Attention :** ce script **modifie la base** (il utilise des identifiants fixes, par exemple il modifie le livre n°2). Après l'avoir lancé, réimportez le schéma puis les données pour retrouver le jeu de données d'origine avant une démonstration.

## Limites connues
- Pas d'authentification : l'application est destinée au bibliothécaire.
- Pas de date de retour prévue ni de pénalités de retard.
- Les tests sont des scripts d'affichage, sans vérifications automatiques.
- Les emprunts sont enregistrés dans la table `emprunts` et traités par la classe `Bibliotheque`.