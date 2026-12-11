from datetime import date, datetime


def aujourdhui():
    return date.today().isoformat()


def texte_obligatoire(texte, nom_champ):
    texte = str(texte).strip()
    if not texte:
        raise ValueError(f"Le champ « {nom_champ} » est obligatoire.")
    return texte


def entier(texte, nom_champ, minimum=0):
    try:
        valeur = int(str(texte).strip())
    except ValueError:
        raise ValueError(f"Le champ « {nom_champ} » doit etre un nombre entier.")

    if valeur < minimum:
        raise ValueError(f"Le champ « {nom_champ} » doit etre superieur ou egal a {minimum}.")

    return valeur


def email_valide(texte):
    texte = texte_obligatoire(texte, "E-mail")
    partie_locale, arobase, domaine = texte.partition("@")

    if not (partie_locale and arobase and "." in domaine and "@" not in domaine):
        raise ValueError("L'adresse e-mail n'est pas valide (exemple : nom@domaine.ma).")

    return texte


def date_valide(texte):
    texte = str(texte).strip()

    try:
        datetime.strptime(texte, "%Y-%m-%d")
    except ValueError:
        raise ValueError("La date doit être au format AAAA-MM-JJ (exemple : 2026-12-11).")

    return texte


def en_texte(valeur):
    return "" if valeur is None else str(valeur)


def extraire_id(texte):
    try:
        return int(str(texte).split(" - ")[0])
    except ValueError:
        raise ValueError("Selection invalide.")