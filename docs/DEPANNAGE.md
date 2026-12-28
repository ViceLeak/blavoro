# Dépannage

Commence par `Blavoro.ps1`, choix **10** : le diagnostic contrôle les outils, l'application et le serveur. Relis-le avant de le partager.

| Problème | Solution |
| --- | --- |
| « L'exécution de scripts est désactivée » | Utilise les trois lignes de `README-FR.md` |
| « … est introuvable » | Choix **2**, puis rouvre PowerShell |
| « Tu n'es pas connecté à GitHub » | `gh auth login` |
| « texte introuvable, Fluxer a changé ce fichier » | Normal après une nouvelle version de Fluxer. Voir [MISES-A-JOUR.md](MISES-A-JOUR.md) |
| « Le logo ou sa couleur a changé » | Ajoute `logo/icone.png`, ou relance la recette sous Linux avec `BLAVORO_ENREGISTRER_RENDU=1` |
| « La mise à jour a échoué » | La version installée reste en place. Réessaie, ou installe la dernière version à la main |
| Les couleurs ne changent pas après connexion | La couleur du serveur est prioritaire. Voir [CONFIGURATION.md](CONFIGURATION.md) |
| Appels qui ne se connectent pas | Ports 7881 TCP et 7882 UDP du VPS, puis `FLUXER_LIVEKIT_NODE_IP` |

Journal de l'application : `%APPDATA%\blavoro-distro\logs\main.log`. Journaux des scripts : `travail\journaux`.
