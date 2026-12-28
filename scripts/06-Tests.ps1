# Teste le module de mise à jour sur ce PC. -Complet : ajoute les vérifications officielles de Fluxer sur GitHub.
param([switch]$Complet)
. (Join-Path $PSScriptRoot 'Commun.ps1')
Lancer-Etape '06-Tests' {
    if (-not (Test-Path -LiteralPath (Join-Path $Source 'fluxer_desktop\src\main\BlavoroUpdate.ts'))) { throw "Sources absentes. Lance d'abord 01-Preparation.ps1." }
    $env:SRC = $Source; $env:STUBS = '1'
    Executer 'node' @('--import', './tests/hook.mjs', '--test', 'tests/maj.test.mjs') $Racine 'Un test a échoué'
    Reussi 'Module de mise à jour'
    if ($Complet) {
        [void](Suivre-Workflow 'verifier.yml' @())
        Reussi 'Vérifications de Fluxer'
    }
    Write-Host 'Les essais à faire à la main (messages, vocal, partage d''écran…) sont dans docs\RAPPORT-TESTS.md.'
}
