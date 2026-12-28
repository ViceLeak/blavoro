# Compilation

## Avec GitHub (conseillé)

`Blavoro.ps1`, choix **3**, puis **6**. Compte environ 25 minutes. Rien n'est publié : les fichiers arrivent dans `travail\sortie`.

GitHub fabrique l'interface sous Linux, puis l'application sous Windows, comme Fluxer. L'application est démarrée pour de vrai avant de créer l'installateur.

## Sur ton PC (expérimental)

```powershell
.\scripts\02-Installation-Dependances.ps1 -Local
.\scripts\04-Compilation-Blavoro.ps1 -Local
.\scripts\07-Creation-Installateur.ps1 -Local
```

Il faut environ 40 Go libres. Fluxer ne fabrique pas son interface sous Windows : cette voie n'a pas encore été essayée.

## Référence originale

`scripts\03-Compilation-Originale.ps1` lance les vérifications officielles de Fluxer sur deux codes : l'original et BLAVORO. Une erreur présente des deux côtés vient de Fluxer. Une erreur seulement côté BLAVORO est une régression.

## Branches

| Branche | Où | Contenu |
| --- | --- | --- |
| `upstream/original` | `travail\original` | Fluxer, jamais modifié |
| `blavoro/develop` | `travail\blavoro` | Fluxer + BLAVORO |
| `main` | dépôt BLAVORO | Recette stable, utilisée pour publier |
| `blavoro/develop` | dépôt BLAVORO | Recette en cours d'essai |

Toutes les différences avec Fluxer :

```powershell
git -C .\travail\blavoro diff upstream/original blavoro/develop
```
## Signature Android

Sans clé, l'APK est signé avec une clé de test connue de tous : il sert **uniquement à tes essais**. Avant de le diffuser, crée ta clé (Java est nécessaire) :

```
keytool -genkeypair -v -keystore blavoro.jks -alias blavoro -keyalg RSA -keysize 4096 -validity 10000
```

Dans les réglages du dépôt GitHub (**Settings > Secrets and variables > Actions**), ajoute :

- `ANDROID_CLE_BASE64` : le contenu de `blavoro.jks` en base64 ;
- `ANDROID_CLE_MOT_DE_PASSE` : son mot de passe.

Garde une copie de `blavoro.jks` et ne la mets jamais dans le dépôt : sans elle, plus aucune mise à jour possible. Passer de la clé de test à la tienne oblige à désinstaller l'appli une fois.

