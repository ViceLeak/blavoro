# Prépare les deux copies du code : Fluxer original (branche upstream/original) et BLAVORO (blavoro/develop).
. (Join-Path $PSScriptRoot 'Commun.ps1')
Lancer-Etape '01-Preparation' {
    $config = Lire-Config
    $commit = $config.fluxer_pc
    if (-not (Outil 'git')) { throw "Git est introuvable. Lance d'abord 02-Installation-Dependances.ps1." }

    $disque = Get-PSDrive -Name ((Split-Path -Qualifier $Racine).TrimEnd(':')) -ErrorAction SilentlyContinue
    if ($disque -and $disque.Free -lt 40GB) { Attention ("Il reste {0:N0} Go libres. Une compilation sur ce PC demande environ 40 Go." -f ($disque.Free / 1GB)) }

    if (-not (Test-Path -LiteralPath (Join-Path $Original '.git'))) {
        Titre 'Téléchargement du code original de Fluxer'
        Executer 'git' @('-c', 'core.autocrlf=false', '-c', 'core.longpaths=true', 'init', '--quiet', $Original)
        Executer 'git' @('config', 'core.autocrlf', 'false') $Original
        Executer 'git' @('config', 'core.longpaths', 'true') $Original
        Executer 'git' @('remote', 'add', 'upstream', $UrlFluxer) $Original
    }
    if ($null -eq (Capturer 'git' @('cat-file', '-t', $commit) $Original)) {
        Executer 'git' @('fetch', '--depth', '1', 'upstream', $commit) $Original 'Téléchargement impossible'
    }
    if (Capturer 'git' @('status', '--porcelain', '--untracked-files=no') $Original) {
        throw "Le code original a été modifié dans $Original. Annule ces changements : cette copie sert de référence."
    }
    Executer 'git' @('checkout', '--quiet', '-B', 'upstream/original', $commit) $Original
    Reussi "Référence : branche upstream/original, commit $($commit.Substring(0, 10))"

    if (Test-Path -LiteralPath $Source) {
        $change = Capturer 'git' @('status', '--porcelain') $Source
        if ($change) { throw "Il y a des changements non enregistrés dans $Source. Enregistre-les avec git commit, ou lance 09-Sauvegarde.ps1." }
        $ancienne = 'blavoro/archive-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
        Executer 'git' @('branch', $ancienne, 'blavoro/develop') $Source
        Attention "L'ancien code BLAVORO est gardé dans la branche $ancienne."
        Executer 'git' @('checkout', '--quiet', '-B', 'blavoro/develop', $commit) $Source
    } else {
        Executer 'git' @('worktree', 'add', '--quiet', '-B', 'blavoro/develop', $Source, $commit) $Original
    }
    Titre 'Application de BLAVORO'
    Executer (Python) @((Join-Path $Racine 'outils\renommer_pc.py'), $Source) $Racine 'La recette BLAVORO a échoué'
    Executer 'git' @('add', '-A') $Source
    Executer 'git' @('-c', 'user.name=BLAVORO', '-c', 'user.email=blavoro@users.noreply.github.com', 'commit', '--quiet', '-m', 'Appliquer BLAVORO') $Source
    Reussi 'Pour voir toutes les différences : git diff upstream/original blavoro/develop'
}
