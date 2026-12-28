# Publie une nouvelle version. Tous les utilisateurs de BLAVORO reçoivent alors la proposition de mise à jour.
# -CreerCle : active la signature des mises à jour (à faire une seule fois).
param([switch]$CreerCle)
. (Join-Path $PSScriptRoot 'Commun.ps1')
Lancer-Etape '12-Preparation-Release' {
    $config = Lire-Config
    Verifier-GitHub
    if ($CreerCle) {
        if ($config.cle_publique_maj) { throw 'Une clé existe déjà. La remplacer bloquerait les mises à jour des applications installées.' }
        $fichier = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Blavoro-cle-privee-mises-a-jour.txt'
        if (Test-Path -LiteralPath $fichier) { throw "$fichier existe déjà." }
        $code = "const k=require('crypto').generateKeyPairSync('ed25519');console.log(k.publicKey.export({format:'der',type:'spki'}).toString('base64'));console.log(k.privateKey.export({format:'der',type:'pkcs8'}).toString('base64'))"
        $cles = (Capturer 'node' @('-e', $code)) -split '\r?\n'
        if ($cles.Count -ne 2) { throw 'La clé n''a pas pu être créée.' }
        Ecrire-TexteUtf8 $fichier $cles[1]
        $cles[1] | & (Outil 'gh') secret set MAJ_CLE_PRIVEE -R $config.depot
        if ($LASTEXITCODE -ne 0) { throw "GitHub a refusé le secret. La clé est dans $fichier." }
        $texte = [IO.File]::ReadAllText($FichierConfig)
        Ecrire-TexteUtf8 $FichierConfig ($texte.Replace('"cle_publique_maj": ""', '"cle_publique_maj": "' + $cles[0] + '"'))
        Reussi 'Signature activée. Envoie blavoro.config.json sur GitHub (git commit puis git push).'
        Attention "Garde une copie de $fichier hors de ce PC. Ne la partage jamais : sans elle, plus de mise à jour possible."
        return
    }

    if (Capturer 'git' @('status', '--porcelain') $Racine) { throw 'Des changements ne sont pas enregistrés. Fais git commit puis git push avant de publier.' }
    $local = Capturer 'git' @('rev-parse', 'HEAD') $Racine
    $distant = Capturer 'gh' @('api', "repos/$($config.depot)/commits/main", '--jq', '.sha')
    if (-not $local -or $local -ne $distant) { throw 'Ce dossier ne correspond pas à la branche main sur GitHub. Envoie tes changements avant de publier.' }
    if (-not $config.cle_publique_maj) { Attention 'La signature des mises à jour n''est pas activée (option -CreerCle).' }

    $lignes = New-Object Collections.Generic.List[string]
    Write-Host 'Nouveautés, une par ligne. Ligne vide pour terminer.'
    while ($true) {
        $ligne = Read-Host '-'
        if (-not $ligne) { break }
        $lignes.Add($ligne.Replace('"', "'").Replace('|', '/').Trim())
    }
    if ($lignes.Count -eq 0) { throw 'Il faut au moins une nouveauté.' }
    Write-Host ''
    $lignes | ForEach-Object { Write-Host "- $_" }
    if ((Read-Host "Tous les utilisateurs recevront cette version. Écris PUBLIER pour confirmer") -cne 'PUBLIER') { Write-Host 'Rien n''a été publié.'; return }
    [void](Suivre-Workflow 'compiler.yml' @('-f', 'applis=Windows', '-f', 'publier=true', '-f', "nouveautes=$($lignes -join '|')"))
    Reussi "Version publiée : https://github.com/$($config.depot)/releases/latest"
}
