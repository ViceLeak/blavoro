export const createChildLogger=()=>({info(){},warn(){},error:(...a)=>globalThis.T.err.push(a.map(String).join(' '))});
