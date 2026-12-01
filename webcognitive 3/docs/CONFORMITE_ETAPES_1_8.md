# Correspondance avec les huit étapes

| Étape | Réalisation | Vérification / preuve |
|---|---|---|
| 1 — Corpus | 31 documents, quatre formats, dix questions sourcées | manifest, questions_validation.json |
| 2 — Parsing | extraction/normalisation et localisateurs | ingestion_report.json, src/verify.py |
| 3 — Embeddings | 7 524 segments, 384 dimensions | vectorization_report.json, empreintes |
| 4 — Base/API | Chroma persistante, indexation et reconstruction explicite | tests backend/pipeline, recette_finale.json |
| 5 — Recherche/RAG | dense/BM25, moteur local, références/citations contrôlées | résultats réels archivés, recette locale à relancer sur le poste équipé |
| 6 — Interface | chat, sources, recherche, documents | tests API et contrôle navigateur archivé |
| 7 — Dataviz | cinq graphiques Plotly, filtres, export | analytics_report.json et analytics_ui_validation.json |
| 8 — Finalisation | recette, manuels Markdown, restitution, Git local | recette_finale.json, documents finaux, REPOSITORY.bundle |

Les tests à composants contrôlés, les exécutions réelles archivées et les actions non exécutées sur Mac sont distingués dans RECETTE_ETAPE_8.md. Le dépôt distant n’a pas été modifié.
