# WebCognitive — Cadrage et stratégie d’ingestion

**Thème :** intelligence artificielle et émotions : reconnaissance, simulation et enjeux éthiques des agents conversationnels.

**Question centrale :** comment les systèmes IA traitent-ils ou simulent-ils les émotions, et quelles limites scientifiques, éthiques et réglementaires encadrent ces usages ?

Le périmètre réunit informatique affective, compagnons virtuels et encadrement européen. Le moteur devra rechercher des passages du corpus et restituer leurs sources. Les étapes actuelles sont limitées à la collecte, au parsing et à la vectorisation ; API, base vectorielle et RAG viennent ensuite.

## Corpus

Les sources originales et fiches personnelles restent séparément identifiables par leur nom, leur format et leur empreinte SHA-256 dans les JSON produits. Les fiches et notes sont des documents secondaires : elles ne constituent pas autant de sources indépendantes. Un lien `.webloc` n’est pas un document téléchargé. Le brouillon de questions a été déplacé dans `docs/` pour ne pas polluer le corpus.

Le corpus fourni comporte 24 documents exploitables. Sept publications scientifiques complètes ont été ajoutées : le corpus atteint 31 documents, conformément à la cible de 30 à 50. Leurs liens sont consignés dans `added_sources.json`. Ces prépublications portent sur les modèles affectifs, les expressions faciales, le multimodal, les effets psychosociaux et les relations avec les compagnons IA. Elles ne sont pas assimilées à des textes réglementaires ni à un consensus scientifique. Le corpus est désormais français/anglais, ce qui motive le modèle multilingue.

## Extraction et contrôle

- PDF : texte par page ; suppression conservatrice des marges récurrentes et numéros de page en marge. Les PDF image nécessitent un OCR externe, explicitement signalé si aucun texte n’est extrait.
- HTML : priorité au contenu `article`/`main`, retrait des menus et scripts ; titre et URL canonique lorsqu’ils existent.
- Word : paragraphes et tableaux.
- TXT : UTF-8, repli CP1252 ; NFC, correction des caractères et des césures.

Les PDF à plusieurs colonnes peuvent conserver un ordre de lecture imparfait avec `pdfplumber` : la localisation par page permet de revenir au document original. Aucun OCR ni analyse avancée de mise en page n’est annoncé.

Chaque document normalisé conserve texte brut, texte propre, date de modification du fichier (pas une date de publication), format, empreinte, unités et offsets. Un rapport d’ingestion compte les échecs et les unités vides. Les questions de validation donnent des extraits vérifiables. Un audit textuel automatisé a été effectué, complété par une inspection visuelle des couvertures des 12 PDF et des pages 48 et 51 du règlement européen. Cette inspection confirme les identités des publications et les passages légaux cités. L’audit a complété le code préexistant ; il ne constitue pas la preuve d’une ouverture manuelle de chaque fichier avant les premiers développements.
