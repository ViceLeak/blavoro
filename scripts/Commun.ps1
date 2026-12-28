# Fonctions partagées par les scripts BLAVORO. Compatible Windows PowerShell 5.1 et PowerShell 7.
Set-StrictMode -Version 2.0
$ErrorActionPreference = 'Stop'
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch { }

$Racine       = Split-Path -Parent $PSScriptRoot
$Travail      = Join-Path $Racine 'travail'
$Original     = Join-Path $Travail 'original'
$Source       = Join-Path $Travail 'blavoro'
$Journaux     = Join-Path $Travail 'journaux'
$Sauvegardes  = Join-Path $Travail 'sauvegardes'
$Sortie       = Join-Path $Travail 'sortie'
$FichierConfig = Join-Path $Racine 'blavoro.config.json'
$UrlFluxer    = 'https://github.com/fluxerapp/fluxer.git'

foreach ($dossier in @($Travail, $Journaux, $Sauvegardes, $Sortie)) {
    if (-not (Test-Path -LiteralPath $dossier)) { New-Item -ItemType Directory -Path $dossier -Force | Out-Null }
}

function Lire-Config { return (Get-Content -LiteralPath $FichierConfig -Raw -Encoding UTF8 | ConvertFrom-Json) }

function Ecrire-TexteUtf8([string]$Chemin, [string]$Texte) {
    [IO.File]::WriteAllText($Chemin, $Texte, (New-Object Text.UTF8Encoding($false)))
}

function Titre([string]$Texte) { Write-Host ''; Write-Host "== $Texte" -ForegroundColor Cyan }
function Reussi([string]$Texte) { Write-Host "[OK] $Texte" -ForegroundColor Green }
function Attention([string]$Texte) { Write-Host "[!] $Texte" -ForegroundColor Yellow }

function Outil([string]$Nom) {
    $trouve = Get-Command $Nom -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($trouve) { return $trouve.Source }
    return $null
}

function Actualiser-Path {
    # Un outil qui vient d'être installé n'est pas encore dans le PATH de cette fenêtre.
    $morceaux = @([Environment]::GetEnvironmentVariable('Path', 'Machine'), [Environment]::GetEnvironmentVariable('Path', 'User'), $env:Path)
    $env:Path = (($morceaux -join ';') -split ';' | Where-Object { $_ } | Select-Object -Unique) -join ';'
}

function Executer([string]$Programme, [string[]]$Arguments, [string]$Dossier = $Racine, [string]$Erreur = '') {
    $chemin = Outil $Programme
    if (-not $chemin) { throw "$Programme est introuvable. Lance d'abord 02-Installation-Dependances.ps1." }
    Write-Host "> $Programme $($Arguments -join ' ')" -ForegroundColor DarkGray
    Push-Location -LiteralPath $Dossier
    $ancien = $ErrorActionPreference
    try {
        # Windows PowerShell 5.1 prend la sortie d'erreur d'un programme pour une exception : on se fie au code de sortie.
        $ErrorActionPreference = 'Continue'
        & $chemin @Arguments | Out-Host
        $code = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $ancien
        Pop-Location
    }
    if ($code -ne 0) {
        if (-not $Erreur) { $Erreur = "$Programme a échoué" }
        throw "$Erreur (code $code)."
    }
}

function Capturer([string]$Programme, [string[]]$Arguments, [string]$Dossier = $Racine) {
    $chemin = Outil $Programme
    if (-not $chemin) { return $null }
    Push-Location -LiteralPath $Dossier
    $ancien = $ErrorActionPreference
    try {
        $ErrorActionPreference = 'SilentlyContinue'
        $texte = & $chemin @Arguments 2>$null
        if ($LASTEXITCODE -ne 0) { return $null }
        return (($texte | Out-String).Trim())
    } finally {
        $ErrorActionPreference = $ancien
        Pop-Location
    }
}

function Python {
    foreach ($nom in @('python', 'python3')) {
        $version = Capturer $nom @('--version')
        if ($version -match '^Python 3\.') { return $nom }
    }
    throw "Python 3 est introuvable. Lance d'abord 02-Installation-Dependances.ps1."
}

function Demander-OuiNon([string]$Question) { return ((Read-Host "$Question (o/N)") -match '^(o|oui)$') }

function Lancer-Etape([string]$Nom, [scriptblock]$Action) {
    $journal = Join-Path $Journaux ("{0}-{1}.log" -f (Get-Date -Format 'yyyyMMdd-HHmmss'), $Nom)
    $transcription = $false
    try { Start-Transcript -LiteralPath $journal | Out-Null; $transcription = $true } catch { }
    $code = 0
    try {
        Titre $Nom
        & $Action
    } catch {
        $code = 1
        Write-Host ''
        Write-Host "[ERREUR] $($_.Exception.Message)" -ForegroundColor Red
        Write-Host "Journal : $journal" -ForegroundColor Red
    } finally {
        if ($transcription) { try { Stop-Transcript | Out-Null } catch { } }
    }
    exit $code
}

# --- Fabrication sur GitHub ---------------------------------------------------
function Verifier-GitHub {
    if (-not (Outil 'gh')) { throw "GitHub CLI est introuvable. Lance d'abord 02-Installation-Dependances.ps1." }
    if ($null -eq (Capturer 'gh' @('auth', 'status'))) { throw "Tu n'es pas connecté à GitHub. Lance : gh auth login" }
}

function Suivre-Workflow([string]$Workflow, [string[]]$Options) {
    Verifier-GitHub
    $depot = (Lire-Config).depot
    $lire = @('run', 'list', '-R', $depot, '--workflow', $Workflow, '--event', 'workflow_dispatch', '--limit', '1', '--json', 'databaseId', '--jq', '.[0].databaseId')
    $avant = Capturer 'gh' $lire
    Executer 'gh' (@('workflow', 'run', $Workflow, '-R', $depot) + $Options) $Racine 'GitHub a refusé le lancement'
    $id = $null
    for ($essai = 0; $essai -lt 20 -and -not $id; $essai++) {
        Start-Sleep -Seconds 3
        $lu = Capturer 'gh' $lire
        if ($lu -and $lu -ne $avant) { $id = $lu }
    }
    if (-not $id) { throw "La compilation est lancée mais son numéro est introuvable. Regarde https://github.com/$depot/actions" }
    Write-Host "Suivi : https://github.com/$depot/actions/runs/$id"
    Executer 'gh' @('run', 'watch', $id, '-R', $depot, '--exit-status', '--interval', '30') $Racine 'La compilation GitHub a échoué'
    return $id
}

# --- Fabrication sur ce PC ----------------------------------------------------
function Preparer-Environnement([string]$Version) {
    $env:BUILD_CHANNEL = 'stable'; $env:BUILD_VERSION = $Version
    $env:FLUXER_OFFLINE = '1'; $env:FLUXER_DESKTOP_PRODUCTION = 'true'
    $env:ARCH = 'x64'; $env:ELECTRON_ARCH = 'x64'; $env:PLATFORM = 'windows'
    $env:CSC_IDENTITY_AUTO_DISCOVERY = 'false'
    $llvm = Join-Path $env:ProgramFiles 'LLVM\bin'
    if (Test-Path -LiteralPath $llvm) { $env:Path = "$llvm;$env:Path" }
}

function Compiler-Bureau([string]$Dossier) {
    if (-not (Test-Path -LiteralPath (Join-Path $Dossier 'fluxer_desktop'))) { throw "Sources absentes. Lance d'abord 01-Preparation.ps1." }
    $date = (Get-Date).ToUniversalTime()
    $version = '{0}.{1}{2:00}.{3}' -f $date.Year, $date.Month, $date.Day, [int]$date.ToString('HHmmss')
    Preparer-Environnement $version
    $bureau = Join-Path $Dossier 'fluxer_desktop'
    Titre 'Dépendances du projet'
    $env:NODE_ENV = 'development'
    Executer 'pnpm' @('install', '--frozen-lockfile') $bureau
    Executer 'pnpm' @('version', $version, '--no-git-tag-version', '--allow-same-version') $bureau
    $env:NODE_ENV = 'production'
    Titre "Interface, modules natifs et application ($version)"
    Executer 'node' @('scripts/build.mjs', '--shared-assets') $bureau "L'interface n'a pas pu être compilée"
    Executer 'node' @('scripts/build.mjs', '--use-shared-renderer') $bureau "Les modules natifs n'ont pas pu être compilés"
    Executer 'pnpm' @('exec', 'electron-builder', '--config', 'electron-builder.config.cjs', '--win', '--x64') $bureau "L'application n'a pas pu être assemblée"
    Ecrire-TexteUtf8 (Join-Path $bureau 'dist-electron\version-blavoro.txt') $version
    Reussi "Application : $(Join-Path $bureau 'dist-electron\win-unpacked')"
}
