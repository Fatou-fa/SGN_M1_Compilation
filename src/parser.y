%{
/*
 * parser.y - Analyseur Syntaxique et Semantique pour le SGN
 * Auteurs : Fatou Fall & Jean Christophe Emmanuel Thiao
 * Date    : 23 Mai 2026
 * Module  : Compilation - GIT2
 *
 * Description :
 *   Grammaire LALR(1) du langage .sgn avec :
 *   - Construction de l AST (table de symboles)
 *   - Verifications semantiques completes
 *   - Recuperation d erreurs via le token error de Bison
 *   - Generation de la sortie JSON sur stdout
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "symboles.h"

/* Declarations externes (fournies par Flex) */
extern int  yylex(void);
extern int  num_ligne;
extern char *yytext;

/* Prototype de la fonction d erreur */
void yyerror(const char *msg);

/* ------------------------------------------------------------------ */
/*  Variables globales                                                   */
/* ------------------------------------------------------------------ */
Programme programme;
int       nb_erreurs = 0;

/* Tableau des messages d erreur pour la sortie JSON */
#define MAX_ERREURS 256
static char *messages_erreurs[MAX_ERREURS];
static int   nb_msg_erreurs = 0;

/* Pointeurs de travail courants */
static Niveau   *niveau_courant   = NULL;
static Etudiant *etudiant_courant = NULL;
static Semestre *semestre_courant = NULL;

/*
 * ajouter_erreur - Enregistre un message d erreur dans le tableau JSON
 * et l affiche aussi sur stderr pour l interface Python.
 */
static void ajouter_erreur(const char *type, int ligne, const char *msg) {
    if (nb_msg_erreurs < MAX_ERREURS) {
        char buf[512];
        snprintf(buf, sizeof(buf), "[%s] Ligne %d : %s", type, ligne, msg);
        fprintf(stderr, "%s\n", buf);
        messages_erreurs[nb_msg_erreurs++] = strdup(buf);
    }
    nb_erreurs++;
}

%}

/* ------------------------------------------------------------------ */
/*  Declaration de l union des valeurs semantiques                      */
/* ------------------------------------------------------------------ */
%union {
    int    entier;
    double reel;
    char  *chaine;
}

/* ------------------------------------------------------------------ */
/*  Declaration des tokens                                              */
/* ------------------------------------------------------------------ */
%token ANNEE NIVEAU ETUDIANT MATRICULE NOM PRENOM SEMESTRE MODULE COEF NOTE
%token L1 L2 L3
%token S1 S2 S3 S4 S5 S6
%token <chaine> STRING
%token <reel>   REEL
%token <entier> ENTIER

/* Types des non-terminaux */
%type <chaine> id_niveau id_semestre
%type <reel>   note_val

/* ------------------------------------------------------------------ */
/*  Grammaire                                                           */
/* ------------------------------------------------------------------ */
%%

programme
    : ANNEE STRING liste_niveaux
        {
            strncpy(programme.annee, $2, sizeof(programme.annee) - 1);
            free($2);
            int i;
            for (i = 0; i < programme.nb_niveaux; i++) {
                calculer_rangs(&programme.niveaux[i]);
            }
            generer_json(&programme);
        }
    /* Recuperation d erreur au niveau du programme */
    | error liste_niveaux
        {
            ajouter_erreur("ERREUR SYNTAXIQUE", num_ligne,
                "declaration ANNEE manquante ou invalide");
            generer_json(&programme);
        }
    ;

liste_niveaux
    : niveau
    | liste_niveaux niveau
    ;

niveau
    : NIVEAU id_niveau '{'
        {
            int idx = programme.nb_niveaux;
            if (idx >= MAX_NIVEAUX) {
                ajouter_erreur("ERREUR SEMANTIQUE", num_ligne,
                    "trop de niveaux (maximum 3 : L1, L2, L3)");
                niveau_courant = NULL;
            } else {
                niveau_courant = &programme.niveaux[idx];
                strncpy(niveau_courant->id, $2, sizeof(niveau_courant->id) - 1);
                niveau_courant->nb_etudiants = 0;
                programme.nb_niveaux++;
            }
            free($2);
        }
      liste_etudiants '}'
    /* Recuperation d erreur dans un bloc niveau */
    | NIVEAU id_niveau '{' error '}'
        {
            ajouter_erreur("ERREUR SYNTAXIQUE", num_ligne,
                "erreur dans le bloc NIVEAU - bloc ignore");
            free($2);
        }
    ;

id_niveau
    : L1 { $$ = strdup("L1"); }
    | L2 { $$ = strdup("L2"); }
    | L3 { $$ = strdup("L3"); }
    ;

liste_etudiants
    : etudiant
    | liste_etudiants etudiant
    ;

etudiant
    : ETUDIANT '{'
        {
            if (niveau_courant == NULL) {
                etudiant_courant = NULL;
            } else {
                int idx = niveau_courant->nb_etudiants;
                if (idx >= MAX_ETUDIANTS) {
                    ajouter_erreur("ERREUR SEMANTIQUE", num_ligne,
                        "trop d etudiants dans ce niveau");
                    etudiant_courant = NULL;
                } else {
                    etudiant_courant = &niveau_courant->etudiants[idx];
                    memset(etudiant_courant, 0, sizeof(Etudiant));
                    niveau_courant->nb_etudiants++;
                }
            }
        }
      MATRICULE ':' STRING
        {
            if (etudiant_courant != NULL) {
                if (matricule_existe(niveau_courant, $6)) {
                    char msg[256];
                    snprintf(msg, sizeof(msg),
                        "matricule '%s' deja present dans le niveau %s",
                        $6, niveau_courant->id);
                    ajouter_erreur("ERREUR SEMANTIQUE", num_ligne, msg);
                }
                strncpy(etudiant_courant->matricule, $6,
                        sizeof(etudiant_courant->matricule) - 1);
            }
            free($6);
        }
      NOM ':' STRING
        {
            if (etudiant_courant != NULL) {
                strncpy(etudiant_courant->nom, $10,
                        sizeof(etudiant_courant->nom) - 1);
            }
            free($10);
        }
      PRENOM ':' STRING
        {
            if (etudiant_courant != NULL) {
                strncpy(etudiant_courant->prenom, $14,
                        sizeof(etudiant_courant->prenom) - 1);
            }
            free($14);
        }
      liste_semestres '}'
        {
            if (etudiant_courant != NULL) {
                etudiant_courant->moyenne_annuelle =
                    calcul_moyenne_annuelle(etudiant_courant);
                determiner_mention(etudiant_courant);
            }
        }
    /* Recuperation d erreur dans un bloc etudiant */
    | ETUDIANT '{' error '}'
        {
            ajouter_erreur("ERREUR SYNTAXIQUE", num_ligne,
                "erreur dans le bloc ETUDIANT - etudiant ignore");
        }
    ;

liste_semestres
    : semestre
    | liste_semestres semestre
    ;

semestre
    : SEMESTRE id_semestre '{'
        {
            if (etudiant_courant == NULL) {
                semestre_courant = NULL;
            } else {
                /* Verification coherence semestre / niveau */
                if (!semestre_valide_pour_niveau($2, niveau_courant->id)) {
                    char msg[128];
                    snprintf(msg, sizeof(msg),
                        "semestre %s incompatible avec niveau %s (ignore)",
                        $2, niveau_courant->id);
                    ajouter_erreur("ERREUR SEMANTIQUE", num_ligne, msg);
                }
                int idx = etudiant_courant->nb_semestres;
                if (idx >= MAX_SEMESTRES) {
                    ajouter_erreur("ERREUR SEMANTIQUE", num_ligne,
                        "trop de semestres pour cet etudiant");
                    semestre_courant = NULL;
                } else {
                    semestre_courant = &etudiant_courant->semestres[idx];
                    memset(semestre_courant, 0, sizeof(Semestre));
                    strncpy(semestre_courant->id, $2,
                            sizeof(semestre_courant->id) - 1);
                    etudiant_courant->nb_semestres++;
                }
            }
            free($2);
        }
      liste_modules '}'
        {
            if (semestre_courant != NULL) {
                semestre_courant->moyenne =
                    calcul_moyenne_semestre(semestre_courant);
            }
        }
    /* Recuperation d erreur dans un bloc semestre */
    | SEMESTRE id_semestre '{' error '}'
        {
            ajouter_erreur("ERREUR SYNTAXIQUE", num_ligne,
                "erreur dans le bloc SEMESTRE - semestre ignore");
            free($2);
        }
    ;

id_semestre
    : S1 { $$ = strdup("S1"); }
    | S2 { $$ = strdup("S2"); }
    | S3 { $$ = strdup("S3"); }
    | S4 { $$ = strdup("S4"); }
    | S5 { $$ = strdup("S5"); }
    | S6 { $$ = strdup("S6"); }
    ;

liste_modules
    : module_entry
    | liste_modules module_entry
    /* Recuperation d erreur sur un module mal forme */
    | liste_modules error
        {
            ajouter_erreur("ERREUR SYNTAXIQUE", num_ligne,
                "declaration MODULE invalide - module ignore");
            yyerrok;
        }
    ;

/*
 * note_val : accepte REEL ou ENTIER comme valeur de note
 * Permet d ecrire NOTE 14.5 (REEL) ou NOTE 14 (ENTIER)
 */
note_val
    : REEL   { $$ = $1; }
    | ENTIER { $$ = (double)$1; }
    ;

module_entry
    : MODULE STRING COEF ENTIER NOTE note_val
        {
            double note_obtenue = $6;

            /* Verification : note dans [0.0, 20.0] */
            if (note_obtenue < NOTE_MIN || note_obtenue > NOTE_MAX) {
                char msg[256];
                snprintf(msg, sizeof(msg),
                    "note %.2f hors intervalle [0.0, 20.0] pour le module '%s'",
                    note_obtenue, $2);
                ajouter_erreur("ERREUR SEMANTIQUE", num_ligne, msg);
            }

            /* Verification : coefficient strictement positif */
            if ($4 < 1) {
                char msg[256];
                snprintf(msg, sizeof(msg),
                    "coefficient %d invalide (doit etre >= 1) pour le module '%s'",
                    $4, $2);
                ajouter_erreur("ERREUR SEMANTIQUE", num_ligne, msg);
            }

            if (semestre_courant != NULL) {
                int idx = semestre_courant->nb_modules;
                if (idx < MAX_MODULES) {
                    strncpy(semestre_courant->modules[idx].nom, $2,
                            sizeof(semestre_courant->modules[idx].nom) - 1);
                    semestre_courant->modules[idx].coef = $4;
                    semestre_courant->modules[idx].note = note_obtenue;
                    semestre_courant->nb_modules++;
                }
            }
            free($2);
        }
    ;

%%

/* ================================================================== */
/*  Fonctions semantiques                                               */
/* ================================================================== */

/*
 * calcul_moyenne_semestre
 * Formule : Ms = SUM(ci * ni) / SUM(ci)
 */
double calcul_moyenne_semestre(Semestre *s) {
    double somme_ponderee = 0.0;
    int    somme_coefs    = 0;
    int i;
    for (i = 0; i < s->nb_modules; i++) {
        somme_ponderee += s->modules[i].coef * s->modules[i].note;
        somme_coefs    += s->modules[i].coef;
    }
    if (somme_coefs == 0) return 0.0;
    return somme_ponderee / somme_coefs;
}

/*
 * calcul_moyenne_annuelle
 * Formule : Ma = (1/S) * SUM(Ms)
 */
double calcul_moyenne_annuelle(Etudiant *e) {
    if (e->nb_semestres == 0) return 0.0;
    double somme = 0.0;
    int i;
    for (i = 0; i < e->nb_semestres; i++) {
        somme += e->semestres[i].moyenne;
    }
    return somme / e->nb_semestres;
}

/*
 * determiner_mention - Affecte mention et decision selon la moyenne annuelle
 */
void determiner_mention(Etudiant *e) {
    double m = e->moyenne_annuelle;
    if (m >= 16.0) {
        strncpy(e->mention,  "Tres Bien", sizeof(e->mention) - 1);
        strncpy(e->decision, "Admis",     sizeof(e->decision) - 1);
    } else if (m >= 14.0) {
        strncpy(e->mention,  "Bien",  sizeof(e->mention) - 1);
        strncpy(e->decision, "Admis", sizeof(e->decision) - 1);
    } else if (m >= 12.0) {
        strncpy(e->mention,  "Assez Bien", sizeof(e->mention) - 1);
        strncpy(e->decision, "Admis",      sizeof(e->decision) - 1);
    } else if (m >= 10.0) {
        strncpy(e->mention,  "Passable", sizeof(e->mention) - 1);
        strncpy(e->decision, "Admis",    sizeof(e->decision) - 1);
    } else {
        strncpy(e->mention,  "",        sizeof(e->mention) - 1);
        strncpy(e->decision, "Ajourne", sizeof(e->decision) - 1);
    }
}

/*
 * calculer_rangs - Trie les etudiants par moyenne decroissante et affecte les rangs
 */
void calculer_rangs(Niveau *n) {
    int i, j;
    for (i = 0; i < n->nb_etudiants - 1; i++) {
        for (j = i + 1; j < n->nb_etudiants; j++) {
            if (n->etudiants[j].moyenne_annuelle >
                n->etudiants[i].moyenne_annuelle) {
                Etudiant tmp     = n->etudiants[i];
                n->etudiants[i] = n->etudiants[j];
                n->etudiants[j] = tmp;
            }
        }
    }
    for (i = 0; i < n->nb_etudiants; i++) {
        n->etudiants[i].rang = i + 1;
    }
}

/*
 * semestre_valide_pour_niveau
 * L1 -> S1, S2 | L2 -> S3, S4 | L3 -> S5, S6
 */
int semestre_valide_pour_niveau(const char *id_sem, const char *id_niv) {
    if (strcmp(id_niv, "L1") == 0)
        return (strcmp(id_sem, "S1") == 0 || strcmp(id_sem, "S2") == 0);
    if (strcmp(id_niv, "L2") == 0)
        return (strcmp(id_sem, "S3") == 0 || strcmp(id_sem, "S4") == 0);
    if (strcmp(id_niv, "L3") == 0)
        return (strcmp(id_sem, "S5") == 0 || strcmp(id_sem, "S6") == 0);
    return 0;
}

/*
 * matricule_existe - Retourne 1 si le matricule est deja dans le niveau
 */
int matricule_existe(Niveau *n, const char *mat) {
    int i;
    /* Compare avec tous les etudiants deja enregistres sauf le dernier en cours */
    for (i = 0; i < n->nb_etudiants - 1; i++) {
        if (strcmp(n->etudiants[i].matricule, mat) == 0) return 1;
    }
    return 0;
}

/* ================================================================== */
/*  Generation JSON                                                     */
/* ================================================================== */

static void escape_json(FILE *f, const char *s) {
    fputc('"', f);
    for (; *s; s++) {
        switch (*s) {
            case '"':  fputs("\\\"", f); break;
            case '\\': fputs("\\\\", f); break;
            case '\n': fputs("\\n",  f); break;
            case '\r': fputs("\\r",  f); break;
            case '\t': fputs("\\t",  f); break;
            default:   fputc(*s, f);     break;
        }
    }
    fputc('"', f);
}

/*
 * generer_json - Produit la sortie JSON complete sur stdout
 * Format conforme a la section 3.3.2 du sujet
 */
void generer_json(Programme *p) {
    FILE *f = stdout;
    int i, j, k, m, ei;

    fprintf(f, "{\n");
    fprintf(f, "  \"annee\": ");
    escape_json(f, p->annee);
    fprintf(f, ",\n");
    fprintf(f, "  \"niveaux\": [\n");

    for (i = 0; i < p->nb_niveaux; i++) {
        Niveau *n = &p->niveaux[i];
        fprintf(f, "    {\n");
        fprintf(f, "      \"niveau\": ");
        escape_json(f, n->id);
        fprintf(f, ",\n");
        fprintf(f, "      \"etudiants\": [\n");

        for (j = 0; j < n->nb_etudiants; j++) {
            Etudiant *e = &n->etudiants[j];
            fprintf(f, "        {\n");
            fprintf(f, "          \"matricule\": ");
            escape_json(f, e->matricule);
            fprintf(f, ",\n");
            fprintf(f, "          \"nom\": ");
            escape_json(f, e->nom);
            fprintf(f, ",\n");
            fprintf(f, "          \"prenom\": ");
            escape_json(f, e->prenom);
            fprintf(f, ",\n");
            fprintf(f, "          \"semestres\": [\n");

            for (k = 0; k < e->nb_semestres; k++) {
                Semestre *s = &e->semestres[k];
                fprintf(f, "            {\n");
                fprintf(f, "              \"id\": ");
                escape_json(f, s->id);
                fprintf(f, ",\n");
                fprintf(f, "              \"modules\": [\n");

                for (m = 0; m < s->nb_modules; m++) {
                    Module *mod = &s->modules[m];
                    fprintf(f, "                {\"nom\": ");
                    escape_json(f, mod->nom);
                    fprintf(f, ", \"coef\": %d, \"note\": %.2f}",
                            mod->coef, mod->note);
                    if (m < s->nb_modules - 1) fprintf(f, ",");
                    fprintf(f, "\n");
                }

                fprintf(f, "              ],\n");
                fprintf(f, "              \"moyenne\": %.2f\n", s->moyenne);
                fprintf(f, "            }");
                if (k < e->nb_semestres - 1) fprintf(f, ",");
                fprintf(f, "\n");
            }

            fprintf(f, "          ],\n");
            fprintf(f, "          \"moyenne_annuelle\": %.2f,\n",
                    e->moyenne_annuelle);
            fprintf(f, "          \"mention\": ");
            escape_json(f, e->mention);
            fprintf(f, ",\n");
            fprintf(f, "          \"decision\": ");
            escape_json(f, e->decision);
            fprintf(f, ",\n");
            fprintf(f, "          \"rang\": %d\n", e->rang);
            fprintf(f, "        }");
            if (j < n->nb_etudiants - 1) fprintf(f, ",");
            fprintf(f, "\n");
        }

        fprintf(f, "      ]\n");
        fprintf(f, "    }");
        if (i < p->nb_niveaux - 1) fprintf(f, ",");
        fprintf(f, "\n");
    }

    /* Champ erreurs : tableau de messages (conforme section 3.3.2) */
    fprintf(f, "  ],\n");
    fprintf(f, "  \"erreurs\": [");
    for (ei = 0; ei < nb_msg_erreurs; ei++) {
        fprintf(f, "\n    ");
        escape_json(f, messages_erreurs[ei]);
        if (ei < nb_msg_erreurs - 1) fprintf(f, ",");
    }
    if (nb_msg_erreurs > 0) fprintf(f, "\n  ");
    fprintf(f, "]\n}\n");
}

/* ================================================================== */
/*  Fonction d erreur Bison                                             */
/* ================================================================== */
void yyerror(const char *msg) {
    ajouter_erreur("ERREUR SYNTAXIQUE", num_ligne, msg);
}
