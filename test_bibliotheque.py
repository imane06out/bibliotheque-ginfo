
from classes.bibliotheque import Bibliotheque
from classes.livre import Livre
from classes.etudiant import Etudiant

# Creer un objet Bibliotheque
biblio = Bibliotheque()

DATE = "2026-12-11"


# ==========================================
# FONCTION POUR AFFICHER LE RESULTAT
# ==========================================

def afficher_resultat(resultat):
    succes, message = resultat

    if succes:
        print("SUCCES :", message)
    else:
        print("ECHEC :", message)


# ==========================================
# TEST AJOUT LIVRE
# ==========================================

print("\n===== TEST AJOUT LIVRE =====")

curseur = biblio.connexion.cursor()
curseur.execute(
    "SELECT id FROM livres WHERE isbn = %s",
    ("123456789",)
)
livre_existe = curseur.fetchone()
curseur.close()

if livre_existe:
    print("Le livre existe deja.")
else:
    livre = Livre(
        None, "Python debutant", "Ahmed",
        "123456789", 5, 5
    )
    afficher_resultat(biblio.ajouter_livre(livre))


# ==========================================
# TEST AJOUT ETUDIANT
# ==========================================

print("\n===== TEST AJOUT ETUDIANT =====")

curseur = biblio.connexion.cursor()
curseur.execute(
    "SELECT id FROM etudiants WHERE email = %s",
    ("test.bibliotheque@example.com",)
)
etudiant_existe = curseur.fetchone()
curseur.close()

if etudiant_existe:
    print("L'etudiant existe deja.")
else:
    etudiant = Etudiant(
        None, "Test", "Etudiant",
        "test.bibliotheque@example.com",
        "Genie Informatique"
    )
    afficher_resultat(biblio.ajouter_etudiant(etudiant))


# ==========================================
# AFFICHER LES LIVRES
# ==========================================

print("\n===== LISTE DES LIVRES =====")

for livre in biblio.afficher_livres():
    print(livre)


# ==========================================
# AFFICHER LES ETUDIANTS
# ==========================================

print("\n===== LISTE DES ETUDIANTS =====")

for etudiant in biblio.afficher_etudiants():
    print(etudiant)


# ==========================================
# TEST EMPRUNT
# ==========================================

print("\n===== TEST EMPRUNT =====")

# Verifier si un emprunt est deja en cours
curseur = biblio.connexion.cursor()
curseur.execute(
    """
    SELECT id FROM emprunts
    WHERE livre_id = 2
    AND etudiant_id = 1
    AND statut = 'En cours'
    ORDER BY id DESC
    LIMIT 1
    """
)
emprunt_en_cours = curseur.fetchone()
curseur.close()

if emprunt_en_cours:
    print("Un emprunt est deja en cours pour ce livre et cet etudiant.")
    emprunt_id = emprunt_en_cours[0]
else:
    resultat = biblio.emprunter_livre(2, 1, DATE)
    afficher_resultat(resultat)

    # Recuperer l'emprunt cree uniquement s'il a reussi
    if resultat[0]:
        curseur = biblio.connexion.cursor()
        curseur.execute(
            """
            SELECT id FROM emprunts
            WHERE livre_id = 2
            AND etudiant_id = 1
            AND statut = 'En cours'
            ORDER BY id DESC
            LIMIT 1
            """
        )
        nouvel_emprunt = curseur.fetchone()
        curseur.close()

        emprunt_id = nouvel_emprunt[0] if nouvel_emprunt else None
    else:
        emprunt_id = None


# ==========================================
# TEST RETOUR
# ==========================================

print("\n===== TEST RETOUR =====")

if emprunt_id is not None:
    resultat_retour = biblio.retourner_livre(emprunt_id, DATE)
    afficher_resultat(resultat_retour)
else:
    print("Aucun emprunt a retourner.")


# ==========================================
# AFFICHER LE STOCK APRES RETOUR
# ==========================================

print("\n===== STOCK APRES RETOUR =====")

for livre in biblio.afficher_livres():
    print(livre)


# ==========================================
# AFFICHER LES EMPRUNTS EN COURS
# ==========================================

print("\n===== EMPRUNTS EN COURS =====")

for emprunt in biblio.afficher_emprunts_en_cours():
    print(emprunt)


# ==========================================
# AFFICHER L'HISTORIQUE
# ==========================================

print("\n===== HISTORIQUE DES EMPRUNTS =====")

for emprunt in biblio.afficher_historique_emprunts():
    print(emprunt)


# ==========================================
# TEST LIVRE INEXISTANT
# ==========================================

print("\n===== TEST LIVRE INEXISTANT =====")

afficher_resultat(
    biblio.emprunter_livre(9999, 1, DATE)
)


# ==========================================
# TEST LIVRE INDISPONIBLE
# ==========================================

print("\n===== TEST LIVRE INDISPONIBLE =====")

curseur = biblio.connexion.cursor()

# Chercher le livre de test s'il existe deja
curseur.execute(
    "SELECT id FROM livres WHERE isbn = %s",
    ("TEST-INDISP-001",)
)
livre_indisponible = curseur.fetchone()

if livre_indisponible:
    livre_indisponible_id = livre_indisponible[0]

    curseur.execute(
        """
        UPDATE livres
        SET quantite = 1, disponible = 0
        WHERE id = %s
        """,
        (livre_indisponible_id,)
    )
else:
    curseur.execute(
        """
        INSERT INTO livres
        (titre, auteur, isbn, quantite, disponible)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (
            "Livre indisponible test",
            "Auteur test",
            "TEST-INDISP-001",
            1,
            0
        )
    )
    livre_indisponible_id = curseur.lastrowid

biblio.connexion.commit()
curseur.close()

# Essayer d'emprunter le livre indisponible
afficher_resultat(
    biblio.emprunter_livre(livre_indisponible_id, 1, DATE)
)

# Supprimer le livre temporaire
curseur = biblio.connexion.cursor()
curseur.execute(
    "DELETE FROM livres WHERE id = %s",
    (livre_indisponible_id,)
)
biblio.connexion.commit()
curseur.close()


# ==========================================
# TEST DOUBLE RETOUR
# ==========================================

print("\n===== TEST DOUBLE RETOUR =====")

if emprunt_id is not None and resultat_retour[0]:
    afficher_resultat(
        biblio.retourner_livre(emprunt_id, DATE)
    )
else:
    print("Impossible de tester le double retour.")


# ==========================================
# TEST MODIFICATION LIVRE
# ==========================================

print("\n===== TEST MODIFICATION LIVRE =====")

afficher_resultat(
    biblio.modifier_livre(
        2,
        "Python avance",
        "Ahmed",
        "TEST-PY-001",
        5
    )
)


# ==========================================
# AFFICHER LE LIVRE MODIFIE
# ==========================================

print("\n===== LIVRE APRES MODIFICATION =====")

for livre in biblio.afficher_livres():
    print(livre)


# ==========================================
# TEST SUPPRESSION LIVRE
# ==========================================

print("\n===== TEST SUPPRESSION LIVRE =====")

livre_test = Livre(
    None,
    "Livre temporaire",
    "Auteur test",
    "TEST-DELETE-001",
    1,
    1
)

# Verifier si le livre temporaire existe deja
curseur = biblio.connexion.cursor()
curseur.execute(
    "SELECT id FROM livres WHERE isbn = %s",
    ("TEST-DELETE-001",)
)
livre_a_supprimer = curseur.fetchone()
curseur.close()

if livre_a_supprimer:
    livre_test_id = livre_a_supprimer[0]
else:
    afficher_resultat(biblio.ajouter_livre(livre_test))

    curseur = biblio.connexion.cursor()
    curseur.execute(
        "SELECT id FROM livres WHERE isbn = %s",
        ("TEST-DELETE-001",)
    )
    resultat_id = curseur.fetchone()
    curseur.close()

    livre_test_id = resultat_id[0] if resultat_id else None

if livre_test_id is not None:
    afficher_resultat(biblio.supprimer_livre(livre_test_id))


# ==========================================
# VERIFICATION SUPPRESSION LIVRE
# ==========================================

print("\n===== VERIFICATION SUPPRESSION =====")

for livre in biblio.afficher_livres():
    print(livre)


# ==========================================
# TEST RECHERCHE LIVRE
# ==========================================

print("\n===== TEST RECHERCHE LIVRE =====")

for resultat in biblio.rechercher_livre("Python"):
    print(resultat)


# ==========================================
# TEST MODIFICATION ETUDIANT
# ==========================================

print("\n===== TEST MODIFICATION ETUDIANT =====")

afficher_resultat(
    biblio.modifier_etudiant(
        1,
        "TestModifie",
        "Etudiant",
        "test.bibliotheque@example.com",
        "Genie Informatique"
    )
)


# ==========================================
# AFFICHER L'ETUDIANT MODIFIE
# ==========================================

print("\n===== ETUDIANT APRES MODIFICATION =====")

for etudiant in biblio.afficher_etudiants():
    print(etudiant)


# ==========================================
# TEST SUPPRESSION ETUDIANT
# ==========================================

print("\n===== TEST SUPPRESSION ETUDIANT =====")

etudiant_test = Etudiant(
    None,
    "Etudiant",
    "Temporaire",
    "temporaire@example.com",
    "Genie Informatique"
)

curseur = biblio.connexion.cursor()
curseur.execute(
    "SELECT id FROM etudiants WHERE email = %s",
    ("temporaire@example.com",)
)
etudiant_a_supprimer = curseur.fetchone()
curseur.close()

if etudiant_a_supprimer:
    etudiant_test_id = etudiant_a_supprimer[0]
else:
    afficher_resultat(biblio.ajouter_etudiant(etudiant_test))

    curseur = biblio.connexion.cursor()
    curseur.execute(
        "SELECT id FROM etudiants WHERE email = %s",
        ("temporaire@example.com",)
    )
    resultat_id = curseur.fetchone()
    curseur.close()

    etudiant_test_id = resultat_id[0] if resultat_id else None

if etudiant_test_id is not None:
    afficher_resultat(biblio.supprimer_etudiant(etudiant_test_id))


# ==========================================
# VERIFICATION SUPPRESSION ETUDIANT
# ==========================================

print("\n===== ETUDIANTS APRES SUPPRESSION =====")

for etudiant in biblio.afficher_etudiants():
    print(etudiant)


# ==========================================
# TEST RECHERCHE ETUDIANT
# ==========================================

print("\n===== TEST RECHERCHE ETUDIANT =====")

for resultat in biblio.rechercher_etudiant("Test"):
    print(resultat)


# ==========================================
# FERMER LA CONNEXION
# ==========================================

biblio.connexion.close()
print("\n===== FIN DES TESTS =====")
