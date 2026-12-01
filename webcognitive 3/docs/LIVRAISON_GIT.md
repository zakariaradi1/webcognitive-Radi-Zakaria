# Livraison Git

Un engagement local final du code et de la documentation est fourni dans `REPOSITORY.bundle`, à la racine. Le nom d’auteur technique du snapshot est WebCognitive Project ; il ne remplace pas l’identité de l’étudiant. Aucun dépôt GitHub/GitLab distant n’a été modifié.

## Reprendre le dépôt

Depuis le dossier extrait contenant le bundle :

```bash
git clone REPOSITORY.bundle ../webcognitive-git
cp -R data ../webcognitive-git/data
cd ../webcognitive-git
git log -1 --oneline
```

Le bundle contient le code et la documentation ; le corpus et les vecteurs sont fournis séparément dans le dossier `data` de l’archive pour éviter de les dupliquer. Les modèles et le `.env` ne sont pas inclus.

## Relier votre dépôt distant

Après avoir remplacé l’URL ci-dessous par celle de votre propre dépôt :

```bash
git remote add origin URL_DE_VOTRE_DEPOT
git push -u origin main
```

Ne pas utiliser de push forcé si le dépôt possède déjà un historique : intégrer les changements dans votre copie habituelle ou utiliser un nouveau dépôt. Ne pas versionner `.env`, les modèles ni les environnements virtuels. Les droits de diffusion des documents originaux doivent être respectés lors d’un dépôt public.
