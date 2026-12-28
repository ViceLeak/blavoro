# Serveur sur un VPS OVH

> **Ton serveur `chat.nexorahost.fr` fonctionne déjà.** N'y lance pas `installer.sh`. Ce paquet sert à un nouveau VPS ou à un déménagement. Le script refuse de toute façon de toucher à un serveur existant.

## Il faut

- Un VPS avec 2 cœurs, 4 Go de mémoire et 20 Go de disque, sous Debian 13 ou Ubuntu 24.04.
- Docker 24 ou plus, avec Compose.
- Un domaine dont l'enregistrement DNS `A` pointe vers l'IPv4 du VPS. Pas d'enregistrement `AAAA`.
- Ces ports ouverts. Chez OVH, le pare-feu réseau est désactivé par défaut ; s'il est activé, ouvre-les dans **Network > Adresses IP publiques**.

| Port | Usage |
| --- | --- |
| 80 TCP, 443 TCP et UDP | Site, API, WebSocket, certificat HTTPS |
| 7881 TCP, 7882 UDP | Vocal et vidéo |

## Installer

Copie le dossier `serveur-ovh` sur le VPS, puis :

```sh
cd serveur-ovh
cp .env.example .env
cp .env.production.example fluxer.env
nano fluxer.env        # remplis FLUXER_DOMAIN
sudo ./installer.sh
```

Le script donne un code à coller sur ton site pour créer le premier compte administrateur. **Choisis bien** entre connexion par e-mail et par nom d'utilisateur : ce choix est définitif.

Un seul conteneur contient tout : API, WebSocket, base, recherche, fichiers, vocal et HTTPS. Le certificat se renouvelle seul et le serveur redémarre avec la machine.

## Ensuite

| Besoin | Commande |
| --- | --- |
| Sauvegarder | `sudo ./sauvegarder.sh` |
| Changer de version | `sudo ./mettre-a-jour.sh 2026.1223.200053` (la version voulue) |
| Restaurer | `sudo ./restaurer.sh sauvegardes/fichier.tar.zst` |
| Voir le journal | `sudo docker compose logs --tail 100 fluxer` |
| Surveiller | `https://ton-domaine/_health` et `https://ton-domaine/api/v1/_health` |

## Changer de domaine

Garde l'ancien domaine actif jusqu'à ce que tout le monde ait mis à jour l'application. Lis d'abord https://docs.fluxer.com/operator/running/, car les clés d'accès sont liées au domaine.
