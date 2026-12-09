
from classes.livre import Livre
from classes.etudiant import Etudiant
from classes.bibliotheque import Bibliotheque
from classes.emprunt import Emprunt
# Creer un objet bibliotheque
biblio = Bibliotheque()

curseur = biblio.connexion.cursor()

# -------------------------------
# 1. Ajouter un livre si necessaire
# -------------------------------

curseur.execute(
    "SELECT id FROM livres WHERE isbn = %s",
    ("TEST-PY-001",)
)

livre_existant = curseur.fetchone()

if livre_existant is None:

    livre1 = Livre(
        None,
        "Python debutant",
        "Ahmed",
        "TEST-PY-001",
        5,
        5
    )

    biblio.ajouter_livre(livre1)

else:
    print("Le livre existe deja.")

# -------------------------------
# 2. Ajouter un etudiant si necessaire
# -------------------------------

curseur.execute(
    "SELECT id FROM etudiants WHERE email = %s",
    ("test.bibliotheque@example.com",)
)

etudiant_existant = curseur.fetchone()

if etudiant_existant is None:

    etudiant1 = Etudiant(
        None,
        "Test",
        "Etudiant",
        "test.bibliotheque@example.com",
        "Genie Informatique"
    )

    biblio.ajouter_etudiant(etudiant1)

else:
    print("L'etudiant existe deja.")

curseur.close()

# -------------------------------
# 3. Afficher les livres
# -------------------------------

print("\n===== LISTE DES LIVRES =====")
biblio.afficher_livres()

# -------------------------------
# 4. Afficher les etudiants
# -------------------------------

print("\n===== LISTE DES ETUDIANTS =====")
biblio.afficher_etudiants()
 
# -------------------------------
# 5. Tester un emprunt
# -------------------------------

curseur = biblio.connexion.cursor()

# Recuperer l'ID du livre de test
curseur.execute(
    "SELECT id, disponible FROM livres WHERE isbn = %s",
    ("TEST-PY-001",)
)
livre = curseur.fetchone()

# Recuperer l'ID de l'etudiant de test
curseur.execute(
    "SELECT id FROM etudiants WHERE email = %s",
    ("test.bibliotheque@example.com",)
)
etudiant = curseur.fetchone()

if livre and etudiant:

    livre_id = livre[0]
    etudiant_id = etudiant[0]

    # Verifier s'il existe deja un emprunt en cours
    curseur.execute(
        """
        SELECT id FROM emprunts
        WHERE livre_id=%s AND etudiant_id=%s
        AND statut='En cours'
        """,
        (livre_id, etudiant_id)
    )

    emprunt_existant = curseur.fetchone()

    if emprunt_existant is None:

        print("\n===== TEST EMPRUNT =====")
        biblio.connexion.commit()
        biblio.emprunter_livre(
            livre_id,
            etudiant_id,
            "2026-12-09"
        )

        # Recuperer l'ID du nouvel emprunt
        curseur.execute(
            """
            SELECT id FROM emprunts
            WHERE livre_id=%s AND etudiant_id=%s
            AND statut='En cours'
            ORDER BY id DESC LIMIT 1
            """,
            (livre_id, etudiant_id)
        )

        emprunt = curseur.fetchone()

    else:
        print("\nUn emprunt est deja en cours.")
        emprunt = emprunt_existant

    # -------------------------------
    # 6. Tester le retour
    # -------------------------------

    if emprunt:

        print("\n===== TEST RETOUR =====")
        biblio.connexion.commit()
        biblio.retourner_livre(
            emprunt[0],
            "2026-12-09"
        )

else:
    print("Livre ou etudiant introuvable.")

curseur.close()

# -------------------------------
# 7. Verifier le stock final
# -------------------------------

print("\n===== STOCK APRES RETOUR =====")
biblio.afficher_livres()


# ==================================
# TEST : AFFICHAGE DES EMPRUNTS
# ==================================

# Afficher les emprunts en cours
print("\n===== EMPRUNTS EN COURS =====")

biblio.connexion.commit()
biblio.afficher_emprunts_en_cours()


# Afficher l'historique des emprunts
print("\n===== HISTORIQUE DES EMPRUNTS =====")

biblio.connexion.commit()
biblio.afficher_historique_emprunts()



# ==================================
# TEST 1 : LIVRE INEXISTANT
# ==================================

print("\n===== TEST LIVRE INEXISTANT =====")

biblio.connexion.commit()

biblio.emprunter_livre(9999, 1, "2026-12-09")

# ==================================
# TEST 2 : LIVRE INDISPONIBLE
# ==================================

print("\n===== TEST LIVRE INDISPONIBLE =====")

biblio.connexion.commit()

biblio.emprunter_livre(2, 1, "2026-12-09")
# ==================================
# TEST 3 : DOUBLE RETOUR
# ==================================

print("\n===== TEST DOUBLE RETOUR =====")

biblio.connexion.commit()

# Récupérer un emprunt déjà retourné
curseur = biblio.connexion.cursor()

curseur.execute("""
    SELECT id FROM emprunts
    WHERE statut = 'Retourné'
    LIMIT 1
""")

emprunt = curseur.fetchone()
curseur.close()

if emprunt:
    biblio.connexion.commit()

    biblio.retourner_livre(emprunt[0], "2026-12-09")