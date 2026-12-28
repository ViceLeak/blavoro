#!/usr/bin/env python3
"""Transforme le code source de Fluxer (serveur, web, Windows) en application BLAVORO pour Windows.

Usage : python3 outils/renommer_pc.py dossier_de_fluxer
"""
import re, sys, subprocess
from commun import *

s = Source(sys.argv[1])
WIN = CFG["id_windows"]
SITE = f"https://{DOMAINE}"
PC = "fluxer_desktop"
APP = "fluxer_app/src"

# Utiliser le sélecteur natif uniquement sur l'écran de connexion Windows.
for nom_patch in ("changer-instance.patch", "mise-a-jour.patch"):
    patch = (RACINE / "outils" / nom_patch).read_bytes().replace(b"\r\n", b"\n")
    subprocess.run(["git", "apply", "--whitespace=nowarn", "-"], cwd=s.d, input=patch, check=True)
    s.modifies.update(re.findall(r"^\+\+\+ b/(.+)$", patch.decode(), flags=re.M))

import os
# Le numéro public reste distinct de la version technique de Velopack.
public = os.environ.get("BLAVORO_PUBLIC_VERSION", "1.0.0")
if not re.fullmatch(r"1\.0\.[0-9]+", public):
    raise SystemExit("Version publique BLAVORO invalide")
s.remplacer(f"{APP}/features/app/components/layout/NativeTitlebar.tsx",
    ("{platform === 'windows' && <BlavoroUpdateButton />}",
     """{platform === 'windows' && (
							<span title="Version installée" data-flx="app.native-titlebar.blavoro-version"
								style={{fontSize: '12px', fontWeight: 600, marginInline: '8px', whiteSpace: 'nowrap', flexShrink: 0}}>
								v""" + public + """
							</span>
						)}
						{platform === 'windows' && <BlavoroUpdateButton />}"""))
s.remplacer(f"{PC}/src/main/IpcHandlers.ts",
    ("const blavoroRepository =", f"const blavoroPublicVersion = '{public}';\nconst blavoroRepository ="),
    ("tag_name: string;", "tag_name: string;\n\t\t\tname?: string;"),
    ("const latest = match[1];", r"""const latest = match[1];
		const nextLabel = / pour Windows v(1\.0\.[0-9]+)$/.exec(release.name ?? '')?.[1] ?? 'mise à jour';"""),
    ("'Version installée · ' + current", "'Version installée · ' + blavoroPublicVersion"),
    ("`BLAVORO ${current} → ${latest}", "`BLAVORO ${blavoroPublicVersion} → ${nextLabel}"))


# État déjà contrôlé par le module de mise à jour. Pas de second appel HTTP.
s.remplacer(f"{PC}/src/main/IpcHandlers.ts",
    ("let blavoroDeferred =", "let blavoroAvailable = '';\nlet blavoroDeferred ="),
    ("if (blavoroVersionNumber(latest) <= blavoroVersionNumber(current)) {", """if (blavoroVersionNumber(latest) <= blavoroVersionNumber(current)) {
            blavoroAvailable = '';"""),
    ("if (automatic && (blavoroTimer === null || !blavoroVisible())) return;", """blavoroAvailable = nextLabel.startsWith('1.0.') ? nextLabel : '';
        if (automatic && (blavoroTimer === null || !blavoroVisible())) return;"""),
    ("message: 'Une mise à jour est disponible'", "message: blavoroAvailable ? `Version ${blavoroAvailable} disponible` : 'Une mise à jour est disponible'"),
    ("ipcMain.handle('blavoro-check-update',", """ipcMain.handle('blavoro-available', (event) => {
        requirePrivilegedRendererDocumentSender(event, 'blavoro-available');
        return blavoroAvailable;
    });
    ipcMain.handle('blavoro-check-update',"""),
    ("ipcMain.removeHandler('blavoro-check-update');", "ipcMain.removeHandler('blavoro-available');\n    ipcMain.removeHandler('blavoro-check-update');"))
s.remplacer(f"{PC}/src/preload/index.ts",
    ("{blavoroCheckUpdate: () => Promise<void>}", "{blavoroCheckUpdate: () => Promise<void>; blavoroAvailable: () => Promise<string>}"),
    ("blavoroCheckUpdate: () => ipcRenderer.invoke", "blavoroAvailable: () => ipcRenderer.invoke('blavoro-available'),\n    blavoroCheckUpdate: () => ipcRenderer.invoke"))
s.remplacer(f"{APP}/features/app/components/layout/NativeTitlebar.tsx",
    ("{blavoroCheckUpdate?: () => Promise<void>}", "{blavoroCheckUpdate?: () => Promise<void>; blavoroAvailable?: () => Promise<string>}"),
    ("const check = api?.blavoroCheckUpdate;", """const check = api?.blavoroCheckUpdate;
    const [available, setAvailable] = useState('');
    const readVersion = api?.blavoroAvailable;
    useEffect(() => {
        if (!readVersion) return;
        let active = true;
        const refresh = () => {
            if (!document.hidden) void readVersion().then(value => { if (active) setAvailable(value); }).catch(() => {});
        };
        refresh();
        const timer = window.setInterval(refresh, 30000);
        window.addEventListener('focus', refresh);
        document.addEventListener('visibilitychange', refresh);
        return () => { active = false; window.clearInterval(timer); window.removeEventListener('focus', refresh); document.removeEventListener('visibilitychange', refresh); };
    }, [readVersion, busy]);"""),
    ("'Rechercher une mise à jour de BLAVORO';", "available ? `Vérifier la mise à jour v${available}` : 'Rechercher une mise à jour de BLAVORO';"),
    ("<button\n\t\t\ttype=\"button\"\n\t\t\tclassName={NATIVE_TITLEBAR_CLASS.action}", """<>
        {available && <span role="status" style={{flexShrink: 0, fontSize: '12px', marginInline: '5px', whiteSpace: 'nowrap', fontWeight: 600}}>v{available} disponible</span>}
        <button
            type="button"
            className={NATIVE_TITLEBAR_CLASS.action}"""),
    ('data-flx="app.native-titlebar.blavoro-update.icon" />\n\t\t</button>', 'data-flx="app.native-titlebar.blavoro-update.icon" />\n\t\t</button></>'))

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
