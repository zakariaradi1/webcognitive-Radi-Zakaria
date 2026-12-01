# Étape 7 — Dataviz et analyse exploratoire

## Résultat

Le menu **Vue d’ensemble** contient désormais cinq graphiques Plotly interactifs, calculés à partir du corpus réel :

1. Répartition des documents par format.
2. Nombre de passages par document, limité aux dix plus représentés.
3. Distribution des tailles des segments, en caractères.
4. Fréquences de huit groupes de mots-clés liés à l’IA et aux émotions.
5. Matrice thèmes × documents, limitée aux douze documents ayant le plus d’occurrences des mots-clés retenus.

Les filtres **format** et **document** se combinent. Le bouton Réinitialiser restaure la vue globale. Un clic sur une barre de document ou sur une case de la matrice sélectionne ce document. Les infobulles donnent les valeurs exactes. L’export JSON contient les indicateurs correspondant aux filtres courants et leurs définitions. Les originaux restent téléchargeables.

Les quatre indicateurs en haut de page décrivent toujours l’index global ; le résumé sous les filtres et les graphiques décrivent la sélection.

## Démarrage

Cette version inclut `launch.py`, `scripts/prepare_gguf.py` et tous les fichiers nécessaires aux étapes précédentes. Extraire l’archive dans un nouveau dossier pour éviter de mélanger deux versions du projet.

```bash
cd /chemin/vers/webcognitive
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python launch.py
```

Sur Mac Intel, remplacer la commande d’installation par :

```bash
python -m pip install -r requirements-macos-intel.txt
```

Ouvrir **http://127.0.0.1:8000/#dashboard**. L’index est préparé à partir des vecteurs fournis. **Le tableau de bord n’utilise ni Ollama, ni llama.cpp, ni le modèle d’embedding.** Le chat et la recherche gardent leurs propres besoins, décrits dans le README. Les dépendances doivent être installées une première fois ; aucun CDN n’est appelé pour afficher les graphiques.

Pour actualiser un environnement existant contenant déjà cette version du code :

```bash
python -m pip install -r requirements.txt
python launch.py
```

## Architecture

| Fichier / route | Responsabilité |
|---|---|
| `src/backend/analytics.py` | Comptes, histogramme, normalisation et figures Plotly Python |
| `CorpusService.analytics()` | État de l’index, validation de la source et application des filtres |
| `GET /api/analytics` | Indicateurs et figures JSON ; paramètres `source`, `format`, `normalized` |
| `GET /assets/plotly.min.js` | Bibliothèque JavaScript servie depuis le package Python installé, en local |
| `web/analytics.js` | Filtres asynchrones, affichage, interactions et export |
| `scripts/analyze_corpus.py` | Rapport reproductible hors API, sans chargement d’un LLM |

Exemples :

```bash
python scripts/analyze_corpus.py
python scripts/analyze_corpus.py --format pdf --output docs/analytics_pdf.json
curl 'http://127.0.0.1:8000/api/analytics?format=txt&normalized=true'
```

## Méthode et limites

- Les fréquences utilisent **le texte nettoyé complet**, sans additionner les segments chevauchants. Si le JSON nettoyé manque, les segments sont fusionnés par leurs offsets ; les documents concernés sont signalés dans `methodology.fallback_documents`.
- Les accents, la casse et la ponctuation sont normalisés. Les mots/expressions entiers sont recherchés avec des variantes françaises et anglaises explicitement listées. Une occurrence d’une variante compte une fois dans son groupe.
- La mesure normalisée vaut `occurrences × 1000 / nombre de mots`. Les mots sont ici les unités séparées par les espaces après normalisation ; cette définition n’est pas celle du tokenizer du modèle.
- L’histogramme compte chaque segment indexé une fois. Ses intervalles sont disjoints : borne inférieure incluse, borne supérieure exclue.
- Les fréquences sont **lexicales**, pas un classement sémantique ni une mesure d’opinion. La longueur d’un document et les reprises de sources influencent les comptes. Le corpus ne constitue pas un échantillon représentatif.
- Les erreurs de parsing et les pages sans texte extrait peuvent réduire la couverture. Les limites restent visibles dans l’interface.
- Les figures sont calculées localement par Plotly Python. Le navigateur charge Plotly.js depuis la même API ; les scripts externes restent interdits par la CSP. Les styles en ligne sont autorisés pour le rendu Plotly.

## Résultats mesurés

Le rapport `analytics_report.json` décrit les **31 documents**, **7 524 segments**, **2 485 065 caractères nettoyés** et **355 975 mots selon la définition ci-dessus**. Ce total est une mesure des textes extraits, sans prétendre mesurer tous les mots des documents originaux.

Les rapports de validation de l’étape 7 sont séparés des anciens tests RAG du 12 octobre. Aucun nouveau test de génération LLM ni test sur Mac n’est revendiqué.

## Vérifications reproductibles

```bash
python -m pip install -r requirements-dev.txt
python -m pytest tests -q
python src/verify.py
python -m playwright install chromium
python scripts/validate_analytics_ui.py
```

Les tests couvrent notamment les chevauchements, les variantes accentuées, les filtres croisés sans résultat, les fréquences normalisées, le contrat API, les cinq graphiques, le filtrage par clic, l’export, l’absence de requêtes externes et l’affichage mobile.

## Speech court (35–40 secondes)

« À l’étape sept, j’ai ajouté une vue analytique complémentaire au chat. Elle présente les formats du corpus, les documents les plus représentés, la taille des passages et les fréquences des thèmes liés à l’IA et aux émotions. Les graphiques Plotly sont interactifs : je peux filtrer par format ou par document et exporter les résultats. Pour éviter les doubles comptes, les mots-clés sont comptés dans les textes nettoyés, sans répéter les chevauchements. Les graphiques fonctionnent localement, même lorsque le modèle de génération n’est pas lancé. »
