# interface graphique de la gestion de la bibliotheque

import tkinter as tk
from tkinter import ttk, messagebox
from ui_helpers import aujourdhui, texte_obligatoire, entier, email_valide, date_valide, en_texte, extraire_id


# creation du tableau avec une barre de defilement
def creer_tableau(parent, colonnes, largeurs):
    cadre = ttk.Frame(parent)
    cadre.pack(fill='both', expand=True, padx=5, pady=5)

    tableau = ttk.Treeview(cadre, columns=colonnes, show='headings', selectmode='browse')

    # ajout des titres et definition des largeurs
    for nom, largeur in zip(colonnes, largeurs):
        tableau.heading(nom, text=nom)
        tableau.column(nom, width=largeur, anchor='w')

    ascenseur = ttk.Scrollbar(cadre, orient='vertical', command=tableau.yview)
    tableau.configure(yscrollcommand=ascenseur.set)

    tableau.pack(side='left', fill='both', expand=True)
    ascenseur.pack(side='right', fill='y')

    return tableau


# classe utilisee par les differents onglets
class Onglet(ttk.Frame):

    def __init__(self, parent, api, app):
        super().__init__(parent)
        self.api = api
        self.app = app

    # execution des actions avec affichage du resultat
    def executer(self, action):
        try:
            succes, message = action()

        except ValueError as erreur:
            messagebox.showwarning('Saisie invalide', str(erreur))
            return False

        except Exception as erreur:
            messagebox.showerror('Erreur', str(erreur))
            return False

        if succes:
            messagebox.showinfo('Succes', message)
            self.app.rafraichir_tout()
        else:
            messagebox.showwarning('Operation impossible', message)

        return succes

    # chaque onglet utilise sa propre methode de rafraichissement
    def rafraichir(self):
        raise NotImplementedError


# classe utilisee pour la gestion des livres et des etudiants
class OngletCrud(Onglet):

    COLONNES = ()
    LARGEURS = ()
    CHAMPS = ()
    LIBELLE_RECHERCHE = ''
    TITRE_FORMULAIRE = ''

    def __init__(self, parent, api, app):
        super().__init__(parent, api, app)

        # stockage des lignes du tableau
        self.lignes = {}

        # zone de recherche
        barre = ttk.Frame(self)
        barre.pack(fill='x', padx=5, pady=5)

        ttk.Label(barre, text=f'Rechercher ({self.LIBELLE_RECHERCHE}) :').pack(side='left')

        self.var_recherche = tk.StringVar()
        champ = ttk.Entry(barre, textvariable=self.var_recherche, width=30)
        champ.pack(side='left', padx=5)

        # lancer la recherche avec la touche entree
        champ.bind('<Return>', lambda evenement: self.rafraichir())

        ttk.Button(barre, text='Rechercher', command=self.rafraichir).pack(side='left')
        ttk.Button(barre, text='Tout afficher', command=self.tout_afficher).pack(side='left', padx=5)

        # tableau des donnees
        self.tableau = creer_tableau(self, self.COLONNES, self.LARGEURS)
        self.tableau.bind('<<TreeviewSelect>>', self.remplir_formulaire)

        # formulaire de saisie
        formulaire = ttk.LabelFrame(self, text=self.TITRE_FORMULAIRE)
        formulaire.pack(fill='x', padx=5, pady=5)

        self.variables = {}

        for i, (cle, libelle, _) in enumerate(self.CHAMPS):
            self.variables[cle] = tk.StringVar()
            ttk.Label(formulaire, text=libelle).grid(row=i // 2, column=i % 2 * 2, padx=5, pady=3, sticky='e')
            ttk.Entry(formulaire, textvariable=self.variables[cle], width=28).grid(row=i // 2, column=i % 2 * 2 + 1, padx=5)

        # boutons du formulaire
        boutons = ttk.Frame(formulaire)
        boutons.grid(row=10, column=0, columnspan=4, pady=6)

        ttk.Button(boutons, text='Ajouter', command=self.ajouter).pack(side='left', padx=4)
        ttk.Button(boutons, text='Modifier la selection', command=self.modifier).pack(side='left', padx=4)
        ttk.Button(boutons, text='Supprimer la selection', command=self.supprimer).pack(side='left', padx=4)
        ttk.Button(boutons, text='Vider le formulaire', command=self.vider_formulaire).pack(side='left', padx=4)

    # methodes definies dans les classes filles
    def lister(self, recherche):
        raise NotImplementedError

    def valider(self, valeurs, modification=False):
        raise NotImplementedError

    def appeler_ajout(self, donnees):
        raise NotImplementedError

    def appeler_modification(self, id_ligne, donnees):
        raise NotImplementedError

    def appeler_suppression(self, id_ligne):
        raise NotImplementedError

    # recuperation des valeurs saisies
    def lire_formulaire(self):
        return {cle: variable.get() for cle, variable in self.variables.items()}

    # vider les champs du formulaire
    def vider_formulaire(self):
        for variable in self.variables.values():
            variable.set('')

        self.tableau.selection_remove(self.tableau.selection())

    # recuperer la ligne selectionnee
    def ligne_selectionnee(self):
        selection = self.tableau.selection()

        if not selection:
            messagebox.showinfo('Information', "Selectionnez d'abord une ligne du tableau.")
            return None

        return self.lignes[selection[0]]

    # remplir le formulaire avec les donnees de la ligne choisie
    def remplir_formulaire(self, evenement=None):
        selection = self.tableau.selection()

        if not selection:
            return

        ligne = self.lignes[selection[0]]

        for cle, _, position in self.CHAMPS:
            self.variables[cle].set(en_texte(ligne[position]))

    # afficher toutes les lignes
    def tout_afficher(self):
        self.var_recherche.set('')
        self.rafraichir()

    # ajouter un nouvel element
    def ajouter(self):
        reussi = self.executer(lambda: self.appeler_ajout(self.valider(self.lire_formulaire())))

        if reussi:
            self.vider_formulaire()

    # modifier l'element selectionne
    def modifier(self):
        ligne = self.ligne_selectionnee()

        if ligne is None:
            return

        self.executer(lambda: self.appeler_modification(ligne[0], self.valider(self.lire_formulaire(), modification=True)))

    # supprimer l'element selectionne
    def supprimer(self):
        ligne = self.ligne_selectionnee()

        if ligne is None:
            return

        if messagebox.askyesno('Confirmation', 'Voulez-vous vraiment supprimer cette ligne ?'):
            if self.executer(lambda: self.appeler_suppression(ligne[0])):
                self.vider_formulaire()

    # actualiser le tableau
    def rafraichir(self):
        try:
            lignes = self.lister(self.var_recherche.get().strip())

        except Exception as erreur:
            messagebox.showerror('Erreur de base de donnees', str(erreur))
            return

        self.tableau.delete(*self.tableau.get_children())
        self.lignes = {}

        for ligne in lignes:
            identifiant = str(ligne[0])
            self.lignes[identifiant] = ligne

            self.tableau.insert('', 'end', iid=identifiant, values=[en_texte(x) for x in ligne[:len(self.COLONNES)]])


# onglet de gestion des livres
class OngletLivres(OngletCrud):

    COLONNES = ('ID', 'Titre', 'Auteur', 'ISBN', 'Quantite', 'Disponible')
    LARGEURS = (50, 250, 170, 120, 70, 80)
    CHAMPS = (('titre', 'Titre', 1), ('auteur', 'Auteur', 2), ('isbn', 'ISBN', 3), ('quantite', 'Quantite', 4))
    LIBELLE_RECHERCHE = 'titre'
    TITRE_FORMULAIRE = 'Livre'

    # afficher les livres selon la recherche
    def lister(self, recherche):
        if recherche:
            return self.api.rechercher_livre(recherche)

        return self.api.afficher_livres()

    # verifier les informations du livre
    def valider(self, valeurs, modification=False):
        titre = texte_obligatoire(valeurs['titre'], 'Titre')
        auteur = texte_obligatoire(valeurs['auteur'], 'Auteur')
        isbn = valeurs['isbn'].strip()
        quantite = entier(valeurs['quantite'], 'Quantite', minimum=0 if modification else 1)

        return (titre, auteur, isbn, quantite)

    def appeler_ajout(self, donnees):
        return self.api.ajouter_livre(*donnees)

    def appeler_modification(self, id_ligne, donnees):
        return self.api.modifier_livre(id_ligne, *donnees)

    def appeler_suppression(self, id_ligne):
        return self.api.supprimer_livre(id_ligne)


# onglet de gestion des etudiants
class OngletEtudiants(OngletCrud):

    COLONNES = ('ID', 'Nom', 'Prenom', 'E-mail', 'Filiere')
    LARGEURS = (50, 140, 140, 230, 160)
    CHAMPS = (('nom', 'Nom', 1), ('prenom', 'Prenom', 2), ('email', 'E-mail', 3), ('filiere', 'Filiere', 4))
    LIBELLE_RECHERCHE = 'nom'
    TITRE_FORMULAIRE = 'Etudiant'

    # afficher les etudiants selon la recherche
    def lister(self, recherche):
        if recherche:
            return self.api.rechercher_etudiant(recherche)

        return self.api.afficher_etudiants()

    # verifier les informations de l'etudiant
    def valider(self, valeurs, modification=False):
        nom = texte_obligatoire(valeurs['nom'], 'Nom')
        prenom = texte_obligatoire(valeurs['prenom'], 'Prenom')
        email = email_valide(valeurs['email'])
        filiere = texte_obligatoire(valeurs['filiere'], 'Filiere')

        return (nom, prenom, email, filiere)

    def appeler_ajout(self, donnees):
        return self.api.ajouter_etudiant(*donnees)

    def appeler_modification(self, id_ligne, donnees):
        return self.api.modifier_etudiant(id_ligne, *donnees)

    def appeler_suppression(self, id_ligne):
        return self.api.supprimer_etudiant(id_ligne)


# onglet de gestion des emprunts et des retours
class OngletEmprunts(Onglet):

    COLONNES = ('N°', 'Livre', 'Etudiant', 'Date emprunt', 'Date retour', 'Statut')

    def __init__(self, parent, api, app):
        super().__init__(parent, api, app)

        self.lignes = {}

        # formulaire d'un nouvel emprunt
        cadre = ttk.LabelFrame(self, text='Nouvel emprunt')
        cadre.pack(fill='x', padx=5, pady=5)

        self.var_livre = tk.StringVar()
        self.var_etudiant = tk.StringVar()
        self.var_date_emprunt = tk.StringVar(value=aujourdhui())

        ttk.Label(cadre, text='Livre').grid(row=0, column=0, padx=5, pady=3, sticky='e')

        self.liste_livres = ttk.Combobox(cadre, textvariable=self.var_livre, state='readonly', width=38)
        self.liste_livres.grid(row=0, column=1, padx=5)

        ttk.Label(cadre, text='Etudiant').grid(row=0, column=2, padx=5, sticky='e')

        self.liste_etudiants = ttk.Combobox(cadre, textvariable=self.var_etudiant, state='readonly', width=30)
        self.liste_etudiants.grid(row=0, column=3, padx=5)

        ttk.Label(cadre, text='Date (AAAA-MM-JJ)').grid(row=1, column=0, padx=5, pady=3, sticky='e')
        ttk.Entry(cadre, textvariable=self.var_date_emprunt, width=14).grid(row=1, column=1, padx=5, sticky='w')

        ttk.Button(cadre, text='Emprunter', command=self.emprunter).grid(row=1, column=3, pady=5, sticky='w')

        # choix du type d'affichage
        vue = ttk.Frame(self)
        vue.pack(fill='x', padx=5)

        self.var_vue = tk.StringVar(value='en_cours')

        ttk.Radiobutton(vue, text='Emprunts en cours', value='en_cours', variable=self.var_vue, command=self.rafraichir).pack(side='left')
        ttk.Radiobutton(vue, text='Historique complet', value='historique', variable=self.var_vue, command=self.rafraichir).pack(side='left', padx=10)

        # tableau des emprunts
        self.tableau = creer_tableau(self, self.COLONNES, (50, 240, 180, 100, 100, 90))
        self.tableau.tag_configure('retourne', foreground='gray')

        # formulaire de retour
        retour = ttk.Frame(self)
        retour.pack(fill='x', padx=5, pady=5)

        self.var_date_retour = tk.StringVar(value=aujourdhui())

        ttk.Label(retour, text='Date de retour (AAAA-MM-JJ)').pack(side='left')
        ttk.Entry(retour, textvariable=self.var_date_retour, width=14).pack(side='left', padx=5)

        ttk.Button(retour, text='Retourner le livre selectionne', command=self.retourner).pack(side='left', padx=5)

    # enregistrer un nouvel emprunt
    def emprunter(self):

        def action():
            if not self.var_livre.get() or not self.var_etudiant.get():
                raise ValueError('Choisissez un livre et un etudiant.')

            return self.api.emprunter_livre(
                extraire_id(self.var_livre.get()),
                extraire_id(self.var_etudiant.get()),
                date_valide(self.var_date_emprunt.get())
            )

        self.executer(action)

    # enregistrer le retour d'un livre
    def retourner(self):

        def action():
            selection = self.tableau.selection()

            if not selection:
                raise ValueError('Selectionnez un emprunt dans le tableau.')

            if self.lignes[selection[0]][6] != 'En cours':
                raise ValueError('Ce livre est deja retourne.')

            return self.api.retourner_livre(
                int(selection[0]),
                date_valide(self.var_date_retour.get())
            )

        self.executer(action)

    # actualiser les listes et le tableau des emprunts
    def rafraichir(self):
        try:
            livres = [l for l in self.api.afficher_livres() if l[5] > 0]
            etudiants = self.api.afficher_etudiants()

            if self.var_vue.get() == 'historique':
                emprunts = self.api.afficher_historique_emprunts()
            else:
                emprunts = self.api.afficher_emprunts_en_cours()

        except Exception as erreur:
            messagebox.showerror('Erreur de base de donnees', str(erreur))
            return

        # remplir les listes deroulantes
        valeurs_livres = [f'{l[0]} - {l[1]}' for l in livres]
        self.liste_livres['values'] = valeurs_livres

        self.liste_etudiants['values'] = [f'{e[0]} - {e[1]} {e[2]}' for e in etudiants]

        if self.var_livre.get() not in valeurs_livres:
            self.var_livre.set('')

        self.var_etudiant.set('')

        # afficher les emprunts dans le tableau
        self.tableau.delete(*self.tableau.get_children())
        self.lignes = {}

        for e in emprunts:
            identifiant = str(e[0])
            self.lignes[identifiant] = e

            etiquette = () if e[6] == 'En cours' else ('retourne',)

            self.tableau.insert(
                '', 'end',
                iid=identifiant,
                tags=etiquette,
                values=(e[0], e[1], f'{e[2]} {e[3]}', en_texte(e[4]), en_texte(e[5]), e[6])
            )


# personnalisation de l'interface
def appliquer_style(fenetre):

    fond = "#f4f6f9"
    bleu = "#1f4e79"
    bleu_clair = "#2e75b6"

    style = ttk.Style(fenetre)
    style.theme_use("clam")

    fenetre.configure(bg=fond)

    style.configure(".", background=fond, font=("Segoe UI", 10))

    style.configure("TLabelframe", background=fond)
    style.configure("TLabelframe.Label", background=fond,
                    foreground=bleu, font=("Segoe UI", 10, "bold"))

    style.configure("TRadiobutton", background=fond)

    style.configure("TButton", background=bleu, foreground="white",
                    padding=6, borderwidth=0)

    style.map("TButton", background=[("active", bleu_clair), ("pressed", "#163a5c")])

    style.configure("TNotebook", background=fond, borderwidth=0)
    style.configure("TNotebook.Tab", padding=(18, 7), font=("Segoe UI", 10, "bold"))

    style.map("TNotebook.Tab",
              background=[("selected", bleu), ("!selected", "#c9d6e6")],
              foreground=[("selected", "white"), ("!selected", bleu)])

    style.configure("Treeview", rowheight=26, background="white", fieldbackground="white")

    style.configure("Treeview.Heading", background=bleu, foreground="white",
                    font=("Segoe UI", 10, "bold"))

    style.map("Treeview.Heading", background=[("active", bleu_clair)])

    style.map("Treeview", background=[("selected", bleu_clair)],
              foreground=[("selected", "white")])


# fenetre principale de l'application
class Application(tk.Tk):

    def __init__(self, api):
        super().__init__()

        appliquer_style(self)

        self.api = api

        self.title('Gestion de la bibliotheque - Departement G.Info')
        self.geometry('940x600')

        # menu principal
        menu = tk.Menu(self)
        menu_fichier = tk.Menu(menu, tearoff=0)

        menu_fichier.add_command(label='Actualiser', command=self.rafraichir_tout)
        menu_fichier.add_command(label='Quitter', command=self.quitter)

        menu.add_cascade(label='Fichier', menu=menu_fichier)
        self.config(menu=menu)

        # creation des trois onglets
        carnet = ttk.Notebook(self)
        carnet.pack(fill='both', expand=True)

        self.onglets = [
            OngletLivres(carnet, api, self),
            OngletEtudiants(carnet, api, self),
            OngletEmprunts(carnet, api, self)
        ]

        for onglet, titre in zip(self.onglets, ('Livres', 'Etudiants', 'Emprunts')):
            carnet.add(onglet, text=titre)

        self.protocol('WM_DELETE_WINDOW', self.quitter)

        # affichage des donnees au lancement
        self.rafraichir_tout()

    # actualiser les trois onglets
    def rafraichir_tout(self):
        for onglet in self.onglets:
            onglet.rafraichir()

    # fermer la connexion et quitter l'application
    def quitter(self):
        try:
            self.api.fermer_connexion()
        except Exception:
            pass

        self.destroy()


# lancement de l'application
def main():
    try:
        import test_interface as api

    except Exception as erreur:
        racine = tk.Tk()
        racine.withdraw()

        messagebox.showerror(
            'Connexion impossible',
            'Impossible de se connecter a la base MySQL.\n'
            'Verifiez que MySQL est demarre, que la base « bibliotheque_db » existe\n'
            'et que mysql-connector-python est installe.\n\nDetail : ' + str(erreur)
        )

        racine.destroy()
        return

    Application(api).mainloop()


if __name__ == '__main__':
    main()