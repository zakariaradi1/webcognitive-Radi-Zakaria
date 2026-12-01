# Démonstration pour le professeur

1. Lancer `python launch.py` et ouvrir l’application locale.
2. Dans **Vue d’ensemble**, montrer les 31 documents, 7 524 segments et 384 dimensions. Expliquer que les graphiques sont calculés sur l’index courant.
3. Dans **Documents**, filtrer sur `arxiv`, puis télécharger une source. Distinguer publications originales et fiches personnelles.
4. Dans **Recherche**, poser une question sur l’AI Act et les émotions au travail. Comparer les modes combiné et sémantique et montrer les passages, les scores et les pages.
5. Dans **Assistant**, utiliser la même question avec le modèle local configuré. Ouvrir une citation et vérifier son texte dans la source.
6. Poser une question dont la réponse n’est pas dans le corpus, par exemple le code PIN d’une carte bancaire. Montrer le refus de répondre.
7. Ouvrir `/docs` pour les endpoints FastAPI. Relancer le serveur et constater que l’index est réutilisé.

## Présentation courte des étapes

**Cadrage.** « J’ai constitué un corpus cohérent sur l’IA et les émotions et défini des questions de validation sourcées. »

**Parsing.** « J’extrais quatre formats, nettoie le texte et conserve les métadonnées et les localisateurs. »

**Vectorisation.** « Les textes deviennent des segments de 500 caractères avec 100 de chevauchement, puis des vecteurs multilingues de 384 dimensions calculés localement. »

**Base et API.** « ChromaDB conserve les vecteurs et leurs métadonnées. FastAPI expose l’indexation, la recherche et les statistiques, avec des contrôles de cohérence. »

**RAG.** « Le modèle local reçoit des extraits retrouvés. Le serveur vérifie les références et associe les citations exactes. Ce mécanisme réduit les réponses invérifiables sans garantir automatiquement toutes les paraphrases. »

**Interface et analyses.** « Le front propose un chat, une recherche filtrée, un inventaire et des visualisations liées au corpus réel. »

Présenter les résultats mesurés dans `VALIDATION_FINALE.md`, en distinguant les tests automatisés, le rappel documentaire et les exemples de génération. Ne pas transformer les limites du modèle en promesse d’absence totale d’hallucinations.
