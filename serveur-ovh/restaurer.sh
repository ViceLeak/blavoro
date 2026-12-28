#!/usr/bin/env bash
# Restaure une sauvegarde : ./restaurer.sh sauvegardes/fichier.tar.zst
source "$(dirname "$(readlink -f "$0")")/commun.sh"
[ $# -eq 1 ] && [ -s "$1" ] || erreur "Indique une sauvegarde : ./restaurer.sh sauvegardes/fichier.tar.zst"
echo "Tout ce qui a été publié depuis cette sauvegarde sera perdu : messages, fichiers, comptes."
read -rp "Écris RESTAURER pour continuer : " reponse
[ "$reponse" = RESTAURER ] || { echo "Rien n'a été modifié."; exit 0; }
if [ -n "$(docker compose ps -q --status running fluxer)" ]; then ./sauvegarder.sh; fi
docker compose stop
docker compose run --rm -T fluxer restore - < "$1"
docker compose up -d
attendre
