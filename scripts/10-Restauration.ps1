# Restaure une sauvegarde dans un nouveau dossier. Le projet actuel n'est jamais écrasé.
param([string]$Fichier)
. (Join-Path $PSScriptRoot 'Commun.ps1')
Lancer-Etape '10-Restauration' {
    if (-not $Fichier) {
        $liste = @(Get-ChildItem -LiteralPath $Sauvegardes -Filter 'blavoro-*.zip' | Sort-Object Name -Descending)
        if ($liste.Count -eq 0) { throw "Aucune sauvegarde dans $Sauvegardes." }
        for ($i = 0; $i -lt $liste.Count; $i++) { Write-Host ("{0}. {1} ({2:N1} Mo)" -f ($i + 1), $liste[$i].Name, ($liste[$i].Length / 1MB)) }
        $choix = 0
        if (-not [int]::TryParse((Read-Host 'Numéro à restaurer'), [ref]$choix) -or $choix -lt 1 -or $choix -gt $liste.Count) { throw 'Numéro invalide.' }
        $Fichier = $liste[$choix - 1].FullName
    }
    if (-not (Test-Path -LiteralPath $Fichier)) { throw "Sauvegarde introuvable : $Fichier" }
    $cible = Join-Path (Split-Path -Parent $Racine) ('Blavoro-restaure-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
    Expand-Archive -LiteralPath $Fichier -DestinationPath $cible
    if (-not (Test-Path -LiteralPath (Join-Path $cible 'blavoro.config.json'))) { throw "Cette archive n'est pas une sauvegarde BLAVORO. Contenu extrait dans $cible." }
    Reussi "Projet restauré dans $cible"
    Write-Host 'Vérifie-le, puis lance son script Blavoro.ps1. Ton projet actuel n''a pas été touché.'
}
