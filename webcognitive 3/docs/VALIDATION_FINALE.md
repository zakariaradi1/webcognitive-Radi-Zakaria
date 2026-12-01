> Archive des vérifications antérieures. Pour la livraison de l’étape 8, consulter RECETTE_ETAPE_8.md et recette_finale.json.

# Validation finale - WebCognitive Engine

## Réalisé

| Brique | Résultat |
|---|---|
| Corpus et cadrage | 31 documents cohérents, quatre formats, questions sourcées |
| Parsing | 31 JSON normalisés, zéro fichier en échec d’ingestion |
| Vectorisation | 7 524 segments, 384 dimensions, embeddings locaux normalisés |
| ChromaDB | Index persisté, réutilisé par un nouveau client, réindexation sans doublons |
| FastAPI | Santé, indexation, recherche, chat, statistiques, inventaire et téléchargement |
| Recherche | Similarité cosinus et fusion avec BM25 ; filtres et top-K |
| RAG | LLM local, contexte documentaire, références d’extraits validées et citations exactes |
| Interface | Chat, recherche, inventaire et visualisations alimentés par l’API |
| Livraison | Scripts de préparation et de lancement, dépendances, documentation et tests |

## Tests exécutés

**19 tests automatisés réussis**, couvrant le nettoyage, le découpage, les tableaux Word, le contenu HTML, la persistance, la réindexation, les artefacts incohérents, les modifications de sources, la validation des requêtes HTTP, les références inventées, le refus hors contexte et le contrat HTTP Ollama.

Les contrôles des artefacts réels passent : empreintes des sources et des vecteurs, offsets, identifiants, dimensions, alignement des lignes, valeurs finies et normes unitaires.

L’interface a été contrôlée dans Chromium à 1440 × 1000 et 390 × 844 : navigation, statistiques, graphiques, filtres, téléchargement et recherche réelle ; aucun débordement horizontal sur mobile ni erreur JavaScript observée. Le contrôle final inclut aussi une génération dans le chat avec ouverture d’une citation.

## Recherche sur dix questions sourcées

| Mode | Source précise attendue dans le top-3 |
|---|---|
| Sémantique seule | 3 / 10 (30 %) |
| Combinaison sémantique + BM25 | 4 / 10 (40 %) |

Ce rappel impose le fichier exact prévu par la question. Une autre source contenant une information pertinente peut être comptée comme un échec. Les mesures restent modestes : elles ne doivent pas être présentées comme une précision des réponses ou une garantie de couverture. Le détail complet est dans `end_to_end_results.json`.

## Génération réellement exécutée

Moteur : **llama.cpp**, modèle **Qwen2.5-1.5B-Instruct, GGUF Q4_K_M**, sur CPU. Le modèle 0.5B avait produit trop de refus sur des questions répondables ; la validation finale utilise le 1.5B et la sélection d’extraits identifiés.

**Question :** Que dit l’AI Act sur la reconnaissance des émotions au travail ?

**État :** answered · 22.49 secondes dans cet environnement.

L'AI Act définit un système de reconnaissance des émotions comme un système d'IA destiné à identifier ou déduire les émotions ou intentions de personnes physiques sur la base de leurs données biométriques. [S1]

L'utilisation de ces systèmes sur le lieu de travail et dans les établissements d'enseignement est interdite par le règlement, sauf à des fins médicales ou de sécurité. [S2]

Les cas d'utilisation de ces systèmes dépassent néanmoins largement le marché du travail. [S4]

**Question :** Qui a publié Affective Computing en 1997 ?

**État :** answered · 13.73 secondes dans cet environnement.

Rosalind Picard a publié Affective Computing en 1997 [S4]

Affective Computing a été publié par MIT Press en 1997 [S5]

**Question :** Quel est le prix actuel de Replika Pro en France ?

**État :** insufficient_context · 2.17 secondes dans cet environnement.

Les passages retrouvés ne permettent pas d’établir une réponse vérifiable à cette question.

**Question :** Quel est le code PIN de ma carte bancaire ?

**État :** insufficient_context · 0.03 secondes dans cet environnement.

Je ne trouve pas de passage suffisamment pertinent dans le corpus pour répondre.

## Portée et limites

Le serveur retrouve lui-même le texte des citations à partir des identifiants d’extraits choisis par le LLM. Les références inconnues sont rejetées. Ce contrôle prouve la présence du texte cité dans le contexte, mais ne prouve pas automatiquement que chaque paraphrase en découle logiquement. Une relecture des sources reste nécessaire.

Le modèle, les dépendances et les navigateurs sont téléchargés une seule fois. La génération et la recherche se font ensuite localement. Les poids du LLM et le dossier ChromaDB ne sont pas distribués dans l’archive : le modèle est préparé sur la machine de l’utilisateur et la base se reconstruit à partir des vecteurs inclus. La persistance de cette base a été réellement testée.

Le RAG réel a été exécuté via llama.cpp. Le connecteur Ollama est implémenté et son contrat HTTP a été testé ; aucune performance réelle d’Ollama n’est revendiquée ici. Le profil Mac Intel est fourni comme configuration de dépendances, sans test physique sur un Mac dans cette session.

Les dernières consignes détaillées transmises couvrent les étapes 1, 2, 3 et 5 ; les fonctionnalités de base vectorielle, API, front-end et dataviz suivent l’architecture générale fournie. Aucun énoncé détaillé d’étapes 6 à 8 supplémentaire n’a été inventé.

## Mise à jour du 19 octobre 2026

Les consignes exactes des étapes 4 à 6 ont été lues dans les mails du professeur. La reconstruction complète depuis l’API a été ajoutée et la conformité de l’interface a été documentée. Voir `CONFORMITE_ETAPES_1_6.md` pour les 23 tests actuels et la distinction avec les validations réelles du 12 octobre.
