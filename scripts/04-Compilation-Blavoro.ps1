# Fabrique BLAVORO pour Windows, sans rien publier. Par défaut sur GitHub (environ 25 minutes). -Local : sur ce PC.
param([switch]$Local)
. (Join-Path $PSScriptRoot 'Commun.ps1')
Lancer-Etape '04-Compilation-Blavoro' {
    if ($Local) {
        Attention 'Compiler sur ce PC est expérimental : Fluxer fabrique son interface sous Linux.'
        Compiler-Bureau $Source
        return
    }
    $id = Suivre-Workflow 'compiler.yml' @('-f', 'applis=Windows', '-f', 'publier=false')
    $dossier = Join-Path $Sortie $id
    Executer 'gh' @('run', 'download', $id, '-R', (Lire-Config).depot, '--name', 'appli-windows', '--dir', $dossier) $Racine 'Téléchargement impossible'
    Reussi "Installateur et version portable : $dossier"
}
