const fs=require('fs'),path=require('path');
exports.UpdateManager=class{constructor(d){this.d=d}isPortable(){return false}getCurrentVersion(){return globalThis.T.version}getAppId(){return 'blavoro_desktop'}
async checkForUpdatesAsync(){const a=JSON.parse(fs.readFileSync(path.join(this.d,'releases.win.json'))).Assets[0];return{TargetFullRelease:a,IsDowngrade:false,DeltasToTarget:[]}}
async downloadUpdateAsync(u,p){if(!fs.existsSync(path.join(this.d,u.TargetFullRelease.FileName)))throw new Error('paquet absent');p(50);p(100)}
waitExitThenApplyUpdate(u,s,r){globalThis.T.log.push('apply '+u.TargetFullRelease.Version+' redemarrer='+r)}};
