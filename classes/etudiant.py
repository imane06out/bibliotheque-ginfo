
class Etudiant:

    # Constructeur
    def __init__(self, id, nom, prenom, email, filiere):

        self.id = id
        self.nom = nom
        self.prenom = prenom
        self.email = email
        self.filiere = filiere

    # Afficher les informations de l'étudiant
    def afficher(self):
        print("ID :", self.id)
        print("Nom :", self.nom)
        print("Prenom :", self.prenom)
        print("Email :", self.email)
        print("Filiere :", self.filiere)
