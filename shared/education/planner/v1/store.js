/* Prometeo Education · planner document store v1.
   Records are private to this browser. Public GitHub hosts code only. */
export const STORAGE_KEY="prometeo.educacion.planificador.v1";
export const SCHEMA="prometeo-study-planner/v1";
export function uid(){return typeof crypto!=="undefined"&&crypto.randomUUID?crypto.randomUUID():"id-"+Date.now().toString(36)+"-"+Math.random().toString(36).slice(2,10)}
export function dateISO(date){const d=new Date(date);return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0")}
export function parseDate(day){return new Date(String(day)+"T12:00:00")}
export function addDays(day,n){const d=typeof day==="string"?parseDate(day):new Date(day);d.setDate(d.getDate()+n);return d}
export function monday(day){const d=typeof day==="string"?parseDate(day):new Date(day);const n=(d.getDay()+6)%7;d.setDate(d.getDate()-n);return d}
export function freshStudent(name,starter){
 const subjects=(starter?.subjects||[]).map(s=>({
  id:uid(),code:s.key||"",name:String(s.name||"").slice(0,80),
  topics:(s.topics||[]).map(t=>({id:uid(),name:String(t.name||"").slice(0,140),confirmed:!!t.confirmed,link:""}))
 }));
 return {id:uid(),name:String(name||"Alumno").slice(0,90),subjects,events:[]};
}
export function seedDocument(config){
 const now=new Date();const base=monday(now);if(now.getDay()===0)base.setDate(base.getDate()+7);
 const student=freshStudent(config.labels?.initialStudent||"Alumno 1",config.starter);
 const mapping=Object.fromEntries(student.subjects.map(s=>[s.code,s.id]));
 const events=(config.starter?.sessions||[]).map(s=>({
  id:uid(),date:dateISO(addDays(base,Number(s.day)||0)),
  start:String(s.start||""),duration:Number(s.duration)||50,
  subjectId:mapping[s.subject]||"",title:String(s.title||"").slice(0,140),
  note:"",done:false,proposal:true
 })).filter(e=>e.subjectId&&e.title);
 student.events=events;
 return {schema:SCHEMA,version:1,selectedDate:dateISO(base),activeStudentId:student.id,students:[student],createdAt:new Date().toISOString()};
}
function str(x,n){return String(x??"").slice(0,n)}
function verifyDate(x){return typeof x==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(x)&&!Number.isNaN(parseDate(x).getTime())}
function cleanUrl(x){const s=str(x,700).trim();if(!s)return "";try{const u=new URL(s);return /^(https?:)$/.test(u.protocol)?u.href:""}catch(e){return ""}}
function validateStudent(x){
 if(!x||typeof x!=="object"||!Array.isArray(x.subjects)||!Array.isArray(x.events))throw Error("student");
 if(x.subjects.length>60||x.events.length>1500)throw Error("too-large");
 const subjects=x.subjects.map(s=>{
  if(!s||typeof s!=="object")throw Error("subject");
  if(!Array.isArray(s.topics)||s.topics.length>150)throw Error("topics");
  return {id:str(s.id,90)||uid(),code:str(s.code,80),name:str(s.name,90)||"Materia",topics:s.topics.map(t=>({
   id:str(t.id,90)||uid(),name:str(t.name,140),confirmed:!!t.confirmed,link:cleanUrl(t.link)
  })).filter(t=>t.name)};
 });
 const subjectIds=new Set(subjects.map(s=>s.id));
 const events=x.events.map(e=>{
  if(!e||typeof e!=="object"||!verifyDate(e.date))throw Error("event date");
  return {id:str(e.id,90)||uid(),date:e.date,start:/^([01]\d|2[0-3]):[0-5]\d$/.test(e.start)?e.start:"",
   duration:Math.min(600,Math.max(5,Number(e.duration)||50)),
   subjectId:subjectIds.has(e.subjectId)?e.subjectId:"",
   title:str(e.title,150)||"Actividad",note:str(e.note,700),done:!!e.done,proposal:!!e.proposal};
 });
 return {id:str(x.id,90)||uid(),name:str(x.name,90)||"Alumno",subjects,events};
}
export function validateDocument(raw){
 if(!raw||typeof raw!=="object"||raw.schema!==SCHEMA||raw.version!==1||!Array.isArray(raw.students))throw Error("schema");
 if(raw.students.length<1||raw.students.length>45)throw Error("students");
 const students=raw.students.map(validateStudent);
 const active=students.find(s=>s.id===raw.activeStudentId)?.id||students[0].id;
 return {schema:SCHEMA,version:1,selectedDate:verifyDate(raw.selectedDate)?raw.selectedDate:dateISO(new Date()),
  activeStudentId:active,students,createdAt:str(raw.createdAt,35)||new Date().toISOString()};
}
export function readDocument(config){
 try{const text=localStorage.getItem(STORAGE_KEY);if(text)return validateDocument(JSON.parse(text))}
 catch(e){/* Broken local draft: preserve stored bytes for manual recovery; start an unpersisted example. */}
 return seedDocument(config);
}
export function writeDocument(doc){localStorage.setItem(STORAGE_KEY,JSON.stringify(validateDocument(doc)))}
export function exportJson(doc){return JSON.stringify(validateDocument(doc),null,2)}
export function importJson(text){if(text.length>2200000)throw Error("too-large");return validateDocument(JSON.parse(text))}
