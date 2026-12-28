# Installe les outils manquants avec winget. -Local ajoute ceux qu'il faut pour compiler sur ce PC.
param([switch]$Local)
. (Join-Path $PSScriptRoot 'Commun.ps1')
Lancer-Etape '02-Installation-Dependances' {
    Actualiser-Path
    if (-not (Outil 'winget')) { throw "winget est introuvable. Installe « Programme d'installation d'application » depuis le Microsoft Store." }

    function Installer([string]$Nom, [string]$Id, [string[]]$Options = @()) {
        Attention "$Nom manque : installation. Windows peut demander ton accord."
        Executer 'winget' (@('install', '--id', $Id, '--exact', '--source', 'winget', '--accept-package-agreements', '--accept-source-agreements') + $Options) $Racine "L'installation de $Nom a échoué"
        Actualiser-Path
    }

    if (Outil 'git') { Reussi 'Git' } else { Installer 'Git' 'Git.Git' }
    if (Outil 'gh') { Reussi 'GitHub CLI' } else { Installer 'GitHub CLI' 'GitHub.cli' }
    $python = $null
    try { $python = Python } catch { }
    if (-not $python) { Installer 'Python 3' 'Python.Python.3.13'; $python = Python }
    Reussi (Capturer $python @('--version'))
    if ($null -eq (Capturer $python @('-c', 'import PIL'))) {
        Executer $python @('-m', 'pip', 'install', '--user', 'pillow') $Racine "L'installation de Pillow a échoué"
    }
    Reussi 'Pillow'

    $node = Capturer 'node' @('--version')
    if (-not $node) { Installer 'Node.js' 'OpenJS.NodeJS'; $node = Capturer 'node' @('--version') }
    if ($node -match '^v26\.') { Reussi "Node.js $node" } else { Attention "Node.js $node est installé. Fluxer est prévu pour la version 26 : une compilation sur ce PC peut échouer." }

    if (-not $Local) {
        Write-Host ''
        Write-Host 'Tout est prêt pour compiler avec GitHub. Pour compiler sur ce PC, relance avec -Local.'
        return
    }
    if (Outil 'rustup') { Reussi 'Rust' } else { Installer 'Rust' 'Rustlang.Rustup' }
    Executer 'rustup' @('toolchain', 'install', '1.100.1', '--profile', 'minimal', '--target', 'wasm32-unknown-unknown', '--target', 'x86_64-pc-windows-msvc')
    if (Test-Path -LiteralPath (Join-Path $env:ProgramFiles 'LLVM\bin\clang.exe')) { Reussi 'LLVM' } else { Installer 'LLVM' 'LLVM.LLVM' }
    $sdk = Capturer 'dotnet' @('--list-sdks')
    if ($sdk -match '(?m)^10\.') { Reussi '.NET SDK 10' } else { Installer '.NET SDK 10' 'Microsoft.DotNet.SDK.10' }
    $vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
    $msvc = $null
    if (Test-Path -LiteralPath $vswhere) { $msvc = & $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath }
    if ($msvc) { Reussi 'Visual Studio Build Tools' } else {
        Installer 'Visual Studio Build Tools (plusieurs Go)' 'Microsoft.VisualStudio.2022.BuildTools' @('--override', '--quiet --wait --norestart --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended')
    }
    $attendu = (Get-Content -LiteralPath (Join-Path $Original 'package.json') -Raw -ErrorAction SilentlyContinue)
    if ($attendu -match '"packageManager":\s*"pnpm@([0-9.]+)"') { $pnpm = $Matches[1] } else { $pnpm = '11.27.0' }
    if ((Capturer 'pnpm' @('--version')) -eq $pnpm) { Reussi "pnpm $pnpm" } else {
        Executer 'npm' @('install', '--global', "pnpm@$pnpm") $Racine "L'installation de pnpm a échoué"
        Actualiser-Path
    }
    Reussi 'Outils de compilation prêts'
}
