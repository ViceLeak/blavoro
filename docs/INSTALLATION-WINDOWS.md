# Installer BLAVORO sur Windows

Windows 10 ou 11, 64 bits.

1. Télécharge `Blavoro-Windows-Setup.exe` depuis la [dernière version](https://github.com/ViceLeak/blavoro/releases/latest).
2. Lance-le. Windows peut afficher « Windows a protégé votre ordinateur », car le programme n'est pas signé. Vérifie que le fichier vient bien de la page ci-dessus, puis clique sur **Informations complémentaires** et **Exécuter quand même**.
3. BLAVORO s'ouvre et crée ses raccourcis. Aucun droit administrateur n'est nécessaire.

**Version portable.** Décompresse `Blavoro-Portable.zip` dans un dossier à toi et lance `BLAVORO.exe`. Les données restent dans ce dossier. Pour la mettre à jour, remplace les fichiers **sauf le dossier `data`**.

**Avec Fluxer.** Les deux applications ont des dossiers, des données et des identités Windows différents. Les liens `fluxer://` restent à Fluxer s'il est installé en premier.

**Désinstaller.** Paramètres Windows > Applications > BLAVORO. Pour effacer aussi tes réglages, supprime ensuite `%APPDATA%\blavoro-distro`.
