import {registerHooks} from 'node:module';import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';
const R=process.env.SRC;const M={'@app/':'fluxer_app/src/','@electron/':'fluxer_desktop/src/','@fluxer/constants/':'fluxer_common/js/fluxer-constants/'};
const S={'electron':'electron.mjs','velopack':'velopack.cjs','@electron/common/Logger':'logger.mjs','@electron/common/UserDataPath':'udp.mjs','@electron/main/PrivilegedRendererDocuments':'priv.mjs','@electron/main/Window':'win.mjs'};
registerHooks({resolve(s,c,n){ if(process.env.STUBS&&S[s])return{url:pathToFileURL(path.join(import.meta.dirname,'stubs',S[s])).href,shortCircuit:true};
 for(const k in M)if(s.startsWith(k)){let f=path.join(R,M[k],s.slice(k.length));for(const e of['.ts','.tsx',''])if(fs.existsSync(f+e))return{url:pathToFileURL(f+e).href,shortCircuit:true}}
 return n(s,c)}});
