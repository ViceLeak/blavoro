# Mises à jour

## Pour les utilisateurs

BLAVORO cherche une nouvelle version 45 secondes après le démarrage, puis toutes les 4 heures. Le bouton en forme de flèches, dans la barre de titre, lance une recherche immédiate. La fréquence se règle dans la fenêtre « BLAVORO est à jour ».

La fenêtre affiche la version installée, la version disponible, la taille et les nouveautés. Le pourcentage s'affiche dans la barre de titre. À la fin, on choisit de redémarrer ou d'installer à la fermeture. Réglages et connexion sont conservés.

**Protections** : taille et empreinte SHA-256 vérifiées, retour à une version plus ancienne refusé, plus de relance automatique après deux installations sans effet.

**Limite** : une version installée qui démarre mal n'est pas remplacée toute seule par l'ancienne. Il faut réinstaller la version précédente depuis la page des publications.

## Publier une version

1. `Blavoro.ps1`, choix **3** : compile sans publier. Installe le résultat et essaie-le.
2. Choix **11** : écris les nouveautés, puis `PUBLIER`.

Tous les utilisateurs reçoivent alors la proposition. Avant ce changement, chaque compilation Windows était publiée automatiquement ; ce n'est plus le cas.

Le numéro (`Alpha 1.0.2`) vient d'une seule source : la dernière publication GitHub, plus un. Il est repris dans l'application, les paramètres et le titre de la publication. Windows et Velopack utilisent en plus un numéro technique (`2026.1228.134130`), qui sert à comparer les versions.

## Signature

```powershell
.\scripts\12-Preparation-Release.ps1 -CreerCle
```

Une seule fois. L'application refuse ensuite toute mise à jour non signée par toi, même si ton compte GitHub est piraté. **Garde la clé privée en deux endroits sûrs** : si elle est perdue, les utilisateurs devront réinstaller BLAVORO à la main.

Cette signature est différente du certificat Windows, qui est payant et qui supprime l'avertissement à l'installation.

## Récupérer les corrections de Fluxer

Choix **7** : télécharge le dernier code de Fluxer et vérifie que la recette s'y applique, sans rien changer. Si Fluxer a modifié un endroit touché par BLAVORO, le message nomme le fichier : adapte alors `outils/renommer_pc.py`. Ensuite, choix **1**, puis `scripts\06-Tests.ps1 -Complet`, avant de publier.
