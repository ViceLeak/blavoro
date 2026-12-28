# Vérifie ou compile Fluxer SANS modification : c'est la référence.
# Par défaut : vérifications officielles sur GitHub, sur le code original et sur BLAVORO. -Local : compile sur ce PC.
param([switch]$Local)
. (Join-Path $PSScriptRoot 'Commun.ps1')
Lancer-Etape '03-Compilation-Originale' {
    if ($Local) {
        Attention 'Compiler sur ce PC est expérimental : Fluxer fabrique son interface sous Linux.'
        Compiler-Bureau $Original
        Executer 'git' @('checkout', '--quiet', '--', '.') $Original
    } else {
        [void](Suivre-Workflow 'verifier.yml' @())
        Reussi "Le code original et BLAVORO passent les vérifications de Fluxer."
    }
}
