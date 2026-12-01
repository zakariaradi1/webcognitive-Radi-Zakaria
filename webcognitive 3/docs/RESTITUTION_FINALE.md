# Restitution finale — parcours de 5 à 6 minutes

## Démonstration

1. **Corpus et parsing — 45 s.** Ouvrir Documents, montrer les quatre formats et télécharger un original. « J’ai réuni 31 documents sur l’IA et les émotions, puis normalisé les textes et conservé les métadonnées. »
2. **Segments et index — 40 s.** Montrer Vue d’ensemble. « Les textes sont découpés avec une cible de 500 caractères et un chevauchement de 100 ; les 7 524 passages sont représentés par 384 dimensions et persistés dans ChromaDB. »
3. **Recherche — 50 s.** Poser une question sur l’AI Act en modes sémantique et hybride. « Je compare une recherche par le sens et une combinaison avec BM25. Les résultats restent reliés aux fichiers et aux pages disponibles. »
4. **RAG — 60 s.** Poser « Qui a publié Affective Computing en 1997 ? », ouvrir une source, puis demander le prix actuel de Replika Pro. « Le modèle local reçoit les extraits. Le serveur contrôle leurs identifiants et associe des citations exactes. Il doit refuser si le corpus ne suffit pas. » Vérifier le moteur local avant cette démonstration ; ne pas présenter un résultat archivé comme un nouvel essai.
5. **Dataviz — 60 s.** Filtrer PDF puis un document, passer en fréquences pour 1 000 mots et exporter. « Les cinq graphiques décrivent les formats, les passages et les termes de la thématique, sans recompter les chevauchements. »
6. **Étape 8 — 40 s.** Ouvrir le rapport de recette et la documentation. « J’ai consolidé le livrable avec une recette reproductible, un README, un manuel utilisateur, une architecture technique et un état Git final. Je distingue les tests automatisés des mesures de qualité du RAG. »

## Questions possibles

- **Pourquoi hybride ?** Pour compléter la similarité des embeddings par des noms ou termes précis ; le gain mesuré sur les dix questions archivées reste modeste.
- **ChromaDB remplace-t-il Ollama ?** Non : ChromaDB stocke/retrouve les passages ; Ollama ou llama.cpp exécute le LLM.
- **100 % de bonnes réponses ?** Non. Les tests logiciels réussis ne mesurent pas la justesse générale des réponses.
- **Pourquoi un refus ?** Un passage peut manquer, être mal extrait ou mal retrouvé ; le modèle peut aussi refuser malgré une source présente.
- **Projet entièrement local ?** Oui après installation et téléchargements initiaux ; ni recherche ni génération ne passent par une API cloud. Le serveur écoute sur la boucle locale.

## Conclusion orale — 20 s

« Le projet relie une chaîne documentaire complète à une interface de recherche, un assistant local et un tableau de bord. L’étape finale apporte une procédure d’installation claire et des preuves de validation. L’amélioration principale reste la qualité de récupération des sources et l’évaluation humaine des réponses sur davantage de questions. »
