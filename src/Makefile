# Makefile — Système de Gestion des Notes (SGN)
# Auteurs : Fatou Fall & Jean Christophe Emmanuel Thiao

# Utilisation :
#   make          -> Compile le projet complet
#   make clean    -> Supprime les fichiers générés
#   make test     -> Lance les jeux de tests

# ── Compilateur et options ────────────────────────────────────────────
CC      = gcc
CFLAGS  = -Wall -Wextra -g -lm
FLEX    = flex
BISON   = bison

# ── Cibles ────────────────────────────────────────────────────────────
TARGET  = sgn
SRCS    = lex.yy.c parser.tab.c main.c

.PHONY: all clean test

all: $(TARGET)

# Génération du lexeur Flex
lex.yy.c: lexer.l parser.tab.h
	$(FLEX) lexer.l

# Génération du parseur Bison (avec fichier d'en-tête)
parser.tab.c parser.tab.h: parser.y
	$(BISON) -d parser.y

# Compilation finale
$(TARGET): $(SRCS)
	$(CC) $(CFLAGS) -o $(TARGET) $(SRCS)

# Nettoyage des fichiers générés
clean:
	rm -f lex.yy.c parser.tab.c parser.tab.h $(TARGET)


# Tests automatisés
test: $(TARGET)
	@echo "=== Test 1 : Fichier valide ==="
	./$(TARGET) ../tests/test_valide.sgn
	@echo ""
	@echo "=== Test 2 : Erreurs lexicales ==="
	./$(TARGET) ../tests/test_erreur_lex.sgn || true
	@echo ""
	@echo "=== Test 3 : Erreurs syntaxiques ==="
	./$(TARGET) ../tests/test_erreur_syn.sgn || true
	@echo ""
	@echo "=== Test 4 : Erreurs sémantiques ==="
	./$(TARGET) ../tests/test_erreur_sem.sgn || true
