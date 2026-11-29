/* Local-first encrypted vault. This is NOT cloud authentication. Never ship passwords or profile data with the site. */
export const VAULT_INDEX="prometeo.educacion.portal.v1.index";
export const KDF_ITERATIONS=310000;
const enc=new TextEncoder(),dec=new TextDecoder();
const b64=bytes=>{let text="";for(let i=0;i<bytes.length;i+=32768)text+=String.fromCharCode(...bytes.subarray(i,i+32768));return btoa(text)};
const bytes=base64=>Uint8Array.from(atob(base64),c=>c.charCodeAt(0));
export function listProfiles(){try{let r=JSON.parse(localStorage.getItem(VAULT_INDEX)||"[]");return Array.isArray(r)?r.filter(a=>a&&typeof a==="object").map(a=>({id:a.id,alias:a.alias,role:a.role,display:a.display})):[]}catch{return []}}
export function normalizeAlias(s){return String(s||"").trim().toLocaleLowerCase("es-AR").normalize("NFKC").replace(/\s+/g," ").slice(0,70)}
function keyFor(id){return "prometeo.educacion.portal.v1.account."+id}
async function derive(password,salt,usages){const raw=await crypto.subtle.importKey("raw",enc.encode(password),"PBKDF2",false,["deriveKey"]);return crypto.subtle.deriveKey({name:"PBKDF2",salt,iterations:KDF_ITERATIONS,hash:"SHA-256"},raw,{name:"AES-GCM",length:256},false,usages)}
export async function createProfile(alias,password,display,role,data){
 if(!crypto?.subtle)throw Error("El navegador no dispone de cifrado seguro.");
 alias=normalizeAlias(alias);
 if(!alias||password.length<10)throw Error("Se necesita un usuario y una contraseña de al menos 10 caracteres.");
 if(!["teacher","student"].includes(role))throw Error("Rol inválido.");
 const all=JSON.parse(localStorage.getItem(VAULT_INDEX)||"[]");
 if(all.some(a=>a.alias===alias))throw Error("Ese usuario ya existe en este navegador.");
 if(all.length>=50)throw Error("Límite de perfiles en este dispositivo.");
 const salt=crypto.getRandomValues(new Uint8Array(16)),iv=crypto.getRandomValues(new Uint8Array(12));
 const key=await derive(password,salt,["encrypt","decrypt"]);
 const cipher=new Uint8Array(await crypto.subtle.encrypt({name:"AES-GCM",iv},key,enc.encode(JSON.stringify(data))));
 const id=crypto.randomUUID();
 const record={id,alias,display:String(display||alias).slice(0,90),role,salt:b64(salt),iv:b64(iv),cipher:b64(cipher),iterations:KDF_ITERATIONS,created:new Date().toISOString()};
 localStorage.setItem(keyFor(id),JSON.stringify(record));
 all.push({id,alias,display:record.display,role});
 localStorage.setItem(VAULT_INDEX,JSON.stringify(all));
 return {meta:{id,alias,display:record.display,role},key,data};
}
export async function unlock(alias,password){
 alias=normalizeAlias(alias);
 const p=listProfiles().find(a=>a.alias===alias);
 if(!p)throw Error("No existe ese perfil en este dispositivo.");
 const record=JSON.parse(localStorage.getItem(keyFor(p.id))||"null");
 if(!record)throw Error("No se encontró el archivo cifrado.");
 try{
  const key=await derive(password,bytes(record.salt),["encrypt","decrypt"]);
  const decrypted=await crypto.subtle.decrypt({name:"AES-GCM",iv:bytes(record.iv)},key,bytes(record.cipher));
  const data=JSON.parse(dec.decode(decrypted));
  if(!data||typeof data!=="object"||data.schema!=="alumnos-local-vault/v1")throw Error("data");
  return {meta:p,key,data};
 }catch{throw Error("Contraseña incorrecta o datos dañados.");}
}
export async function persistUnlocked(session){
 const rec=JSON.parse(localStorage.getItem(keyFor(session.meta.id))||"null");
 if(!rec)throw Error("Perfil no disponible.");
 const iv=crypto.getRandomValues(new Uint8Array(12));
 const encrypted=await crypto.subtle.encrypt({name:"AES-GCM",iv},session.key,enc.encode(JSON.stringify(session.data)));
 rec.iv=b64(iv);rec.cipher=b64(new Uint8Array(encrypted));
 localStorage.setItem(keyFor(rec.id),JSON.stringify(rec));
}
export function emptyVault(role){
 return {schema:"alumnos-local-vault/v1",role,subjects:[],events:[],sessions:[],payments:[],adjustments:[],assignments:[],people:[],photo:"",createdAt:new Date().toISOString()};
}
export function exportEncryptedProfile(profileId){
 const p=listProfiles().find(v=>v.id===profileId);
 if(!p)throw Error("Perfil no disponible.");
 const r=JSON.parse(localStorage.getItem(keyFor(profileId))||"null");
 if(!r)throw Error("Datos cifrados no disponibles.");
 return JSON.stringify({schema:"alumnos-local-backup/v1",profiles:[p],records:[r]},null,2);
}
export function allLocalEncryptedExport(){
 const idx=localStorage.getItem(VAULT_INDEX)||"[]";
 const profiles=JSON.parse(idx);
 const records=profiles.map(p=>localStorage.getItem(keyFor(p.id))).filter(Boolean).map(JSON.parse);
 return JSON.stringify({schema:"alumnos-local-backup/v1",profiles,records},null,2);
}
export function importEncryptedBackup(raw){
 const b=JSON.parse(raw);
 if(b.schema!=="alumnos-local-backup/v1"||!Array.isArray(b.records)||!Array.isArray(b.profiles)||b.records.length>50)throw Error("Copia no válida.");
 const safe=b.records.every(r=>r&&typeof r.id==="string"&&typeof r.alias==="string"&&typeof r.iv==="string"&&typeof r.cipher==="string"&&r.iterations===KDF_ITERATIONS);
 if(!safe)throw Error("Formato de copia incompatible.");
 const old=listProfiles();
 if(old.length)throw Error("La importación requiere un navegador sin perfiles existentes para evitar sobrescribir datos.");
 for(const r of b.records)localStorage.setItem(keyFor(r.id),JSON.stringify(r));
 localStorage.setItem(VAULT_INDEX,JSON.stringify(b.profiles));
 return b.records.length;
}
