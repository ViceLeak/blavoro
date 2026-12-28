export const getMainWindow=()=>({isDestroyed:()=>false,isVisible:()=>true,isMinimized:()=>false,isFocused:()=>true,setProgressBar:(v)=>globalThis.T.barre.push(v)});
