# Menu principal BLAVORO.
$ErrorActionPreference = 'Stop'
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch { }
$scripts = Join-Path $PSScriptRoot 'scripts'
$moteur = (Get-Process -Id $PID).Path
if ((Split-Path -Leaf $moteur) -notin @('powershell.exe', 'pwsh.exe')) { $moteur = 'powershell.exe' }
# Les fichiers venus d'un zip téléchargé sont marqués : on lève cette marque seulement pour les scripts BLAVORO.
Get-ChildItem -LiteralPath $scripts -Filter '*.ps1' | Unblock-File
$actions = @{
    '1' = '01-Preparation.ps1'; '2' = '02-Installation-Dependances.ps1'; '3' = '04-Compilation-Blavoro.ps1'
    '4' = '05-Demarrage-Local.ps1'; '5' = '06-Tests.ps1'; '6' = '07-Creation-Installateur.ps1'
    '7' = '08-Mise-A-Jour.ps1'; '8' = '09-Sauvegarde.ps1'; '9' = '10-Restauration.ps1'
    '10' = '11-Diagnostic.ps1'; '11' = '12-Preparation-Release.ps1'
}
while ($true) {
    Write-Host ''
    Write-Host '========================================' -ForegroundColor Magenta
    Write-Host '            BLAVORO MANAGER' -ForegroundColor Cyan
    Write-Host '========================================' -ForegroundColor Magenta
    Write-Host @'

1.  Préparer l'environnement
2.  Installer les dépendances
3.  Compiler BLAVORO
4.  Démarrer BLAVORO
5.  Exécuter les tests
6.  Créer l'installateur Windows
7.  Préparer une mise à jour
8.  Sauvegarder le projet
9.  Restaurer une sauvegarde
10. Générer un diagnostic
11. Préparer une publication
0.  Quitter

'@
    $choix = (Read-Host 'Ton choix').Trim()
    if ($choix -eq '0') { break }
    if (-not $actions.ContainsKey($choix)) { Write-Host 'Choix inconnu.' -ForegroundColor Yellow; continue }
    # Chaque étape a son propre processus : son code de sortie est fiable et le menu reste ouvert en cas d'erreur.
    & $moteur -NoProfile -ExecutionPolicy RemoteSigned -File (Join-Path $scripts $actions[$choix])
    if ($LASTEXITCODE -ne 0) { Write-Host 'Cette étape a échoué. Le message rouge ci-dessus explique pourquoi.' -ForegroundColor Red }
    [void](Read-Host 'Appuie sur Entrée pour revenir au menu')
}
