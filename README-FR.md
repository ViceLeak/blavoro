# BLAVORO : présentation

Ce dépôt ne contient pas une copie figée de Fluxer. Il contient la **recette** qui prend le vrai code de Fluxer, à une version précise, et en fait BLAVORO. Toutes les fonctionnalités de Fluxer restent donc en place, et ses futures corrections se récupèrent facilement.

## Démarrer sur Windows

Place ce dossier dans `D:\Blavoro`, ouvre PowerShell et colle :

```powershell
cd D:\Blavoro
Get-ChildItem -Recurse -Filter *.ps1 | Unblock-File
powershell -NoProfile -ExecutionPolicy RemoteSigned -File .\Blavoro.ps1
```

Première fois : choix **2** (outils), `gh auth login`, puis **1** (préparer le code). Ensuite **3** compile et **6** récupère l'installateur.

## Contenu

| Élément | Rôle |
| --- | --- |
| `blavoro.config.json` | Nom, serveur, couleurs, langue, version de Fluxer utilisée |
| `Blavoro.ps1`, `scripts/` | Menu et scripts PowerShell |
| `outils/` | La recette : modifications appliquées au code de Fluxer |
| `ajouts/` | Fichiers écrits pour BLAVORO, copiés tels quels |
| `logo/` | Logo et icônes |
| `tests/` | Tests du module de mise à jour |
| `serveur-ovh/` | Installation du serveur sur un VPS |
| `.github/workflows/` | Fabrication et vérification sur GitHub |

## Documentation

[Installer sur Windows](docs/INSTALLATION-WINDOWS.md) · [Serveur OVH](docs/INSTALLATION-OVH.md) · [Compiler](docs/COMPILATION.md) · [Configurer](docs/CONFIGURATION.md) · [Mises à jour](docs/MISES-A-JOUR.md) · [Sauvegarder](docs/SAUVEGARDE.md) · [Restaurer](docs/RESTAURATION.md) · [Dépannage](docs/DEPANNAGE.md) · [Audit de Fluxer](docs/AUDIT-FLUXER.md) · [Tests](docs/RAPPORT-TESTS.md) · [Changements](docs/CHANGELOG.md) · [Licences](docs/LICENCES.md)
