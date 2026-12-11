
from classes.bibliotheque import Bibliotheque
from classes.livre import Livre
from classes.etudiant import Etudiant


# Creer un objet Bibliotheque
biblio = Bibliotheque()


# ==========================================
# GESTION DES LIVRES
# ==========================================

def ajouter_livre(titre, auteur, isbn, quantite):
    livre = Livre(None, titre, auteur, isbn, quantite, quantite)
    return biblio.ajouter_livre(livre)


def afficher_livres():
    return biblio.afficher_livres()


def modifier_livre(id, titre, auteur, isbn, quantite):
    return biblio.modifier_livre(id, titre, auteur, isbn, quantite)


def supprimer_livre(id):
    return biblio.supprimer_livre(id)


def rechercher_livre(titre):
    return biblio.rechercher_livre(titre)


# ==========================================
# GESTION DES ETUDIANTS
# ==========================================

def ajouter_etudiant(nom, prenom, email, filiere):
    etudiant = Etudiant(None, nom, prenom, email, filiere)
    return biblio.ajouter_etudiant(etudiant)


def afficher_etudiants():
    return biblio.afficher_etudiants()


def modifier_etudiant(id, nom, prenom, email, filiere):
    return biblio.modifier_etudiant(id, nom, prenom, email, filiere)


def supprimer_etudiant(id):
    return biblio.supprimer_etudiant(id)


def rechercher_etudiant(nom):
    return biblio.rechercher_etudiant(nom)


# ==========================================
# GESTION DES EMPRUNTS
# ==========================================

def emprunter_livre(livre_id, etudiant_id, date_emprunt):
    return biblio.emprunter_livre(livre_id, etudiant_id, date_emprunt)


def retourner_livre(emprunt_id, date_retour):
    return biblio.retourner_livre(emprunt_id, date_retour)


def afficher_emprunts_en_cours():
    return biblio.afficher_emprunts_en_cours()


def afficher_historique_emprunts():
    return biblio.afficher_historique_emprunts()


# ==========================================
# FERMER LA CONNEXION
# ==========================================

def fermer_connexion():
    if biblio.connexion.is_connected():
        biblio.connexion.close()


# ==========================================
# TEST DU FICHIER
# ==========================================

if __name__ == "__main__":

    print("\n===== TEST INTERFACE =====")

    print("\nLISTE DES LIVRES :")
    for livre in afficher_livres():
        print(livre)

    print("\nLISTE DES ETUDIANTS :")
    for etudiant in afficher_etudiants():
        print(etudiant)

    print("\nTest termine avec succes !")

    fermer_connexion()
