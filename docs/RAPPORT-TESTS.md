# Rapport de tests

État au 28 décembre 2026. **VALIDÉ** signifie qu'une preuve existe. Tout ce qui n'a pas été essayé est **NON TESTÉ**, même si le code est présent.

## Version publiée 1.0.0 (commit `b220588`)

Preuve : [compilation GitHub 52307117135](https://github.com/ViceLeak/blavoro/actions/runs/52307117135).

| Fonctionnalité | Attendu | Obtenu | Résultat |
| --- | --- | --- | --- |
| Compilation de l'interface | Réussit | Réussie en 11 min | VALIDÉ |
| 10 modules natifs Windows | Tous compilés | Les 10 compilés | VALIDÉ |
| Démarrage de `BLAVORO.exe` | S'ouvre avec sa propre interface | Démarre sur Windows Server 2025 | VALIDÉ |
| Installateur | Créé, empreinte correcte | Créé, 401 Mo, SHA-256 vérifié | VALIDÉ |
| Signature Windows | Signé | Non signé : pas de certificat | ÉCHEC |

## Changements en cours d'essai

| Fonctionnalité | Attendu | Obtenu | Résultat |
| --- | --- | --- | --- |
| Recette sur le code utilisé | S'applique sans erreur | 100 fichiers modifiés | VALIDÉ |
| Recette sur le dernier Fluxer | S'applique sans erreur | S'applique | VALIDÉ |
| Recette sans outil Linux | Même résultat | Code identique, octet par octet | VALIDÉ |
| Syntaxe TypeScript | 0 erreur | 0 erreur sur 30 fichiers | VALIDÉ |
| Palette | Couleurs demandées, aucune variable perdue | 182 variables sur 182 | VALIDÉ |
| Module de mise à jour | 13 scénarios | 13 réussis, avec un faux GitHub et un faux Velopack | VALIDÉ |
| Numérotation | Suit la dernière publication | 1.0.1 proposé après 1.0.0 | VALIDÉ |
| Scripts du serveur | Refus, sauvegarde, mise à jour, restauration | Conformes, avec un faux Docker | VALIDÉ |
| `compose.yaml` | Accepté par Docker Compose | Accepté | VALIDÉ |
| Types TypeScript complets | 0 erreur | Paquets npm inaccessibles ici | BLOQUÉ |
| Tests officiels de Fluxer, original et BLAVORO | Même résultat | À lancer sur GitHub | BLOQUÉ |
| Compilation et démarrage sous Windows | Réussis | À lancer sur GitHub | BLOQUÉ |
| Scripts PowerShell | Fonctionnent | Structure contrôlée, jamais exécutés | NON TESTÉ |
| Compilation sur le PC | Fonctionne | – | NON TESTÉ |
| Vraie mise à jour entre deux versions | Installe et redémarre | – | NON TESTÉ |
| Serveur sur un VPS neuf | Démarre | – | NON TESTÉ |

## À essayer à la main

Avec deux comptes et deux appareils, sur la version de test installée. Fais le même essai dans Fluxer en cas de doute. Remplis la dernière colonne.

| Fonctionnalité | Comportement original attendu | Résultat | Erreur et correction |
| --- | --- | --- | --- |
| Création de compte et connexion | Le compte s'ouvre après approbation | NON TESTÉ | |
| Double authentification, sessions | Code demandé, session révocable | NON TESTÉ | |
| Envoi et réception de messages | Immédiats sur les deux appareils | NON TESTÉ | |
| Modification, suppression, réponse, réaction | Visibles des deux côtés | NON TESTÉ | |
| Pièces jointes, images, GIF | Envoi, aperçu, téléchargement | NON TESTÉ | |
| Création de communauté et de salons | Apparaissent chez les membres | NON TESTÉ | |
| Rôles et permissions | Un salon privé reste invisible | NON TESTÉ | |
| Notifications Windows | S'affichent, un clic ouvre le salon | NON TESTÉ | |
| Appel vocal, vidéo | Son et image dans les deux sens | NON TESTÉ | |
| Partage d'écran avec le son | Fluide et audible | NON TESTÉ | |
| Appuyer pour parler | Fonctionne, fenêtre réduite | NON TESTÉ | |
| Coupure puis retour du réseau | Reconnexion seule | NON TESTÉ | |
| Redémarrage | Réglages et connexion gardés | NON TESTÉ | |
| Installation à côté de Fluxer | Les deux fonctionnent | NON TESTÉ | |
| Désinstallation | Fluxer intact | NON TESTÉ | |
| Bouton « Changer d'instance » | Ouvre le choix du serveur | NON TESTÉ | |

## Performances

NON TESTÉ : il faut un vrai PC. Compare Fluxer et BLAVORO avec le même compte et le même salon, au repos puis en appel, dans le Gestionnaire des tâches (processeur, mémoire, GPU, réseau). BLAVORO n'ajoute au code d'origine qu'une lecture d'état locale toutes les 30 secondes et une recherche de mise à jour toutes les 4 heures.
