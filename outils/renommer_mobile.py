#!/usr/bin/env python3
"""Transforme le code source de l'appli mobile de Fluxer en application BLAVORO pour Android.

Usage : python3 outils/renommer_mobile.py dossier_de_flutter_client
"""
import json, re, sys
from commun import *
from PIL import Image, ImageChops

s = Source(sys.argv[1])
SITE = f"https://{DOMAINE}"
ID = CFG["id_android"]
RES = "android/app/src/main/res"

# 1. Serveur par défaut.
s.remplacer("lib/core/instance/instance_constants.dart",
            ("'https://fluxer.com/api/v1'", f"'{SITE}/api'"),
            ("'wss://gateway.fluxer.com'", f"'wss://{DOMAINE}/gateway'"),
            ("defaultInstanceInputUrl = 'fluxer.com'", f"defaultInstanceInputUrl = '{DOMAINE}'"),
            ("'https://fluxer.com/terms'", f"'{SITE}/terms'"),
            ("'https://fluxer.com/privacy'", f"'{SITE}/privacy'"),
            ("defaultProductName = 'Fluxer'", f"defaultProductName = '{NOM}'"))
s.motif("lib/core/instance/instance_constants.dart",
        (r"officialInstanceHosts = <String>\{[^}]*\}", f"officialInstanceHosts = <String>{{'{DOMAINE}'}}"))
s.remplacer("lib/core/instance/instance_endpoints.dart",
            ("defaultMedia = 'https://fluxerusercontent.com'", f"defaultMedia = '{SITE}/media'"),
            ("defaultStaticCdn = 'https://fluxerstatic.com'", f"defaultStaticCdn = '{SITE}'"),
            ("defaultInvite = 'https://fluxer.app'", f"defaultInvite = '{SITE}/invite'"),
            ("defaultGift = 'https://fluxer.app/gift'", f"defaultGift = '{SITE}/gift'"),
            ("defaultWebApp = 'https://web.fluxer.app'", f"defaultWebApp = '{SITE}'"))
s.remplacer("lib/features/auth/data/passkey_relying_party.dart",
            ("kPasskeyMigrationRpId = 'fluxer.com'", f"kPasskeyMigrationRpId = '{DOMAINE}'"))

# 2. Liens reconnus par l'appli.
for f, nom, chemin in (
    ("lib/features/guilds/utils/invites/link_parser.dart", "kOfficialInviteUrlBases", "invite"),
    ("lib/features/guilds/utils/invites/link_parser.dart", "_officialMessageInviteUrlBases", "invite"),
    ("lib/features/gifts/utils/gift_code_utils.dart", "kOfficialGiftUrlBases", "gift"),
    ("lib/features/themes/utils/shared_theme_links.dart", "kOfficialThemeUrlBases", "theme"),
):
    s.motif(f, (rf"{nom} = <String>\[[^\]]*\]", f"{nom} = <String>['{SITE}/{chemin}']"))
s.motif("lib/core/deep_links/path_policy.dart",
        (r"kOfficialAppLinkHosts = <String>\{[^}]*\}", f"kOfficialAppLinkHosts = <String>{{'{DOMAINE}'}}"))
s.motif("lib/core/utils/channel_jump_link.dart",
        (r"kOfficialChannelJumpHosts = <String>\{[^}]*\}", f"kOfficialChannelJumpHosts = <String>{{'{DOMAINE}'}}"))
s.motif("lib/shared/external_links/external_link_utils.dart",
        (r"implicitlyTrustedDomains = <String>\[[^\]]*\]", f"implicitlyTrustedDomains = <String>['{DOMAINE}', '*.{DOMAINE}']"))
s.motif("lib/shared/markdown/fluxer_markdown_adapter.dart", (r"https://fluxer\.app(?=[$/])", SITE))
s.remplacer("lib/core/constants/external_urls.dart", ("'https://fluxer.com/download'", f"'{SITE}'"))
if CFG["email_support"]:
    s.remplacer("lib/core/constants/contact_emails.dart", ("'support@fluxer.com'", f"'{CFG['email_support']}'"))

# 3. Identité Android : installée à côté de Fluxer. Le « namespace » interne com.fluxer ne change pas.
s.remplacer("android/app/build.gradle.kts",
            ('applicationId = "com.fluxer"', f'applicationId = "{ID}"'),
            ('manifestPlaceholders["appLabel"] = "Fluxer"', f'manifestPlaceholders["appLabel"] = "{NOM}"'),
            ('manifestPlaceholders["appIconAliasPrefix"] = "com.fluxer.MainActivity"',
             f'manifestPlaceholders["appIconAliasPrefix"] = "{ID}.MainActivity"'))
f = "android/app/src/main/AndroidManifest.xml"
s.motif(f, (r'^[^\n]*android:host="web\.canary\.fluxer\.app"[^\n]*\n', ""),
        (r'android:host="web\.fluxer\.app"', f'android:host="{DOMAINE}"'),
        (r'android:scheme="https" android:host="fluxer\.gg"', f'android:scheme="https" android:host="{DOMAINE}" android:pathPrefix="/invite"'))

# 4. Textes affichés.
anglais = json.loads(s.lire("lib/l10n/fluxer_en.arb"))
GARDER_CLES = re.compile(r"^(push|notificationsPush|advancedCrash|observability|operatorPass|premium|store|instanceOutdated|instanceRequires)")
nb = 0
for arb in sorted((s.d / "lib/l10n").glob("fluxer_*.arb")):
    lignes = arb.read_text("utf-8").split("\n")
    for i, l in enumerate(lignes):
        m = re.match(r'( {2,4}"([A-Za-z0-9_]+)": )(".*)$', l)
        if not m or "Fluxer" not in l:
            continue
        en = anglais.get(m[2], "")
        if not isinstance(en, str) or GARDER.search(en) or GARDER_CLES.match(m[2]):
            continue
        neuf = m[1] + renommer(m[3])
        nb += neuf != l
        lignes[i] = neuf
    texte = "\n".join(lignes)
    json.loads(texte)
    s.ecrire(arb.relative_to(s.d), texte)
if nb < 300:
    raise SystemExit(f"Seulement {nb} traductions renommées : le format des traductions de Fluxer a changé.")

# 5. Logos.
VECTEUR = '<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android"\n    android:width="{t}dp"\n    android:height="{t}dp"\n    android:viewportWidth="{v}"\n    android:viewportHeight="{v}">\n{c}</vector>\n'
ROND = "M256,0a256,256 0,1 1,0 512a256,256 0,1 1,0 -512Z"


def vecteur(t, v, echelle, decalage, *chemins):
    c = "".join(f'        <path android:fillColor="{coul}" android:pathData="{d}"/>\n' for coul, d in chemins)
    return VECTEUR.format(t=t, v=v, c=f'    <group android:scaleX="{echelle}" android:scaleY="{echelle}"\n        android:translateX="{decalage}" android:translateY="{decalage}">\n{c}    </group>\n')


BLANC = "@android:color/white"
avant_plan = vecteur(108, 108, 0.140625, 18, (BLANC, SYMBOLE))
for n in ("ic_launcher_foreground", "ic_launcher_monochrome", "fluxer_icon_default_brutalist_foreground",
          "fluxer_icon_default_canary_brutalist_foreground", "fluxer_icon_greyscale_foreground"):
    s.lire(f"{RES}/drawable/{n}.xml")
    s.ecrire(f"{RES}/drawable/{n}.xml", avant_plan)
s.ecrire(f"{RES}/drawable/ic_stat_fluxer.xml", vecteur(24, 512, 1.6, -153.6, (BLANC, SYMBOLE)))
marque = (("@color/splash_brand", ROND), ("@color/splash_symbol", SYMBOLE))
s.ecrire(f"{RES}/drawable/splash_logo.xml", vecteur(85, 512, 1, 0, *marque))
s.ecrire(f"{RES}/drawable/splash_icon.xml", vecteur(288, 288, 0.166015625, 101.5, *marque))
s.motif(f"{RES}/values/colors.xml", (r'(name="splash_brand">)#[0-9A-Fa-f]{6}', rf"\g<1>{COULEUR}"))
s.motif(f"{RES}/values/ic_launcher_background.xml", (r"#[0-9A-Fa-f]{6}", COULEUR))
s.motif(f"{RES}/values/fluxer_icon_default_brutalist_background.xml", (r"#[0-9A-Fa-f]{6}", COULEUR))

A = "assets/images"
s.ecrire(f"{A}/fluxer-symbol.svg", svg(f'<path fill="#fff" d="{SYMBOLE}"/>'))
s.ecrire(f"{A}/fluxer-logo-monochrome.svg",
         svg(f'<circle cx="256" cy="256" r="236" stroke="currentColor" stroke-width="40"/><path fill="currentColor" d="{SYMBOLE}"/>'))
for n in ("fluxer-logo-text.svg", "fluxer-logo-wordmark-monochrome.svg"):
    s.ecrire(f"{A}/{n}", svg(f'<path fill="currentColor" d="{TEXTE}"/>', BOITE_TEXTE))
carre = f'<rect width="512" height="512" fill="{COULEUR}"/>'
s.octets(f"{A}/app_icon.png", en_octets(
    icone(1024) if (RACINE / "logo/icone.png").exists() else dessiner(svg(carre + symbole()), 1024), "PNG"))

# Icônes au choix (réglages > icône de l'appli) : mêmes fonds, avec le symbole BLAVORO.
ARC = '<linearGradient id="a" x1="0" y1="100" x2="0" y2="412" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#FF5F6D"/><stop offset=".3" stop-color="#FFC371"/><stop offset=".55" stop-color="#47E891"/><stop offset=".8" stop-color="#3FA9F5"/><stop offset="1" stop-color="#A259FF"/></linearGradient>'
P108 = 72 / 108  # le symbole occupe la zone visible de l'icône


def calque(variante, taille):
    if variante == "rainbow":
        corps = ARC + symbole("url(#a)", P108)
    elif variante == "chromatic_aberration":
        corps = "".join(f'<g transform="translate({x} 0)" style="mix-blend-mode:screen">{symbole(c, P108)}</g>'
                        for x, c in ((-9, "#ff2d55"), (9, "#00e5ff"), (0, "#ffffff")))
    else:
        corps = symbole("#fff", P108)
    return dessiner(svg(corps), taille)


def fond(variante, taille):
    variante = {"default_canary": "default_canary_brutalist"}.get(variante, variante)
    p = s.d / RES / f"mipmap-xxxhdpi/fluxer_icon_{variante}_background.webp"
    if p.exists():
        return Image.open(p).convert("RGBA").resize((taille, taille), Image.LANCZOS)
    n = "ic_launcher_background" if variante == "default" else f"fluxer_icon_{variante}_background"
    return Image.new("RGBA", (taille, taille), re.search(r"#[0-9A-Fa-f]{6}", s.lire(f"{RES}/values/{n}.xml"))[0])


def complete(variante, masque):
    """Fond + symbole, découpé selon la forme de l'icône d'origine."""
    t = masque.width
    grand = round(t * 1.5)
    if variante == "default" and (RACINE / "logo/icone.png").exists():
        im = icone(t)
    else:
        im = Image.alpha_composite(fond(variante, grand), calque(variante, grand))
        m = (grand - t) // 2
        im = im.crop((m, m, m + t, m + t))
    im.putalpha(ImageChops.multiply(im.getchannel("A"), masque.convert("RGBA").getchannel("A")))
    return im


VARIANTES = ("starfield", "sweden", "waves", "greyscale", "rainbow", "chromatic_aberration",
             "default_brutalist", "greyscale_brutalist", "default_canary_brutalist")
for dossier in sorted((s.d / RES).glob("mipmap-*dpi")):
    for v in ("default",) + VARIANTES:
        base = "ic_launcher" if v == "default" else f"fluxer_icon_{v}"
        for suffixe in ("", "_round"):
            p = dossier / f"{base}{suffixe}.webp"
            if p.exists():
                s.octets(p.relative_to(s.d), en_octets(complete(v, Image.open(p)), "WEBP", quality=92))
        p = dossier / f"{base}_foreground.webp"
        if p.exists():
            s.octets(p.relative_to(s.d), en_octets(calque(v, Image.open(p).width), "WEBP", quality=92))
for v in ("default", "default_canary") + VARIANTES:
    p = s.d / A / f"app_icon_previews/android/{v}.png"
    s.octets(p.relative_to(s.d), en_octets(complete(v, Image.open(p).convert("RGBA")), "PNG"))

print(f"{NOM} pour Android : {len(s.modifies)} fichiers modifiés, {nb} traductions renommées, serveur {SITE}")
