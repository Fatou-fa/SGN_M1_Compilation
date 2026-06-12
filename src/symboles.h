/*
 * symboles.h — Table de symboles et structures de données du SGN
 * Auteurs : Fatou Fall & Jean Christophe Emmanuel Thiao
 * Module  : Compilation — GIT2
 *
 * Description :
 *   Définit toutes les structures de données représentant l'AST
 *   (Arbre de Syntaxe Abstraite) du langage .sgn.
 */

#ifndef SYMBOLES_H
#define SYMBOLES_H

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* ------------------------------------------------------------------ */
/*  Constantes                                                          */
/* ------------------------------------------------------------------ */
#define MAX_MODULES     50
#define MAX_SEMESTRES   6
#define MAX_ETUDIANTS   200
#define MAX_NIVEAUX     3
#define NOTE_MIN        0.0
#define NOTE_MAX        20.0

/* ------------------------------------------------------------------ */
/*  Structure : Module                                                  */
/* ------------------------------------------------------------------ */
typedef struct {
    char   nom[256];   /* Intitulé du module              */
    int    coef;       /* Coefficient (entier >= 1)        */
    double note;       /* Note obtenue [0.0 – 20.0]        */
} Module;

/* ------------------------------------------------------------------ */
/*  Structure : Semestre                                                */
/* ------------------------------------------------------------------ */
typedef struct {
    char   id[4];                    /* "S1" … "S6"            */
    Module modules[MAX_MODULES];    /* Liste des modules       */
    int    nb_modules;              /* Nombre de modules       */
    double moyenne;                 /* Moyenne pondérée        */
} Semestre;

/* ------------------------------------------------------------------ */
/*  Structure : Etudiant                                                */
/* ------------------------------------------------------------------ */
typedef struct {
    char      matricule[64];              /* Identifiant unique       */
    char      nom[128];                   /* Nom de famille           */
    char      prenom[128];                /* Prénom                   */
    Semestre  semestres[MAX_SEMESTRES];   /* Semestres de l'étudiant  */
    int       nb_semestres;               /* Nombre de semestres      */
    double    moyenne_annuelle;           /* Moyenne annuelle          */
    char      mention[32];               /* Très Bien, Bien, etc.    */
    char      decision[16];              /* Admis / Ajourné           */
    int       rang;                       /* Rang dans le niveau       */
} Etudiant;

/* ------------------------------------------------------------------ */
/*  Structure : Niveau                                                  */
/* ------------------------------------------------------------------ */
typedef struct {
    char      id[4];                        /* "L1", "L2", "L3"       */
    Etudiant  etudiants[MAX_ETUDIANTS];     /* Liste d'étudiants       */
    int       nb_etudiants;                 /* Nombre d'étudiants      */
} Niveau;

/* ------------------------------------------------------------------ */
/*  Structure : Programme (racine de l'AST)                             */
/* ------------------------------------------------------------------ */
typedef struct {
    char   annee[16];              /* Année académique         */
    Niveau niveaux[MAX_NIVEAUX];   /* Les 3 niveaux L1/L2/L3   */
    int    nb_niveaux;             /* Nombre de niveaux        */
} Programme;

/* ------------------------------------------------------------------ */
/*  Variable globale partagée                                            */
/* ------------------------------------------------------------------ */
extern Programme programme;
extern int       nb_erreurs;

/* ------------------------------------------------------------------ */
/*  Prototypes des fonctions utilitaires                                */
/* ------------------------------------------------------------------ */

/* Calcule la moyenne pondérée d'un semestre */
double calcul_moyenne_semestre(Semestre *s);

/* Calcule la moyenne annuelle d'un étudiant */
double calcul_moyenne_annuelle(Etudiant *e);

/* Détermine la mention selon la moyenne */
void   determiner_mention(Etudiant *e);

/* Calcule les rangs pour tous les étudiants d'un niveau */
void   calculer_rangs(Niveau *n);

/* Vérifie la cohérence semestre/niveau */
int    semestre_valide_pour_niveau(const char *id_sem, const char *id_niv);

/* Vérifie si un matricule est déjà présent dans un niveau */
int    matricule_existe(Niveau *n, const char *mat);

/* Génère la sortie JSON sur stdout */
void   generer_json(Programme *p);

/* Écriture JSON avec indentation */
void   json_ecrire(FILE *f, Programme *p);

#endif /* SYMBOLES_H */
