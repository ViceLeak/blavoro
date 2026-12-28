#!/usr/bin/env python3
"""Transforme le code source de Fluxer (serveur, web, Windows) en application BLAVORO pour Windows.

Usage : python3 outils/renommer_pc.py dossier_de_fluxer
"""
import os, re, sys, subprocess
from commun import *

s = Source(sys.argv[1])
WIN = CFG["id_windows"]
SITE = f"https://{DOMAINE}"
PC = "fluxer_desktop"
APP = "fluxer_app/src"

# Bouton « Changer d'instance » sur l'écran de connexion Windows.
patch = (RACINE / "outils" / "changer-instance.patch").read_bytes().replace(b"\r\n", b"\n")
subprocess.run(["git", "apply", "--whitespace=nowarn", "-"], cwd=s.d, input=patch, check=True)
s.modifies.update(re.findall(r"^\+\+\+ b/(.+)$", patch.decode(), flags=re.M))

# Fichiers propres à BLAVORO. Le numéro public vient de la publication GitHub (voir compiler.yml).
public = os.environ.get("BLAVORO_PUBLIC_VERSION") or CFG["serie_version"] + ".0"
if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", public):
    raise SystemExit("Version publique BLAVORO invalide")
VALEURS = {
    "@@VERSION_PUBLIQUE@@": public,
    "@@VERSION_COMPLETE@@": f"{CFG['phase']} {public}".strip(),
    "@@PHASE@@": CFG["phase"],
    "@@DEPOT@@": CFG["depot"],
    "@@ID_PAQUET@@": f"{WIN}_desktop",
    "@@CLE_PUBLIQUE@@": CFG["cle_publique_maj"],
}
for source in sorted((RACINE / "ajouts").rglob("*.ts*")):
    texte = source.read_text("utf-8")
    for jeton, valeur in VALEURS.items():
        texte = texte.replace(jeton, valeur)
    if "@@" in texte:
        raise SystemExit(f"{source.name} : une valeur n'a pas été remplacée")
    f = source.relative_to(RACINE / "ajouts")
    if (s.d / f).exists():
        raise SystemExit(f"{f} existe maintenant dans Fluxer : renomme l'ajout BLAVORO")
    s.octets(f, texte.encode("utf-8"))

# Mises à jour : raccorder le module BLAVORO aux points d'entrée de Fluxer.
s.remplacer(f"{PC}/src/main/IpcHandlers.ts",
    ("import {DesktopBrowserHandoff} from", "import {cleanupBlavoroUpdate, registerBlavoroUpdate} from '@electron/main/BlavoroUpdate';\nimport {DesktopBrowserHandoff} from"),
    ("export function registerIpcHandlers(): void {\n", "export function registerIpcHandlers(): void {\n\tregisterBlavoroUpdate();\n"),
    ("export function cleanupIpcHandlers(_options: {quitting?: boolean} = {}): void {\n",
     "export function cleanupIpcHandlers(_options: {quitting?: boolean} = {}): void {\n\tcleanupBlavoroUpdate();\n"))
s.remplacer(f"{PC}/src/preload/index.ts",
    ("const api: ElectronAPI = {\n", """const api: ElectronAPI & {
	blavoroMajEtat: () => Promise<unknown>;
	blavoroMajVerifier: () => Promise<void>;
} = {
	blavoroMajEtat: () => ipcRenderer.invoke('blavoro-maj-etat'),
	blavoroMajVerifier: () => ipcRenderer.invoke('blavoro-maj-verifier'),
"""))
s.remplacer(f"{APP}/features/app/components/layout/NativeTitlebar.tsx",
    ("import {NativeDownloads} from", "import {BlavoroUpdate} from '@app/features/app/components/layout/BlavoroUpdate';\nimport {NativeDownloads} from"),
    ("\t\t\t\t\t\t{!isSystemTitleBarActive() && <NativeWindowControls",
     "\t\t\t\t\t\t{platform === 'windows' && <BlavoroUpdate />}\n\t\t\t\t\t\t{!isSystemTitleBarActive() && <NativeWindowControls"))
# Version BLAVORO toujours visible dans les paramètres, au-dessus des versions techniques de Fluxer.
s.remplacer(f"{APP}/features/app/components/dialogs/components/ClientInfo.tsx",
    ("import Config from", "import {BLAVORO_VERSION} from '@app/features/app/components/layout/BlavoroUpdate';\nimport Config from"),
    ("\t\t\t\t\t{desktopBuildLabel && <span",
     f"\t\t\t\t\t<span data-flx=\"app.client-info.blavoro\">{NOM} {{BLAVORO_VERSION}}</span>\n\t\t\t\t\t{{desktopBuildLabel && <span"))

# Langue par défaut, tant que l'utilisateur n'en a pas choisi une autre.
if CFG["langue"]:
    s.remplacer(f"{APP}/app/I18n.ts",
        ("function detectPreferredLocale(", f"const BLAVORO_LOCALE: string = '{CFG['langue']}';\n\nfunction detectPreferredLocale("),
        ("\tconst nativeLocale = getNativeLocaleIdentifier();\n", "\tconst nativeLocale = BLAVORO_LOCALE || getNativeLocaleIdentifier();\n"))

# Cohabitation : ne pas prendre les liens fluxer:// à l'appli Fluxer si elle est déjà installée.
s.remplacer(f"{PC}/src/main/DeepLinks.ts",
    ("\tif (app.isPackaged) {\n\t\tapp.setAsDefaultProtocolClient(APP_PROTOCOL);",
     f"""\tconst autreAppli =
\t\tprocess.platform === 'win32' && !app.isDefaultProtocolClient(APP_PROTOCOL)
\t\t\t? app.getApplicationNameForProtocol(APP_PROTOCOL_SCHEME + '//')
\t\t\t: '';
\tif (app.isPackaged && (autreAppli === '' || autreAppli.includes('{NOM}'))) {{
\t\tapp.setAsDefaultProtocolClient(APP_PROTOCOL);"""))

# Palette : uniquement par le système de couleurs de Fluxer, qui génère toutes les variables CSS.
P = {k: tsl(v) for k, v in CFG["palette"].items()}


def famille(nom, couleur):
    h, sat, _ = P[couleur]
    return (rf"(\n\t{nom}: \{{hue: )\d+(, saturation: )\d+", rf"\g<1>{h}\g<2>{sat}")


# La luminosité haute est calculée pour que le 2e niveau (position 0,16) tombe sur « fond_secondaire ».
bas = P["fond"][2]
haut = round(bas + (P["fond_secondaire"][2] - bas) / (1 - 0.84 ** 2), 1)
s.motif(f"{APP}/features/theme/utils/ColorSystemPalette.ts",
        famille("neutralDark", "fond_secondaire"), famille("brand", "principale"), famille("link", "accent"),
        famille("accentPurple", "secondaire"), famille("statusOnline", "succes"),
        famille("statusIdle", "avertissement"), famille("statusDanger", "erreur"),
        (r"(darkSurface: \{\n\t\tfamily: 'neutralDark',\n\t\trange: )\[5, 24\]", rf"\g<1>[{bas}, {haut}]"))
lum = P["principale"][2]
s.remplacer("fluxer_app/scripts/GenerateColorSystem.ts",
    ("{name: '--brand-primary', family: 'brand', lightness: 55,", f"{{name: '--brand-primary', family: 'brand', lightness: {lum},"))
for f in (f"{APP}/rail/RailApp.module.css", f"{APP}/tabstrip/StripApp.module.css"):
    s.remplacer(f, ("--brand-primary: #4641d9;", f"--brand-primary: {CFG['palette']['principale']};"))
s.remplacer(f"{APP}/features/app/components/layout/AuthLayout.module.css",
    ("--auth-hero-from: #4641d9;", f"--auth-hero-from: {CFG['palette']['principale']};"))
s.remplacer(f"{PC}/src/splash/index.css",
    ("--brand: #4641d9;", f"--brand: {CFG['palette']['principale']};"),
    ("--brand-bright: #5b56e8;", f"--brand-bright: {CFG['palette']['secondaire']};"),
    ("--window-background: #1a1a1a;", f"--window-background: {CFG['palette']['fond']};"))

# En mode hors ligne, le gestionnaire de modules ne journalise pas la version servie.
# Publier la version lue dans renderer/version.json pour le test de démarrage.
ancre = "\tlet launchBlocked = false;"
s.remplacer(f"{PC}/src/main/Bootstrap.ts", (ancre, """\tif (!modulesEnabled && HAS_OFFLINE_RENDERER && BUNDLED_RENDERER_VERSION) {
\t\tlogger.info(
\t\t\t`Serving the renderer: source=bundled version=${BUNDLED_RENDERER_VERSION} bundled=${BUNDLED_RENDERER_VERSION}`,
\t\t);
\t}
""" + ancre))

# 1. Le serveur « officiel » de l'appli devient celui de BLAVORO.
f = "fluxer_common/js/fluxer-instance-bootstrap/src/OfficialInstance.ts"
t = s.lire(f)
t = t.replace("OFFICIAL_INSTANCE_NAME = 'Fluxer'", f"OFFICIAL_INSTANCE_NAME = '{NOM}'")
t = t.replace("'https://feedback.fluxer.com'", f"'{SITE}'")
t = re.sub(r"\n\t'\*\.fluxer\.dev',|\n\t'fluxer\.dev',|\n\t'(\*\.)?fluxerstatus\.com',|\n\t'fluxer\.gg',|\n\t'fluxer\.gift',", "", t)
t = t.replace("'https://fluxer.gg/invite'", f"'{SITE}/invite'").replace("'https://fluxer.gg'", f"'{SITE}/invite'")
t = t.replace("'https://fluxer.gift/gift'", f"'{SITE}/gift'").replace("'https://fluxer.gift'", f"'{SITE}/gift'")
t = re.sub(r"OFFICIAL_DESKTOP_PASSKEY_RP_IDS: ReadonlyArray<string> = Object\.freeze\(\[[^\]]*\]\)",
           f"OFFICIAL_DESKTOP_PASSKEY_RP_IDS: ReadonlyArray<string> = Object.freeze(['{DOMAINE}', '{'.'.join(DOMAINE.split('.')[-2:])}'])", t)
# Les images d'illustration restent chez Fluxer : le serveur auto-hébergé ne les fournit pas forcément.
t = t.replace("https://fluxer.app/static/img", "@@IMG@@")
t = re.sub(r"(?:(?:web|api|canary)\.)*fluxer\.(?:com|app)", DOMAINE, t)
t = t.replace("@@IMG@@", "https://fluxer.app/static/img")
s.ecrire(f, t)
reste = [l for l in t.splitlines() if re.search(r"fluxer\.(com|app|gg|gift|dev)", l) and "HOSTED_MEDIA" not in l]
if reste:
    raise SystemExit("OfficialInstance.ts : adresses Fluxer restantes :\n" + "\n".join(reste))

s.remplacer(f"{PC}/src/main/DesktopRuntimeDiscovery.ts",
            ("return getLaunchInstanceEndpointOverride();", f"return getLaunchInstanceEndpointOverride() ?? '{SITE}/api';"))
s.remplacer(f"{PC}/src/common/Constants.ts",
            ("'https://web.fluxer.app'", f"'{SITE}'"),
            ("stable: 'https://fluxer.com/download'", f"stable: '{SITE}'"),
            ("STABLE_MIGRATED_APP_ORIGIN = 'https://fluxer.com'", f"STABLE_MIGRATED_APP_ORIGIN = '{SITE}'"))
s.motif(f"{PC}/src/main/LocalAppCSP.ts",
        (r"(https|wss)://(?:\*\.)?fluxer\.(?:app|com|media)", rf"\1://{DOMAINE}"))
s.remplacer(f"{PC}/src/main/Menu.ts", ("'https://fluxer.com'", f"'{SITE}'"))

# 2. Aucune mise à jour venant de Fluxer : elle remplacerait BLAVORO par l'appli officielle.
s.remplacer(f"{PC}/src/main/ShellDownloadFormats.ts", ("stable: 'https://pkgs.fluxer.com'", f"stable: '{SITE}/telechargements'"))

# 3. Identité Windows : installée à côté de Fluxer, sans jamais le remplacer.
s.remplacer(f"{PC}/src/common/DesktopIdentity.ts",
            ("stable: 'Fluxer',", f"stable: '{NOM}',"),
            ("stable: 'fluxer_desktop'", f"stable: '{WIN}_desktop'"),
            ("stable: 'Fluxer.Fluxer'", f"stable: '{WIN}.{WIN}'"),
            ("{48EEF21B-F3AE-431E-8CF2-386FFB2143F2}", CFG["clsid_windows"]),
            ("WINDOWS_SHORTCUT_AUTHOR = 'Fluxer Platform AB'", f"WINDOWS_SHORTCUT_AUTHOR = '{CFG['editeur']}'"),
            ("WINDOWS_LEGACY_SQUIRREL_ID = 'fluxer_app'", f"WINDOWS_LEGACY_SQUIRREL_ID = '{WIN}_app'"))
s.remplacer(f"{PC}/src/common/UserDataPath.ts", ("stable: 'fluxer'", f"stable: '{WIN}'"))
s.remplacer(f"{PC}/scripts/release-check.mjs",
            ("stable: 'fluxer'", f"stable: '{WIN}-distro'"),
            ("/^fluxer/iu", f"/^{NOM}/iu"))
s.remplacer(f"{PC}/src/main/FluxerAudioIdentity.ts",
            ("FALLBACK_PRODUCT_NAMES = ['Fluxer',", f"FALLBACK_PRODUCT_NAMES = ['{NOM}', 'Fluxer',"))
s.remplacer(f"{PC}/electron-builder.config.cjs",
            ("productName: 'Fluxer',", f"productName: '{NOM}',"),
            ("artifactProductName: 'Fluxer',", f"artifactProductName: '{NOM}',"),
            ("appId: 'app.fluxer',", f"appId: '{CFG['id_android']}',"),
            ("copyright: 'Copyright © 2026 Fluxer Platform AB'",
             f"copyright: '{NOM}, version modifiée de Fluxer. Copyright © 2026 Fluxer Platform AB'"))
s.remplacer(f"{PC}/package.json",
            ('"author": "Fluxer Platform AB <support@fluxer.com>"', f'"author": "{CFG["editeur"]}"'),
            ('"homepage": "https://fluxer.com"', f'"homepage": "{SITE}"'))
s.remplacer(f"{PC}/src/splash/index.html", ("<title>Fluxer Updater</title>", f"<title>{NOM}</title>"))

# 4. Nom visible dans l'interface.
s.remplacer(f"{APP}/features/app/config/ProductConstants.ts", ("PRODUCT_NAME = 'Fluxer'", f"PRODUCT_NAME = '{NOM}'"))
s.remplacer(f"{APP}/features/app/config/I18nDisplayConstants.ts",
            ("`${PRODUCT_NAME} Labs`", "'Fluxer Labs'"),
            ("DESKTOP_ENTRY_NAME = 'Fluxer'", f"DESKTOP_ENTRY_NAME = '{NOM}'"),
            ("stable: 'https://fluxer.com/download'", f"stable: '{SITE}'"),
            ("LINK_PREVIEW_EXAMPLE_URL = 'https://fluxer.com'", f"LINK_PREVIEW_EXAMPLE_URL = '{SITE}'"),
            ("'https://play.google.com/store/apps/details?id=com.fluxer'", f"'{SITE}'"))
if CFG["email_support"]:
    s.remplacer(f"{APP}/features/app/config/I18nDisplayConstants.ts", ("'support@fluxer.com'", f"'{CFG['email_support']}'"))
# Le fond et le logo réglés dans le panneau d'administration restent utilisés à la connexion.
s.remplacer(f"{APP}/features/auth/InstanceBranding.ts",
            ("backdropUrl: isOfficial ? null : resolveUrl(branding.sign_in_backdrop_url)",
             "backdropUrl: resolveUrl(branding.sign_in_backdrop_url)"))

for f in (f"{PC}/src/main/MainI18n.ts",):
    s.ecrire(f, re.sub(r"(?<=: )(['\"]).*?\1(?=,?$)", lambda m: renommer(m.group(0)), s.lire(f), flags=re.M))

nb = 0
for po in sorted((s.d / APP / "features/i18n/locales").glob("*/messages.po")):
    lignes, cle, garde = po.read_text("utf-8").split("\n"), "", True
    for i, l in enumerate(lignes):
        if l.startswith("msgid "):
            cle, garde = l, bool(GARDER.search(l))
        elif l.startswith("msgstr ") and not garde and "Fluxer" in cle:
            neuf = renommer(l)
            nb += neuf != l
            lignes[i] = neuf
    s.ecrire(po.relative_to(s.d), "\n".join(lignes))
if nb < 500:
    raise SystemExit(f"Seulement {nb} traductions renommées : le format des traductions de Fluxer a changé.")

# 5. Logos.
rond = f'<circle cx="256" cy="256" r="256" fill="{COULEUR}"/>'
s.ecrire(f"{APP}/media/images/fluxer-logo-color.svg", svg(rond + symbole()))
s.ecrire(f"{APP}/media/images/fluxer-wordmark.svg", svg(f'<path fill="currentColor" d="{TEXTE}"/>', BOITE_TEXTE))
s.ecrire(f"{APP}/media/images/fluxer-logo-wordmark-monochrome.svg", svg(f'<path fill="currentColor" d="{TEXTE}"/>', BOITE_TEXTE))
s.motif(f"{APP}/features/ui/components/icons/FluxerIconMark.tsx", (r'\bd="M121\.272[^"]+"', f'd="{SYMBOLE}"'))
s.ecrire(f"{PC}/src/splash/symbol.svg", svg(rond + symbole(), attributs=' width="512" height="512"'))
ic = f"{PC}/build_resources/icons-stable"
for n in (16, 24, 32, 48, 64, 128, 256, 512, 1024):
    s.octets(f"{ic}/{n}x{n}.png", en_octets(icone(n), "PNG"))
s.octets(f"{ic}/icon.png", en_octets(icone(512), "PNG"))
s.octets(f"{ic}/icon.ico", ico())
for n, suffixe in ((16, ""), (32, "@2x")):
    s.octets(f"{ic}/FluxerTrayTemplate{suffixe}.png", en_octets(dessiner(svg(symbole("#000", 1.6)), n), "PNG"))

print(f"{NOM} pour Windows : {len(s.modifies)} fichiers modifiés, {nb} traductions renommées, serveur {SITE}")
