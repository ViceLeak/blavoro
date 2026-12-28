// SPDX-License-Identifier: AGPL-3.0-or-later
// Ajout BLAVORO : mises à jour Windows depuis les publications GitHub de BLAVORO.

import {createHash, createPublicKey, verify} from 'node:crypto';
import {createWriteStream, readFileSync, writeFileSync} from 'node:fs';
import {mkdtemp, readFile, rm} from 'node:fs/promises';
import {createRequire} from 'node:module';
import {join} from 'node:path';
import {pipeline} from 'node:stream/promises';
import {createChildLogger} from '@electron/common/Logger';
import {isPortableMode} from '@electron/common/UserDataPath';
import {requirePrivilegedRendererDocumentSender} from '@electron/main/PrivilegedRendererDocuments';
import {getMainWindow} from '@electron/main/Window';
import {app, dialog, ipcMain, shell} from 'electron';

// Valeurs écrites par outils/renommer_pc.py à partir de blavoro.config.json.
const VERSION_PUBLIQUE = '@@VERSION_PUBLIQUE@@';
const PHASE = '@@PHASE@@';
const DEPOT = '@@DEPOT@@';
const ID_PAQUET = '@@ID_PAQUET@@';
const CLE_PUBLIQUE = '@@CLE_PUBLIQUE@@';

const INSTALLATEUR = 'Blavoro-Windows-Setup.exe';
const MANIFESTE = 'releases.win.json';
const SIGNATURE = 'releases.win.json.sig';
const TITRE = 'Mises à jour de BLAVORO';
const HEURE = 60 * 60 * 1000;
const ESSAIS_MAX = 2;
const FREQUENCES = [
	{nom: 'Toutes les 4 heures', heures: 4},
	{nom: 'Une fois par jour', heures: 24},
	{nom: 'Au démarrage seulement', heures: 0},
];

const journal = createChildLogger('BlavoroUpdate');

interface Fichier {
	id: number;
	name: string;
	state: string;
	size: number;
	digest?: string;
}

interface Publication {
	tag_name: string;
	name?: string;
	body?: string;
	draft: boolean;
	prerelease: boolean;
	assets: Array<Fichier>;
}

interface Reglages {
	heures: number;
	cible: string;
	essais: number;
}

export interface EtatMiseAJour {
	installee: string;
	disponible: string;
	phase: 'repos' | 'verification' | 'telechargement' | 'prete';
	pourcent: number;
}

const etat: EtatMiseAJour = {
	installee: libelle(VERSION_PUBLIQUE),
	disponible: '',
	phase: 'repos',
	pourcent: 0,
};
let enCours: Promise<void> | null = null;
let minuterie: ReturnType<typeof setTimeout> | null = null;
let reportee = '';
let rappelerApres = 0;
let appliquerALaFermeture: (() => void) | null = null;

function libelle(version: string): string {
	return PHASE ? `${PHASE} ${version}` : version;
}

function numero(version: string): number {
	if (!/^\d{4}\.\d{3,4}\.\d{1,6}$/.test(version)) throw new Error('Version technique invalide');
	const [annee, jour, heure] = version.split('.').map(Number);
	return (annee ?? 0) * 1e10 + (jour ?? 0) * 1e6 + (heure ?? 0);
}

function cheminReglages(): string {
	return join(app.getPath('userData'), 'blavoro-mises-a-jour.json');
}

function lireReglages(): Reglages {
	try {
		const lu = JSON.parse(readFileSync(cheminReglages(), 'utf8')) as Partial<Reglages>;
		return {
			heures: FREQUENCES.some((f) => f.heures === lu.heures) ? (lu.heures as number) : 4,
			cible: typeof lu.cible === 'string' ? lu.cible : '',
			essais: Number.isSafeInteger(lu.essais) ? (lu.essais as number) : 0,
		};
	} catch {
		return {heures: 4, cible: '', essais: 0};
	}
}

function ecrireReglages(changement: Partial<Reglages>): void {
	try {
		writeFileSync(cheminReglages(), JSON.stringify({...lireReglages(), ...changement}));
	} catch (erreur) {
		journal.warn('Réglages de mise à jour non enregistrés', erreur);
	}
}

function nouveautes(publication: Publication): string {
	const bloc = /<!-- nouveautes -->([\s\S]*?)<!-- \/nouveautes -->/.exec(publication.body ?? '')?.[1]?.trim();
	if (!bloc) return 'Aucune note de version n’a été publiée pour cette version.';
	return bloc.length > 1500 ? `${bloc.slice(0, 1500)}…` : bloc;
}

function fenetreVisible(): boolean {
	const fenetre = getMainWindow();
	return !!fenetre && !fenetre.isDestroyed() && fenetre.isVisible() && !fenetre.isMinimized() && fenetre.isFocused();
}

function avancer(fraction: number): void {
	etat.pourcent = Math.max(0, Math.min(100, Math.round(fraction * 100)));
	const fenetre = getMainWindow();
	if (fenetre && !fenetre.isDestroyed()) fenetre.setProgressBar(fraction);
}

async function telecharger(
	fichier: Fichier,
	version: string,
	dossier: string,
	progression?: (fraction: number) => void,
): Promise<void> {
	if (
		!Number.isSafeInteger(fichier.id) ||
		fichier.id <= 0 ||
		fichier.state !== 'uploaded' ||
		!Number.isSafeInteger(fichier.size) ||
		fichier.size <= 0 ||
		!/^sha256:[a-f0-9]{64}$/i.test(fichier.digest ?? '') ||
		!/^([a-z0-9._-]+\.nupkg|releases\.win\.json(\.sig)?)$/i.test(fichier.name)
	) {
		throw new Error('Métadonnées de publication invalides');
	}
	const adresses = [
		`https://api.github.com/repos/${DEPOT}/releases/assets/${fichier.id}`,
		`https://github.com/${DEPOT}/releases/download/windows-${version}/${fichier.name}`,
	];
	for (const adresse of adresses) {
		const reponse = await fetch(adresse, {
			headers: {Accept: 'application/octet-stream', 'User-Agent': 'Blavoro-Windows'},
			signal: AbortSignal.timeout(fichier.name.endsWith('.nupkg') ? 1800000 : 30000),
		});
		if (!reponse.ok || !reponse.body) {
			await reponse.body?.cancel();
			if (adresse === adresses[0] && [403, 404, 429].includes(reponse.status)) continue;
			throw new Error(`HTTP ${reponse.status} · ${fichier.name}`);
		}
		const corps = reponse.body;
		const empreinte = createHash('sha256');
		let recus = 0;
		async function* morceaux() {
			const lecteur = corps.getReader();
			try {
				for (;;) {
					const lot = await lecteur.read();
					if (lot.done) break;
					recus += lot.value.byteLength;
					if (recus > fichier.size) throw new Error('Taille excessive');
					empreinte.update(lot.value);
					progression?.(recus / fichier.size);
					yield lot.value;
				}
			} finally {
				await lecteur.cancel().catch(() => undefined);
			}
		}
		await pipeline(morceaux(), createWriteStream(join(dossier, fichier.name), {flags: 'wx'}));
		if (recus !== fichier.size || `sha256:${empreinte.digest('hex')}` !== fichier.digest?.toLowerCase()) {
			throw new Error('Intégrité incorrecte');
		}
		return;
	}
	throw new Error('Fichier indisponible');
}

// Le manifeste contient l'empreinte SHA-256 du paquet : le signer protège donc aussi le paquet.
async function verifierSignature(publication: Publication, version: string, dossier: string): Promise<void> {
	if (!CLE_PUBLIQUE) return;
	const fichier = publication.assets.find((item) => item.name === SIGNATURE);
	if (!fichier || fichier.size > 1024) throw new Error('Signature absente');
	await telecharger(fichier, version, dossier);
	const cle = createPublicKey({key: Buffer.from(CLE_PUBLIQUE, 'base64'), format: 'der', type: 'spki'});
	const signature = Buffer.from((await readFile(join(dossier, SIGNATURE), 'utf8')).trim(), 'base64');
	if (!verify(null, await readFile(join(dossier, MANIFESTE)), cle, signature)) throw new Error('Signature refusée');
}

async function choisirFrequence(): Promise<void> {
	const actuelle = lireReglages().heures;
	const reponse = await dialog.showMessageBox({
		title: TITRE,
		type: 'question',
		message: 'Quand rechercher les mises à jour ?',
		detail: `Réglage actuel : ${FREQUENCES.find((f) => f.heures === actuelle)?.nom}`,
		buttons: [...FREQUENCES.map((f) => f.nom), 'Annuler'],
		cancelId: FREQUENCES.length,
		noLink: true,
	});
	const choix = FREQUENCES[reponse.response];
	if (!choix) return;
	ecrireReglages({heures: choix.heures});
	programmer(choix.heures * HEURE);
}

async function afficherAJour(): Promise<void> {
	const reponse = await dialog.showMessageBox({
		title: TITRE,
		type: 'info',
		message: 'BLAVORO est à jour.',
		detail: `Version installée : ${etat.installee}`,
		buttons: ['OK', 'Fréquence de vérification…'],
		defaultId: 0,
		cancelId: 0,
		noLink: true,
	});
	if (reponse.response === 1) await choisirFrequence();
}

async function proposer(publication: Publication, disponible: string, taille: number, note: string): Promise<boolean> {
	const portable = isPortableMode();
	for (;;) {
		const reponse = await dialog.showMessageBox({
			title: TITRE,
			type: 'info',
			message: 'Une nouvelle version est disponible.',
			detail: `Version installée : ${etat.installee}\nVersion disponible : ${disponible}\nTéléchargement : ${Math.ceil(taille / 1048576)} Mo${note}`,
			buttons: [portable ? 'Ouvrir la page de téléchargement' : 'Télécharger la mise à jour', 'Voir les nouveautés', 'Plus tard'],
			defaultId: 0,
			cancelId: 2,
			noLink: true,
		});
		if (reponse.response === 2) return false;
		if (reponse.response === 0) {
			if (!portable) return true;
			await shell.openExternal(`https://github.com/${DEPOT}/releases/tag/${publication.tag_name}`);
			return false;
		}
		await dialog.showMessageBox({
			title: TITRE,
			type: 'info',
			message: `Nouveautés de BLAVORO ${disponible}`,
			detail: nouveautes(publication),
			buttons: ['Retour'],
		});
	}
}

async function verifier(automatique: boolean): Promise<void> {
	const actuelle = app.getVersion();
	let etape = 'Lecture de la publication GitHub';
	let accepte = false;
	let dossier: string | undefined;
	if (appliquerALaFermeture) {
		if (!automatique) {
			await dialog.showMessageBox({
				title: TITRE,
				type: 'info',
				message: 'La mise à jour est prête.',
				detail: 'Elle s’installera quand tu quitteras BLAVORO (menu de la zone de notification, puis Quitter).',
			});
		}
		return;
	}
	etat.phase = 'verification';
	try {
		const reponse = await fetch(`https://api.github.com/repos/${DEPOT}/releases/latest`, {
			headers: {Accept: 'application/vnd.github+json', 'User-Agent': 'Blavoro-Windows'},
			signal: AbortSignal.timeout(15000),
			redirect: 'error',
		});
		if (!reponse.ok) throw new Error(`GitHub ${reponse.status}`);
		const publication = (await reponse.json()) as Publication;
		const cible = /^windows-(\d{4}\.\d{3,4}\.\d{1,6})$/.exec(publication.tag_name)?.[1];
		if (
			!cible ||
			publication.draft ||
			publication.prerelease ||
			!publication.assets.some((item) => item.name === INSTALLATEUR && item.state === 'uploaded' && item.size > 0)
		) {
			throw new Error('Publication Windows non reconnue');
		}
		if (numero(cible) <= numero(actuelle)) {
			etat.disponible = '';
			etat.phase = 'repos';
			ecrireReglages({cible: '', essais: 0});
			if (!automatique) await afficherAJour();
			return;
		}
		const publique = / pour Windows v(\d+\.\d+\.\d+)$/.exec(publication.name ?? '')?.[1];
		const disponible = publique ? libelle(publique) : cible;
		etat.disponible = disponible;
		const memoire = lireReglages();
		const essais = memoire.cible === cible ? memoire.essais : 0;
		// Après deux installations sans effet, on ne relance plus la mise à jour toute seule.
		if (automatique && essais >= ESSAIS_MAX) return;
		if (automatique && cible === reportee && Date.now() < rappelerApres) return;

		etape = 'Vérification du manifeste';
		const manifeste = publication.assets.find((item) => item.name === MANIFESTE);
		if (!manifeste || manifeste.size > 1048576) throw new Error('Manifeste absent ou trop volumineux');
		dossier = await mkdtemp(join(app.getPath('temp'), 'blavoro-maj-'));
		await telecharger(manifeste, cible, dossier);
		await verifierSignature(publication, cible, dossier);

		const note =
			essais > 0 ? '\n\nLa dernière installation de cette version n’a pas abouti. Tu peux réessayer.' : '';
		if (isPortableMode()) {
			const archive = publication.assets.find((item) => item.name === 'Blavoro-Portable.zip');
			etat.phase = 'repos';
			if (!(await proposer(publication, disponible, archive?.size ?? 0, note))) {
				reportee = cible;
				rappelerApres = Date.now() + 24 * HEURE;
			}
			return;
		}

		etape = 'Lecture du paquet';
		const {UpdateManager} = createRequire(import.meta.url)('velopack') as typeof import('velopack');
		const gestionnaire = new UpdateManager(dossier, {
			AllowVersionDowngrade: false,
			MaximumDeltasBeforeFallback: -1,
			ExplicitChannel: 'win',
		});
		if (
			gestionnaire.isPortable() ||
			gestionnaire.getCurrentVersion() !== actuelle ||
			gestionnaire.getAppId() !== ID_PAQUET
		) {
			throw new Error('Installation non reconnue');
		}
		const miseAJour = await gestionnaire.checkForUpdatesAsync();
		if (!miseAJour || miseAJour.IsDowngrade || miseAJour.DeltasToTarget?.length) throw new Error('Version incompatible');
		const paquet = miseAJour.TargetFullRelease;
		const fichier = publication.assets.find((item) => item.name === paquet.FileName && item.state === 'uploaded');
		if (
			paquet.PackageId !== ID_PAQUET ||
			paquet.Version !== cible ||
			paquet.Type !== 'Full' ||
			!paquet.FileName.startsWith(`${ID_PAQUET}-`) ||
			!paquet.FileName.endsWith('-full.nupkg') ||
			!fichier ||
			fichier.size !== paquet.Size ||
			!/^[a-f0-9]{64}$/i.test(paquet.SHA256) ||
			fichier.digest?.toLowerCase() !== `sha256:${paquet.SHA256.toLowerCase()}`
		) {
			throw new Error('Paquet ou empreinte incompatible');
		}
		if (automatique && (minuterie === null || !fenetreVisible())) return;
		if (!(await proposer(publication, disponible, fichier.size, note))) {
			reportee = cible;
			rappelerApres = Date.now() + 24 * HEURE;
			return;
		}
		accepte = true;
		etape = 'Téléchargement';
		etat.phase = 'telechargement';
		avancer(0);
		await telecharger(fichier, cible, dossier, (fraction) => avancer(fraction * 0.9));
		etape = 'Préparation';
		await gestionnaire.downloadUpdateAsync(miseAJour, (pourcent) => avancer(0.9 + pourcent / 1000));

		etat.phase = 'prete';
		etape = 'Installation';
		const appliquer = (redemarrer: boolean) => {
			ecrireReglages({cible, essais: essais + 1});
			gestionnaire.waitExitThenApplyUpdate(miseAJour, true, redemarrer);
		};
		const choix = await dialog.showMessageBox({
			title: TITRE,
			type: 'info',
			message: `BLAVORO ${disponible} est prêt.`,
			detail: 'Redémarrer interrompt les appels en cours. Tes réglages et ta connexion sont conservés.',
			buttons: ['Redémarrer maintenant', 'Installer à la fermeture'],
			defaultId: 0,
			cancelId: 1,
			noLink: true,
		});
		if (choix.response === 0) {
			appliquer(true);
			app.quit();
			return;
		}
		appliquerALaFermeture = () => appliquer(false);
		app.once('will-quit', () => {
			try {
				appliquerALaFermeture?.();
			} catch (erreur) {
				journal.error('Installation à la fermeture impossible', erreur);
			}
		});
	} catch (erreur) {
		journal.error('Échec de la mise à jour', etape, erreur);
		etat.phase = 'repos';
		if (automatique && !accepte) return;
		await dialog.showMessageBox({
			title: TITRE,
			type: 'warning',
			message: `La mise à jour a échoué : ${etape.toLowerCase()}.`,
			detail: `${erreur instanceof Error ? erreur.message : String(erreur)}\n\nTa version ${etat.installee} reste installée. Vérifie ta connexion et l’espace disque, puis réessaie.`,
		});
	} finally {
		if (etat.phase === 'verification') etat.phase = 'repos';
		const fenetre = getMainWindow();
		if (fenetre && !fenetre.isDestroyed()) fenetre.setProgressBar(-1);
		if (dossier) await rm(dossier, {recursive: true, force: true}).catch(() => undefined);
	}
}

function demander(automatique: boolean): Promise<void> {
	enCours ??= verifier(automatique).finally(() => {
		enCours = null;
	});
	return enCours;
}

function programmer(delai: number): void {
	if (minuterie !== null) clearTimeout(minuterie);
	minuterie = null;
	if (delai <= 0) return;
	minuterie = setTimeout(() => {
		if (!fenetreVisible()) {
			programmer(60000);
			return;
		}
		void demander(true)
			.catch((erreur) => journal.error('Vérification automatique', erreur))
			.finally(() => {
				if (minuterie !== null) programmer(lireReglages().heures * HEURE);
			});
	}, delai);
}

export function registerBlavoroUpdate(): void {
	if (process.platform !== 'win32') return;
	if (app.isPackaged && !process.argv.includes('--fluxer-portable')) programmer(45000);
	ipcMain.handle('blavoro-maj-etat', (event): EtatMiseAJour => {
		requirePrivilegedRendererDocumentSender(event, 'blavoro-maj-etat');
		return {...etat};
	});
	ipcMain.handle('blavoro-maj-verifier', (event) => {
		requirePrivilegedRendererDocumentSender(event, 'blavoro-maj-verifier');
		return demander(false);
	});
}

export function cleanupBlavoroUpdate(): void {
	if (minuterie !== null) clearTimeout(minuterie);
	minuterie = null;
	ipcMain.removeHandler('blavoro-maj-etat');
	ipcMain.removeHandler('blavoro-maj-verifier');
}
