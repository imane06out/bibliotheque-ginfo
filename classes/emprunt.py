class Emprunt:
    def __init__(self, id, livre, etudiant, date_emprunt):
        self.id = id
        self.livre = livre
        self.etudiant = etudiant
        self.date_emprunt = date_emprunt
        self.date_retour = None
        self.statut = "En cours"

    def afficher(self):
        print("ID emprunt :", self.id)
        print("Livre :", self.livre.titre)
        print("Etudiant :", self.etudiant.nom, self.etudiant.prenom)
        print("Date emprunt :", self.date_emprunt)
        print("Date retour :", self.date_retour)
        print("Statut :", self.statut)

    def retourner(self, date_retour):
        if self.statut == "En cours":
            self.date_retour = date_retour
            self.statut = "Retourné"
            print("Retour enregistré avec succès !")
        else:
            print("Ce livre est déjà retourné.")