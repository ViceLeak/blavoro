# Crée l'installateur Windows. Par défaut : récupère celui de la dernière compilation GitHub. -Local : depuis ce PC.
param([switch]$Local)
. (Join-Path $PSScriptRoot 'Commun.ps1')
Lancer-Etape '07-Creation-Installateur' {
    $config = Lire-Config
    if (-not $Local) {
        Verifier-GitHub
        $id = Capturer 'gh' @('run', 'list', '-R', $config.depot, '--workflow', 'compiler.yml', '--status', 'success', '--limit', '1', '--json', 'databaseId', '--jq', '.[0].databaseId')
        if (-not $id) { throw "Aucune compilation réussie. Lance d'abord 04-Compilation-Blavoro.ps1." }
        $dossier = Join-Path $Sortie $id
        if (-not (Test-Path -LiteralPath (Join-Path $dossier 'Blavoro-Windows-Setup.exe'))) {
            Executer 'gh' @('run', 'download', $id, '-R', $config.depot, '--name', 'appli-windows', '--dir', $dossier) $Racine 'Téléchargement impossible (GitHub efface les fichiers après 90 jours)'
        }
    } else {
        $bureau = Join-Path $Source 'fluxer_desktop'
        $app = Join-Path $bureau 'dist-electron\win-unpacked'
        $fichierVersion = Join-Path $bureau 'dist-electron\version-blavoro.txt'
        if (-not (Test-Path -LiteralPath $fichierVersion)) { throw "Lance d'abord 04-Compilation-Blavoro.ps1 -Local." }
        $version = (Get-Content -LiteralPath $fichierVersion -Raw).Trim()
        $outil = Join-Path $Travail 'velopack'
        if (-not (Test-Path -LiteralPath (Join-Path $outil 'vpk.exe'))) { Executer 'dotnet' @('tool', 'install', '--tool-path', $outil, 'vpk', '--version', '1.2.0') }
        $dossier = Join-Path $Sortie $version
        $env:Path = "$outil;$env:Path"
        Executer 'vpk' @('--yes', 'pack', '--packId', "$($config.id_windows)_desktop", '--packVersion', $version, '--packDir', $app, '--mainExe', "$($config.nom).exe", '--packTitle', $config.nom, '--packAuthors', $config.editeur, '--shortcuts', 'Desktop,StartMenu', '--runtime', 'win-x64', '--icon', 'build_resources/icons-stable/icon.ico', '--outputDir', $dossier, '--delta', 'None') $bureau "L'installateur n'a pas pu être créé"
        $brut = Get-ChildItem -LiteralPath $dossier -Filter '*Setup.exe' | Select-Object -First 1
        if (-not $brut) { throw 'Installateur introuvable après la fabrication.' }
        Copy-Item -LiteralPath $brut.FullName -Destination (Join-Path $dossier 'Blavoro-Windows-Setup.exe') -Force
    }
    $setup = Get-Item -LiteralPath (Join-Path $dossier 'Blavoro-Windows-Setup.exe')
    if ($setup.Length -lt 50MB) { throw "L'installateur est anormalement petit." }
    Reussi ("{0} ({1:N0} Mo)" -f $setup.FullName, ($setup.Length / 1MB))
    Write-Host "SHA-256 : $((Get-FileHash -LiteralPath $setup.FullName -Algorithm SHA256).Hash)"
}
