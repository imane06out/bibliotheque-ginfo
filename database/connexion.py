#Ce fichier servira à établir la connexion entre Python et MySQL.


import mysql.connector

# Etablir la connexion avec MySQL
connexion = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="bibliotheque_db",
    autocommit=True
)

# Verifier la connexion
if connexion.is_connected():
    print("Connexion à la base de données réussie !")
