#!/usr/bin/env bash
# Change la version du serveur : ./mettre-a-jour.sh 2026.1223.200053
source "$(dirname "$(readlink -f "$0")")/commun.sh"
[[ ${1:-} =~ ^[0-9]{4}\.[0-9]{3,4}\.[0-9]{1,6}$ ]] || erreur "Indique une version, par exemple : ./mettre-a-jour.sh 2026.1223.200053"
actuelle="$(sed -n 's/^FLUXER_VERSION=//p' .env)"
[ "$actuelle" != "$1" ] || erreur "Le serveur est déjà en version $1."
[ "$(printf '%s\n%s\n' "$actuelle" "$1" | sort -V | tail -n1)" = "$1" ] || erreur "$1 est plus ancienne que $actuelle. Pour revenir en arrière, suis RESTAURATION.md."
docker pull "ghcr.io/fluxerapp/fluxer:$1"
./sauvegarder.sh
cp .env ".env.avant-$1"
sed -i "s/^FLUXER_VERSION=.*/FLUXER_VERSION=$1/" .env
docker compose up -d
attendre
echo "Serveur passé de $actuelle à $1."
