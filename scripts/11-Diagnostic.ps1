# Écrit un rapport sur les outils, le projet et l'application. Aucun mot de passe ni message n'est lu.
. (Join-Path $PSScriptRoot 'Commun.ps1')
Lancer-Etape '11-Diagnostic' {
    $config = Lire-Config
    $r = New-Object Collections.Generic.List[string]
    $r.Add("Diagnostic BLAVORO du $(Get-Date -Format 'dd/MM/yyyy HH:mm')")
    $os = Get-CimInstance Win32_OperatingSystem
    $r.Add("Windows : $($os.Caption) $($os.Version), $([math]::Round($os.TotalVisibleMemorySize / 1MB)) Go de mémoire")
    $r.Add("PowerShell : $($PSVersionTable.PSVersion)")
    foreach ($disque in Get-PSDrive -PSProvider FileSystem) { if ($disque.Free) { $r.Add(("Disque {0}: {1:N0} Go libres" -f $disque.Name, ($disque.Free / 1GB))) } }
    $r.Add(''); $r.Add('Outils')
    foreach ($o in @('git', 'gh', 'node', 'pnpm', 'python', 'cargo', 'dotnet')) {
        $v = Capturer $o @('--version')
        if ($v) { $r.Add("  $o : $(($v -split "`n")[0].Trim())") } else { $r.Add("  $o : absent") }
    }
    $r.Add(''); $r.Add('Projet')
    $r.Add("  Fluxer utilisé : $($config.fluxer_pc)")
    $r.Add("  Version : $($config.phase) $($config.serie_version).x, dépôt $($config.depot), serveur $($config.domaine)")
    $r.Add("  Signature des mises à jour : $(if ($config.cle_publique_maj) { 'activée' } else { 'non configurée' })")
    $r.Add("  Code préparé : $(Test-Path -LiteralPath $Source)")
    $r.Add(''); $r.Add('Application')
    $exe = Join-Path $env:LOCALAPPDATA "$($config.id_windows)_desktop\current\$($config.nom).exe"
    if (Test-Path -LiteralPath $exe) { $r.Add("  Installée : version technique $((Get-Item -LiteralPath $exe).VersionInfo.ProductVersion)") } else { $r.Add('  Non installée') }
    foreach ($chemin in @('/_health', '/api/v1/_health')) {
        try {
            $rep = Invoke-WebRequest -Uri "https://$($config.domaine)$chemin" -UseBasicParsing -TimeoutSec 15
            $r.Add("  Serveur $chemin : $($rep.StatusCode)")
        } catch { $r.Add("  Serveur $chemin : ERREUR $($_.Exception.Message)") }
    }
    $journal = Join-Path $env:APPDATA "$($config.id_windows)-distro\logs\main.log"
    if (Test-Path -LiteralPath $journal) {
        $r.Add(''); $r.Add('Dernières erreurs de l''application')
        Get-Content -LiteralPath $journal -Tail 2000 -Encoding UTF8 | Where-Object { $_ -match '\[error\]' } | Select-Object -Last 20 | ForEach-Object { $r.Add("  $_") }
    }
    $texte = ($r -join "`r`n").Replace($env:USERPROFILE, '%USERPROFILE%')
    $fichier = Join-Path $Journaux ('diagnostic-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.txt')
    Ecrire-TexteUtf8 $fichier $texte
    Write-Host $texte
    Reussi "Rapport : $fichier"
}
