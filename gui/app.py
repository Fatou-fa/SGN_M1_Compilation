"""
app.py — Contrôleur principal du Système de Gestion des Notes (SGN)
Auteurs : Fatou Fall 
Module  : Compilation — Master 1 Informatique

Description :
    Contrôleur MVC de l'application.
    Instancie les vues définies dans interface.py,
    orchestre les interactions utilisateur,
    et délègue les appels C à parser_bridge.py.

Architecture MVC :
    Modèle      → parser_bridge.py  (données, appel binaire C)
    Vue         → interface.py      (tous les widgets Tkinter)
    Contrôleur  → app.py            (ce fichier)

Lancement :
    python3 app.py
"""

import tkinter as tk
from tkinter import filedialog, messagebox
import csv
import os
import sys
import threading

# Import de la Vue
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interface import (
    ConstantesUI as C,
    VueEntete,
    VueBarreOutils,
    VueEditeur,
    VueTableau,
    VueErreurs,
    VueBarreStatut
)

# Import du Modèle
from parser_bridge import (
    compiler_projet,
    analyser_contenu,
    extraire_lignes_erreur
)


# ─────────────────────────────────────────────────────────────────────────────
#  Contrôleur principal
# ─────────────────────────────────────────────────────────────────────────────

class AppSGN(tk.Tk):
    """
    Contrôleur principal de l'application SGN.
    Gère les événements utilisateur et coordonne Vue et Modèle.
    """

    def __init__(self):
        super().__init__()
        self.title("SGN — Système de Gestion des Notes  |  Master 1 Informatique")
        self.geometry("1280x800")
        self.minsize(900, 600)
        self.configure(bg=C.FOND)

        # État interne
        self._chemin_courant = None
        self._lignes_export  = []   # Cache pour l'export CSV/TXT

        self._construire_interface()
        self._afficher_texte_accueil()

    # ── Construction de l'interface ──────────────────────────────────────────

    def _construire_interface(self):
        """Instancie et dispose tous les composants de la Vue."""

        # En-tête
        self._entete = VueEntete(self)
        self._entete.pack(fill="x", side="top")

        # Barre d'outils
        self._barre_outils = VueBarreOutils(self, callbacks={
            "ouvrir":      self._ouvrir_fichier,
            "sauvegarder": self._sauvegarder,
            "analyser":    self._lancer_analyse,
            "compiler":    self._compiler_projet,
            "exporter":    self._exporter_resultats,
        })
        self._barre_outils.pack(fill="x", side="top")

        # Barre de statut (bas)
        self._barre_statut = VueBarreStatut(self)
        self._barre_statut.pack(fill="x", side="bottom")

        # Corps principal : PanedWindow horizontal
        corps = tk.PanedWindow(
            self,
            orient="horizontal",
            bg=C.FOND,
            sashwidth=6,
            sashrelief="flat"
        )
        corps.pack(fill="both", expand=True)

        # Panneau gauche : Éditeur
        self._editeur = VueEditeur(corps)
        corps.add(self._editeur, minsize=300, width=480)

        # Panneau droit : Tableau + Erreurs (PanedWindow vertical)
        paned_droit = tk.PanedWindow(
            corps,
            orient="vertical",
            bg=C.FOND,
            sashwidth=6
        )
        corps.add(paned_droit, minsize=350)

        self._tableau = VueTableau(paned_droit)
        paned_droit.add(self._tableau, minsize=200, height=400)

        self._erreurs = VueErreurs(paned_droit)
        paned_droit.add(self._erreurs, minsize=120, height=180)

    def _afficher_texte_accueil(self):
        self._editeur.set_contenu(
            "-- Système de Gestion des Notes (SGN)\n"
            "-- Master 1 Informatique — Module Compilation\n"
            "-- Auteurs : Fatou Fall & Jean Christophe Emmanuel Thiao\n"
            "--\n"
            "-- Chargez un fichier .sgn ou saisissez directement votre contenu,\n"
            "-- puis cliquez sur ▶ Analyser.\n"
        )

    # ── Actions utilisateur (Contrôleur) ────────────────────────────────────

    def _ouvrir_fichier(self):
        """Charge un fichier .sgn dans l'éditeur."""
        chemin = filedialog.askopenfilename(
            title="Ouvrir un fichier SGN",
            filetypes=[("Fichiers SGN", "*.sgn"), ("Tous les fichiers", "*.*")]
        )
        if not chemin:
            return
        try:
            with open(chemin, "r", encoding="utf-8") as f:
                contenu = f.read()
            self._editeur.set_contenu(contenu)
            self._chemin_courant = chemin
            self._barre_statut.set_chemin(chemin)
            self._set_statut(f"Fichier chargé : {os.path.basename(chemin)}")
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de lire le fichier :\n{e}")

    def _sauvegarder(self):
        """Sauvegarde le contenu de l'éditeur dans un fichier .sgn."""
        chemin = self._chemin_courant or filedialog.asksaveasfilename(
            defaultextension=".sgn",
            filetypes=[("Fichiers SGN", "*.sgn"), ("Tous les fichiers", "*.*")]
        )
        if not chemin:
            return
        try:
            with open(chemin, "w", encoding="utf-8") as f:
                f.write(self._editeur.get_contenu())
            self._chemin_courant = chemin
            self._barre_statut.set_chemin(chemin)
            self._set_statut("Fichier sauvegardé.")
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible d'écrire le fichier :\n{e}")

    def _compiler_projet(self):
        """Lance la compilation Flex/Bison dans un thread séparé (non-bloquant)."""
        self._set_statut("Compilation en cours…")
        self._erreurs.ecrire("Compilation du projet Flex/Bison...\n", "info")

        def _thread():
            succes, msg = compiler_projet()
            self.after(0, lambda: self._fin_compilation(succes, msg))

        threading.Thread(target=_thread, daemon=True).start()

    def _fin_compilation(self, succes: bool, msg: str):
        if succes:
            self._erreurs.ecrire("✓ Compilation réussie.\n" + msg + "\n", "succes")
            self._set_statut("Compilation réussie.")
        else:
            self._erreurs.ecrire("✗ Erreur de compilation :\n" + msg + "\n", "erreur")
            self._set_statut("Erreur de compilation.")

    def _lancer_analyse(self):
        """Analyse le contenu de l'éditeur dans un thread séparé."""
        contenu = self._editeur.get_contenu().strip()
        if not contenu:
            messagebox.showwarning("Avertissement", "L'éditeur est vide.")
            return

        self._set_statut("Analyse en cours…")
        self._vider_resultats()
        self._erreurs.ecrire("Lancement de l'analyse...\n", "info")

        def _thread():
            resultat = analyser_contenu(contenu)
            self.after(0, lambda: self._afficher_resultats(resultat))

        threading.Thread(target=_thread, daemon=True).start()

    def _exporter_resultats(self):
        """Exporte les résultats en CSV ou TXT."""
        if not self._lignes_export:
            messagebox.showwarning("Export", "Aucun résultat à exporter.")
            return

        chemin = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[
                ("Fichier CSV", "*.csv"),
                ("Fichier texte", "*.txt"),
                ("Tous les fichiers", "*.*")
            ]
        )
        if not chemin:
            return

        try:
            if chemin.endswith(".txt"):
                self._exporter_txt(chemin)
            else:
                self._exporter_csv(chemin)
            messagebox.showinfo("Export", f"Résultats exportés :\n{chemin}")
            self._set_statut(f"Exporté : {os.path.basename(chemin)}")
        except Exception as e:
            messagebox.showerror("Erreur d'export", str(e))

    # ── Affichage des résultats ──────────────────────────────────────────────

    def _afficher_resultats(self, resultat: dict):
        """
        Reçoit le résultat du Modèle (parser_bridge) et
        met à jour le Tableau et la Vue Erreurs.
        """
        self._vider_resultats()

        # Affichage des erreurs stderr
        erreurs_txt = resultat.get("erreurs", "")
        if erreurs_txt:
            for err in extraire_lignes_erreur(erreurs_txt):
                prefixe = f"  Ligne {err['ligne']:>3} — " if err['ligne'] > 0 else "  "
                tag = "erreur" if "ERREUR" in err["type"].upper() else "avertissement"
                self._erreurs.ecrire(
                    f"[{err['type']}] {prefixe}{err['message']}\n", tag
                )

        donnees = resultat.get("donnees")
        if not donnees:
            self._erreurs.ecrire(
                "\n✗ Analyse échouée.\n"
                "  → Si le binaire est absent, cliquez sur 🔨 Compiler d'abord.\n",
                "erreur"
            )
            self._set_statut("Analyse terminée avec erreurs.")
            return

        # Affichage des erreurs JSON (tableau erreurs[])
        for msg_err in donnees.get("erreurs", []):
            self._erreurs.ecrire(f"{msg_err}\n", "erreur")

        # Remplissage du tableau
        annee     = donnees.get("annee", "N/A")
        nb_etuds  = 0
        for niveau_data in donnees.get("niveaux", []):
            id_niv = niveau_data.get("niveau", "?")
            for etud in niveau_data.get("etudiants", []):
                semestres = etud.get("semestres", [])
                ids_sem   = ", ".join(s.get("id", "") for s in semestres)
                moy_ann   = etud.get("moyenne_annuelle", 0.0)
                decision  = etud.get("decision", "")
                rang      = etud.get("rang", 0)
                mention   = etud.get("mention", "")

                valeurs = (
                    etud.get("matricule", ""),
                    etud.get("nom", ""),
                    etud.get("prenom", ""),
                    id_niv,
                    ids_sem,
                    f"{moy_ann:.2f}",
                    mention,
                    decision,
                    str(rang)
                )
                admis = decision.lower() == "admis"
                self._tableau.ajouter_ligne(valeurs, admis)
                self._lignes_export.append(valeurs)
                nb_etuds += 1

        # Résumé final
        nb_err_json = len(donnees.get("erreurs", []))
        if nb_err_json == 0 and not erreurs_txt:
            self._erreurs.ecrire(
                "✓ Analyse réussie — aucune erreur détectée.\n", "succes"
            )
        self._set_statut(
            f"Analyse terminée — {nb_etuds} étudiant(s) — Année {annee}"
        )

    def _vider_resultats(self):
        self._tableau.vider()
        self._erreurs.vider()
        self._lignes_export.clear()

    # ── Export ───────────────────────────────────────────────────────────────

    def _exporter_csv(self, chemin: str):
        entetes = [
            "Matricule", "Nom", "Prénom", "Niveau",
            "Semestres", "Moy. Annuelle", "Mention", "Décision", "Rang"
        ]
        with open(chemin, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(entetes)
            writer.writerows(self._lignes_export)

    def _exporter_txt(self, chemin: str):
        colonnes = [
            "Matricule", "Nom", "Prénom", "Niveau",
            "Semestres", "Moy. Ann.", "Mention", "Décision", "Rang"
        ]
        largeurs = [14, 18, 14, 7, 10, 10, 12, 10, 5]
        sep = "+" + "+".join("-" * (l + 2) for l in largeurs) + "+"

        def ligne_format(vals):
            return "| " + " | ".join(
                str(v)[:l].ljust(l) for v, l in zip(vals, largeurs)
            ) + " |"

        with open(chemin, "w", encoding="utf-8") as f:
            f.write("SYSTEME DE GESTION DES NOTES — Resultats\n")
            f.write("Fatou Fall & Jean Christophe Emmanuel Thiao\n\n")
            f.write(sep + "\n")
            f.write(ligne_format(colonnes) + "\n")
            f.write(sep + "\n")
            for row in self._lignes_export:
                f.write(ligne_format(row) + "\n")
            f.write(sep + "\n")

    # ── Utilitaires ──────────────────────────────────────────────────────────

    def _set_statut(self, msg: str):
        self._barre_outils.set_statut(msg)
        self.update_idletasks()


# ─────────────────────────────────────────────────────────────────────────────
#  Point d'entrée
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = AppSGN()
    app.mainloop()
