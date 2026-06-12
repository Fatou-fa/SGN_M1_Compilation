"""
interface.py — Widgets Tkinter du Système de Gestion des Notes (SGN)
Auteurs : Fatou Fall 
Date    : 1er juin 2026
Module  : Compilation — Master 1 Informatique

Description :
    Ce module définit tous les composants visuels (Vue) de l'application :
    - VueEditeur      : éditeur de texte avec numéros de ligne
    - VueTableau      : tableau synthétique des résultats
    - VueErreurs      : zone d'affichage des erreurs colorées
    - VueBarreOutils  : barre de boutons
    - VueEntete       : bandeau titre
    - ConstantesUI    : palette et polices partagées

    Ces widgets sont instanciés et pilotés par le contrôleur (app.py).
"""

import tkinter as tk
from tkinter import ttk, scrolledtext


# ─────────────────────────────────────────────────────────────────────────────
#  Constantes visuelles (palette + polices)
# ─────────────────────────────────────────────────────────────────────────────

class ConstantesUI:
    """Regroupe toutes les constantes de design de l'application."""

    # Couleurs
    FOND          = "#1a1f2e"
    SURFACE       = "#242938"
    SURFACE2      = "#2d3347"
    ACCENT        = "#4f8ef7"
    ACCENT2       = "#7c5cbf"
    SUCCES        = "#3ddc84"
    ERREUR        = "#ff5370"
    AVERTISSEMENT = "#ffcb6b"
    TEXTE         = "#e8eaf6"
    TEXTE_DIM     = "#8892b0"
    ADMIS         = "#3ddc84"
    AJOURNE       = "#ff5370"

    # Couleurs lignes tableau
    LIGNE_ADMIS   = "#1e3a2f"
    LIGNE_AJOURNE = "#3a1e1e"

    # Polices
    POLICE_TITRE   = ("Georgia", 16, "bold")
    POLICE_H2      = ("Georgia", 11, "bold")
    POLICE_CODE    = ("Courier New", 10)
    POLICE_BOUTON  = ("Segoe UI", 10, "bold")
    POLICE_TABLEAU = ("Segoe UI", 9)
    POLICE_INFO    = ("Segoe UI", 9)
    POLICE_ERREUR  = ("Courier New", 9)


C = ConstantesUI  # Alias court


# ─────────────────────────────────────────────────────────────────────────────
#  Vue : En-tête
# ─────────────────────────────────────────────────────────────────────────────

class VueEntete(tk.Frame):
    """Bandeau supérieur avec le titre et les informations du projet."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=C.SURFACE, height=64, **kwargs)
        self.pack_propagate(False)

        tk.Label(
            self,
            text="⚙  Système de Gestion des Notes",
            font=C.POLICE_TITRE,
            bg=C.SURFACE,
            fg=C.TEXTE,
            padx=20
        ).pack(side="left", pady=12)

        tk.Label(
            self,
            text="Fatou Fall & Jean Christophe Emmanuel Thiao  —  M1 Informatique 2025-2026",
            font=C.POLICE_INFO,
            bg=C.SURFACE,
            fg=C.TEXTE_DIM,
            padx=20
        ).pack(side="right", pady=12)


# ─────────────────────────────────────────────────────────────────────────────
#  Vue : Barre d'outils
# ─────────────────────────────────────────────────────────────────────────────

class VueBarreOutils(tk.Frame):
    """Barre de boutons d'action et indicateur de statut."""

    def __init__(self, parent, callbacks: dict, **kwargs):
        """
        callbacks : dict associant les noms de boutons à leurs commandes.
            {
              'ouvrir': ..., 'sauvegarder': ..., 'analyser': ...,
              'compiler': ..., 'exporter': ...
            }
        """
        super().__init__(parent, bg=C.SURFACE2, height=48, **kwargs)
        self.pack_propagate(False)

        boutons_config = [
            ("📂 Ouvrir",      callbacks.get("ouvrir"),      C.ACCENT),
            ("💾 Sauvegarder", callbacks.get("sauvegarder"), C.ACCENT2),
            ("▶  Analyser",    callbacks.get("analyser"),    C.SUCCES),
            ("🔨 Compiler",    callbacks.get("compiler"),    C.AVERTISSEMENT),
            ("📤 Exporter",    callbacks.get("exporter"),    "#e06c75"),
        ]

        for texte, cmd, couleur in boutons_config:
            btn = tk.Button(
                self,
                text=texte,
                command=cmd,
                bg=C.SURFACE,
                fg=couleur,
                activebackground=couleur,
                activeforeground="white",
                font=C.POLICE_BOUTON,
                relief="flat",
                padx=14,
                pady=8,
                cursor="hand2",
                bd=0
            )
            btn.pack(side="left", padx=6, pady=6)

        # Indicateur de statut (côté droit)
        self.lbl_statut = tk.Label(
            self,
            text="Prêt",
            font=C.POLICE_INFO,
            bg=C.SURFACE2,
            fg=C.TEXTE_DIM
        )
        self.lbl_statut.pack(side="right", padx=16)

    def set_statut(self, message: str):
        """Met à jour le message de statut."""
        self.lbl_statut.config(text=message)


# ─────────────────────────────────────────────────────────────────────────────
#  Vue : Éditeur de texte
# ─────────────────────────────────────────────────────────────────────────────

class VueEditeur(tk.Frame):
    """
    Panneau éditeur avec :
    - Numéros de ligne synchronisés
    - Zone de texte éditable
    - Scrollbar verticale
    """

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=C.FOND, **kwargs)

        tk.Label(
            self,
            text="Éditeur .sgn",
            font=C.POLICE_H2,
            bg=C.FOND,
            fg=C.ACCENT
        ).pack(anchor="w", padx=12, pady=(10, 4))

        # Conteneur interne pour numéros + éditeur + scrollbar
        conteneur = tk.Frame(self, bg=C.SURFACE)
        conteneur.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # Numéros de ligne
        self._numeros = tk.Text(
            conteneur,
            width=4,
            bg=C.SURFACE2,
            fg=C.TEXTE_DIM,
            font=C.POLICE_CODE,
            state="disabled",
            relief="flat",
            bd=0,
            selectbackground=C.SURFACE2
        )
        self._numeros.pack(side="left", fill="y")

        # Scrollbar
        self._scrollbar = tk.Scrollbar(conteneur, command=self._sync_scroll)
        self._scrollbar.pack(side="right", fill="y")

        # Zone de texte principale
        self.texte = tk.Text(
            conteneur,
            bg=C.SURFACE,
            fg=C.TEXTE,
            insertbackground=C.ACCENT,
            font=C.POLICE_CODE,
            wrap="none",
            relief="flat",
            bd=0,
            undo=True,
            yscrollcommand=self._on_scroll
        )
        self.texte.pack(side="left", fill="both", expand=True)

        # Liaisons pour mise à jour des numéros
        self.texte.bind("<KeyRelease>", self._maj_numeros)
        self.texte.bind("<MouseWheel>", self._maj_numeros)
        self.texte.bind("<Button-4>",   self._maj_numeros)
        self.texte.bind("<Button-5>",   self._maj_numeros)

    # ── API publique ───────────────────────────────────────────────────

    def get_contenu(self) -> str:
        return self.texte.get("1.0", "end-1c")

    def set_contenu(self, texte: str):
        self.texte.delete("1.0", "end")
        self.texte.insert("1.0", texte)
        self._maj_numeros()

    def effacer(self):
        self.texte.delete("1.0", "end")
        self._maj_numeros()

    # ── Gestion interne ────────────────────────────────────────────────

    def _maj_numeros(self, event=None):
        nb = int(self.texte.index("end-1c").split(".")[0])
        self._numeros.config(state="normal")
        self._numeros.delete("1.0", "end")
        for i in range(1, nb + 1):
            self._numeros.insert("end", f"{i:>3}\n")
        self._numeros.config(state="disabled")

    def _on_scroll(self, *args):
        self._scrollbar.set(*args)
        self._numeros.yview_moveto(args[0])

    def _sync_scroll(self, *args):
        self.texte.yview(*args)
        self._numeros.yview(*args)


# ─────────────────────────────────────────────────────────────────────────────
#  Vue : Tableau des résultats
# ─────────────────────────────────────────────────────────────────────────────

class VueTableau(tk.Frame):
    """
    Tableau synthétique Treeview affichant les résultats de l'analyse :
    Matricule, Nom, Prénom, Niveau, Semestres, Moyenne, Mention, Décision, Rang.
    """

    COLONNES = (
        "Matricule", "Nom", "Prénom", "Niveau",
        "Semestres", "Moy. Annuelle", "Mention", "Décision", "Rang"
    )
    LARGEURS = [110, 140, 100, 60, 80, 100, 100, 80, 50]

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=C.FOND, **kwargs)

        tk.Label(
            self,
            text="Résultats — Tableau Synthétique",
            font=C.POLICE_H2,
            bg=C.FOND,
            fg=C.ACCENT
        ).pack(anchor="w", padx=12, pady=(10, 4))

        # Styles ttk
        style = ttk.Style()
        style.configure("SGN.Treeview",
            background=C.SURFACE,
            foreground=C.TEXTE,
            fieldbackground=C.SURFACE,
            rowheight=26,
            font=C.POLICE_TABLEAU
        )
        style.configure("SGN.Treeview.Heading",
            background=C.ACCENT2,
            foreground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat"
        )
        style.map("SGN.Treeview",
            background=[("selected", C.ACCENT)],
            foreground=[("selected", "white")]
        )

        # Scrollbars
        scroll_y = ttk.Scrollbar(self, orient="vertical")
        scroll_x = ttk.Scrollbar(self, orient="horizontal")

        # Treeview
        self.tree = ttk.Treeview(
            self,
            columns=self.COLONNES,
            show="headings",
            style="SGN.Treeview",
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )
        for col, larg in zip(self.COLONNES, self.LARGEURS):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=larg, minwidth=40)

        # Tags de couleur
        self.tree.tag_configure(
            "admis",
            background=C.LIGNE_ADMIS,
            foreground=C.ADMIS
        )
        self.tree.tag_configure(
            "ajourne",
            background=C.LIGNE_AJOURNE,
            foreground=C.AJOURNE
        )

        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)

        scroll_y.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True, padx=8)
        scroll_x.pack(fill="x", padx=8)

    def ajouter_ligne(self, valeurs: tuple, admis: bool):
        """Insère une ligne dans le tableau avec la couleur appropriée."""
        tag = "admis" if admis else "ajourne"
        self.tree.insert("", "end", values=valeurs, tags=(tag,))

    def vider(self):
        """Supprime toutes les lignes du tableau."""
        for item in self.tree.get_children():
            self.tree.delete(item)


# ─────────────────────────────────────────────────────────────────────────────
#  Vue : Zone d'erreurs
# ─────────────────────────────────────────────────────────────────────────────

class VueErreurs(tk.Frame):
    """
    Zone de texte colorée affichant les erreurs lexicales, syntaxiques
    et sémantiques avec leur numéro de ligne.
    """

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=C.FOND, **kwargs)

        tk.Label(
            self,
            text="Erreurs & Diagnostics",
            font=C.POLICE_H2,
            bg=C.FOND,
            fg=C.ERREUR
        ).pack(anchor="w", padx=12, pady=(10, 4))

        self._zone = scrolledtext.ScrolledText(
            self,
            bg="#1a0a0a",
            fg=C.TEXTE,
            font=C.POLICE_ERREUR,
            relief="flat",
            bd=0,
            height=8,
            state="disabled"
        )
        self._zone.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # Tags de couleur
        self._zone.tag_configure("erreur",        foreground=C.ERREUR)
        self._zone.tag_configure("avertissement", foreground=C.AVERTISSEMENT)
        self._zone.tag_configure("succes",        foreground=C.SUCCES)
        self._zone.tag_configure("info",          foreground=C.ACCENT)

    def ecrire(self, texte: str, tag: str = "info"):
        """Ajoute du texte coloré dans la zone d'erreurs."""
        self._zone.config(state="normal")
        self._zone.insert("end", texte, tag)
        self._zone.see("end")
        self._zone.config(state="disabled")

    def vider(self):
        """Efface tout le contenu."""
        self._zone.config(state="normal")
        self._zone.delete("1.0", "end")
        self._zone.config(state="disabled")


# ─────────────────────────────────────────────────────────────────────────────
#  Vue : Barre de statut (bas de fenêtre)
# ─────────────────────────────────────────────────────────────────────────────

class VueBarreStatut(tk.Frame):
    """Barre de statut inférieure affichant le chemin du fichier courant."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=C.SURFACE, height=24, **kwargs)
        self.pack_propagate(False)

        self._lbl_chemin = tk.Label(
            self,
            text="Aucun fichier ouvert",
            font=("Segoe UI", 8),
            bg=C.SURFACE,
            fg=C.TEXTE_DIM,
            padx=12
        )
        self._lbl_chemin.pack(side="left")

    def set_chemin(self, chemin: str):
        self._lbl_chemin.config(text=chemin)
