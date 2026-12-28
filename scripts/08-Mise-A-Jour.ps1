# Récupère les dernières corrections officielles de Fluxer, seulement si la recette BLAVORO s'y applique encore.
. (Join-Path $PSScriptRoot 'Commun.ps1')
Lancer-Etape '08-Mise-A-Jour' {
    if (-not (Test-Path -LiteralPath (Join-Path $Original '.git'))) { throw "Lance d'abord 01-Preparation.ps1." }
    $actuel = (Lire-Config).fluxer_pc
    $ligne = Capturer 'git' @('ls-remote', $UrlFluxer, 'refs/heads/main')
    if (-not $ligne) { throw 'GitHub est injoignable.' }
    $nouveau = ($ligne -split '\s+')[0]
    if ($nouveau -notmatch '^[0-9a-f]{40}$') { throw 'Réponse inattendue de GitHub.' }
    if ($nouveau -eq $actuel) { Reussi 'BLAVORO utilise déjà le dernier code de Fluxer.'; return }

    Executer 'git' @('fetch', '--depth', '1', 'upstream', $nouveau) $Original
    Write-Host (Capturer 'git' @('diff', '--shortstat', $actuel, $nouveau) $Original)
    $essai = Join-Path $Travail ('essai-' + $nouveau.Substring(0, 10))
    if (Test-Path -LiteralPath $essai) { Executer 'git' @('worktree', 'remove', '--force', $essai) $Original }
    Executer 'git' @('worktree', 'add', '--quiet', '--detach', $essai, $nouveau) $Original
    try {
        Executer (Python) @((Join-Path $Racine 'outils\renommer_pc.py'), $essai) $Racine "Fluxer a changé un endroit que BLAVORO modifie. Le message ci-dessus nomme le fichier. Rien n'a été changé"
    } finally {
        Executer 'git' @('worktree', 'remove', '--force', $essai) $Original
    }
    Reussi 'La recette BLAVORO fonctionne avec ce nouveau code.'
    if (-not (Demander-OuiNon 'Utiliser cette version pour la prochaine compilation ?')) { return }
    $texte = [IO.File]::ReadAllText($FichierConfig)
    Ecrire-TexteUtf8 $FichierConfig ($texte.Replace($actuel, $nouveau))
    Reussi 'blavoro.config.json est à jour. Lance maintenant 01-Preparation.ps1, puis 06-Tests.ps1 -Complet avant de publier.'
}
