# Démarre BLAVORO : la version compilée sur ce PC si elle existe, sinon la version installée.
param([switch]$Reference)
. (Join-Path $PSScriptRoot 'Commun.ps1')
Lancer-Etape '05-Demarrage-Local' {
    $nom = (Lire-Config).nom
    $candidats = @(
        (Join-Path $Source "fluxer_desktop\dist-electron\win-unpacked\$nom.exe"),
        (Join-Path $env:LOCALAPPDATA "$((Lire-Config).id_windows)_desktop\current\$nom.exe")
    )
    if ($Reference) { $candidats = @((Join-Path $Original 'fluxer_desktop\dist-electron\win-unpacked\Fluxer.exe')) }
    $exe = $candidats | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
    if (-not $exe) { throw "Aucune version à démarrer. Lance 04-Compilation-Blavoro.ps1, puis installe BLAVORO." }
    $processus = Start-Process -FilePath $exe -PassThru
    Start-Sleep -Seconds 8
    $processus.Refresh()
    if ($processus.HasExited -and $processus.ExitCode -ne 0) { throw "L'application s'est fermée au démarrage (code $($processus.ExitCode))." }
    Reussi "Démarré : $exe"
}
