#!/usr/bin/env bash
# Première installation sur un serveur VIDE. Refuse de toucher à une installation existante.
source "$(dirname "$(readlink -f "$0")")/commun.sh"
if docker volume inspect fluxer-data >/dev/null 2>&1; then
	erreur "Un serveur existe déjà ici (volume fluxer-data). Utilise mettre-a-jour.sh. Rien n'a été modifié."
fi
for port in 80 443 7881; do
	if ss -Hltn "sport = :$port" | grep -q .; then erreur "Le port $port est déjà utilisé sur ce serveur."; fi
done
if [[ ! $DOMAINE =~ ^[0-9.]+$ ]]; then
	getent ahostsv4 "$DOMAINE" >/dev/null || erreur "$DOMAINE ne pointe vers aucune adresse. Crée l'enregistrement DNS A vers l'IP du VPS."
fi
docker compose pull
docker compose up -d
attendre
echo "Ouvre https://$DOMAINE et colle ce code dans l'assistant :"
docker compose exec -T fluxer fluxerd setup-token
