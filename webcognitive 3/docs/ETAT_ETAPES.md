# État de la livraison — 9 novembre 2026

Les huit étapes sont assemblées dans cette archive : corpus, parsing, embeddings, index/API, recherche/RAG, interface, dataviz et documentation finale.

La recette technique finale exécutée sous Linux passe **27 tests** et contrôle l’intégrité des 31 documents, 7 524 segments et vecteurs de 384 dimensions, l’indexation API, la réouverture de l’index et la cohérence des graphiques.

Les preuves de recherche et de RAG réels datent du **12 octobre** ; les contrôles navigateur détaillés de la dataviz datent du **2 novembre**. Aucun nouvel essai LLM ni test sur Mac n’est déclaré dans la recette du 9 novembre. Voir `RECETTE_ETAPE_8.md` pour les limites et les commandes de vérification locale.

Le modèle, le binding compatible et la configuration doivent être présents sur le poste pour le chat. `scripts/doctor.py` aide à contrôler la copie utilisée. Le tableau de bord fonctionne sans LLM.

Le code et la documentation sont engagés dans une archive Git locale `REPOSITORY.bundle`. Aucun push sur un dépôt distant n’a été effectué. La procédure est décrite dans `LIVRAISON_GIT.md`.
