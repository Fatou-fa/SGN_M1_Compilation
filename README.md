# SGN — Système de Gestion des Notes

**Projet de fin de semestre — GIT 2 — Module Compilation**

**Auteurs :** Fatou Fall & Jean Christophe Emmanuel Thiao  
**Année académique :** 2025–2026  
**Date limite :** 15 Juin 2026

---

## Description

Ce projet implémente un **Système de Gestion des Notes (SGN)** comprenant :

- Un **analyseur lexical** écrit avec **Flex** (`lexer.l`)
- Un **analyseur syntaxique et sémantique** écrit avec **Bison** (`parser.y`)
- Une **interface graphique** Python avec **Tkinter** (`gui/app.py`)

Le système analyse des fichiers `.sgn` décrivant les notes d'étudiants de Licence (L1/L2/L3), calcule les moyennes, mentions et décisions, puis génère une sortie **JSON** structurée.

---

## Prérequis

### Système

- Linux (Ubuntu/Debian recommandé)
- `gcc` ≥ 9
- `flex` ≥ 2.6
- `bison` ≥ 3.0
- `make`
- `python3` ≥ 3.10 (avec `tkinter`)

### Installation des outils

```bash
sudo apt update
sudo apt install gcc flex bison make python3-tk
```

---

## Compilation du projet C (Flex/Bison)

```bash
cd sgn_project/src
make
```

Le binaire `sgn` est généré dans `src/`.

### Nettoyage

```bash
make clean
```

---

## Lancement de l'interface graphique

```bash
cd sgn_project/gui
python3 app.py
```

---

## Utilisation de l'interface

1. **Ouvrir** : chargez un fichier `.sgn` via le bouton 📂
2. **Éditer** : modifiez le contenu directement dans l'éditeur intégré
3. **Compiler** : cliquez sur 🔨 pour compiler le projet Flex/Bison
4. **Analyser** : cliquez sur ▶ pour lancer l'analyse
5. **Exporter** : cliquez sur 📤 pour exporter les résultats en `.csv` ou `.txt`

---

## Utilisation du binaire en ligne de commande

```bash
./src/sgn tests/test_valide.sgn
```

La sortie JSON est émise sur `stdout`, les erreurs sur `stderr`.

---

## Jeux de tests

| Fichier                       | Description                              |
|-------------------------------|------------------------------------------|
| `tests/test_valide.sgn`       | Fichier sans erreur (3 niveaux, 6 étudiants) |
| `tests/test_erreur_lex.sgn`   | Caractères lexicaux invalides            |
| `tests/test_erreur_syn.sgn`   | Structure syntaxique incorrecte          |
| `tests/test_erreur_sem.sgn`   | Note hors intervalle, doublon, incohérence niveau/semestre |

---

## Architecture du projet

```
sgn_project/
├── src/
│   ├── lexer.l          # Analyseur lexical Flex
│   ├── parser.y         # Analyseur syntaxique/sémantique Bison
│   ├── symboles.h       # Table de symboles et structures AST
│   ├── main.c           # Point d'entrée
│   └── Makefile
├── gui/
│   ├── app.py           # Application Python principale
│   └── parser_bridge.py # Pont Python ↔ Binaire C
├── tests/
│   ├── test_valide.sgn
│   ├── test_erreur_lex.sgn
│   ├── test_erreur_syn.sgn
│   └── test_erreur_sem.sgn
├── rapport/
│   └── rapport.pdf
│   └── rapport.tex
│   └── captures/           #les captures d'ecrans
└── README.md
```

---

## Règles de calcul

**Moyenne pondérée d'un semestre :**

$$\bar{M}_s = \frac{\sum_{i=1}^{n} c_i \times n_i}{\sum_{i=1}^{n} c_i}$$

**Moyenne annuelle :**

$$\bar{M}_a = \frac{1}{S} \sum_{s=1}^{S} \bar{M}_s$$

**Décisions de passage :**

| Moyenne annuelle          | Décision | Mention      |
|---------------------------|----------|--------------|
| $\bar{M}_a \geq 16.0$     | Admis    | Très Bien    |
| $14.0 \leq \bar{M}_a < 16.0$ | Admis | Bien        |
| $12.0 \leq \bar{M}_a < 14.0$ | Admis | Assez Bien  |
| $10.0 \leq \bar{M}_a < 12.0$ | Admis | Passable    |
| $\bar{M}_a < 10.0$        | Ajourné  | —            |

---

## Contraintes respectées

- ✅ Compilation sans erreur avec `make` sous Linux
- ✅ Erreurs lexicales signalées avec numéro de ligne
- ✅ Récupération d'erreurs Bison (`yyerror`)
- ✅ Vérifications sémantiques complètes (notes, coefficients, doublons, cohérence)
- ✅ Interface Python exécutable avec `python3 app.py`
- ✅ Communication Python ↔ C via `subprocess` + `stdout`
- ✅ Code commenté en français avec en-têtes auteur/date
- ✅ Arborescence conforme au sujet
