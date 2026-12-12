# fonctions utilisees pour verifier les donnees saisies

from datetime import date, datetime


# recuperer la date du jour
def aujourdhui():
    return date.today().isoformat()


# verifier qu'un champ n'est pas vide
def texte_obligatoire(texte, nom_champ):
    texte = str(texte).strip()

    if not texte:
        raise ValueError(f"Le champ « {nom_champ} » est obligatoire.")

    return texte


# convertir une valeur en entier et verifier sa valeur minimale
def entier(texte, nom_champ, minimum=0):
    try:
        valeur = int(str(texte).strip())
    except ValueError:
        raise ValueError(f"Le champ « {nom_champ} » doit etre un nombre entier.")

    if valeur < minimum:
        raise ValueError(f"Le champ « {nom_champ} » doit etre superieur ou egal a {minimum}.")

    return valeur


# verifier le format d'une adresse e-mail
def email_valide(texte):
    texte = texte_obligatoire(texte, "E-mail")

    partie_locale, arobase, domaine = texte.partition("@")

    if not (partie_locale and arobase and "." in domaine and "@" not in domaine):
        raise ValueError("L'adresse e-mail n'est pas valide (exemple : nom@domaine.ma).")

    return texte


# verifier une date
def date_valide(texte):
    texte = str(texte).strip()

    try:
        datetime.strptime(texte, "%Y-%m-%d")
    except ValueError:
        raise ValueError("La date doit etre au format AAAA-MM-JJ (exemple : 2026-12-11).")

    return texte


# convertir une valeur en texte
def en_texte(valeur):
    return "" if valeur is None else str(valeur)


# recuperer l'id depuis la liste deroulante
def extraire_id(texte):
    try:
        return int(str(texte).split(" - ")[0])
    except ValueError:
        raise ValueError("Selection invalide.")