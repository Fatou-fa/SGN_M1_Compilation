%{
/*
 * lexer.l - Analyseur Lexical pour le Systeme de Gestion des Notes (SGN)
 * Auteurs : Fatou Fall 
 * Date    :20 Mai 2026
 * Module  : Compilation - GIT2
 *
 * Reconnait tous les tokens du langage .sgn.
 * Signale les erreurs lexicales avec le numero de ligne.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "parser.tab.h"

int num_ligne = 1;

%}

%option noyywrap
%option yylineno

ESPACE       [ \t\r]+
SAUT_LIGNE   \n
COMMENTAIRE  "--"[^\n]*
ENTIER       [0-9]+
REEL         [0-9]+\.[0-9]+
STRING       \"[^\"]*\"

%%

{COMMENTAIRE}   { /* Ignorer les commentaires */ }
{ESPACE}        { /* Ignorer espaces et tabulations */ }
{SAUT_LIGNE}    { num_ligne++; }

"ANNEE"         { return ANNEE; }
"NIVEAU"        { return NIVEAU; }
"ETUDIANT"      { return ETUDIANT; }
"MATRICULE"     { return MATRICULE; }
"NOM"           { return NOM; }
"PRENOM"        { return PRENOM; }
"SEMESTRE"      { return SEMESTRE; }
"MODULE"        { return MODULE; }
"COEF"          { return COEF; }
"NOTE"          { return NOTE; }

"L1"            { return L1; }
"L2"            { return L2; }
"L3"            { return L3; }

"S1"            { return S1; }
"S2"            { return S2; }
"S3"            { return S3; }
"S4"            { return S4; }
"S5"            { return S5; }
"S6"            { return S6; }

{REEL}          {
                    /* Nombre reel (avec point decimal obligatoire) */
                    yylval.reel = atof(yytext);
                    return REEL;
                }
{ENTIER}        {
                    /* Nombre entier (sans point decimal) */
                    yylval.entier = atoi(yytext);
                    return ENTIER;
                }
{STRING}        {
                    /* Chaine de caracteres entre guillemets */
                    int len = strlen(yytext) - 2;
                    yylval.chaine = (char*)malloc(len + 1);
                    strncpy(yylval.chaine, yytext + 1, len);
                    yylval.chaine[len] = '\0';
                    return STRING;
                }

"{"             { return '{'; }
"}"             { return '}'; }
":"             { return ':'; }

.               {
                    fprintf(stderr,
                        "[ERREUR LEXICALE] Ligne %d : caractere inattendu '%s'\n",
                        num_ligne, yytext);
                }

%%
