# WebCognitive Engine

Un moteur documentaire **entièrement local** sur l’IA et les émotions : extraction de documents, embeddings multilingues, index ChromaDB, API FastAPI, assistant RAG et interface web avec visualisations.

Le corpus fourni contient **31 documents**, **7 524 segments** et des embeddings de **384 dimensions**. Les JSON traités et les vecteurs sont inclus : il n’est pas nécessaire de recalculer le corpus pour démarrer.

## Livraison finale — étape 8

- [Manuel utilisateur et dépannage](docs/MANUEL_UTILISATEUR.md)
- [Architecture technique](docs/ARCHITECTURE.md)
- [Recette et limites des résultats](docs/RECETTE_ETAPE_8.md)
- [Conformité des huit étapes](docs/CONFORMITE_ETAPES_1_8.md)
- [Démonstration et speech](docs/RESTITUTION_FINALE.md)
- [Reprise du dépôt Git](docs/LIVRAISON_GIT.md)

Diagnostic rapide : `python scripts/doctor.py`. Recette technique : `python scripts/final_acceptance.py` (dépendances de développement nécessaires). Les modèles et le `.env` ne sont pas transportés dans l’archive ; conserver ceux de l’ancienne copie.

## Étape 7 — Analyse exploratoire

Ouvrir **Vue d’ensemble** : cinq graphiques Plotly locaux (formats, documents, tailles des passages, mots-clés et matrice thèmes/documents), filtres combinables, fréquences pour 1 000 mots et export JSON. Le tableau de bord fonctionne **sans LLM ni téléchargement du modèle d’embedding** ; les dépendances Python restent nécessaires.

Guide, méthode, lancement et speech : [docs/ETAPE_7_DATAVIZ.md](docs/ETAPE_7_DATAVIZ.md). Rapport réel : [docs/analytics_report.json](docs/analytics_report.json).

## Démarrage rapide

Depuis le dossier `webcognitive`, avec Python **3.11 ou 3.12** :

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/prepare_models.py
python launch.py
```

Ouvrir **http://127.0.0.1:8000**. La base ChromaDB est reconstruite automatiquement au premier lancement et réutilisée lors des suivants. Le serveur écoute uniquement sur la machine locale.

Le téléchargement initial des dépendances et du modèle d’embedding demande Internet. Ensuite, la recherche fonctionne hors ligne ; le corpus n’est transmis à aucun service externe. Sur Linux sans GPU, on peut installer PyTorch CPU avant les autres dépendances :

```bash
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
```

## Activer le chat : choisir un moteur local

### Option A : Ollama

Installer [Ollama](https://ollama.com/download), puis :

```bash
ollama pull qwen2.5:1.5b
```

Lancer Ollama ou `ollama serve` si aucun service n’est déjà actif. Le serveur WebCognitive se connecte à `http://127.0.0.1:11434`. Copier `.env.example` vers `.env` pour changer le modèle ou les paramètres, puis redémarrer l’application. L’interface indique si le modèle local est disponible.

### Option B : llama.cpp / GGUF

Cette option utilise un fichier GGUF directement en Python, sans service Ollama. Elle est aussi utile pour une machine dont la version de macOS ne permet pas l’installation d’Ollama récent.

```bash
python -m pip install -r requirements-llamacpp.txt
python scripts/prepare_gguf.py --size 1.5b --configure
python launch.py
```

Le téléchargement prépare `models/` et renseigne le chemin local dans `.env`. Un compilateur peut être nécessaire pour `llama-cpp-python`. Le dépôt officiel fournit aussi des [roues CPU](https://github.com/abetlen/llama-cpp-python#installation) :

```bash
python -m pip install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu
```

**Mac Intel / macOS ancien :** utiliser Python 3.11 et `requirements-macos-intel.txt` à la place du fichier principal, puis le moteur GGUF. Installer les outils de compilation Xcode si le binding doit être compilé. Ce profil n’a pas été exécuté sur un Mac dans cette validation ; les tests ont été réalisés sous Linux CPU. La version actuelle d’Ollama demande [macOS 14 ou plus](https://docs.ollama.com/macos).

Les poids des LLM ne sont pas inclus dans l’archive : ils sont téléchargés une fois sur ta machine. Le modèle 0.5B sert aux machines très limitées, avec davantage de refus et une qualité plus faible.

## Fonctionnalités

- **Assistant** : question en français, contexte issu du corpus, réponse générée localement et citations contrôlées.
- **Recherche** : mode sémantique ou combinaison dense + BM25, filtre par document et top-3/5/10.
- **Vue d’ensemble** : documents, segments, formats et documents les plus représentés, calculés sur l’index réel.
- **Documents** : filtre de l’inventaire et téléchargement des originaux.
- **Conversation** : historique local dans le navigateur, effacement et export JSON.
- **API** : documentation interactive sur `/docs`, disponible en local.

## API

| Route | Fonction |
|---|---|
| `GET /api/health` | État de l’index et du modèle local |
| `POST /api/index` | Réutiliser l’index, ou reconstruire tout le pipeline avec `{"rebuild":true}` |
| `POST /api/search` | Rechercher des passages, avec filtres |
| `POST /api/chat` | Répondre avec un modèle local et des citations |
| `GET /api/stats` | Statistiques de l’index |
| `GET /api/documents` | Inventaire documentaire |
| `GET /api/documents/{id}/download` | Télécharger un original connu |

Exemple de requête de recherche :

```json
{"question":"Que dit l’AI Act sur la reconnaissance des émotions au travail ?","top_k":5,"mode":"hybrid"}
```

Le chat reçoit `question`, `top_k` et, éventuellement, `source` (nom exact du fichier). Les alias `/health`, `/index`, `/search`, `/chat` et `/stats` sont également disponibles.

## Reproduire le traitement documentaire

```bash
python run_steps_1_3.py
```

Cette commande extrait, nettoie, découpe, vectorise et évalue le corpus. Après téléchargement du modèle, ajouter `--offline`. Les anciennes données vectorielles sont invalidées avant chaque nouveau découpage ; les erreurs d’ingestion bloquent la vectorisation. La base reçoit une génération distincte lorsque les artefacts changent, ce qui évite de mélanger les anciens et nouveaux segments.

## Tests et preuves

```bash
python -m pip install -r requirements-dev.txt
python -m pytest tests -q
python src/verify.py
python scripts/validate_project.py
```

Pour tester aussi le RAG réel : `python scripts/validate_project.py --rag` avec Ollama prêt, ou `--gguf /chemin/vers/modele.gguf`.

Contrôle optionnel dans un navigateur :

```bash
python -m playwright install chromium
python scripts/browser_smoke.py --with-search
```

Les résultats de recette finale figurent dans `docs/recette_finale.json`. Les tests unitaires emploient de petits encodeurs/LLM contrôlés. La recherche et le RAG réels dans `docs/end_to_end_results.json` sont archivés du 12 octobre 2026 ; ils ne constituent pas une nouvelle exécution de la version finale. Voir `docs/RECETTE_ETAPE_8.md`.

## Structure

```text
src/parsing/       extraction et normalisation
src/chunking/      découpage, embeddings et comparaisons
src/backend/       configuration, index, recherche, RAG et API
web/               interface HTML / CSS / JavaScript sans CDN
scripts/           préparation, indexation et validations
tests/            tests automatisés
data/raw/         documents originaux
data/processed/   JSON normalisés
data/chunks.json  segments et localisateurs
data/vectors.npy  embeddings locaux
docs/             cadrage, protocoles et résultats
```

`data/chroma/`, les environnements Python et les poids des modèles sont générés localement et exclus de la distribution. La base persistante est recréée à partir des vecteurs inclus.

## Limites à connaître

Les contrôles imposent des citations copiées d’un passage réel et refusent les références inventées. Ils ne constituent pas une preuve automatique que toutes les paraphrases sont logiquement déduites de leurs citations. Un modèle peut refuser une question dont la réponse est présente ; on peut alors consulter les résultats de recherche. Les PDF scannés nécessitent un OCR et certains documents à colonnes demandent une vérification de l’ordre de lecture.

Aucun service payant, aucune clé API et aucun déploiement externe ne sont requis. Le projet n’inclut pas d’authentification multiutilisateur : conserver le serveur sur `127.0.0.1`.

## Validation des consignes du professeur jusqu’à l’étape 6

Voir `docs/CONFORMITE_ETAPES_1_6.md`. Les consignes des étapes 4, 5 et 6 ont été vérifiées dans les mails de Nasreddine Bouhaï. L’interface de chat utilise des appels HTTP asynchrones et affiche les fichiers sources et les pages disponibles sous les réponses.

Pour relancer automatiquement extraction, découpage, embeddings et persistance depuis l’API : envoyer `{"rebuild":true}` à `POST /api/index` (ou `/index`). Cette opération peut prendre plusieurs minutes sur CPU ; le modèle d’embedding doit déjà être disponible si le mode hors ligne est actif. Sans ce paramètre, l’application réutilise rapidement les vecteurs fournis. Les artefacts sont préparés dans un dossier temporaire avant publication, pour préserver les anciennes données si l’extraction ou le calcul échoue.
