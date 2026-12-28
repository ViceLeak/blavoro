# Configuration

## Application : `blavoro.config.json`

| Réglage | Rôle |
| --- | --- |
| `nom`, `editeur` | Nom affiché et éditeur |
| `domaine` | Serveur proposé par défaut. L'utilisateur peut en choisir un autre à la connexion |
| `depot` | Dépôt GitHub où l'application cherche ses mises à jour |
| `phase` | `Alpha`, `Beta` ou vide. S'affiche devant le numéro |
| `serie_version` | Début du numéro, par exemple `1.0`. Le dernier chiffre augmente seul à chaque publication |
| `langue` | Langue au premier lancement. Vide : celle de Windows |
| `couleur` | Fond rond du logo |
| `palette` | Couleurs de l'interface sombre |
| `fluxer_pc`, `fluxer_mobile` | Version exacte du code de Fluxer |
| `cle_publique_maj` | Active la signature des mises à jour. Se remplit avec `12-Preparation-Release.ps1 -CreerCle` |

**Ne change jamais** `id_windows`, `id_android` ni `clsid_windows` : les applications installées ne se mettraient plus à jour.

**La couleur principale du serveur gagne.** Si une couleur est réglée dans le panneau d'administration du serveur, elle remplace `palette.principale` pour ses utilisateurs. Change-la aussi là-bas : page d'apparence de l'instance.

**Logo.** Ajoute `logo/icone.png` (carré, 1024 × 1024) pour utiliser ton image comme icône Windows.

## Serveur : `serveur-ovh/`

| Fichier | Rôle |
| --- | --- |
| `.env.example` | Version du serveur |
| `.env.production.example` | Réglages du VPS |
| `.env.development.example` | Réglages d'un serveur d'essai |

Copie le modèle voulu en `fluxer.env`. Les fichiers remplis sont exclus de Git. Chaque réglage peut aussi être lu dans un fichier séparé : ajoute `_FILE` à son nom et donne le chemin.

Tous les réglages : https://docs.fluxer.com/operator/settings/
