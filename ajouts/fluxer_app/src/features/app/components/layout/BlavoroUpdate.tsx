// SPDX-License-Identifier: AGPL-3.0-or-later
// Ajout BLAVORO : version installée et bouton de mise à jour dans la barre de titre Windows.

import {getElectronAPI} from '@app/features/ui/utils/NativeUtils';
import {NATIVE_TITLEBAR_CLASS} from '@fluxer/desktop_ipc/src/NativeTitlebarShell';
import {ArrowsClockwiseIcon} from '@phosphor-icons/react';
import {useEffect, useState} from 'react';

export const BLAVORO_VERSION = '@@VERSION_COMPLETE@@';

interface EtatMiseAJour {
	installee: string;
	disponible: string;
	phase: 'repos' | 'verification' | 'telechargement' | 'prete';
	pourcent: number;
}

interface BlavoroAPI {
	blavoroMajEtat?: () => Promise<EtatMiseAJour>;
	blavoroMajVerifier?: () => Promise<void>;
}

const TEXTE = {fontSize: '12px', fontWeight: 600, marginInline: '6px', whiteSpace: 'nowrap', flexShrink: 0} as const;

function resume(etat: EtatMiseAJour | null): string {
	if (etat?.phase === 'telechargement') return `Téléchargement ${etat.pourcent} %`;
	if (etat?.phase === 'prete') return 'Mise à jour prête';
	return etat?.disponible ? `${etat.disponible} disponible` : '';
}

export function BlavoroUpdate() {
	const api = getElectronAPI() as BlavoroAPI | null;
	const lire = api?.blavoroMajEtat;
	const verifier = api?.blavoroMajVerifier;
	const [etat, setEtat] = useState<EtatMiseAJour | null>(null);
	const [occupe, setOccupe] = useState(false);
	const actif = occupe || etat?.phase === 'telechargement' || etat?.phase === 'verification';
	useEffect(() => {
		if (!lire) return;
		let monte = true;
		const rafraichir = () => {
			if (document.hidden) return;
			lire().then(
				(valeur) => {
					if (monte) setEtat(valeur);
				},
				() => undefined,
			);
		};
		rafraichir();
		const minuterie = window.setInterval(rafraichir, actif ? 1000 : 30000);
		window.addEventListener('focus', rafraichir);
		return () => {
			monte = false;
			window.clearInterval(minuterie);
			window.removeEventListener('focus', rafraichir);
		};
	}, [lire, actif]);
	if (!verifier) return null;
	const texte = resume(etat);
	const aide = actif ? 'Mise à jour en cours…' : 'Rechercher une mise à jour de BLAVORO';
	return (
		<>
			<span title="Version installée" style={TEXTE} data-flx="app.native-titlebar.blavoro-version">
				{BLAVORO_VERSION}
			</span>
			{texte && (
				<span role="status" style={TEXTE} data-flx="app.native-titlebar.blavoro-status">
					{texte}
				</span>
			)}
			<button
				type="button"
				className={NATIVE_TITLEBAR_CLASS.action}
				title={aide}
				aria-label={aide}
				aria-busy={actif}
				disabled={actif}
				data-flx="app.native-titlebar.blavoro-update"
				onClick={() => {
					setOccupe(true);
					verifier()
						.catch(() => undefined)
						.finally(() => setOccupe(false));
				}}
			>
				<ArrowsClockwiseIcon
					size={18}
					weight="bold"
					aria-hidden="true"
					data-flx="app.native-titlebar.blavoro-update.icon"
				/>
			</button>
		</>
	);
}
