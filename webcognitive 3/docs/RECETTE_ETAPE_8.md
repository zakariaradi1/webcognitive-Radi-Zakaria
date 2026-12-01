# Recette et état de livraison — étape 8

## Preuves à distinguer

| Preuve | Portée |
|---|---|
| `recette_finale.json` | Recette exécutée sur la version finale sous Linux : tests logiciels, intégrité, indexation API, réouverture de l’index, routes et cohérence dataviz |
| `analytics_ui_validation.json` | Test navigateur du 2 novembre : cinq graphiques, filtres, export, mobile, absence de requêtes externes |
| `end_to_end_results.json` | Recherche réelle sur les dix questions et quatre essais RAG archivés du 12 octobre |
| `questions_validation.json` | Questions, extraits attendus et sources de référence |

Aucune nouvelle exécution de LLM ni de modèle d’embedding n’est revendiquée pour la recette finale. La reconstruction de corpus via API est couverte par un test d’intégration avec encodeur contrôlé ; elle n’a pas été relancée sur tout le corpus dans cette recette. Aucun test sur Mac n’est revendiqué.

## Mesures archivées

- Source exacte attendue dans le top-3 : sémantique **3/10**, hybride **4/10**.
- Ce rappel documentaire n’est pas une précision des réponses. Une autre source pertinente peut être comptée comme échec.
- Quatre exemples RAG : deux réponses sourcées (AI Act, Picard) et deux refus (prix actuel absent du corpus, code PIN).
- Ces exemples ne permettent pas de calculer une précision générale. Une citation copiée ne prouve pas automatiquement la validité logique d’une paraphrase.

## Relancer la recette technique

```bash
python -m pip install -r requirements-dev.txt
python scripts/final_acceptance.py
```

## Recette réelle sur la machine équipée des modèles

```bash
python scripts/doctor.py
python scripts/validate_project.py --rag --output docs/recette_locale.json
```

Pour imposer un GGUF :

```bash
python scripts/validate_project.py --gguf "/chemin/absolu/modele.gguf" --output docs/recette_locale.json
```

Cette commande évalue les deux recherches sur les dix questions, puis génère des réponses aux dix questions et aux deux contrôles négatifs. Elle conserve les questions, sources attendues, réponses attendues, réponses obtenues et citations. Le champ `human_correctness` est laissé à `null` : il faut réellement vérifier le sens de la réponse pour le renseigner. Les résultats archivés ne sont plus écrasés.

Pour chaque cas, vérifier : contenu correct/complet, source pertinente, citation exacte, page correcte lorsqu’elle existe, refus justifié ou injustifié. Calculer ensuite séparément la proportion de bonnes réponses et celle des sources pertinentes ; conserver les refus dans le dénominateur choisi et l’expliciter.

## État final

Le code et les documents des huit étapes sont assemblés. La génération réelle sur le poste de présentation et la publication du dépôt distant restent des actions propres à ce poste. Le fichier `LIVRAISON_GIT.md` explique comment reprendre l’engagement local sans prétendre qu’un push distant a déjà été effectué.
