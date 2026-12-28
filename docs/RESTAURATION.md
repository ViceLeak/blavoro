# Restauration

## Projet

`Blavoro.ps1`, choix **9**. La sauvegarde s'ouvre dans un **nouveau** dossier, à côté du projet actuel, qui n'est pas touché.

## Application

Désinstalle BLAVORO, puis réinstalle une version précédente depuis https://github.com/ViceLeak/blavoro/releases. Tes réglages restent. L'application proposera de nouveau la mise à jour : choisis **Plus tard**.

## Serveur

```sh
sudo ./restaurer.sh sauvegardes/blavoro-AAAA-MM-JJ-HHMMSS.tar.zst
```

**Tout ce qui a été publié depuis cette sauvegarde est perdu.** Le script demande confirmation et sauvegarde d'abord l'état actuel. La sauvegarde doit venir de la même version du serveur ou d'une plus ancienne.

**Revenir à une version précédente du serveur** : remets l'ancien numéro dans `.env`, puis :

```sh
sudo docker compose up -d
sudo docker compose logs fluxer
```

Si la base a été modifiée par la version plus récente, le journal affiche la commande exacte qui restaure la sauvegarde faite avant la mise à jour.
