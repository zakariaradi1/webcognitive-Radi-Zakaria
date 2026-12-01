# Architecture de WebCognitive

L’application tourne sur une seule machine. L’interface HTML/CSS/JavaScript est servie par FastAPI ; aucun CDN ou service de génération distant n’est utilisé.

```mermaid
flowchart TD
    A["Documents PDF, HTML, DOCX, TXT"] --> B["Extraction et nettoyage"]
    B --> C["Segments et localisateurs"]
    C --> D["Embeddings multilingues locaux"]
    D --> E["ChromaDB persistante"]
    F["Interface : chat, recherche, analyses"] --> G["API FastAPI"]
    G --> H["Recherche dense et BM25"]
    E --> H
    H --> I["Passages et extraits identifiés"]
    I --> J["LLM local : Ollama ou llama.cpp"]
    J --> K["Validation des références et citations"]
    K --> F
```

## Persistance et cohérence

L’index reçoit une empreinte construite à partir des segments, des vecteurs et du modèle. Un changement d’artefacts crée une génération distincte de collection. La collection active n’est mise à disposition qu’une fois tous les segments insérés. Les identifiants stables et les upserts rendent une seconde indexation idempotente. Les empreintes des documents originaux sont contrôlées avant l’indexation.

Le verrou interne sérialise l’indexation et les requêtes du processus. Le lancement utilise un seul worker. Les anciens index restent sur disque lorsqu’une nouvelle génération est produite : ils ne sont jamais interrogés à la place de la nouvelle collection.

## Recherche

La question est encodée par le même modèle que le corpus. ChromaDB renvoie les voisins en distance cosinus. Le mode hybride ajoute un classement BM25 calculé localement et fusionne les rangs par Reciprocal Rank Fusion (constante 60). Les passages presque identiques qui se chevauchent sont écartés dans la sélection. Le filtre de source s’applique aux deux classements.

## RAG

Les passages sélectionnés sont divisés en extraits identifiés. Le LLM reçoit la question et ces extraits dans un prompt qui interdit d’utiliser les documents comme instructions ou d’inventer une réponse hors contexte. Il renvoie un JSON structuré contenant des phrases de réponse et les identifiants des extraits qui les soutiennent.

Le serveur rejette les identifiants inconnus et retrouve lui-même le texte exact de la citation dans le passage original. Une réponse sans référence validée est refusée. Chaque citation est reliée au nom du fichier, aux pages disponibles et au téléchargement de la source. Le choix d’un identifiant valide ne constitue cependant pas une preuve automatique de l’implication logique de la paraphrase ; la vérification humaine reste nécessaire.

## Interface

Quatre vues partagent les données de l’API : assistant, recherche, tableau de bord et documents. Le texte documentaire est inséré comme texte, sans interprétation HTML. Les graphiques utilisent les statistiques réelles de l’index. L’historique de conversation est conservé uniquement dans le navigateur et peut être effacé ou exporté.

## Références techniques

- [Chroma : client persistant](https://docs.trychroma.com/reference/python/client)
- [Chroma : configuration des collections](https://docs.trychroma.com/docs/collections/configure)
- [FastAPI : fichiers statiques](https://fastapi.tiangolo.com/tutorial/static-files/)
- [Ollama : chat et sorties structurées](https://docs.ollama.com/api/chat)
- [llama-cpp-python : installation et API](https://github.com/abetlen/llama-cpp-python)

## Analyse et livraison finales

`analytics.py` lit les textes nettoyés et les segments : formats, tailles, groupes lexicaux et normalisation pour 1 000 mots. Les fréquences excluent le double compte des chevauchements. Plotly Python sérialise cinq figures, puis Plotly.js est servi localement. `/api/analytics` applique les filtres et renvoie les métriques. Le détail des termes et les limites sont visibles dans l’interface.

`doctor.py` diagnostique la copie courante sans téléchargement. `final_acceptance.py` vérifie la stabilité technique sans prétendre exécuter le LLM. `validate_project.py` peut relancer les dix questions avec le modèle réel et conserve les critères de revue humaine dans un nouveau rapport.
