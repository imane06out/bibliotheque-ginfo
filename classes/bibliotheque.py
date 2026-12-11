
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

        try:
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

            return True, "Livre ajouté avec succès !"

        except Exception as erreur:
            self.connexion.rollback()
            return False, str(erreur)

        finally:
            curseur.close()

    # Afficher tous les livres
    def afficher_livres(self):

        curseur = self.connexion.cursor()

        try:
            curseur.execute("SELECT * FROM livres")
            return curseur.fetchall()

        finally:
            curseur.close()

    # Modifier un livre
    def modifier_livre(self, id, nouveau_titre, nouvel_auteur,
                       nouvel_isbn, nouvelle_quantite):

        curseur = self.connexion.cursor()

        try:
            # Vérifier si le livre existe
            curseur.execute(
                "SELECT quantite, disponible FROM livres WHERE id=%s",
                (id,)
            )

            resultat = curseur.fetchone()

            if resultat is None:
                return False, "Livre introuvable."

            ancienne_quantite, disponible = resultat

            # Calculer le nombre de livres déjà empruntés
            empruntes = ancienne_quantite - disponible

            if nouvelle_quantite < empruntes:
                return False, "La quantité ne peut pas être inférieure au nombre de livres empruntés."

            if nouvelle_quantite < 0:
                return False, "La quantité doit être positive."

            sql = """
            UPDATE livres
            SET titre=%s,
                auteur=%s,
                isbn=%s,
                quantite=%s,
                disponible=%s
            WHERE id=%s
            """

            nouvelle_disponibilite = nouvelle_quantite - empruntes

            valeurs = (
                nouveau_titre,
                nouvel_auteur,
                nouvel_isbn,
                nouvelle_quantite,
                nouvelle_disponibilite,
                id
            )

            curseur.execute(sql, valeurs)
            self.connexion.commit()

            return True, "Livre modifié avec succès !"

        except Exception as erreur:
            self.connexion.rollback()
            return False, str(erreur)

        finally:
            curseur.close()

    # Supprimer un livre
    def supprimer_livre(self, id):

        curseur = self.connexion.cursor()

        try:
            curseur.execute(
                "DELETE FROM livres WHERE id=%s",
                (id,)
            )

            if curseur.rowcount == 0:
                return False, "Livre introuvable."

            self.connexion.commit()

            return True, "Livre supprimé avec succès !"

        except Exception as erreur:
            self.connexion.rollback()
            return False, str(erreur)

        finally:
            curseur.close()

    # Rechercher un livre par son titre
    def rechercher_livre(self, titre):

        curseur = self.connexion.cursor()

        try:
            requete = """
            SELECT * FROM livres
            WHERE titre LIKE %s
            """

            curseur.execute(requete, ("%" + titre + "%",))

            return curseur.fetchall()

        finally:
            curseur.close()

    # ==================================
    # GESTION DES ETUDIANTS
    # ==================================

    # Ajouter un étudiant
    def ajouter_etudiant(self, etudiant):

        curseur = self.connexion.cursor()

        try:
            sql = """
            INSERT INTO etudiants
            (nom, prenom, email, filiere)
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

            return True, "Etudiant ajouté avec succès !"

        except Exception as erreur:
            self.connexion.rollback()
            return False, str(erreur)

        finally:
            curseur.close()

    # Afficher tous les étudiants
    def afficher_etudiants(self):

        curseur = self.connexion.cursor()

        try:
            curseur.execute("SELECT * FROM etudiants")
            return curseur.fetchall()

        finally:
            curseur.close()

    # Modifier un étudiant
    def modifier_etudiant(self, id, nom, prenom, email, filiere):

        curseur = self.connexion.cursor()

        try:
            curseur.execute(
                "SELECT id FROM etudiants WHERE id=%s",
                (id,)
            )

            if curseur.fetchone() is None:
                return False, "Etudiant introuvable."

            sql = """
            UPDATE etudiants
            SET nom=%s, prenom=%s, email=%s, filiere=%s
            WHERE id=%s
            """

            valeurs = (nom, prenom, email, filiere, id)

            curseur.execute(sql, valeurs)
            self.connexion.commit()

            return True, "Etudiant modifié avec succès !"

        except Exception as erreur:
            self.connexion.rollback()
            return False, str(erreur)

        finally:
            curseur.close()

    # Supprimer un étudiant
    def supprimer_etudiant(self, id):

        curseur = self.connexion.cursor()

        try:
            curseur.execute(
                "DELETE FROM etudiants WHERE id=%s",
                (id,)
            )

            if curseur.rowcount == 0:
                return False, "Etudiant introuvable."

            self.connexion.commit()

            return True, "Etudiant supprimé avec succès !"

        except Exception as erreur:
            self.connexion.rollback()
            return False, str(erreur)

        finally:
            curseur.close()

    # Rechercher un étudiant par son nom
    def rechercher_etudiant(self, nom):

        curseur = self.connexion.cursor()

        try:
            requete = """
            SELECT * FROM etudiants
            WHERE nom LIKE %s
            """

            curseur.execute(requete, ("%" + nom + "%",))

            return curseur.fetchall()

        finally:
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

            # Vérifier si l'étudiant existe
            curseur.execute(
                "SELECT id FROM etudiants WHERE id=%s",
                (etudiant_id,)
            )

            if curseur.fetchone() is None:
                raise Exception("Etudiant introuvable.")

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

            return True, "Emprunt enregistré avec succès !"

        except Exception as erreur:
            self.connexion.rollback()
            return False, str(erreur)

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

            return True, "Retour enregistré avec succès !"

        except Exception as erreur:
            self.connexion.rollback()
            return False, str(erreur)

        finally:
            curseur.close()

    # Afficher les emprunts en cours
    def afficher_emprunts_en_cours(self):

        curseur = self.connexion.cursor()

        try:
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
            WHERE emprunts.statut = 'En cours'
            ORDER BY emprunts.id DESC
            """

            curseur.execute(sql)

            return curseur.fetchall()

        finally:
            curseur.close()

    # Afficher l'historique de tous les emprunts
    def afficher_historique_emprunts(self):

        curseur = self.connexion.cursor()

        try:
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

            return curseur.fetchall()

        finally:
            curseur.close()
            