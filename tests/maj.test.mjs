import {test} from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import crypto from 'node:crypto';
Object.defineProperty(process,'platform',{value:'win32'});
const src=fs.readFileSync(process.env.SRC+'/fluxer_desktop/src/main/BlavoroUpdate.ts','utf8');
const {publicKey,privateKey}=crypto.generateKeyPairSync('ed25519');const autre=crypto.generateKeyPairSync('ed25519').privateKey;
const h=b=>crypto.createHash('sha256').update(b).digest('hex');
const V=/VERSION_PUBLIQUE = '([\d.]+)'/.exec(src)[1];const I=`Alpha ${V}`;
let n=0;
async function cas({version='2026.1228.100000',latest='2026.1229.90000',rep=[],portable=false,signe=false,cleSig=privateKey,sansSig=false,corrompu=false,reglages,panne=false}={}){
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'t-'));
 const T=globalThis.T={version,dir,rep:[...rep],portable,dialogs:[],ipc:{},log:[],err:[],barre:[],garde:0};
 if(reglages)fs.writeFileSync(dir+'/blavoro-mises-a-jour.json',JSON.stringify(reglages));
 const nup=crypto.randomBytes(300000),fn=`blavoro_desktop-${latest}-full.nupkg`;
 const man=Buffer.from(JSON.stringify({Assets:[{PackageId:'blavoro_desktop',Version:latest,Type:'Full',FileName:fn,Size:nup.length,SHA256:h(nup).toUpperCase()}]}));
 const F={'Blavoro-Windows-Setup.exe':Buffer.from('x'),'releases.win.json':man,[fn]:nup,'Blavoro-Portable.zip':Buffer.alloc(3e6)};
 if(!sansSig)F['releases.win.json.sig']=Buffer.from(crypto.sign(null,man,cleSig).toString('base64'));
 const noms=Object.keys(F);const assets=noms.map((name,i)=>({id:i+1,name,state:'uploaded',size:F[name].length,digest:'sha256:'+h(F[name])}));
 if(corrompu){F[fn]=Buffer.from(nup);F[fn][5]^=1}
 globalThis.fetch=async u=>{ if(panne)throw new Error('réseau coupé'); if(u.endsWith('/latest'))return Response.json({tag_name:'windows-'+latest,name:'BLAVORO Alpha pour Windows v1.0.3',body:'a<!-- nouveautes -->\n- Correctif X\n<!-- /nouveautes -->',draft:false,prerelease:false,assets});
  return new Response(F[noms[+u.split('/').pop()-1]])};
 const f=path.join(process.env.SRC,'fluxer_desktop/src/main',`Test${process.pid}_${n++}.ts`);
 fs.writeFileSync(f,signe?src.replace("CLE_PUBLIQUE = ''",`CLE_PUBLIQUE: string = '${publicKey.export({format:'der',type:'spki'}).toString('base64')}'`):src);
 // electron est un module partagé : on recharge un bouchon neuf par cas
 const e=await import('electron');const prop={T:{get:()=>globalThis.T}};
 try{const m=await import(f);m.registerBlavoroUpdate();await T.ipc['blavoro-maj-verifier']({});T.etat=T.ipc['blavoro-maj-etat']({});m.cleanupBlavoroUpdate();assert.deepEqual(Object.keys(T.ipc),[]);T.app=e.app}finally{fs.rmSync(f)}
 try{T.reg=JSON.parse(fs.readFileSync(dir+'/blavoro-mises-a-jour.json'))}catch{}
 T.restes=fs.readdirSync(dir).filter(x=>x.startsWith('blavoro-maj-'));return T}
const M=T=>T.dialogs.map(d=>d.message);
test('déjà à jour',async()=>{const T=await cas({latest:'2026.1228.100000'});assert.deepEqual(M(T),['BLAVORO est à jour.']);assert.ok(T.dialogs[0].detail.includes(I))});
test('jamais de retour en arrière',async()=>{const T=await cas({latest:'2026.1227.235959'});assert.deepEqual(M(T),['BLAVORO est à jour.'])});
test('les deux versions, nouveautés, téléchargement, redémarrage',async()=>{const T=await cas({rep:[1,0,0,0]});
 assert.ok(T.dialogs[0].detail.includes(`installée : ${I}\nVersion disponible : Alpha 1.0.3`));assert.deepEqual(T.dialogs[0].buttons,['Télécharger la mise à jour','Voir les nouveautés','Plus tard']);
 assert.equal(T.dialogs[1].detail,'- Correctif X');assert.deepEqual(T.log,['apply 2026.1229.90000 redemarrer=true','quit']);assert.equal(T.barre.at(-1),-1);assert.ok(T.barre.some(v=>v>0.3&&v<=0.9));assert.equal(T.reg.essais,1);assert.deepEqual(T.restes,[]);assert.ok(T.garde>=2)});
test('installer à la fermeture',async()=>{const T=await cas({rep:[0,1]});assert.deepEqual(T.log,[]);assert.equal(T.etat.phase,'prete');T.app.emit('will-quit');assert.deepEqual(T.log,['apply 2026.1229.90000 redemarrer=false'])});
test('plus tard',async()=>{const T=await cas({rep:[2]});assert.deepEqual(T.log,[]);assert.equal(T.etat.disponible,'Alpha 1.0.3');assert.equal(T.etat.phase,'repos')});
test('paquet corrompu refusé',async()=>{const T=await cas({rep:[0],corrompu:true});assert.match(M(T).at(-1),/échoué : téléchargement/);assert.match(T.dialogs.at(-1).detail,/Intégrité incorrecte/);assert.deepEqual(T.log,[]);assert.deepEqual(T.restes,[])});
test('réseau coupé : message clair, version gardée',async()=>{const T=await cas({panne:true});assert.ok(T.dialogs[0].detail.includes('réseau coupé')&&T.dialogs[0].detail.includes(`${I} reste installée`))});
test('signature valide acceptée',async()=>{const T=await cas({signe:true,rep:[0,0]});assert.equal(T.log[0],'apply 2026.1229.90000 redemarrer=true')});
test('signature d’une autre clé refusée',async()=>{const T=await cas({signe:true,cleSig:autre,rep:[0,0]});assert.match(T.dialogs[0].detail,/Signature refusée/);assert.deepEqual(T.log,[])});
test('signature absente refusée',async()=>{const T=await cas({signe:true,sansSig:true});assert.match(T.dialogs[0].detail,/Signature absente/)});
test('après deux échecs : avertit et reste possible à la main',async()=>{const T=await cas({reglages:{heures:4,cible:'2026.1229.90000',essais:2},rep:[2]});assert.match(T.dialogs[0].detail,/n’a pas abouti/)});
test('fréquence réglable et mémorisée',async()=>{const T=await cas({latest:'2026.1228.100000',rep:[1,1]});assert.equal(T.reg.heures,24)});
test('portable : ouvre la page, n’installe rien',async()=>{const T=await cas({portable:true,rep:[0]});assert.deepEqual(T.log,['open https://github.com/ViceLeak/blavoro/releases/tag/windows-2026.1229.90000'])});
