/*
 * main.c — Point d'entrée du Système de Gestion des Notes
 * Auteurs : Fatou Fall & Jean Christophe Emmanuel Thiao
 * Date    : Juin 2026
 * Module  : Compilation — Master 1 Informatique
 *
 * Description :
 *   Lance l'analyse lexicale et syntaxique d'un fichier .sgn
 *   passé en argument, puis génère la sortie JSON sur stdout.
 *
 * Usage :
 *   ./sgn <fichier.sgn>
 */

#include <stdio.h>
#include <stdlib.h>
#include "symboles.h"

/* Déclaration de la fonction principale du parseur Bison */
extern int  yyparse(void);
extern FILE *yyin;
extern int  nb_erreurs;

int main(int argc, char *argv[]) {
    /* Vérification des arguments */
    if (argc != 2) {
        fprintf(stderr, "Usage : %s <fichier.sgn>\n", argv[0]);
        return EXIT_FAILURE;
    }

    /* Ouverture du fichier d'entrée */
    yyin = fopen(argv[1], "r");
    if (yyin == NULL) {
        fprintf(stderr, "[ERREUR] Impossible d'ouvrir le fichier : %s\n", argv[1]);
        return EXIT_FAILURE;
    }

    /* Initialisation du programme */
    memset(&programme, 0, sizeof(Programme));
    nb_erreurs = 0;

    /* Lancement de l'analyse */
    int resultat = yyparse();

    fclose(yyin);

    /* Code de retour : 0 si succès, 1 si erreur(s) */
    return (resultat == 0 && nb_erreurs == 0) ? EXIT_SUCCESS : EXIT_FAILURE;
}
