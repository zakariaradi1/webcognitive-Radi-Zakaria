# WebCognitive - conformité aux consignes des étapes 1 à 6

Vérification du 19 octobre 2026 à partir des mails de Nasreddine Bouhaï (Université Paris 8) et de la version du projet livrée le 12 octobre. Les fonctionnalités déjà présentes ont été conservées ; la route de reconstruction complète a été ajoutée après lecture de la fiche de l’étape 4.

| Étape | Attendu | Réalisation et preuve |
|---|---|---|
| 1. Cadrage et corpus | Thème unifié, documents variés, questions de validation, versioning | 31 documents sur l’IA et les émotions ; `CADRAGE.md`, inventaire, questions sourcées, dépôt Git |
| 2. Parsing | Extraction PDF/HTML/DOCX/TXT, nettoyage et métadonnées | JSON normalisés dans `data/processed/`, texte brut et propre, empreintes et pages ; rapport d’ingestion sans échec de fichier |
| 3. Chunking et embeddings | Chevauchement, modèle local, comparaison des tailles | 7 524 segments, 500/100 caractères, 384 dimensions ; comparaisons structurelles et rappel documentaire documentés |
| 4. Base et API | Stockage vecteurs/textes/métadonnées ; route automatisant le pipeline | ChromaDB persistante ; `/api/index` et `/index` ; `{"rebuild":true}` relance extraction, chunking, embeddings puis persistance |
| 5. Recherche et RAG | Top-K, similarité, prompt contextuel et LLM local | Recherche sémantique et hybride ; Ollama ou llama.cpp ; citations contrôlées et refus sans contexte suffisant |
| 6. Front-end | Zone de dialogue, champ de saisie, appels HTTP asynchrones, sources et pages sous les réponses | `web/index.html`, `web/app.js`, `fetch` asynchrone, état d’attente, historique, sources dépliables avec fichier, pages disponibles, extrait et téléchargement |

## Ce qui a été ajouté dans cette mise à jour

La version précédente savait créer/réutiliser la base depuis des vecteurs existants, mais la route HTTP ne relançait pas tout le pipeline documentaire. Elle accepte maintenant un paramètre explicite de reconstruction complète. La préparation se fait dans un dossier temporaire ; si le parsing ou les embeddings échouent, les artefacts précédents sont conservés. Le verrou de service empêche une recherche pendant la publication de la nouvelle génération.

Les tests supplémentaires couvrent la publication de nouveaux artefacts, l’échec de reconstruction, le déclenchement explicite depuis l’API et la conservation du fichier, du numéro de page et de la citation dans la réponse du chat.

## Vérifications et limites

- **23 tests automatisés réussis** dans cette mise à jour et contrôles d’intégrité des artefacts réels réussis.
- L’orchestration de reconstruction est testée avec le vrai parsing d’un petit corpus et un encodeur de test contrôlé. Le recalcul complet des 7 524 embeddings n’a pas été relancé dans cette vérification rapide.
- Le chat et le navigateur avaient été testés avec un vrai modèle local dans la livraison précédente ; leurs comptes rendus figurent dans `end_to_end_results.json` et `ui_validation.json`. Cette mise à jour ne revendique pas une nouvelle exécution du LLM ou du navigateur.
- Le formulaire dialogue de façon asynchrone ; les réponses sont affichées à la fin de la génération, sans diffusion token par token.
- Les pages apparaissent pour les sources PDF qui en disposent. Les fichiers HTML, DOCX et TXT ne reçoivent aucun numéro de page inventé.
- La présence d’une citation est contrôlée ; l’exactitude logique de toutes les paraphrases reste à vérifier humainement. Les mesures de rappel antérieures restent inchangées et ne sont pas une précision générale du système.

## Sources des consignes

- [Étape 4 - Base de données vectorielle et API d’indexation](https://mail.google.com/mail/u/?authuser=zakariaradiprof%40gmail.com#all/1a10604434a52759), 4 octobre 2026.
- [Étape 5 - Recherche sémantique et RAG local](https://mail.google.com/mail/u/?authuser=zakariaradiprof%40gmail.com#all/1a10606b1a419193), 4 octobre 2026.
- [Étape 6 - Développement du front-end](https://mail.google.com/mail/u/?authuser=zakariaradiprof%40gmail.com#all/1a12faf09de3eb06), 12 octobre 2026.

Le contenu pédagogique pertinent des trois mails est conservé dans les fichiers `CONSIGNE_ETAPE_4.txt`, `CONSIGNE_ETAPE_5.txt` et `CONSIGNE_ETAPE_6.txt`, sans les en-têtes ni les listes de destinataires.

## Présentation orale de l’étape 6

« J’ai construit une interface web autour d’une zone de dialogue. Le navigateur envoie la question à l’API de manière asynchrone et reste utilisable pendant le traitement. Le back-end recherche les passages du corpus puis les transmet au modèle local. Sous la réponse, j’affiche les fichiers utilisés, les pages lorsqu’elles existent et les extraits exacts pour permettre de vérifier l’information. »
