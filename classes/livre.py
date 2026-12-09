
class Livre:

    # Constructeur
    def __init__(self, id, titre, auteur, isbn, quantite, disponible):

        self.id = id
        self.titre = titre
        self.auteur = auteur
        self.isbn = isbn
        self.quantite = quantite
        self.disponible = disponible

    # Afficher les informations du livre
    def afficher(self):
        print("ID :", self.id)
        print("Titre :", self.titre)
        print("Auteur :", self.auteur)
        print("ISBN :", self.isbn)
        print("Quantité :", self.quantite)
        print("Disponible :", self.disponible)

