# Manuel utilisateur — WebCognitive

## Installer et lancer

Extraire l’archive dans un nouveau dossier. Ne pas supprimer l’ancienne copie : ses modèles et son `.env` peuvent être réutilisés. Ouvrir le terminal dans le dossier contenant **launch.py**.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/doctor.py
python launch.py
```

Sur **Mac Intel**, installer `requirements-macos-intel.txt` à la place de `requirements.txt`. Python 3.11 ou 3.12 est prévu ; le profil Intel utilise Python 3.11. Ouvrir http://127.0.0.1:8000. Laisser le terminal ouvert ; Ctrl+C arrête le serveur.

Le tableau de bord et les téléchargements utilisent les vecteurs inclus et ne nécessitent pas de modèle génératif.

## Activer la recherche

```bash
python scripts/prepare_models.py
```

Le téléchargement initial nécessite Internet. Il prépare le modèle d’embedding ; les questions sont ensuite encodées localement.

## Activer le chat : choisir un seul moteur

### Option A — llama.cpp (sans Ollama)

```bash
python -m pip install "numpy==1.26.4" "llama-cpp-python>=0.3,<1"
python scripts/prepare_gguf.py --size 1.5b --configure
python launch.py
```

Le script affiche la progression, crée `models/` et écrit `.env`. Si un GGUF existe déjà dans une ancienne copie, renseigner son **chemin absolu réel** dans `.env` :

```env
LLM_PROVIDER=llamacpp
LLAMA_MODEL_PATH=/chemin/absolu/vers/le-modele.gguf
```

Un compilateur peut être nécessaire pour installer le binding. Les poids ne sont pas inclus dans le ZIP.

### Option B — Ollama installé sur la machine

```bash
ollama serve
```

Dans un deuxième terminal :

```bash
ollama pull qwen2.5:1.5b
```

Dans `.env` du projet :

```env
LLM_PROVIDER=ollama
OLLAMA_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen2.5:1.5b
```

Redémarrer `python launch.py`. Si le port est déjà occupé, le service Ollama peut être déjà lancé. Si `ollama` est introuvable, utiliser llama.cpp ou installer une version d’Ollama compatible avec le système.

## Les quatre boutons

- **Assistant** : saisir une question, attendre la réponse, ouvrir les références et vérifier les extraits dans les originaux. « Contexte insuffisant » est un refus de réponse, pas une panne.
- **Recherche** : comparer sémantique/hybride, choisir le nombre de passages et filtrer un document. Le moteur génératif n’est pas nécessaire ; le modèle d’embedding l’est.
- **Vue d’ensemble** : voir les cinq graphiques de l’étape 7. Les filtres format et document se combinent ; un clic sur une barre ou une case sélectionne un document. Exporter les indicateurs en JSON. Les quatre indicateurs supérieurs restent ceux de l’index global.
- **Documents** : filtrer la liste et télécharger les originaux. L’export de conversation contient uniquement l’historique conservé dans ce navigateur.

Le bouton « Actualiser l’index » réutilise les artefacts préparés. Une reconstruction complète exige la route API `POST /api/index` avec `{"rebuild":true}` et le modèle d’embedding disponible.

## Dépannage

| Symptôme | Vérification / action |
|---|---|
| `can't open file launch.py` | Mauvais dossier : `pwd` et `ls launch.py`. Ne pas créer un fichier vide. |
| `command not found: ollama` | Ollama absent ; l’option llama.cpp ne l’utilise pas. |
| `.env` et GGUF absents | Configuration non copiée avec la nouvelle archive ; réutiliser le modèle existant ou lancer `prepare_gguf.py --configure`. |
| `Numpy is not available` / NumPy 2 | Dans la bonne `.venv` : `python -m pip install --force-reinstall "numpy==1.26.4"`, puis redémarrer. |
| HTTP 503 LLM | Exécuter `python scripts/doctor.py` ; vérifier moteur, fichier GGUF/binding ou service et nom de modèle Ollama. |
| Embedding indisponible | Exécuter `python scripts/prepare_models.py`. |
| Graphiques absents | Installer les dépendances, redémarrer et actualiser la page. Vérifier `/api/analytics` et `/assets/plotly.min.js`. |
| Port 8000 occupé | Arrêter l’ancien serveur ou lancer `python launch.py --port 8001`. |

Les comptes et références aident à vérifier le corpus ; ils ne garantissent pas l’exactitude de chaque réponse.
