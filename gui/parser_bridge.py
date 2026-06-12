"""
parser_bridge.py — Pont Python ↔ Binaire C (SGN)
Auteurs : Fatou Fall 
Date    : 1er Juin 2026
Module  : Compilation — Master 1 Informatique

Description :
    Gère la compilation du projet Flex/Bison et l'appel au binaire C
    via subprocess. Retourne les résultats JSON et les erreurs.
"""

import subprocess
import json
import os
import tempfile
import platform


# Chemin vers le répertoire src du projet
SRC_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
BINARY  = os.path.join(SRC_DIR, "sgn")


def compiler_projet() -> tuple[bool, str]:
    """
    Lance `make` dans le répertoire src pour compiler le projet.
    Retourne (succès: bool, message: str).
    """
    if not os.path.isdir(SRC_DIR):
        return False, f"Répertoire src introuvable : {SRC_DIR}"

    try:
        result = subprocess.run(
            ["make"],
            cwd=SRC_DIR,
            capture_output=True,
            text=True,
            timeout=60
        )
        if result.returncode == 0:
            return True, result.stdout or "Compilation réussie."
        else:
            return False, result.stderr or result.stdout or "Erreur de compilation inconnue."
    except FileNotFoundError:
        return False, "Commande `make` introuvable. Vérifiez que make, flex et bison sont installés."
    except subprocess.TimeoutExpired:
        return False, "La compilation a dépassé le délai imparti (60 secondes)."
    except Exception as e:
        return False, f"Erreur inattendue lors de la compilation : {e}"


def analyser_fichier(chemin_fichier: str) -> dict:
    """
    Appelle le binaire C sur le fichier .sgn donné.
    Retourne un dictionnaire avec :
        - 'succes'  : bool
        - 'donnees' : dict (JSON parsé) ou None
        - 'erreurs' : str (stderr du binaire)
        - 'stdout'  : str (sortie brute)
    """
    if not os.path.isfile(BINARY):
        return {
            "succes": False,
            "donnees": None,
            "erreurs": f"Binaire introuvable : {BINARY}\nVeuillez d'abord compiler le projet.",
            "stdout": ""
        }

    if not os.path.isfile(chemin_fichier):
        return {
            "succes": False,
            "donnees": None,
            "erreurs": f"Fichier introuvable : {chemin_fichier}",
            "stdout": ""
        }

    try:
        result = subprocess.run(
            [BINARY, chemin_fichier],
            capture_output=True,
            text=True,
            timeout=30
        )

        stdout = result.stdout.strip()
        stderr = result.stderr.strip()

        # Tentative de parsing JSON
        donnees = None
        if stdout:
            try:
                donnees = json.loads(stdout)
            except json.JSONDecodeError as e:
                stderr += f"\n[Interface] Erreur de décodage JSON : {e}"

        return {
            "succes":  result.returncode == 0 and donnees is not None,
            "donnees": donnees,
            "erreurs": stderr,
            "stdout":  stdout
        }

    except subprocess.TimeoutExpired:
        return {
            "succes": False,
            "donnees": None,
            "erreurs": "L'analyse a dépassé le délai imparti (30 secondes).",
            "stdout": ""
        }
    except Exception as e:
        return {
            "succes": False,
            "donnees": None,
            "erreurs": f"Erreur inattendue : {e}",
            "stdout": ""
        }


def analyser_contenu(contenu: str) -> dict:
    """
    Analyse un contenu .sgn passé en tant que chaîne (depuis l'éditeur).
    Crée un fichier temporaire, l'analyse, puis le supprime.
    """
    with tempfile.NamedTemporaryFile(
        mode='w', suffix='.sgn', delete=False, encoding='utf-8'
    ) as tmp:
        tmp.write(contenu)
        chemin_tmp = tmp.name

    try:
        resultat = analyser_fichier(chemin_tmp)
    finally:
        os.unlink(chemin_tmp)

    return resultat


def extraire_lignes_erreur(texte_erreur: str) -> list[dict]:
    """
    Parse les messages d'erreur du binaire C.
    Retourne une liste de dicts : {'ligne': int, 'type': str, 'message': str}
    """
    import re
    erreurs = []
    pattern = re.compile(
        r'\[(ERREUR\s+\w+)\]\s+Ligne\s+(\d+)\s*:\s*(.+)',
        re.IGNORECASE
    )
    for ligne in texte_erreur.splitlines():
        m = pattern.match(ligne.strip())
        if m:
            erreurs.append({
                "type":    m.group(1),
                "ligne":   int(m.group(2)),
                "message": m.group(3).strip()
            })
        elif ligne.strip():
            erreurs.append({
                "type":    "ERREUR",
                "ligne":   0,
                "message": ligne.strip()
            })
    return erreurs
