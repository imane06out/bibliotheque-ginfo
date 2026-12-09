
# Importer la connexion à MySQL
from database.connexion import connexion


class Bibliotheque:

    # Constructeur
    def __init__(self):
        self.connexion = connexion

    # ==================================
    # GESTION DES LIVRES
    # ==================================

    # Ajouter un livre
    def ajouter_livre(self, livre):

        curseur = self.connexion.cursor()

        sql = """
        INSERT INTO livres
        (titre, auteur, isbn, quantite, disponible)
        VALUES (%s, %s, %s, %s, %s)
        """

        valeurs = (
            livre.titre,
            livre.auteur,
            livre.isbn,
            livre.quantite,
            livre.disponible
        )

        curseur.execute(sql, valeurs)
        self.connexion.commit()

        curseur.close()
        print("Livre ajouté avec succès !")

    # Afficher tous les livres
    def afficher_livres(self):

        curseur = self.connexion.cursor()

        curseur.execute("SELECT * FROM livres")

        livres = curseur.fetchall()

        for livre in livres:
            print(livre)

        curseur.close()

    # Modifier un livre
    def modifier_livre(self, id, nouveau_titre, nouvel_auteur,
                       nouvel_isbn, nouvelle_quantite):

        curseur = self.connexion.cursor()

        sql = """
        UPDATE livres
        SET titre=%s, auteur=%s, isbn=%s,
            quantite=%s,
            disponible = disponible + (%s - quantite)
        WHERE id=%s
        """

        valeurs = (
            nouveau_titre,
            nouvel_auteur,
            nouvel_isbn,
            nouvelle_quantite,
            nouvelle_quantite,
            id
        )

        curseur.execute(sql, valeurs)
        self.connexion.commit()

        print("Livre modifié avec succès !")
        curseur.close()

    # Supprimer un livre
    def supprimer_livre(self, id):

        curseur = self.connexion.cursor()

        curseur.execute(
            "DELETE FROM livres WHERE id=%s",
            (id,)
        )

        self.connexion.commit()

        print("Livre supprimé avec succès !")
        curseur.close()

    # Rechercher un livre par son titre
    def rechercher_livre(self, titre):

        curseur = self.connexion.cursor()

        curseur.execute(
            "SELECT * FROM livres WHERE titre LIKE %s",
            ("%" + titre + "%",)
        )

        resultats = curseur.fetchall()

        for livre in resultats:
            print(livre)

        curseur.close()

    # ==================================
    # GESTION DES ETUDIANTS
    # ==================================

    # Ajouter un étudiant
    def ajouter_etudiant(self, etudiant):

        curseur = self.connexion.cursor()

        sql = """
        INSERT INTO etudiants (nom, prenom, email, filiere)
        VALUES (%s, %s, %s, %s)
        """

        valeurs = (
            etudiant.nom,
            etudiant.prenom,
            etudiant.email,
            etudiant.filiere
        )

        curseur.execute(sql, valeurs)
        self.connexion.commit()

        print("Etudiant ajouté avec succès !")
        curseur.close()

    # Afficher tous les étudiants
    def afficher_etudiants(self):

        curseur = self.connexion.cursor()

        curseur.execute("SELECT * FROM etudiants")

        resultats = curseur.fetchall()

        for etudiant in resultats:
            print(etudiant)

        curseur.close()

    # Modifier un étudiant
    def modifier_etudiant(self, id, nom, prenom, email, filiere):

        curseur = self.connexion.cursor()

        sql = """
        UPDATE etudiants
        SET nom=%s, prenom=%s, email=%s, filiere=%s
        WHERE id=%s
        """

        valeurs = (nom, prenom, email, filiere, id)

        curseur.execute(sql, valeurs)
        self.connexion.commit()

        print("Etudiant modifié avec succès !")
        curseur.close()

    # Supprimer un étudiant
    def supprimer_etudiant(self, id):

        curseur = self.connexion.cursor()

        curseur.execute(
            "DELETE FROM etudiants WHERE id=%s",
            (id,)
        )

        self.connexion.commit()

        print("Etudiant supprimé avec succès !")
        curseur.close()

    # Rechercher un étudiant par son nom
    def rechercher_etudiant(self, nom):

        curseur = self.connexion.cursor()

        curseur.execute(
            "SELECT * FROM etudiants WHERE nom LIKE %s",
            ("%" + nom + "%",)
        )

        resultats = curseur.fetchall()

        for etudiant in resultats:
            print(etudiant)

        curseur.close()

    # ==================================
    # GESTION DES EMPRUNTS
    # ==================================

    # Emprunter un livre
    def emprunter_livre(self, livre_id, etudiant_id, date_emprunt):

        curseur = self.connexion.cursor()

        try:
            self.connexion.start_transaction()

            # Vérifier la disponibilité du livre
            curseur.execute(
                "SELECT disponible FROM livres WHERE id=%s FOR UPDATE",
                (livre_id,)
            )

            resultat = curseur.fetchone()

            if resultat is None:
                raise Exception("Livre introuvable.")

            if resultat[0] <= 0:
                raise Exception("Ce livre n'est pas disponible.")

            # Enregistrer l'emprunt
            sql = """
            INSERT INTO emprunts
            (livre_id, etudiant_id, date_emprunt, statut)
            VALUES (%s, %s, %s, 'En cours')
            """

            curseur.execute(
                sql,
                (livre_id, etudiant_id, date_emprunt)
            )

            # Diminuer le stock disponible
            curseur.execute(
                "UPDATE livres SET disponible = disponible - 1 WHERE id=%s",
                (livre_id,)
            )

            self.connexion.commit()
            print("Emprunt enregistré avec succès !")

        except Exception as erreur:
            self.connexion.rollback()
            print("Erreur :", erreur)

        finally:
            curseur.close()

    # Retourner un livre
    def retourner_livre(self, emprunt_id, date_retour):

        curseur = self.connexion.cursor()

        try:
            self.connexion.start_transaction()

            # Vérifier l'emprunt
            curseur.execute(
                "SELECT livre_id, statut FROM emprunts WHERE id=%s FOR UPDATE",
                (emprunt_id,)
            )

            resultat = curseur.fetchone()

            if resultat is None:
                raise Exception("Emprunt introuvable.")

            livre_id, statut = resultat

            if statut != "En cours":
                raise Exception("Ce livre est déjà retourné.")

            # Enregistrer la date de retour
            curseur.execute(
                """
                UPDATE emprunts
                SET date_retour=%s, statut='Retourné'
                WHERE id=%s
                """,
                (date_retour, emprunt_id)
            )

            # Augmenter le stock disponible
            curseur.execute(
                "UPDATE livres SET disponible = disponible + 1 WHERE id=%s",
                (livre_id,)
            )

            self.connexion.commit()
            print("Retour enregistré avec succès !")

        except Exception as erreur:
            self.connexion.rollback()
            print("Erreur :", erreur)

        finally:
            curseur.close()

    # Afficher les emprunts en cours
    def afficher_emprunts_en_cours(self):

        curseur = self.connexion.cursor()

        sql = """
        SELECT
            emprunts.id,
            livres.titre,
            etudiants.nom,
            etudiants.prenom,
            emprunts.date_emprunt,
            emprunts.statut
        FROM emprunts
        INNER JOIN livres ON emprunts.livre_id = livres.id
        INNER JOIN etudiants ON emprunts.etudiant_id = etudiants.id
        WHERE emprunts.statut = 'En cours'
        """

        curseur.execute(sql)

        resultats = curseur.fetchall()

        for emprunt in resultats:
            print(emprunt)

        curseur.close()

    # Afficher l'historique de tous les emprunts
    def afficher_historique_emprunts(self):

        curseur = self.connexion.cursor()

        sql = """
        SELECT
            emprunts.id,
            livres.titre,
            etudiants.nom,
            etudiants.prenom,
            emprunts.date_emprunt,
            emprunts.date_retour,
            emprunts.statut
        FROM emprunts
        INNER JOIN livres ON emprunts.livre_id = livres.id
        INNER JOIN etudiants ON emprunts.etudiant_id = etudiants.id
        ORDER BY emprunts.id DESC
        """

        curseur.execute(sql)

        resultats = curseur.fetchall()

        for emprunt in resultats:
            print(emprunt)

        curseur.close()

