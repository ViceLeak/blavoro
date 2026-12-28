# Audit du code source de Fluxer

Fait le 28 décembre 2026 sur le code téléchargé depuis le dépôt officiel.

## Conclusion

- Le dépôt public contient le client web, l'application Windows/macOS/Linux, tout le serveur et les outils de compilation. L'application mobile est dans un second dépôt public.
- Rien d'indispensable à BLAVORO sous Windows ne manque.
- Il manque des **comptes et des clés** que seul Fluxer possède : signature Windows, notifications Google et Apple, magasins d'applications. Voir « Ce qui n'est pas dans le code ».

## Version étudiée

| Élément | Valeur |
| --- | --- |
| Dépôt | https://github.com/fluxerapp/fluxer |
| Commit utilisé par BLAVORO | `e96e1ba3285a6b8ee8daf29a0b60e3ddd649af1e`, 28 décembre 2026 |
| Dernier commit au moment de l'audit | `5f6b3a9885dbee7755d8d8320fff11fce4b26e5c` : 2 fichiers de différence, recette compatible |
| Application mobile | https://github.com/fluxerapp/flutter_client, commit `788a0da91f6743b3cb5c0efe364731b84b8faace` |
| Serveur en ligne BLAVORO | version 2026.1223.200053 (notée dans le projet, non revérifiée pendant l'audit) |

Fluxer ne range pas de numéro de version dans son code : il est fourni à la compilation, au format `année.mois-jour.heure`.

## Licences

- Code : AGPL-3.0 ou ultérieure. Images de Fluxer : CC BY-SA 4.0. Émojis Twemoji : CC BY 4.0.
- Le nom et le logo Fluxer sont des marques. Une version aux fonctions modifiées doit porter son propre nom et son propre logo ; elle peut se dire « basée sur Fluxer ».
- Détail et obligations : [LICENCES.md](LICENCES.md).

## Langages et outils

| Élément | Valeur |
| --- | --- |
| Langages | TypeScript, Rust, Gleam (Erlang), Go, C/C++ ; Dart pour le mobile |
| Interface | React 19.3.1, MobX, Lingui, Rspack 2.3.6 |
| Bureau | Electron 44.10.0, electron-builder 27.0.0-alpha.8, Velopack 1.2.0 |
| Node.js | 26 |
| Paquets JavaScript | pnpm 11.27.0, verrouillés par `pnpm-lock.yaml` |
| Rust | 1.100.1, 910 paquets verrouillés par `Cargo.lock` |
| Passerelle | Gleam, verrouillée par `fluxer_gateway/manifest.toml` |

## Architecture

| Partie | Dossier | Technologie |
| --- | --- | --- |
| Client web | `fluxer_app` | React + 3 modules WebAssembly en Rust |
| Application de bureau | `fluxer_desktop` | Electron, avec 10 modules natifs Rust sous Windows |
| API HTTP et tâches | `fluxer_api` | TypeScript, Hono |
| WebSocket temps réel | `fluxer_gateway` | Gleam sur Erlang + Rust |
| Vocal et vidéo | `fluxer_voice` et `fluxer_app` | LiveKit (WebRTC). Le moteur Rust de `fluxer_voice` est encore réservé à la version Canary sur PC |
| Médias, GIF, aperçus | `fluxer_media_proxy`, `fluxer_gifs`, `fluxer_unfurl` | Rust |
| Notifications mobiles | `fluxer_push` | Rust |
| Administration | `fluxer_admin` | Rust |
| Assemblage du serveur | `fluxer_server` (`fluxerd`) | Rust : démarre tous les services |
| Installation | `fluxer_rexctl`, `deploy/`, `packaging/` | Go, Docker, Helm, systemd |

L'application de bureau embarque le client web : on ne peut pas compiler l'une sans l'autre.

**Données** : PostgreSQL 17, recherche et file de messages NATS internes, fichiers sur disque ou stockage S3. Tout est dans `/var/lib/fluxer`. L'ancien format (Cassandra, Valkey, SeaweedFS) reste migrable.

**Authentification** : e-mail ou nom d'utilisateur, double authentification (codes et clés d'accès), SSO, sessions gérables. Sans e-mail configuré, un kit de récupération remplace le mot de passe oublié.

**Mises à jour d'origine** : Velopack et des modules téléchargés depuis `pkgs.fluxer.com`. BLAVORO les coupe, sinon l'application deviendrait la version officielle, et utilise ses propres publications GitHub.

## Fonctionnalités : présentes dans la source ?

« Présent » signifie que le code existe. Cela ne prouve pas que la fonction a été essayée dans BLAVORO : voir [RAPPORT-TESTS.md](RAPPORT-TESTS.md).

| Domaine | Présent dans la source |
| --- | --- |
| Comptes | Création, connexion, vérification d'e-mail, mot de passe oublié, double authentification, clés d'accès, sessions et appareils, suppression |
| Messagerie | Privés, groupes, modification, suppression, réponses, réactions, mentions, épingles, recherche, pièces jointes, GIF, émojis, aperçus de liens, saisie en cours, non lus |
| Communautés | Catégories, salons texte et vocaux, fils, forums, scènes, invitations, membres, rôles, permissions par salon, journal d'audit, expulsions, bannissements, émojis et autocollants |
| Vocal et vidéo | Appels privés et de groupe, choix des périphériques, volumes, détection vocale, appuyer pour parler, réduction du bruit, annulation d'écho, caméra, partage d'écran et de son, reconnexion, qualité réseau |
| Profils | Avatar, bannière, pseudo, biographie, statut, présence, amis, blocage |
| Windows | Notifications, zone de notification, démarrage avec Windows, raccourcis globaux, accélération matérielle, cache, téléchargements, accessibilité |
| Développeurs | API, bots, webhooks, applications OAuth2 |

Aucune fonction de ta liste n'est absente de la source. Certaines dépendent du serveur : l'e-mail exige un service SMTP, et la recherche peut être désactivée.

## Ce qui n'est pas dans le code

| Élément absent | Conséquence pour BLAVORO |
| --- | --- |
| Certificat de signature Windows de Fluxer | Windows affiche « Éditeur inconnu » à l'installation, tant que BLAVORO n'a pas son propre certificat |
| Comptes Google et Apple pour les notifications | Appli mobile fermée : passer par UnifiedPush sur Android, ou créer ses propres comptes |
| Fiches Play Store et App Store | Comptes développeur nécessaires pour publier |
| Serveur TURN | Fluxer n'en fournit pas. Utile seulement aux réseaux qui bloquent les ports 7881 et 7882 |
| Infrastructure de fluxer.com | Leurs réglages de production ne sont pas publics. Sans effet : BLAVORO a son serveur |

## Compilation officielle

- **Interface** : sous Linux, avec Node 26, pnpm, Rust (cible WebAssembly) et clang.
- **Windows** : sous Windows, avec MSVC, Rust, Python 3, LLVM et .NET, en reprenant l'interface déjà fabriquée.
- Fluxer documente la compilation pour Linux (`fluxer_desktop/PACKAGING.md`), et indique compiler lui-même Windows et macOS. BLAVORO suit donc son fichier `build-desktop.yaml`.

## Différences entre la compilation BLAVORO et l'officielle

| Point | Officiel | BLAVORO |
| --- | --- | --- |
| Modules natifs Windows | 10 | Les 10 mêmes |
| Moteur vocal Rust sur PC | Canary seulement | Absent aussi : BLAVORO suit la version stable |
| Interface | Embarquée, mise à jour par modules | Embarquée, mise à jour avec l'application |
| Signature du programme | Oui | Non |
| Dossier de données | `%APPDATA%\fluxer` | `%APPDATA%\blavoro-distro` |
