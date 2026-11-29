/* ALUMNOS · portal v1. Public code, local encrypted data. Never turn a local vault into a claim of cloud authentication. */
import {listProfiles,createProfile,unlock,persistUnlocked,emptyVault,exportEncryptedProfile,importEncryptedBackup} from "./auth-local.js";
import {parseARS,ars,ledger,nextSessions,capStr} from "./finance.js";
import {sportsCard,sportsCompact} from "./sports.js";
const root=document.getElementById("app"),dialog=document.getElementById("modal"),fileImport=document.getElementById("importVault"),photoInput=document.getElementById("photoInput");
let config={},studyConfig={},catalog={materials:[]},teams={teams:[]},football=null,session=null,screen="login",expanded=new Set(),selectedDay="",sportsOpen=false,busy=false,feedback="";
const $=selector=>root.querySelector(selector);
const esc=x=>String(x??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const html=(x)=>esc(x);
const uid=()=>crypto.randomUUID();
const today=()=>{const d=new Date();return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0")};
const fromISO=x=>new Date(x+"T12:00:00");
const addDays=(d,n)=>{const a=fromISO(d);a.setDate(a.getDate()+n);return a.getFullYear()+"-"+String(a.getMonth()+1).padStart(2,"0")+"-"+String(a.getDate()).padStart(2,"0")};
const monday=x=>{const d=fromISO(x);return addDays(x,-((d.getDay()+6)%7))};
const dateLabel=(v,opts={day:"numeric",month:"short"})=>new Intl.DateTimeFormat("es-AR",opts).format(fromISO(v));
const dateLong=v=>new Intl.DateTimeFormat("es-AR",{weekday:"long",day:"numeric",month:"long"}).format(fromISO(v));
const button=(action,label,cls="ghost",attrs="")=>'<button class="'+cls+'" type="button" data-action="'+action+'" '+attrs+'>'+esc(label)+'</button>';
const row=(title,sub,right="")=>'<div class="row"><div><div class="row-title">'+esc(title)+'</div>'+(sub?'<div class="row-sub">'+esc(sub)+'</div>':"")+'</div><div class="row-end">'+right+'</div></div>';
const sourceLink=(text,url)=>url?'<a class="readmore" target="_blank" rel="noopener noreferrer" href="'+esc(url)+'">'+esc(text)+' ↗</a>':"";
const warn=text=>'<div class="warn" role="alert">'+esc(text)+'</div>';
const foot='<p class="foot">Los datos de esta cuenta están cifrados en este navegador. No existe sincronización automática entre dispositivos. Conservá una copia de seguridad.</p>';
function blankStudent(){
 const subjects=(studyConfig.starter?.subjects||[]).map(s=>({id:uid(),name:s.name,code:s.key,topics:(s.topics||[]).map(t=>({name:t.name,confirmed:!!t.confirmed}))}));
 const from=monday(today());const base=new Date().getDay()===0?addDays(from,7):from;
 const index=new Map(subjects.map(s=>[s.code,s.id]));
 const events=(studyConfig.starter?.sessions||[]).map(s=>({id:uid(),date:addDays(base,s.day||0),start:s.start||"",duration:s.duration||50,subjectId:index.get(s.subject)||"",title:s.title,note:"",done:false,proposal:true})).filter(e=>e.subjectId);
 return {subjects,events,selectedDate:base};
}
function render(){
 if(screen==="login"||screen==="register"){renderLogin();return}
 if(!session){screen="login";renderLogin();return}
 if(session.meta.role==="teacher")renderTeacher();else renderStudent();
}
function renderLogin(){
 let out='<main class="access-view"><form id="authForm" class="access-widget" aria-label="Iniciar sesión">';
 out+='<label class="sr-only" for="alias">Usuario</label><input id="alias" name="alias" type="text" autocomplete="username" required maxlength="70" autocapitalize="none" spellcheck="false" aria-label="Usuario" placeholder="usuario">';
 out+='<label class="sr-only" for="pass">Contraseña</label><input id="pass" name="password" type="password" autocomplete="current-password" required aria-label="Contraseña" placeholder="contraseña">';
 out+='<button class="access-submit" type="submit" aria-label="Ingresar" '+(busy?"disabled":"")+'><svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h15M13 6l6 6-6 6"/></svg></button>';
 if(feedback)out+='<p class="access-error" role="alert">'+esc(feedback)+'</p>';
 out+='</form></main>';
 root.innerHTML=out;
}
async function authorize(alias,password){
 const expected=config?.auth;
 if(expected?.mode!=="preconfigured-local-v1"||!expected?.saltHex||!expected?.digestHex||!Number.isInteger(expected.iterations))throw Error("Acceso aún sin configurar.");
 const name=String(alias||"").trim().toLocaleLowerCase("es-AR").normalize("NFKC");
 const account=(config.sampleProfiles||[]).find(x=>x.alias===name);
 const salt=Uint8Array.from(expected.saltHex.match(/../g).map(v=>parseInt(v,16)));
 const target=Uint8Array.from(expected.digestHex.match(/../g).map(v=>parseInt(v,16)));
 if(!crypto?.subtle||typeof password!=="string")throw Error("Este navegador no admite el acceso cifrado.");
 const raw=await crypto.subtle.importKey("raw",new TextEncoder().encode(password),"PBKDF2",false,["deriveBits"]);
 const result=new Uint8Array(await crypto.subtle.deriveBits({name:"PBKDF2",salt,iterations:expected.iterations,hash:"SHA-256"},raw,256));
 let different=result.length^target.length;
 for(let i=0;i<Math.max(result.length,target.length);i++)different|=(result[i]||0)^(target[i]||0);
 if(different!==0||!account)throw Error("Usuario o contraseña incorrectos.");
 if(!["student","teacher"].includes(account.role))throw Error("Configuración de acceso inválida.");
 return {alias:account.alias,role:account.role,display:account.display};
}
async function authSubmit(form){
 if(busy)return;
 busy=true;feedback="";
 const fd=new FormData(form),alias=String(fd.get("alias")||"").trim(),pass=String(fd.get("password")||"");
 const submit=form.querySelector('button[type="submit"]');
 if(submit){submit.disabled=true;submit.classList.add("working");submit.setAttribute("aria-label","Ingresando");}
 let watchdog=null;
 try{
  const work=(async()=>{
   const identity=await authorize(alias,pass);
   const existing=listProfiles().find(p=>p.alias===identity.alias);
   let profile;
   if(existing){
    if(existing.role!==identity.role)throw Error("Hay un perfil local anterior con otro tipo de cuenta. Conservá una copia antes de migrarlo.");
    profile=await unlock(identity.alias,pass);
   }else{
    const vault=emptyVault(identity.role);
    if(identity.role==="student")Object.assign(vault,blankStudent());
    profile=await createProfile(identity.alias,pass,identity.display,identity.role,vault);
   }
   return {identity,profile};
  })();
  const result=await Promise.race([
   work,
   new Promise((_,reject)=>{watchdog=setTimeout(()=>reject(new Error("El ingreso está tardando demasiado. Intentá nuevamente.")),30000)})
  ]);
  session=result.profile;
  screen=result.identity.role==="teacher"?"teacher":"student";
  selectedDay=session.data.selectedDate||today();
  expanded.clear();sportsOpen=false;
 }catch(e){
  session=null;screen="login";
  feedback=e?.message||"No se pudo ingresar. Intentá nuevamente.";
 }finally{
  if(watchdog!==null)clearTimeout(watchdog);
  busy=false;
  try{render();}
  catch(error){
   console.error("Portal failed to render after login",error);
   session=null;screen="login";feedback="No se pudo abrir el panel. Recargá la página o intentá nuevamente.";
   renderLogin();
  }
 }
}
function mast(){
 const display=esc(session?.meta?.display||"");
 return '<div class="mast"><span class="brand">ALUMNOS</span><div class="small-gap"><span class="userword">'+display+'</span>'+button("logout","Salir","link")+'</div></div>';
}
function renderStudent(){
 const v=session.data,events=v.events||[],subjects=v.subjects||[];
 if(!selectedDay)selectedDay=v.selectedDate||today();
 const ui=config.studentUi||{};
 const t=(key,fallback)=>esc(ui[key]||fallback);
 const week=monday(selectedDay);
 const labelMonth=new Intl.DateTimeFormat("es-AR",{month:"long",year:"numeric"}).format(fromISO(selectedDay));
 const activeEvents=events.filter(e=>e.date===selectedDay).sort((a,b)=>(a.start||"").localeCompare(b.start||""));
 let out='<main class="student-min" aria-label="Agenda">';
 out+='<div class="student-nav"><span class="student-month">'+esc(labelMonth)+'</span><div class="student-nav-actions">'+button("week-prev","‹","min-icon",'aria-label="'+t("previousWeek","Semana anterior")+'"')+button("week-next","›","min-icon",'aria-label="'+t("nextWeek","Semana siguiente")+'"')+button("expand",expanded.has("__settings")?"×":"⋯","min-icon min-settings",'data-id="__settings" aria-expanded="'+expanded.has("__settings")+'" aria-label="'+t("settings","Opciones")+'"')+'</div></div>';
 out+='<div class="student-days" role="group" aria-label="'+t("chooseDay","Seleccionar día")+'">';
 const labels=["L","M","M","J","V","S","D"];
 for(let i=0;i<7;i++){
  const iso=addDays(week,i),chosen=selectedDay===iso,hasEvent=events.some(e=>e.date===iso);
  out+='<button type="button" data-action="day" data-date="'+iso+'" aria-pressed="'+chosen+'" aria-label="'+esc(dateLong(iso))+'" class="student-day'+(chosen?" selected":"")+'"><span class="student-weekletter">'+labels[i]+'</span><span class="student-date">'+fromISO(iso).getDate()+'</span><span class="student-daydot'+(hasEvent?" has":"")+'"></span></button>';
 }
 out+='</div>';
 if(expanded.has("__settings")){
  out+='<div class="student-utilities">'+button("backup",ui.backup||"Exportar copia","link")+'<button type="button" class="link" data-action="logout">'+t("logout","Salir")+'</button></div>';
 }
 out+='<div class="student-activities" aria-label="'+t("activities","Actividades")+'">';
 if(!activeEvents.length)out+='<div class="student-empty">'+t("noActivities","Sin actividades")+'</div>';
 for(const e of activeEvents){
  const subj=subjects.find(s=>s.id===e.subjectId);
  out+='<div class="student-task'+(e.done?" completed":"")+'">';
  out+='<div class="student-task-info"><span class="student-task-title">'+esc(e.title)+'</span><span class="student-task-meta">'+esc([subj?.name,e.start].filter(Boolean).join(" · "))+'</span></div>';
  out+='<button type="button" class="student-check'+(e.done?" checked":"")+'" data-action="toggle-study" data-id="'+esc(e.id)+'" aria-label="'+esc((e.done?(ui.undo||"Reabrir"):(ui.done||"Completar"))+" "+e.title)+'" aria-pressed="'+!!e.done+'"><span aria-hidden="true">'+(e.done?"✓":"")+'</span></button>';
  out+='</div>';
 }
 out+='</div>';
 const sections=[
  {id:"__subjects",name:ui.subjects||"Materias",count:subjects.length},
  {id:"__materials",name:ui.materials||"Materiales",count:(catalog.materials||[]).filter(m=>!m.teacherOnly).length}
 ];
 out+='<div class="student-sections">';
 for(const section of sections){
  const open=expanded.has(section.id);
  out+='<section class="student-section"><button type="button" class="student-fold" data-action="expand" data-id="'+section.id+'" aria-expanded="'+open+'"><span>'+esc(section.name)+'</span><span class="student-fold-end"><span class="student-qty">'+section.count+'</span><span class="student-chevron" aria-hidden="true">'+(open?"−":"+")+'</span></span></button>';
  if(open&&section.id==="__subjects"){
   out+='<div class="student-subjects">';
   for(const subject of subjects){
    const so=expanded.has(subject.id);
    out+='<div class="student-subject"><button type="button" class="student-subject-head" data-action="expand" data-id="'+esc(subject.id)+'" aria-expanded="'+so+'"><span>'+esc(subject.name)+'</span><span aria-hidden="true">'+(so?"−":"+")+'</span></button>';
    if(so){out+='<div class="student-topics">';
     if(!(subject.topics||[]).length)out+='<span class="student-muted">'+t("pending","Por confirmar")+'</span>';
     for(const topic of subject.topics||[])out+='<div class="student-topic"><span>'+esc(topic.name)+'</span>'+(topic.confirmed?'':'<span class="student-pending">·</span>')+'</div>';
     out+='</div>'}
    out+='</div>';
   }
   out+='</div>';
  }
  if(open&&section.id==="__materials")out+='<div class="student-resources">'+renderMaterials(false)+'</div>';
  out+='</section>';
 }
 out+=sportsCompact(football,teams,expanded.has("__football"));
 out+='</div></main>';
 root.innerHTML=out;
}
function renderMaterials(teacher=false){
 const rows=(catalog.materials||[]).filter(m=>!m.teacherOnly);
 if(!rows.length)return '<div class="student-empty">Sin materiales</div>';
 return rows.map(m=>'<div class="resource"><div><b>'+esc(m.name)+'</b>'+(teacher?'<span>'+esc(m.curriculum||m.subject)+' · '+esc(m.topics?.join(", ")||"")+'</span>':'')+'</div><a href="'+esc(m.url)+'" target="_blank" rel="noopener noreferrer" aria-label="Abrir '+esc(m.name)+'">↗</a></div>').join("");
}
function renderTeacher(){
 const v=session.data,balance=ledger(v),peeps=v.people||[],next=nextSessions(v);
 let out='<main>'+mast()+'<h1 class="headline">Mis clases.</h1><p class="intro">Agenda, materiales y cobros en un solo lugar.</p>';
 out+='<div class="metrics teacher"><div class="metric"><b>'+balance.planned+'</b><small>Programadas</small></div><div class="metric"><b>'+balance.done+'</b><small>Realizadas</small></div><div class="metric"><b>'+balance.unpaidCount+'</b><small>Sin cobrar</small></div><div class="metric"><b>'+ars(balance.due)+'</b><small>Saldo total / crédito</small></div></div>';
 out+='<div class="grid-actions">'+button("add-person","+ Alumno","ghost")+button("add-session","+ Clase","solid")+button("add-payment","+ Pago","ghost")+'</div>';
 out+='<section class="section"><div class="section-head"><h2>Próximas.</h2><small>'+next.length+' programadas</small></div>';
 if(!next.length)out+='<p class="empty">Todavía no hay clases programadas.</p>';
 for(const s of next.slice(0,16)){
  const p=peeps.find(x=>x.id===s.personId);out+=row(p?.name||"Alumno",s.date+" · "+(s.start||"Sin hora")+" · "+(s.subject||"Clase")+" · "+ars(s.cents),
  button("class-done","Hecha","link",'data-id="'+esc(s.id)+'"')+' '+button("class-cancel","Cancelar","link",'data-id="'+esc(s.id)+'"'));
 }
 out+='</section><section class="section"><div class="section-head"><h2>Alumnos.</h2><small>'+peeps.length+'</small></div>';
 if(!peeps.length)out+='<p class="empty">Agregá un alumno para registrar clases y cobros.</p>';
 if(peeps.length){out+='<table class="table"><thead><tr><th>Alumno</th><th>Clases</th><th>Saldo</th><th></th></tr></thead><tbody>';
  for(const p of peeps){const l=ledger(v,p.id);out+='<tr><td><strong>'+esc(p.name)+'</strong><div class="row-sub">'+esc(p.payer?"Responsable: "+p.payer:(p.note||""))+'</div></td><td>'+l.done+'</td><td class="money">'+ars(l.due)+'</td><td>'+button("person-detail","Ver","link",'data-id="'+esc(p.id)+'"')+'</td></tr>'}
  out+='</tbody></table>'}
 const families=new Map();
 for(const p of peeps){if(!p.payer)continue;const key=p.payer.toLocaleLowerCase("es-AR").trim(),due=ledger(v,p.id).due;const old=families.get(key)||{name:p.payer,count:0,due:0};old.count++;old.due+=due;families.set(key,old)}
 if(families.size){out+='<section class="section"><div class="section-head"><h2>Responsables.</h2><small>'+families.size+'</small></div>';
 for(const f of families.values())out+=row(f.name,f.count+' alumno(s)', '<strong class="money">'+ars(f.due)+'</strong>');
 out+='</section>'}
 out+='<section class="section"><div class="section-head"><h2>Biblioteca.</h2><small>'+((catalog.materials||[]).length)+' material(es)</small></div>'+renderMaterials(true)+'<div class="source">Una misma práctica puede asignarse a distintos alumnos sin duplicarla. Las asignaciones todavía no se sincronizan por internet.</div></section>';
 out+='<section class="section"><div class="section-head"><h2>Movimientos.</h2><small>Historial local</small></div>';
 const movement=[...(v.sessions||[]).filter(x=>x.status==="done").map(x=>({...x,kind:"Clase",amount:x.cents})),...(v.payments||[]).map(x=>({...x,kind:"Pago",amount:-x.cents}))].sort((a,b)=>b.date.localeCompare(a.date));
 for(const m of movement.slice(0,25)){const p=peeps.find(x=>x.id===m.personId);out+=row(m.kind+" · "+(p?.name||"Alumno"),m.date+(m.note?" · "+m.note:""),'<span class="money">'+ars(m.amount)+'</span> '+button("delete-entry","Eliminar","link",'data-id="'+esc(m.id)+'" data-kind="'+esc(m.kind)+'"'))}
 if(!movement.length)out+='<p class="empty">Sin movimientos registrados.</p>';
 out+='</section><div class="grid-actions" style="margin-top:38px">'+button("backup","Exportar copia cifrada","ghost")+sourceLink("Planificador semanal","./planificador/")+'</div>'+foot+'</main>';
 root.innerHTML=out;
}
function modal(title,fields,submitType,del=""){
 dialog.innerHTML='<button class="close" type="button" data-action="close-dialog" aria-label="Cerrar">×</button><h2>'+esc(title)+'</h2><form id="dataForm" data-kind="'+submitType+'">'+fields+'<div class="dialog-actions">'+button("close-dialog","Cancelar","ghost")+'<button class="solid" type="submit">Guardar</button></div></form>';
 dialog.showModal();
}
function fld(name,label,type="text",required=true,extra=""){
 return '<div class="field"><label for="f-'+name+'">'+esc(label)+'</label><input name="'+name+'" id="f-'+name+'" type="'+type+'" '+(required?"required":"")+' '+extra+'></div>';
}
function selectPerson(){
 return '<div class="field"><label for="f-personId">Alumno</label><select required name="personId" id="f-personId">'+session.data.people.map(p=>'<option value="'+esc(p.id)+'">'+esc(p.name)+'</option>').join("")+'</select></div>';
}
function openAddPerson(){modal("Nuevo alumno",fld("name","Nombre")+fld("payer","Responsable de pago (opcional)","text",false)+fld("note","Nota opcional","text",false),"person")}
function openClass(){
 if(!session.data.people?.length){openAddPerson();return}
 modal("Nueva clase",selectPerson()+fld("date","Fecha","date",true,'value="'+today()+'"')+
 '<div class="form-grid">'+fld("start","Hora","time",true,'value="16:00"')+fld("amount","Precio acordado (ARS)","text",true,'placeholder="12000" inputmode="decimal"')+'</div>'+
 fld("subject","Materia / objetivo","text",false)+
 '<div class="field"><label for="f-status">Estado</label><select id="f-status" name="status"><option value="planned">Programada</option><option value="done">Realizada</option><option value="cancelled">Cancelada</option></select></div>',"session");
}
function openPayment(){
 if(!session.data.people?.length){openAddPerson();return}
 modal("Registrar pago",selectPerson()+fld("date","Fecha","date",true,'value="'+today()+'"')+
 fld("amount","Importe recibido (ARS)","text",true,'inputmode="decimal" placeholder="12000"')+fld("note","Referencia / nota","text",false),"payment");
}
function openPersonDetail(id){
 const p=session.data.people.find(x=>x.id===id);if(!p)return;
 const l=ledger(session.data,id),items=(session.data.sessions||[]).filter(x=>x.personId===id).sort((a,b)=>b.date.localeCompare(a.date));
 let content='<p><strong>'+esc(p.name)+'</strong></p><div class="metrics"><div class="metric"><b>'+l.done+'</b><small>Dadas</small></div><div class="metric"><b>'+ars(l.received)+'</b><small>Cobrado</small></div><div class="metric"><b>'+ars(l.due)+'</b><small>Saldo</small></div></div>';
 content+='<div class="source">'+items.slice(0,12).map(x=>esc(x.date+" · "+x.status+" · "+ars(x.cents))).join("<br>")+'</div>';
 content+='<div class="dialog-actions">'+button("close-dialog","Cerrar","ghost")+button("add-session","+ Clase","ghost")+button("add-payment","+ Pago","solid")+'</div>';
 dialog.innerHTML='<button class="close" data-action="close-dialog">×</button><h2>Alumno.</h2>'+content;dialog.showModal();
}
async function persist(){try{await persistUnlocked(session);feedback="";return true}catch(e){feedback="No se pudo guardar la información cifrada. "+e.message;return false}}
async function submitData(form){
 if(!session||session.meta.role!=="teacher")return;
 const fd=new FormData(form),kind=form.dataset.kind,v=session.data;
 try{
  if(kind==="person"){
   const name=capStr(fd.get("name"),90);if(!name)throw Error("Falta el nombre");
   v.people.push({id:uid(),name,payer:capStr(fd.get("payer"),90),note:capStr(fd.get("note"),160)});
  }else if(kind==="session"){
   const cents=parseARS(fd.get("amount"));if(!cents)throw Error("El precio debe ser mayor que cero");
   v.sessions.push({id:uid(),personId:String(fd.get("personId")),date:String(fd.get("date")),start:String(fd.get("start")||""),
    status:String(fd.get("status")),cents,subject:capStr(fd.get("subject"),130),note:""});
  }else if(kind==="payment"){
   const cents=parseARS(fd.get("amount"));if(!cents)throw Error("El pago debe ser mayor que cero");
   v.payments.push({id:uid(),personId:String(fd.get("personId")),date:String(fd.get("date")),cents,note:capStr(fd.get("note"),200)});
  }
  await persist();dialog.close();render();
 }catch(e){window.alert(e.message||"No se pudo guardar")}
}
function downloadBackup(){
 const text=exportEncryptedProfile(session.meta.id),a=document.createElement("a");
 const link=URL.createObjectURL(new Blob([text],{type:"application/json"}));
 a.href=link;a.download="alumnos-"+session.meta.alias+"-"+today()+".json";document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(link),1200);
}
function photoChooser(){if(session?.meta.role!=="student")return;photoInput.click()}
photoInput.addEventListener("change",async e=>{
 const f=e.target.files?.[0];e.target.value="";if(!f||!session||session.meta.role!=="student")return;
 if(!window.confirm("¿Tenés autorización de las personas fotografiadas para guardar esta foto en este dispositivo? No se publicará en internet."))return;
 if(!/^image\/(jpeg|png|webp)$/.test(f.type)||f.size>6e6){window.alert("Usá una foto JPG, PNG o WebP de menos de 6 MB.");return}
 try{
  const image=await createImageBitmap(f),canvas=document.createElement("canvas");
  const max=600,ratio=Math.min(1,max/Math.max(image.width,image.height));canvas.width=Math.round(image.width*ratio);canvas.height=Math.round(image.height*ratio);
  canvas.getContext("2d").drawImage(image,0,0,canvas.width,canvas.height);
  session.data.photo=canvas.toDataURL("image/jpeg",.72);image.close();await persist();render();
 }catch(e){window.alert("No se pudo preparar la foto.")}
});
fileImport.addEventListener("change",async e=>{
 const f=e.target.files?.[0];e.target.value="";if(!f)return;
 try{
  if(f.size>3000000)throw Error("Archivo demasiado grande");
  if(!window.confirm("¿Importar los perfiles cifrados de este archivo? Se requiere la contraseña correspondiente para abrirlos."))return;
  importEncryptedBackup(await f.text());feedback="Importado. Ingresá con tu contraseña.";screen="login";session=null;render();
 }catch(e){window.alert(e.message)}
});
root.addEventListener("click",async e=>{
 const b=e.target.closest("[data-action]");if(!b)return;
 const a=b.dataset.action,id=b.dataset.id;
 if(a==="login"){feedback="";screen="login";render();return}
 if(a==="logout"){session=null;screen="login";feedback="";render();return}
 if(a==="import-vault"){fileImport.click();return}
 if(a==="choose-photo"){photoChooser();return}
 if(a==="toggle-sports"){sportsOpen=!sportsOpen;render();return}
 if(a==="expand"){expanded.has(id)?expanded.delete(id):expanded.add(id);render();return}
 if(a==="go-day"||a==="day"){selectedDay=b.dataset.date;session.data.selectedDate=selectedDay;await persist();render();return}
 if(a==="week-prev"||a==="week-next"){selectedDay=addDays(monday(selectedDay),a==="week-prev"?-7:7);session.data.selectedDate=selectedDay;await persist();render();return}
 if(a==="toggle-study"){const row=session.data.events.find(x=>x.id===id);if(row){row.done=!row.done;await persist();render()}return}
 if(a==="backup"){downloadBackup();return}
 if(a==="add-person"){dialog.open&&dialog.close();openAddPerson();return}
 if(a==="add-session"){dialog.open&&dialog.close();openClass();return}
 if(a==="add-payment"){dialog.open&&dialog.close();openPayment();return}
 if(a==="person-detail"){openPersonDetail(id);return}
 if(a==="class-done"||a==="class-cancel"){const row=session.data.sessions.find(x=>x.id===id);if(row){row.status=a==="class-done"?"done":"cancelled";await persist();render()}return}
 if(a==="delete-entry"){if(!window.confirm("¿Eliminar este movimiento?"))return;const prop=b.dataset.kind==="Pago"?"payments":"sessions";session.data[prop]=session.data[prop].filter(v=>v.id!==id);await persist();render();return}
});
document.addEventListener("click",e=>{const b=e.target.closest('button[data-action="close-dialog"]');if(b)dialog.close()});
document.addEventListener("submit",async e=>{
 if(e.target.id==="authForm"){e.preventDefault();await authSubmit(e.target)}
 if(e.target.id==="dataForm"){e.preventDefault();await submitData(e.target)}
});
dialog.addEventListener("click",e=>{if(e.target===dialog)dialog.close()});
async function load(){
 try{
  const links=["./portal-config.json","./planificador/config.json","./materiales/catalogo.json","../shared/education/sports/v1/teams.json","../shared/education/sports/v1/estudiantes-2026.json"];
  const all=await Promise.all(links.map(async u=>{const r=await fetch(u,{cache:"no-store"});if(!r.ok)throw Error(u+" HTTP "+r.status);return r.json()}));
  [config,studyConfig,catalog,teams,football]=all;
  if(config.schema!=="alumnos-portal-config/v1"||!Array.isArray(studyConfig.starter?.subjects))throw Error("Config inválida");
  screen="login";render();
 }catch(e){root.innerHTML='<main><div class="brand">ALUMNOS</div>'+warn("La página no pudo cargar sus módulos. Revisá la conexión e intentá de nuevo.")+'</main>';console.error(e)}
}
load();
