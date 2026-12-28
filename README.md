# BLAVORO

Ce dépôt fabrique les applications **BLAVORO** pour Windows et Android à partir du code source de [Fluxer](https://github.com/fluxerapp/fluxer). Toutes les fonctionnalités restent celles de Fluxer : seuls le nom, le logo, les identifiants et l'adresse du serveur changent.

BLAVORO est un projet indépendant, basé sur Fluxer. Il n'est ni édité ni approuvé par Fluxer Platform AB.

## Fabriquer les applications

1. Crée un dépôt **public** sur GitHub et mets-y tout le contenu de ce dossier, y compris le dossier `.github`.
2. Ouvre l'onglet **Actions**, puis **Compiler BLAVORO**, puis **Run workflow**.
3. Quand c'est terminé, l'installateur Windows est dans **Releases**. L'APK d'essai se télécharge en bas de la page de l'exécution, sous `appli-android`.

## Navigateur

Rien à compiler. Dans le panneau d'administration de ton serveur, page d'apparence de l'instance, mets le nom `BLAVORO` et ton logo.

## Changer de nom de domaine

Change `domaine` dans `blavoro.config.json`, puis relance la compilation. Les applications déjà installées gardent l'ancienne adresse : garde l'ancien domaine actif jusqu'à ce que tout le monde ait mis à jour.
Ne change pas `id_android`, `id_windows` ni `clsid_windows` : ce sont les identités de l'appli, et la nouvelle version ne remplacerait plus l'ancienne.

## Mettre ton logo

- `logo/icone.png` (à ajouter) : icône complète, carrée, 1024 × 1024.
- `logo/symbole.svg` : symbole seul, `viewBox="0 0 512 512"`, un seul `<path>`. Il s'affiche en une couleur.
- `logo/texte.svg` : le nom, un seul `<path>`.

## Suivre une nouvelle version de Fluxer

Remplace `fluxer_pc` et `fluxer_mobile` par les identifiants de commit des nouvelles versions stables. Si Fluxer a modifié un endroit que les scripts changent, la compilation s'arrête et indique le fichier concerné.

## Signature Android

Sans clé, l'APK est signé avec une clé de test connue de tous : il sert **uniquement à tes essais**. Avant de le diffuser, crée ta clé (Java est nécessaire) :

```
keytool -genkeypair -v -keystore blavoro.jks -alias blavoro -keyalg RSA -keysize 4096 -validity 10000
```

Dans les réglages du dépôt GitHub (**Settings > Secrets and variables > Actions**), ajoute :

- `ANDROID_CLE_BASE64` : le contenu de `blavoro.jks` en base64 ;
- `ANDROID_CLE_MOT_DE_PASSE` : son mot de passe.

Garde une copie de `blavoro.jks` et ne la mets jamais dans le dépôt : sans elle, plus aucune mise à jour possible. Passer de la clé de test à la tienne oblige à désinstaller l'appli une fois.

## Limites connues

- **Windows** : l'installateur n'est pas signé, donc Windows affiche un avertissement au premier lancement. Les mises à jour automatiques de Fluxer sont coupées, sinon elles remplaceraient BLAVORO. Pour mettre à jour, on relance un nouvel installateur.
- **Notifications Android** : appli fermée, il faut une appli UnifiedPush comme ntfy, car le relais Google de Fluxer est réservé à l'appli officielle.
- **Clés d'accès (passkeys) sur Android** : le serveur Fluxer n'autorise que l'appli officielle. Connecte-toi avec ton mot de passe.
- Les liens internes `fluxer://` sont conservés, car le serveur les utilise. Si Fluxer et BLAVORO sont installés ensemble, l'un peut s'ouvrir à la place de l'autre.
- Quelques textes parlent encore de Fluxer là où il s'agit vraiment de l'entreprise ou du logiciel serveur.

## Licence

Code sous [AGPL-3.0](LICENSE), comme Fluxer. Copyright © Fluxer Platform AB et contributeurs pour le code d'origine. Modifications BLAVORO : décembre 2026. Les fichiers `blavoro-source-*.tar.gz` produits à chaque compilation contiennent le code source modifié : rends-les accessibles à tes utilisateurs avec l'application.

Lettres du logo de départ : police Poppins (SIL Open Font License).
