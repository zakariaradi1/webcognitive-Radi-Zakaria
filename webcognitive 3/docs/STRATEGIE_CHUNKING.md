# Stratégie de chunking et vectorisation locale

Le corpus est majoritairement français, complété par des publications anglaises. Le modèle `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` fournit des représentations multilingues de 384 dimensions et s’exécute localement sur CPU. Les poids sont téléchargés une seule fois ; `--offline` impose ensuite leur disponibilité locale.

Le réglage principal est **500 caractères / 100 de chevauchement**. Le découpage préfère une frontière de phrase ou de mot dans la seconde moitié du segment, avec progression obligatoire. Les offsets exacts dans le texte normalisé et les pages traversées sont conservés. Les limites sont validées avant découpage pour éviter les boucles infinies.

Le nombre de tokens est contrôlé pour chaque segment avant encodage. Le plafond d’encodage est porté à la capacité native du Transformer, avec un maximum de 512 tokens ; aucune troncature silencieuse n’est acceptée. Les embeddings sont normalisés et sauvegardés en float32. Chaque ligne de la matrice correspond à la ligne de même rang dans `chunks.json`.

La comparaison à 300/60, 500/100 et 800/160 comporte deux volets : statistiques sur le corpus complet et rappel documentaire top-3 sur un même sous-corpus contrôlé. Celui-ci contient le début de chaque document et des fenêtres autour des preuves, identiques entre configurations. Ce protocole montre un effet du découpage sur la recherche, mais ne constitue pas un test indépendant de généralisation. Le rappel exige la source précise prévue par la question : une réponse équivalente dans une fiche dérivée peut donc être comptée comme un échec.

Le test sur l’index complet est distinct. Ces mesures portent sur la récupération de sources ; elles ne certifient pas l’exactitude d’une future réponse de LLM. Aucun LLM ni RAG n’intervient à l’étape 3.
