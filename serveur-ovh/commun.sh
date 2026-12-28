# Fonctions partagées par les scripts du serveur.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
erreur() { echo "ERREUR : $*" >&2; exit 1; }
docker info >/dev/null 2>&1 || erreur "Docker n'est pas installé, pas démarré, ou ce compte n'y a pas accès (essaie avec sudo)."
docker compose version >/dev/null 2>&1 || erreur "Le module Docker Compose manque."
[ -f .env ] || erreur "Le fichier .env manque : cp .env.example .env"
[ -f fluxer.env ] || erreur "Le fichier fluxer.env manque : cp .env.production.example fluxer.env"
DOMAINE="$(sed -n 's/^FLUXER_DOMAIN=//p' fluxer.env | tail -n1)"
[ -n "$DOMAINE" ] || erreur "Renseigne FLUXER_DOMAIN dans fluxer.env."

attendre() {
	echo "Attente du serveur (jusqu'à 5 minutes)…"
	for _ in $(seq 60); do
		[ "$(docker inspect -f '{{.State.Health.Status}}' "$(docker compose ps -q fluxer)" 2>/dev/null)" = healthy ] && { echo "Serveur prêt."; return; }
		sleep 5
	done
	docker compose logs --tail 40 fluxer
	erreur "Le serveur n'est pas prêt. Son journal est affiché ci-dessus."
}
