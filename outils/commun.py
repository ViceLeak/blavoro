"""Fonctions partagées par les scripts de renommage."""
import base64, colorsys, hashlib, io, json, os, shutil, re, subprocess, tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CFG = json.loads((RACINE / "blavoro.config.json").read_text("utf-8"))
NOM, DOMAINE, COULEUR = CFG["nom"], CFG["domaine"], CFG["couleur"]

for cle, motif in {
    "nom": r"[A-Za-z0-9][A-Za-z0-9 _-]{0,29}",
    "domaine": r"[a-z0-9-]+(\.[a-z0-9-]+)+",
    "couleur": r"#[0-9A-Fa-f]{6}",
    "id_android": r"[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+",
    "id_windows": r"[a-z][a-z0-9_]*",
    "clsid_windows": r"\{[0-9A-F]{8}(-[0-9A-F]{4}){3}-[0-9A-F]{12}\}",
    "depot": r"[A-Za-z0-9-]+/[A-Za-z0-9._-]+",
    "phase": r"(Alpha|Beta|)",
    "serie_version": r"[0-9]+\.[0-9]+",
    "langue": r"([a-z]{2}(-[A-Z]{2})?|)",
    "cle_publique_maj": r"([A-Za-z0-9+/]{58,62}={0,2}|)",
}.items():
    if not re.fullmatch(motif, CFG[cle]):
        raise SystemExit(f"blavoro.config.json : la valeur de « {cle} » n'est pas valable : {CFG[cle]!r}")
for cle, valeur in CFG["palette"].items():
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", valeur):
        raise SystemExit(f"blavoro.config.json : la couleur « {cle} » n'est pas valable : {valeur!r}")
if CFG["cle_publique_maj"] and len(base64.b64decode(CFG["cle_publique_maj"])) != 44:
    raise SystemExit("blavoro.config.json : « cle_publique_maj » n'est pas une clé publique Ed25519.")


def tsl(hexa):
    """Teinte (degrés), saturation (%) et luminosité (%) d'une couleur #RRVVBB."""
    r, v, b = (int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, v, b)
    return round(h * 360), round(s * 100), round(l * 100, 1)


class Source:
    """Un dossier de code source Fluxer. Chaque remplacement doit trouver sa cible."""

    def __init__(self, dossier):
        self.d = Path(dossier).resolve()
        self.modifies = set()

    def lire(self, f):
        return (self.d / f).read_text("utf-8")

    def ecrire(self, f, texte):
        (self.d / f).write_bytes(texte.encode("utf-8"))
        self.modifies.add(str(f))

    def remplacer(self, f, *paires):
        t = self.lire(f)
        for avant, apres in paires:
            if avant not in t:
                raise SystemExit(f"{f} : texte introuvable, Fluxer a changé ce fichier : {avant!r}")
            t = t.replace(avant, apres)
        self.ecrire(f, t)

    def motif(self, f, *paires):
        t = self.lire(f)
        for avant, apres in paires:
            t, n = re.subn(avant, lambda m, a=apres: m.expand(a) if "\\" in a else a, t, flags=re.S | re.M)
            if n == 0:
                raise SystemExit(f"{f} : motif introuvable, Fluxer a changé ce fichier : {avant!r}")
        self.ecrire(f, t)

    def octets(self, f, contenu):
        p = self.d / f
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(contenu)
        self.modifies.add(str(f))


# --- Textes -----------------------------------------------------------------
# Phrases qui parlent vraiment de Fluxer (l'entreprise, le logiciel serveur, ses
# services) : les renommer les rendrait fausses.
GARDER = re.compile(
    r"Fluxer Platform AB|Fluxer Labs|Creator of Fluxer|Fluxer staff|rexctl|FLUXER_|(?<!official )Fluxer instance"
    r"|Fluxer release|newer version of Fluxer than|to update Fluxer|wordmark|Fluxer icon|Fluxer's indigo"
    r"|Fluxer variable|redirected the request|[Pp]ush relay|Push relay|Fluxer relay|error tracker"
    r"|[Pp]rivacy [Pp]olicy|crash report|[Ff]ix bugs|#operators|for iPhone|from Google Play|Plutonium"
)
_NOM = re.compile(r"(?<![A-Za-z/._\-@#])Fluxer[a-zà-ž]{0,4}(?![A-Za-z])")


def renommer(phrase):
    return _NOM.sub(NOM, phrase)


# --- Images -----------------------------------------------------------------
def _chemin_svg(nom):
    t = (RACINE / "logo" / nom).read_text("utf-8")
    boite = re.search(r'viewBox="([^"]+)"', t)
    chemins = re.findall(r'<path[^>]*\sd="([^"]+)"', t)
    if not boite or len(chemins) != 1:
        raise SystemExit(f"logo/{nom} doit contenir un viewBox et un seul <path>.")
    return boite.group(1), chemins[0]


BOITE_SYMBOLE, SYMBOLE = _chemin_svg("symbole.svg")
BOITE_TEXTE, TEXTE = _chemin_svg("texte.svg")
if BOITE_SYMBOLE != "0 0 512 512":
    raise SystemExit("logo/symbole.svg doit avoir viewBox=\"0 0 512 512\".")


def svg(corps, boite="0 0 512 512", attributs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="{boite}"{attributs}>{corps}</svg>\n'


def dessiner(source_svg, taille):
    """Dessine le SVG avec rsvg-convert ou, s'il est absent (Windows), relit l'image déjà enregistrée dans logo/rendu."""
    from PIL import Image
    rendu = RACINE / "logo" / "rendu" / f"{hashlib.sha256(source_svg.encode()).hexdigest()[:16]}-{taille}.png"
    if not shutil.which("rsvg-convert"):
        if not rendu.exists():
            raise SystemExit("Le logo ou sa couleur a changé : lance d'abord ce script sous Linux (ou WSL) avec "
                             "librsvg2-bin et la variable BLAVORO_ENREGISTRER_RENDU=1, ou ajoute logo/icone.png.")
        return Image.open(rendu).convert("RGBA")
    with tempfile.NamedTemporaryFile("w", suffix=".svg", encoding="utf-8") as f:
        f.write(source_svg)
        f.flush()
        png = subprocess.run(["rsvg-convert", "-w", str(taille), "-h", str(taille), f.name],
                             check=True, capture_output=True).stdout
    if os.environ.get("BLAVORO_ENREGISTRER_RENDU"):
        rendu.parent.mkdir(exist_ok=True)
        rendu.write_bytes(png)
    return Image.open(io.BytesIO(png)).convert("RGBA")


def symbole(couleur="#fff", echelle=1.0):
    m = 256 * (1 - echelle)
    return f'<g transform="translate({m} {m}) scale({echelle})"><path fill="{couleur}" d="{SYMBOLE}"/></g>'


def icone(taille):
    """Icône complète : logo/icone.png si elle existe, sinon symbole blanc sur rond de couleur."""
    from PIL import Image
    perso = RACINE / "logo" / "icone.png"
    if perso.exists():
        return Image.open(perso).convert("RGBA").resize((taille, taille), Image.LANCZOS)
    return dessiner(svg(f'<circle cx="256" cy="256" r="256" fill="{COULEUR}"/>' + symbole()), taille)


def en_octets(image, fmt, **options):
    b = io.BytesIO()
    image.save(b, fmt, **options)
    return b.getvalue()


def ico(tailles=(16, 24, 32, 48, 64, 128, 256)):
    return en_octets(icone(256), "ICO", sizes=[(t, t) for t in tailles])
