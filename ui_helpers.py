
# fonctions utilisees pour verifier les donnees saisies

# importer les outils necessaires pour travailler avec les dates
from datetime import date, datetime


# recuperer la date du jour au format AAAA-MM-JJ
def aujourdhui():
    # obtenir la date actuelle et la convertir en texte
    return date.today().isoformat()


# verifier qu'un champ contient une valeur obligatoire
def texte_obligatoire(texte, nom_champ):
    # convertir la valeur en texte et supprimer les espaces inutiles
    texte = str(texte).strip()

    # verifier si le champ est vide
    if not texte:
        # afficher une erreur si le champ ne contient aucune valeur
        raise ValueError(f"Le champ « {nom_champ} » est obligatoire.")

    # retourner le texte si le champ est correctement rempli
    return texte


# convertir une valeur en entier et verifier sa valeur minimale
def entier(texte, nom_champ, minimum=0):
    try:
        # convertir le texte en nombre entier
        valeur = int(str(texte).strip())

    except ValueError:
        # afficher une erreur si la valeur n'est pas un entier valide
        raise ValueError(f"Le champ « {nom_champ} » doit etre un nombre entier.")

    # verifier que la valeur respecte le minimum demande
    if valeur < minimum:
        # afficher une erreur si la valeur est inferieure au minimum
        raise ValueError(f"Le champ « {nom_champ} » doit etre superieur ou egal a {minimum}.")

    # retourner le nombre entier valide
    return valeur


# verifier le format d'une adresse e-mail
def email_valide(texte):
    # verifier d'abord que le champ e-mail n'est pas vide
    texte = texte_obligatoire(texte, "E-mail")

    # separer l'adresse en trois parties a partir du caractere @
    # partie_locale : texte avant @
    # arobase : caractere @
    # domaine : texte apres @
    partie_locale, arobase, domaine = texte.partition("@")

    # verifier les conditions de base d'une adresse e-mail
    if not (partie_locale and arobase and "." in domaine and "@" not in domaine):
        # afficher une erreur si l'adresse n'a pas un format valide
        raise ValueError("L'adresse e-mail n'est pas valide (exemple : nom@domaine.ma).")

    # retourner l'adresse e-mail valide
    return texte


# verifier qu'une date respecte le format demande
def date_valide(texte):
    # convertir la valeur en texte et supprimer les espaces inutiles
    texte = str(texte).strip()

    try:
        # verifier que la date existe et respecte le format AAAA-MM-JJ
        datetime.strptime(texte, "%Y-%m-%d")

    except ValueError:
        # afficher une erreur si le format ou la date est incorrect
        raise ValueError("La date doit etre au format AAAA-MM-JJ (exemple : 2026-12-11).")

    # retourner la date si elle est valide
    return texte


# convertir une valeur en texte
def en_texte(valeur):
    # si la valeur est None, retourner une chaine vide
    # sinon, convertir la valeur en texte
    return "" if valeur is None else str(valeur)


# recuperer l'identifiant depuis une liste deroulante (Combobox)
def extraire_id(texte):
    try:
        # separer le texte a partir de " - "
        # recuperer la premiere partie qui contient l'identifiant
        # convertir cet identifiant en nombre entier
        return int(str(texte).split(" - ")[0])

    except ValueError:
        # afficher une erreur si la selection ne contient pas un identifiant valide
        raise ValueError("Selection invalide.")
