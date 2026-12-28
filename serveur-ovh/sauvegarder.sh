#!/usr/bin/env bash
# Crée une sauvegarde complète. Le serveur reste en ligne, avec une courte page de maintenance.
source "$(dirname "$(readlink -f "$0")")/commun.sh"
umask 077
mkdir -p sauvegardes
fichier="sauvegardes/blavoro-$(date +%F-%H%M%S).tar.zst"
trap 'rm -f "$fichier.tmp"' EXIT
docker compose exec -T fluxer fluxerd backup --out - > "$fichier.tmp"
[ -s "$fichier.tmp" ] || erreur "La sauvegarde est vide."
mv "$fichier.tmp" "$fichier"
echo "Sauvegarde : $PWD/$fichier ($(du -h "$fichier" | cut -f1))"
echo "Elle contient toutes les clés du serveur : copie-la hors du VPS, dans un endroit privé."
