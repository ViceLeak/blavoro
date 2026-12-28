# Sauvegarde

## Projet (PC)

`Blavoro.ps1`, choix **8**. Le zip, dans `travail\sauvegardes`, contient les fichiers, l'historique Git et tes changements dans le code. Le code de Fluxer n'y est pas : il se retélécharge. Garde une copie sur un autre disque.

La clé privée des mises à jour n'est pas dans ce zip : sauvegarde-la à part.

## Serveur

- **Automatique** : chaque nuit, avec le modèle `.env.production.example`. 7 sauvegardes sont gardées dans le volume du serveur.
- **À la main** : `sudo ./sauvegarder.sh`, résultat dans `serveur-ovh/sauvegardes`.

**Copie-les hors du VPS.** Une sauvegarde sur le même disque disparaît avec lui. Elle contient toutes les clés du serveur, sans chiffrement : garde-la dans un endroit privé.
