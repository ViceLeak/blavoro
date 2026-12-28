import {EventEmitter} from 'node:events';
const T=new Proxy({},{get:(_,k)=>globalThis.T[k]});
export const app=Object.assign(new EventEmitter(),{isPackaged:true,getVersion:()=>T.version,getPath:(k)=>T.dir,quit:()=>{T.log.push('quit');app.emit('will-quit')}});
export const dialog={showMessageBox:async(o)=>{T.dialogs.push(o);return{response:T.rep.length?T.rep.shift():(o.cancelId??0)}}};
export const ipcMain={handle:(c,f)=>{T.ipc[c]=f},removeHandler:(c)=>{delete T.ipc[c]}};
export const shell={openExternal:async(u)=>{T.log.push('open '+u)}};
