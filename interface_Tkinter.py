# ============================================================
# INTERFACE GRAPHIQUE DE GESTION DE LA BIBLIOTHEQUE
# Bibliotheques utilisees
# ============================================================

# tkinter : creation de la fenetre principale et des composants
import tkinter as tk

# ttk : composants graphiques avec un style plus moderne
from tkinter import ttk, messagebox

# Importation des fonctions utilitaires pour verifier les saisies
from ui_helpers import (
    aujourdhui,
    texte_obligatoire,
    entier,
    email_valide,
    date_valide,
    en_texte,
    extraire_id
)


# ============================================================
# PARTIE 1 : CREATION D'UN TABLEAU AVEC UNE BARRE DE DEFILEMENT
# ============================================================

# parent : fenetre ou cadre qui va contenir le tableau
# colonnes : noms des colonnes du tableau
# largeurs : largeur de chaque colonne
def creer_tableau(parent, colonnes, largeurs):

    # Creer un cadre pour regrouper le tableau et la barre
    cadre = ttk.Frame(parent)

    # Placer le cadre et lui permettre de prendre toute la place
    cadre.pack(fill='both', expand=True, padx=5, pady=5)

    # Creer un tableau Treeview
    # columns : colonnes du tableau
    # show='headings' : afficher uniquement les titres des colonnes
    # selectmode='browse' : autoriser une seule selection
    tableau = ttk.Treeview(
        cadre,
        columns=colonnes,
        show='headings',
        selectmode='browse'
    )

    # Parcourir les noms et les largeurs des colonnes
    # zip associe chaque nom a sa largeur
    for nom, largeur in zip(colonnes, largeurs):

        # Definir le titre de chaque colonne
        tableau.heading(nom, text=nom)

        # Definir la largeur et l'alignement du contenu
        tableau.column(nom, width=largeur, anchor='w')

    # Creer une barre de defilement verticale
    # command=tableau.yview permet de faire defiler le tableau
    ascenseur = ttk.Scrollbar(
        cadre,
        orient='vertical',
        command=tableau.yview
    )

    # Synchroniser le tableau avec la barre de defilement
    tableau.configure(yscrollcommand=ascenseur.set)

    # Placer le tableau a gauche et lui donner l'espace disponible
    tableau.pack(side='left', fill='both', expand=True)

    # Placer la barre de defilement a droite
    ascenseur.pack(side='right', fill='y')

    # Retourner le tableau pour pouvoir l'utiliser dans les onglets
    return tableau


# ============================================================
# PARTIE 2 : CLASSE DE BASE DES ONGLETS
# ============================================================

# Cette classe contient les methodes communes aux differents onglets
# ttk.Frame signifie que chaque onglet est un cadre graphique
class Onglet(ttk.Frame):

    # Constructeur de la classe
    def __init__(self, parent, api, app):

        # Initialiser la classe Frame parente
        super().__init__(parent)

        # Memoriser l'API pour acceder aux operations de la base
        self.api = api

        # Memoriser l'application principale
        self.app = app

    # Methode qui execute une operation et gere ses resultats
    def executer(self, action):

        try:
            # Executer la fonction recue en parametre
            # Elle retourne un resultat et un message
            succes, message = action()

        # Gerer les erreurs liees aux saisies incorrectes
        except ValueError as erreur:

            # Afficher un avertissement a l'utilisateur
            messagebox.showwarning(
                'Saisie invalide',
                str(erreur)
            )

            return False

        # Gerer les autres erreurs
        except Exception as erreur:

            # Afficher une boite de dialogue d'erreur
            messagebox.showerror(
                'Erreur',
                str(erreur)
            )

            return False

        # Verifier si l'operation a reussi
        if succes:

            # Afficher un message de succes
            messagebox.showinfo('Succes', message)

            # Actualiser tous les onglets apres une operation reussie
            self.app.rafraichir_tout()

        else:

            # Afficher un avertissement si l'operation a echoue
            messagebox.showwarning(
                'Operation impossible',
                message
            )

        # Retourner le resultat de l'operation
        return succes

    # Methode a redefinir dans les classes filles
    # NotImplementedError indique que la classe fille doit l'implementer
    def rafraichir(self):
        raise NotImplementedError


# ============================================================
# PARTIE 3 : CLASSE CRUD POUR LES LIVRES ET LES ETUDIANTS
# ============================================================

# CRUD signifie :
# Create : Ajouter
# Read : Afficher et rechercher
# Update : Modifier
# Delete : Supprimer

# Cette classe regroupe les fonctionnalites communes
# aux onglets des livres et des etudiants
class OngletCrud(Onglet):

    # Attributs de classe qui seront definis dans les classes filles
    COLONNES = ()
    LARGEURS = ()
    CHAMPS = ()
    LIBELLE_RECHERCHE = ''
    TITRE_FORMULAIRE = ''

    # Constructeur
    def __init__(self, parent, api, app):

        # Initialiser la classe Onglet
        super().__init__(parent, api, app)

        # Dictionnaire qui associe chaque identifiant a ses donnees
        self.lignes = {}

        # Creer un cadre pour la barre de recherche
        barre = ttk.Frame(self)

        # Placer la barre de recherche
        barre.pack(fill='x', padx=5, pady=5)

        # Ajouter le texte qui indique le type de recherche
        ttk.Label(
            barre,
            text=f'Rechercher ({self.LIBELLE_RECHERCHE}) :'
        ).pack(side='left')

        # StringVar permet de memoriser le texte saisi
        self.var_recherche = tk.StringVar()

        # Creer le champ de saisie de recherche
        champ = ttk.Entry(
            barre,
            textvariable=self.var_recherche,
            width=30
        )

        # Placer le champ de recherche
        champ.pack(side='left', padx=5)

        # Lancer la recherche lorsque l'utilisateur appuie sur Entree
        # bind associe un evenement clavier a une fonction
        champ.bind(
            '<Return>',
            lambda evenement: self.rafraichir()
        )

        # Bouton pour lancer la recherche
        ttk.Button(
            barre,
            text='Rechercher',
            command=self.rafraichir
        ).pack(side='left')

        # Bouton pour afficher toutes les donnees
        ttk.Button(
            barre,
            text='Tout afficher',
            command=self.tout_afficher
        ).pack(side='left', padx=5)

        # Creer le tableau a partir des colonnes et largeurs de la classe fille
        self.tableau = creer_tableau(
            self,
            self.COLONNES,
            self.LARGEURS
        )

        # Detecter la selection d'une ligne dans le tableau
        # La methode remplir_formulaire sera appelee automatiquement
        self.tableau.bind(
            '<<TreeviewSelect>>',
            self.remplir_formulaire
        )

        # Creer un cadre avec un titre pour le formulaire
        formulaire = ttk.LabelFrame(
            self,
            text=self.TITRE_FORMULAIRE
        )

        # Placer le formulaire
        formulaire.pack(fill='x', padx=5, pady=5)

        # Dictionnaire qui contient les variables des champs
        self.variables = {}

        # Parcourir les champs definis dans la classe fille
        # Chaque champ contient : cle, libelle et position
        for i, (cle, libelle, _) in enumerate(self.CHAMPS):

            # Creer une variable pour memoriser la saisie
            self.variables[cle] = tk.StringVar()

            # Creer le Label correspondant au champ
            # grid permet de placer les elements en lignes et colonnes
            ttk.Label(
                formulaire,
                text=libelle
            ).grid(
                row=i // 2,
                column=i % 2 * 2,
                padx=5,
                pady=3,
                sticky='e'
            )

            # Creer le champ Entry correspondant
            ttk.Entry(
                formulaire,
                textvariable=self.variables[cle],
                width=28
            ).grid(
                row=i // 2,
                column=i % 2 * 2 + 1,
                padx=5
            )

        # Creer un cadre pour regrouper les boutons
        boutons = ttk.Frame(formulaire)

        # Placer les boutons sur une ligne
        # columnspan=4 signifie que le cadre occupe quatre colonnes
        boutons.grid(
            row=10,
            column=0,
            columnspan=4,
            pady=6
        )

        # Bouton pour ajouter un element
        ttk.Button(
            boutons,
            text='Ajouter',
            command=self.ajouter
        ).pack(side='left', padx=4)

        # Bouton pour modifier l'element selectionne
        ttk.Button(
            boutons,
            text='Modifier la selection',
            command=self.modifier
        ).pack(side='left', padx=4)

        # Bouton pour supprimer l'element selectionne
        ttk.Button(
            boutons,
            text='Supprimer la selection',
            command=self.supprimer
        ).pack(side='left', padx=4)

        # Bouton pour vider tous les champs du formulaire
        ttk.Button(
            boutons,
            text='Vider le formulaire',
            command=self.vider_formulaire
        ).pack(side='left', padx=4)

    # ========================================================
    # METHODES A IMPLEMENTER DANS LES CLASSES FILLES
    # ========================================================

    # Recuperer les donnees depuis la base
    def lister(self, recherche):
        raise NotImplementedError

    # Verifier les donnees saisies
    def valider(self, valeurs, modification=False):
        raise NotImplementedError

    # Appeler la fonction d'ajout de l'API
    def appeler_ajout(self, donnees):
        raise NotImplementedError

    # Appeler la fonction de modification de l'API
    def appeler_modification(self, id_ligne, donnees):
        raise NotImplementedError

    # Appeler la fonction de suppression de l'API
    def appeler_suppression(self, id_ligne):
        raise NotImplementedError

    # ========================================================
    # RECUPERATION DES DONNEES DU FORMULAIRE
    # ========================================================

    # Lire toutes les valeurs des champs
    def lire_formulaire(self):

        # Creer un dictionnaire avec les valeurs saisies
        # get() recupere le contenu de chaque variable
        return {
            cle: variable.get()
            for cle, variable in self.variables.items()
        }

    # ========================================================
    # VIDER LE FORMULAIRE
    # ========================================================

    def vider_formulaire(self):

        # Parcourir toutes les variables du formulaire
        for variable in self.variables.values():

            # Remplacer chaque valeur par une chaine vide
            variable.set('')

        # Supprimer la selection actuelle du tableau
        self.tableau.selection_remove(
            self.tableau.selection()
        )

    # ========================================================
    # RECUPERER LA LIGNE SELECTIONNEE
    # ========================================================

    def ligne_selectionnee(self):

        # Recuperer l'identifiant de la ligne selectionnee
        selection = self.tableau.selection()

        # Verifier si aucune ligne n'a ete selectionnee
        if not selection:

            # Afficher un message d'information
            messagebox.showinfo(
                'Information',
                "Selectionnez d'abord une ligne du tableau."
            )

            return None

        # Retourner les donnees correspondantes a cette ligne
        return self.lignes[selection[0]]

    # ========================================================
    # REMPLIR LE FORMULAIRE AVEC LES DONNEES SELECTIONNEES
    # ========================================================

    def remplir_formulaire(self, evenement=None):

        # Recuperer la selection actuelle
        selection = self.tableau.selection()

        # Si aucune ligne n'est selectionnee, quitter la methode
        if not selection:
            return

        # Recuperer les donnees de la ligne selectionnee
        ligne = self.lignes[selection[0]]

        # Parcourir les champs et leurs positions dans la ligne
        for cle, _, position in self.CHAMPS:

            # Afficher chaque valeur dans le champ correspondant
            self.variables[cle].set(
                en_texte(ligne[position])
            )

    # ========================================================
    # AFFICHER TOUTES LES DONNEES
    # ========================================================

    def tout_afficher(self):

        # Vider le champ de recherche
        self.var_recherche.set('')

        # Actualiser le tableau sans filtre
        self.rafraichir()

    # ========================================================
    # AJOUTER UN ELEMENT
    # ========================================================

    def ajouter(self):

        # Lire et valider les donnees avant de les ajouter
        # lambda permet de transmettre l'action a executer
        reussi = self.executer(
            lambda: self.appeler_ajout(
                self.valider(self.lire_formulaire())
            )
        )

        # Vider le formulaire si l'ajout a reussi
        if reussi:
            self.vider_formulaire()

    # ========================================================
    # MODIFIER UN ELEMENT
    # ========================================================

    def modifier(self):

        # Recuperer les informations de la ligne selectionnee
        ligne = self.ligne_selectionnee()

        # Arreter si aucune ligne n'a ete selectionnee
        if ligne is None:
            return

        # Valider les nouvelles donnees puis appeler l'API
        self.executer(
            lambda: self.appeler_modification(
                ligne[0],
                self.valider(
                    self.lire_formulaire(),
                    modification=True
                )
            )
        )

    # ========================================================
    # SUPPRIMER UN ELEMENT
    # ========================================================

    def supprimer(self):

        # Recuperer la ligne selectionnee
        ligne = self.ligne_selectionnee()

        # Arreter si aucune ligne n'est selectionnee
        if ligne is None:
            return

        # Demander une confirmation avant la suppression
        if messagebox.askyesno(
            'Confirmation',
            'Voulez-vous vraiment supprimer cette ligne ?'
        ):

            # Executer la suppression
            if self.executer(
                lambda: self.appeler_suppression(ligne[0])
            ):

                # Vider le formulaire si la suppression a reussi
                self.vider_formulaire()

    # ========================================================
    # ACTUALISER LE TABLEAU
    # ========================================================

    def rafraichir(self):

        try:
            # Recuperer les donnees selon le texte de recherche
            # strip() supprime les espaces au debut et a la fin
            lignes = self.lister(
                self.var_recherche.get().strip()
            )

        # Gerer les erreurs de recuperation depuis la base
        except Exception as erreur:

            messagebox.showerror(
                'Erreur de base de donnees',
                str(erreur)
            )

            return

        # Supprimer toutes les anciennes lignes du tableau
        self.tableau.delete(
            *self.tableau.get_children()
        )

        # Reinitialiser le dictionnaire des lignes
        self.lignes = {}

        # Parcourir les nouvelles donnees
        for ligne in lignes:

            # Recuperer l'identifiant de chaque ligne
            identifiant = str(ligne[0])

            # Memoriser les donnees dans le dictionnaire
            self.lignes[identifiant] = ligne

            # Inserer la ligne dans le tableau
            # iid permet d'associer un identifiant a chaque ligne
            # values contient les valeurs affichees
            self.tableau.insert(
                '',
                'end',
                iid=identifiant,
                values=[
                    en_texte(x)
                    for x in ligne[:len(self.COLONNES)]
                ]
            )


# ============================================================
# PARTIE 4 : ONGLET DE GESTION DES LIVRES
# ============================================================

# Cette classe herite de OngletCrud
# Elle reutilise les fonctionnalites Ajouter, Modifier et Supprimer
class OngletLivres(OngletCrud):

    # Titres des colonnes du tableau
    COLONNES = (
        'ID',
        'Titre',
        'Auteur',
        'ISBN',
        'Quantite',
        'Disponible'
    )

    # Largeur de chaque colonne
    LARGEURS = (50, 250, 170, 120, 70, 80)

    # Champs du formulaire
    # Chaque element contient : nom interne, titre affiche, position
    CHAMPS = (
        ('titre', 'Titre', 1),
        ('auteur', 'Auteur', 2),
        ('isbn', 'ISBN', 3),
        ('quantite', 'Quantite', 4)
    )

    # Texte affiche dans la barre de recherche
    LIBELLE_RECHERCHE = 'titre'

    # Titre du formulaire
    TITRE_FORMULAIRE = 'Livre'

    # Recuperer les livres selon la recherche
    def lister(self, recherche):

        # Si un texte est saisi, effectuer une recherche
        if recherche:
            return self.api.rechercher_livre(recherche)

        # Sinon, afficher tous les livres
        return self.api.afficher_livres()

    # Verifier les informations saisies pour un livre
    def valider(self, valeurs, modification=False):

        # Verifier que le titre n'est pas vide
        titre = texte_obligatoire(
            valeurs['titre'],
            'Titre'
        )

        # Verifier que le nom de l'auteur n'est pas vide
        auteur = texte_obligatoire(
            valeurs['auteur'],
            'Auteur'
        )

        # Recuperer l'ISBN et supprimer les espaces
        isbn = valeurs['isbn'].strip()

        # Verifier la quantite et la convertir en entier
        # En ajout, minimum = 1
        # En modification, minimum = 0
        quantite = entier(
            valeurs['quantite'],
            'Quantite',
            minimum=0 if modification else 1
        )

        # Retourner les donnees sous forme de tuple
        return (titre, auteur, isbn, quantite)

    # Appeler la methode d'ajout dans l'API
    def appeler_ajout(self, donnees):
        return self.api.ajouter_livre(*donnees)

    # Appeler la methode de modification dans l'API
    def appeler_modification(self, id_ligne, donnees):
        return self.api.modifier_livre(id_ligne, *donnees)

    # Appeler la methode de suppression dans l'API
    def appeler_suppression(self, id_ligne):
        return self.api.supprimer_livre(id_ligne)


# ============================================================
# PARTIE 5 : ONGLET DE GESTION DES ETUDIANTS
# ============================================================

# Cette classe herite egalement de OngletCrud
# Elle reutilise les methodes communes aux operations CRUD
class OngletEtudiants(OngletCrud):

    # Titres des colonnes du tableau
    COLONNES = (
        'ID',
        'Nom',
        'Prenom',
        'E-mail',
        'Filiere'
    )

    # Largeurs des colonnes
    LARGEURS = (50, 140, 140, 230, 160)

    # Champs du formulaire avec leurs positions
    CHAMPS = (
        ('nom', 'Nom', 1),
        ('prenom', 'Prenom', 2),
        ('email', 'E-mail', 3),
        ('filiere', 'Filiere', 4)
    )

    # Libelle de recherche
    LIBELLE_RECHERCHE = 'nom'

    # Titre du formulaire
    TITRE_FORMULAIRE = 'Etudiant'

    # Afficher les etudiants selon le texte de recherche
    def lister(self, recherche):

        # Effectuer une recherche si le champ n'est pas vide
        if recherche:
            return self.api.rechercher_etudiant(recherche)

        # Sinon, recuperer tous les etudiants
        return self.api.afficher_etudiants()

    # Verifier les informations de l'etudiant
    def valider(self, valeurs, modification=False):

        # Verifier que le nom est obligatoire
        nom = texte_obligatoire(
            valeurs['nom'],
            'Nom'
        )

        # Verifier que le prenom est obligatoire
        prenom = texte_obligatoire(
            valeurs['prenom'],
            'Prenom'
        )

        # Verifier le format de l'adresse email
        email = email_valide(
            valeurs['email']
        )

        # Verifier que la filiere n'est pas vide
        filiere = texte_obligatoire(
            valeurs['filiere'],
            'Filiere'
        )

        # Retourner les informations validees
        return (nom, prenom, email, filiere)

    # Appeler la methode d'ajout d'un etudiant
    def appeler_ajout(self, donnees):
        return self.api.ajouter_etudiant(*donnees)

    # Appeler la methode de modification d'un etudiant
    def appeler_modification(self, id_ligne, donnees):
        return self.api.modifier_etudiant(id_ligne, *donnees)

    # Appeler la methode de suppression d'un etudiant
    def appeler_suppression(self, id_ligne):
        return self.api.supprimer_etudiant(id_ligne)


# ============================================================
# PARTIE 6 : ONGLET DE GESTION DES EMPRUNTS ET DES RETOURS
# ============================================================

# Cette classe herite de Onglet car les emprunts ont des
# fonctionnalites differentes des operations CRUD classiques
class OngletEmprunts(Onglet):

    # Noms des colonnes du tableau
    COLONNES = (
        'N°',
        'Livre',
        'Etudiant',
        'Date emprunt',
        'Date retour',
        'Statut'
    )

    # Constructeur
    def __init__(self, parent, api, app):

        # Initialiser la classe Onglet
        super().__init__(parent, api, app)

        # Dictionnaire pour memoriser les informations des emprunts
        self.lignes = {}

        # Creer un formulaire pour enregistrer un nouvel emprunt
        cadre = ttk.LabelFrame(
            self,
            text='Nouvel emprunt'
        )

        # Placer le formulaire
        cadre.pack(fill='x', padx=5, pady=5)

        # Variable pour memoriser le livre choisi
        self.var_livre = tk.StringVar()

        # Variable pour memoriser l'etudiant choisi
        self.var_etudiant = tk.StringVar()

        # Variable contenant la date actuelle par defaut
        self.var_date_emprunt = tk.StringVar(
            value=aujourdhui()
        )

        # Ajouter le texte Livre
        ttk.Label(
            cadre,
            text='Livre'
        ).grid(
            row=0,
            column=0,
            padx=5,
            pady=3,
            sticky='e'
        )

        # Creer une liste deroulante des livres
        # readonly empeche la saisie manuelle
        self.liste_livres = ttk.Combobox(
            cadre,
            textvariable=self.var_livre,
            state='readonly',
            width=38
        )

        # Placer la liste des livres
        self.liste_livres.grid(
            row=0,
            column=1,
            padx=5
        )

        # Ajouter le texte Etudiant
        ttk.Label(
            cadre,
            text='Etudiant'
        ).grid(
            row=0,
            column=2,
            padx=5,
            sticky='e'
        )

        # Creer une liste deroulante des etudiants
        self.liste_etudiants = ttk.Combobox(
            cadre,
            textvariable=self.var_etudiant,
            state='readonly',
            width=30
        )

        # Placer la liste des etudiants
        self.liste_etudiants.grid(
            row=0,
            column=3,
            padx=5
        )

        # Ajouter le texte de la date d'emprunt
        ttk.Label(
            cadre,
            text='Date (AAAA-MM-JJ)'
        ).grid(
            row=1,
            column=0,
            padx=5,
            pady=3,
            sticky='e'
        )

        # Creer le champ de saisie de la date
        ttk.Entry(
            cadre,
            textvariable=self.var_date_emprunt,
            width=14
        ).grid(
            row=1,
            column=1,
            padx=5,
            sticky='w'
        )

        # Bouton pour enregistrer l'emprunt
        ttk.Button(
            cadre,
            text='Emprunter',
            command=self.emprunter
        ).grid(
            row=1,
            column=3,
            pady=5,
            sticky='w'
        )

        # Creer un cadre pour choisir le type d'affichage
        vue = ttk.Frame(self)

        # Placer le cadre
        vue.pack(fill='x', padx=5)

        # Variable qui memorise le type d'affichage choisi
        self.var_vue = tk.StringVar(value='en_cours')

        # RadioButton pour afficher les emprunts en cours
        ttk.Radiobutton(
            vue,
            text='Emprunts en cours',
            value='en_cours',
            variable=self.var_vue,
            command=self.rafraichir
        ).pack(side='left')

        # RadioButton pour afficher tout l'historique
        ttk.Radiobutton(
            vue,
            text='Historique complet',
            value='historique',
            variable=self.var_vue,
            command=self.rafraichir
        ).pack(side='left', padx=10)

        # Creer le tableau des emprunts
        self.tableau = creer_tableau(
            self,
            self.COLONNES,
            (50, 240, 180, 100, 100, 90)
        )

        # Afficher les emprunts retournes en gris
        self.tableau.tag_configure(
            'retourne',
            foreground='gray'
        )

        # Creer un cadre pour le formulaire de retour
        retour = ttk.Frame(self)

        # Placer le cadre
        retour.pack(fill='x', padx=5, pady=5)

        # Variable contenant la date de retour actuelle
        self.var_date_retour = tk.StringVar(
            value=aujourdhui()
        )

        # Ajouter le texte de la date de retour
        ttk.Label(
            retour,
            text='Date de retour (AAAA-MM-JJ)'
        ).pack(side='left')

        # Champ pour saisir la date de retour
        ttk.Entry(
            retour,
            textvariable=self.var_date_retour,
            width=14
        ).pack(side='left', padx=5)

        # Bouton pour enregistrer le retour du livre
        ttk.Button(
            retour,
            text='Retourner le livre selectionne',
            command=self.retourner
        ).pack(side='left', padx=5)

    # ========================================================
    # ENREGISTRER UN NOUVEL EMPRUNT
    # ========================================================

    def emprunter(self):

        # Fonction locale qui contient les validations et l'emprunt
        def action():

            # Verifier que le livre et l'etudiant sont selectionnes
            if not self.var_livre.get() or not self.var_etudiant.get():

                # Signaler une erreur si une selection manque
                raise ValueError(
                    'Choisissez un livre et un etudiant.'
                )

            # Appeler la fonction d'emprunt dans l'API
            return self.api.emprunter_livre(

                # Extraire l'identifiant du livre choisi
                extraire_id(self.var_livre.get()),

                # Extraire l'identifiant de l'etudiant choisi
                extraire_id(self.var_etudiant.get()),

                # Verifier et convertir la date d'emprunt
                date_valide(self.var_date_emprunt.get())
            )

        # Executer l'action et gerer les erreurs
        self.executer(action)

    # ========================================================
    # ENREGISTRER LE RETOUR D'UN LIVRE
    # ========================================================

    def retourner(self):

        # Fonction locale qui effectue les verifications
        def action():

            # Recuperer la ligne selectionnee dans le tableau
            selection = self.tableau.selection()

            # Verifier si une ligne a ete selectionnee
            if not selection:
                raise ValueError(
                    'Selectionnez un emprunt dans le tableau.'
                )

            # Verifier si le livre est encore en cours d'emprunt
            if self.lignes[selection[0]][6] != 'En cours':
                raise ValueError(
                    'Ce livre est deja retourne.'
                )

            # Appeler la fonction de retour dans l'API
            return self.api.retourner_livre(

                # Convertir l'identifiant en entier
                int(selection[0]),

                # Verifier la date de retour
                date_valide(self.var_date_retour.get())
            )

        # Executer l'action et gerer les erreurs
        self.executer(action)

    # ========================================================
    # ACTUALISER LES LISTES ET LE TABLEAU DES EMPRUNTS
    # ========================================================

    def rafraichir(self):

        try:
            # Recuperer uniquement les livres ayant une quantite disponible
            # l[5] represente la quantite disponible selon les donnees de l'API
            livres = [
                l
                for l in self.api.afficher_livres()
                if l[5] > 0
            ]

            # Recuperer tous les etudiants
            etudiants = self.api.afficher_etudiants()

            # Verifier le type d'affichage choisi
            if self.var_vue.get() == 'historique':

                # Recuperer tout l'historique des emprunts
                emprunts = self.api.afficher_historique_emprunts()

            else:

                # Recuperer uniquement les emprunts en cours
                emprunts = self.api.afficher_emprunts_en_cours()

        # Gerer les erreurs de recuperation des donnees
        except Exception as erreur:

            messagebox.showerror(
                'Erreur de base de donnees',
                str(erreur)
            )

            return

        # Preparer les valeurs a afficher dans la liste des livres
        # Exemple : 5 - Python
        valeurs_livres = [
            f'{l[0]} - {l[1]}'
            for l in livres
        ]

        # Mettre a jour les valeurs de la liste des livres
        self.liste_livres['values'] = valeurs_livres

        # Mettre a jour les valeurs de la liste des etudiants
        # Exemple : 3 - Ali Ahmed
        self.liste_etudiants['values'] = [
            f'{e[0]} - {e[1]} {e[2]}'
            for e in etudiants
        ]

        # Si le livre choisi n'existe plus dans la liste, vider le choix
        if self.var_livre.get() not in valeurs_livres:
            self.var_livre.set('')

        # Reinitialiser le choix de l'etudiant
        self.var_etudiant.set('')

        # Supprimer toutes les anciennes lignes du tableau
        self.tableau.delete(
            *self.tableau.get_children()
        )

        # Reinitialiser le dictionnaire des emprunts
        self.lignes = {}

        # Parcourir tous les emprunts recuperes
        for e in emprunts:

            # Recuperer l'identifiant de l'emprunt
            identifiant = str(e[0])

            # Memoriser toutes les informations de l'emprunt
            self.lignes[identifiant] = e

            # Definir le tag selon le statut
            # Un emprunt en cours n'a pas de tag
            # Un emprunt retourne recoit le tag retourne
            etiquette = (
                ()
                if e[6] == 'En cours'
                else ('retourne',)
            )

            # Inserer l'emprunt dans le tableau
            self.tableau.insert(
                '',
                'end',

                # Utiliser l'identifiant de l'emprunt comme identifiant de ligne
                iid=identifiant,

                # Appliquer le tag pour les emprunts retournes
                tags=etiquette,

                # Valeurs affichees dans les colonnes
                values=(
                    e[0],
                    e[1],
                    f'{e[2]} {e[3]}',
                    en_texte(e[4]),
                    en_texte(e[5]),
                    e[6]
                )
            )


# ============================================================
# PARTIE 7 : PERSONNALISATION DE L'INTERFACE
# ============================================================

# Cette fonction definit les couleurs, les polices et les styles
# de tous les composants ttk
def appliquer_style(fenetre):

    # Definir les couleurs principales de l'application
    fond = "#f4f6f9"
    bleu = "#1f4e79"
    bleu_clair = "#2e75b6"

    # Creer un objet Style pour personnaliser les widgets ttk
    style = ttk.Style(fenetre)

    # Choisir le theme clam pour permettre la personnalisation
    style.theme_use("clam")

    # Definir la couleur de fond de la fenetre principale
    fenetre.configure(bg=fond)

    # Configurer le style general des composants
    style.configure(
        ".",
        background=fond,
        font=("Segoe UI", 10)
    )

    # Personnaliser les cadres avec titre
    style.configure(
        "TLabelframe",
        background=fond
    )

    # Personnaliser les titres des cadres
    style.configure(
        "TLabelframe.Label",
        background=fond,
        foreground=bleu,
        font=("Segoe UI", 10, "bold")
    )

    # Personnaliser les RadioButtons
    style.configure(
        "TRadiobutton",
        background=fond
    )

    # Personnaliser les boutons
    style.configure(
        "TButton",
        background=bleu,
        foreground="white",
        padding=6,
        borderwidth=0
    )

    # Changer la couleur du bouton selon son etat
    style.map(
        "TButton",
        background=[
            ("active", bleu_clair),
            ("pressed", "#163a5c")
        ]
    )

    # Personnaliser le Notebook qui contient les onglets
    style.configure(
        "TNotebook",
        background=fond,
        borderwidth=0
    )

    # Personnaliser les onglets
    style.configure(
        "TNotebook.Tab",
        padding=(18, 7),
        font=("Segoe UI", 10, "bold")
    )

    # Changer la couleur des onglets selon leur selection
    style.map(
        "TNotebook.Tab",
        background=[
            ("selected", bleu),
            ("!selected", "#c9d6e6")
        ],
        foreground=[
            ("selected", "white"),
            ("!selected", bleu)
        ]
    )

    # Personnaliser les lignes du tableau
    style.configure(
        "Treeview",
        rowheight=26,
        background="white",
        fieldbackground="white"
    )

    # Personnaliser les titres des colonnes
    style.configure(
        "Treeview.Heading",
        background=bleu,
        foreground="white",
        font=("Segoe UI", 10, "bold")
    )

    # Changer la couleur des titres au survol
    style.map(
        "Treeview.Heading",
        background=[
            ("active", bleu_clair)
        ]
    )

    # Personnaliser la couleur de la ligne selectionnee
    style.map(
        "Treeview",
        background=[
            ("selected", bleu_clair)
        ],
        foreground=[
            ("selected", "white")
        ]
    )


# ============================================================
# PARTIE 8 : CLASSE PRINCIPALE DE L'APPLICATION
# ============================================================

# Cette classe herite de tk.Tk
# Elle represente la fenetre principale du programme
class Application(tk.Tk):

    # Constructeur de l'application
    def __init__(self, api):

        # Initialiser la fenetre principale Tkinter
        super().__init__()

        # Appliquer le style personnalise
        appliquer_style(self)

        # Memoriser l'API pour acceder a la base de donnees
        self.api = api

        # Definir le titre de la fenetre
        self.title(
            'Gestion de la bibliotheque - Departement G.Info'
        )

        # Definir la taille de la fenetre
        self.geometry('940x600')

        # ====================================================
        # CREATION DU MENU PRINCIPAL
        # ====================================================

        # Creer le menu principal
        menu = tk.Menu(self)

        # Creer le sous-menu Fichier
        # tearoff=0 empeche de detacher le menu
        menu_fichier = tk.Menu(
            menu,
            tearoff=0
        )

        # Ajouter une commande pour actualiser les onglets
        menu_fichier.add_command(
            label='Actualiser',
            command=self.rafraichir_tout
        )

        # Ajouter une commande pour quitter l'application
        menu_fichier.add_command(
            label='Quitter',
            command=self.quitter
        )

        # Ajouter le sous-menu Fichier au menu principal
        menu.add_cascade(
            label='Fichier',
            menu=menu_fichier
        )

        # Afficher le menu dans la fenetre
        self.config(menu=menu)

        # ====================================================
        # CREATION DES TROIS ONGLETS
        # ====================================================

        # Creer un Notebook qui contient les differents onglets
        carnet = ttk.Notebook(self)

        # Placer le Notebook dans toute la fenetre
        carnet.pack(fill='both', expand=True)

        # Creer les trois onglets
        self.onglets = [

            # Onglet de gestion des livres
            OngletLivres(carnet, api, self),

            # Onglet de gestion des etudiants
            OngletEtudiants(carnet, api, self),

            # Onglet de gestion des emprunts
            OngletEmprunts(carnet, api, self)
        ]

        # Associer chaque onglet a son titre
        # zip associe chaque objet a son nom
        for onglet, titre in zip(
            self.onglets,
            ('Livres', 'Etudiants', 'Emprunts')
        ):

            # Ajouter l'onglet au Notebook
            carnet.add(
                onglet,
                text=titre
            )

        # Executer quitter lorsque l'utilisateur ferme la fenetre avec X
        self.protocol(
            'WM_DELETE_WINDOW',
            self.quitter
        )

        # Actualiser les donnees au demarrage
        self.rafraichir_tout()

    # ========================================================
    # ACTUALISER TOUS LES ONGLETS
    # ========================================================

    def rafraichir_tout(self):

        # Parcourir la liste des onglets
        for onglet in self.onglets:

            # Appeler la methode rafraichir de chaque onglet
            onglet.rafraichir()

    # ========================================================
    # FERMER L'APPLICATION
    # ========================================================

    def quitter(self):

        try:
            # Fermer la connexion avec la base de donnees
            self.api.fermer_connexion()

        # Ignorer l'erreur si la connexion est deja fermee
        except Exception:
            pass

        # Detruire la fenetre principale
        self.destroy()


# ============================================================
# PARTIE 9 : LANCEMENT DE L'APPLICATION
# ============================================================

# Fonction principale qui permet de lancer le programme
def main():

    try:
        # Importer le module qui contient les fonctions de connexion
        # et les operations de la base de donnees
        import test_interface as api

    except Exception as erreur:

        # Creer une fenetre temporaire en cas d'erreur
        racine = tk.Tk()

        # Cacher la fenetre temporaire
        racine.withdraw()

        # Afficher un message expliquant le probleme de connexion
        messagebox.showerror(
            'Connexion impossible',

            # Informations affichees a l'utilisateur
            'Impossible de se connecter a la base MySQL.\n'
            'Verifiez que MySQL est demarre, que la base « bibliotheque_db » existe\n'
            'et que mysql-connector-python est installe.\n\nDetail : '
            + str(erreur)
        )

        # Detruire la fenetre temporaire
        racine.destroy()

        # Arreter le lancement de l'application
        return

    # Creer l'application et lancer la boucle principale
    # mainloop() permet de recevoir les evenements de l'utilisateur
    Application(api).mainloop()


# Verifier si ce fichier est execute directement
# Si oui, appeler la fonction main()
if __name__ == '__main__':

    main()
