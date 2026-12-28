# Sauvegarde le projet BLAVORO : fichiers, historique Git et tes changements dans le code. Le code de Fluxer se retélécharge.
. (Join-Path $PSScriptRoot 'Commun.ps1')
Lancer-Etape '09-Sauvegarde' {
    $nom = 'blavoro-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
    $temp = Join-Path $Sauvegardes $nom
    New-Item -ItemType Directory -Path $temp | Out-Null
    try {
        Get-ChildItem -LiteralPath $Racine -Force | Where-Object { $_.Name -notin @('travail', '.git') } | ForEach-Object {
            Copy-Item -LiteralPath $_.FullName -Destination $temp -Recurse -Force
        }
        if (Test-Path -LiteralPath (Join-Path $Racine '.git')) {
            Executer 'git' @('bundle', 'create', (Join-Path $temp 'historique.bundle'), '--all') $Racine
        }
        if (Test-Path -LiteralPath $Source) {
            $commit = (Lire-Config).fluxer_pc
            Executer 'git' @('add', '--intent-to-add', '.') $Source
            Executer 'git' @('diff', '--binary', "--output=$(Join-Path $temp 'code-blavoro.patch')", $commit) $Source
        }
        $zip = "$temp.zip"
        Compress-Archive -Path (Join-Path $temp '*') -DestinationPath $zip
        Reussi ("{0} ({1:N1} Mo)" -f $zip, ((Get-Item -LiteralPath $zip).Length / 1MB))
    } finally {
        Remove-Item -LiteralPath $temp -Recurse -Force
    }
}
