/* Prometeo Education · shared Study Planner UI v1
   One frontend for all students. Material lives in editable data, not in this renderer. */
import {STORAGE_KEY,SCHEMA,uid,dateISO,parseDate,addDays,monday,freshStudent,readDocument,writeDocument,exportJson,importJson} from "./store.js";
const mount=document.getElementById("planner");
const popup=document.getElementById("editor");
const importInput=document.getElementById("importFile");
let config=null,doc=null,expanded=new Set(),notice="";
const escapeHtml=x=>String(x??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const L=k=>config?.labels?.[k]||k;
const student=()=>doc.students.find(s=>s.id===doc.activeStudentId)||doc.students[0];
const subjectById=id=>student().subjects.find(s=>s.id===id);
const dayStr=d=>new Intl.DateTimeFormat("es-AR",{day:"numeric",month:"short"}).format(parseDate(d)).replace(".","");
const dateSpan=(d1,d2)=>dayStr(d1)+" — "+dayStr(d2)+" "+d2.slice(0,4);
function weekNumber(iso){
 const d=parseDate(iso);d.setDate(d.getDate()+4-(d.getDay()||7));
 const yearStart=new Date(d.getFullYear(),0,1,12);
 return Math.ceil((((d-yearStart)/86400000)+1)/7);
}
function save(){
 try{writeDocument(doc);notice="";}catch(e){notice=L("saveFailed");}
}
function refresh(){render();if(notice){const n=mount.querySelector("#saveWarning");if(n){n.textContent=notice;n.hidden=false;}}}
function button(action,text,css="",more=""){return '<button type="button" class="'+css+'" data-action="'+action+'" '+more+'>'+escapeHtml(text)+'</button>'}
function render(){
 if(!doc||!config)return;
 const st=student(),start=monday(doc.selectedDate),end=addDays(start,6),selected=doc.selectedDate;
 const events=st.events.filter(e=>e.date===selected).sort((a,b)=>(a.start||"99:99").localeCompare(b.start||"99:99"));
 let h='<div class="app">';
 h+='<div class="mast"><div class="signature">'+escapeHtml(L("brand"))+'</div>'+button("students",'<x>','pupil')+'</div>';
 // Display name is injected as escaped data, never used in a public URL.
 h=h.replace('<x>',escapeHtml(st.name)+' <span aria-hidden="true">⌄</span>');
 h+='<div class="hero"><div><div class="eyebrow">'+escapeHtml(L("weeklyPlan"))+'</div><h1>'+escapeHtml(L("week"))+' '+weekNumber(selected)+'</h1><div class="date-range">'+escapeHtml(dateSpan(dateISO(start),dateISO(end)))+'</div></div>';
 h+='<div class="week-arrows">'+button("prev-week","‹","iconbtn",'aria-label="'+escapeHtml(L("previousWeek"))+'"')+button("next-week","›","iconbtn",'aria-label="'+escapeHtml(L("nextWeek"))+'"')+'</div></div>';
 h+='<div class="weekdays" role="group" aria-label="'+escapeHtml(L("chooseDay"))+'">';
 for(let i=0;i<7;i++){
  const when=dateISO(addDays(start,i)),count=st.events.filter(e=>e.date===when).length,on=when===selected;
  const dayTitle=new Intl.DateTimeFormat("es-AR",{weekday:"long",day:"numeric",month:"long"}).format(parseDate(when));
  h+='<button type="button" class="day'+(on?' active':'')+'" data-action="date" data-date="'+when+'" aria-pressed="'+(on?"true":"false")+'" aria-label="'+escapeHtml(dayTitle)+'"><span class="day-label">'+escapeHtml(config.weekdays[i])+'</span><span class="number">'+parseDate(when).getDate()+'</span><span class="dot'+(count?"":" blank")+'"></span></button>';
 }
 h+='</div>';
 h+='<section class="section" id="agenda"><div class="section-head"><h2>'+escapeHtml(new Intl.DateTimeFormat("es-AR",{weekday:"long"}).format(parseDate(selected)))+'</h2><div class="head-controls"><span class="microcount">'+events.length+' '+escapeHtml(events.length===1?L("activity"):L("activities"))+'</span>'+button("new-event",L("add"),"textbutton")+'</div></div>';
 h+='<div class="agenda">';
 if(!events.length)h+='<div class="empty">'+escapeHtml(L("noActivities"))+'</div>';
 for(const event of events){
  const sub=subjectById(event.subjectId),detail=[sub?.name||L("noSubject"),event.duration?event.duration+" "+L("minutes"):"",event.proposal?L("draft"):""].filter(Boolean).join("  ·  ");
  h+='<div class="entry'+(event.done?" done":"")+'">';
  h+='<div class="entry-time">'+escapeHtml(event.start||L("flexible"))+'</div>';
  h+='<button type="button" class="entry-body" data-action="edit-event" data-id="'+escapeHtml(event.id)+'"><span class="entry-title">'+escapeHtml(event.title)+'</span><span class="entry-meta">'+escapeHtml(detail)+'</span></button>';
  h+='<button type="button" class="check'+(event.done?" checked":"")+'" data-action="toggle-event" data-id="'+escapeHtml(event.id)+'" aria-label="'+escapeHtml((event.done?L("markPending"):L("markDone"))+": "+event.title)+'" aria-pressed="'+(event.done?"true":"false")+'">✓</button></div>';
 }
 h+='</div></section>';
 h+='<section class="section" id="subjects"><div class="section-head"><h2>'+escapeHtml(L("subjects"))+'</h2><div class="head-controls"><span class="microcount">'+st.subjects.length+'</span>'+button("new-subject",L("add"),"textbutton")+'</div></div>';
 h+='<div class="subject-list">';
 for(const s of st.subjects){
  const open=expanded.has(s.id),left=s.topics.length;
  h+='<div class="subject-wrap"><button type="button" class="subject-head" data-action="expand" data-id="'+escapeHtml(s.id)+'" aria-expanded="'+(open?"true":"false")+'"><span class="subject-name">'+escapeHtml(s.name)+'</span><span class="subject-count">'+left+' '+escapeHtml(left===1?L("topic"):L("topics"))+'</span><span class="chevron" aria-hidden="true">⌄</span></button>';
  if(open){
   h+='<div class="subject-content">';
   if(!s.topics.length)h+='<div class="source-hint">'+escapeHtml(L("missingSyllabus"))+'</div>';
   for(const t of s.topics){
    const valid=t.link&&/^https?:\/\//i.test(t.link);
    h+='<div class="topic"><div class="topic-row"><span class="topic-name">'+escapeHtml(t.name)+'</span><span class="topic-status">'+escapeHtml(t.confirmed?L("confirmed"):L("unverified"))+'</span>';
    if(valid)h+='<a href="'+escapeHtml(t.link)+'" target="_blank" rel="noopener noreferrer">'+escapeHtml(L("material"))+'</a>';
    h+='</div>'+button("edit-topic",L("edit"),"", 'data-subject="'+escapeHtml(s.id)+'" data-id="'+escapeHtml(t.id)+'"')+'</div>';
   }
   h+='<div class="subject-tools">'+button("new-topic",L("addTopic"),"", 'data-id="'+escapeHtml(s.id)+'"')+button("edit-subject",L("editSubject"),"", 'data-id="'+escapeHtml(s.id)+'"')+button("new-event",L("addActivity"),"", 'data-subject="'+escapeHtml(s.id)+'"')+'</div>';
   h+='</div>';
  }
  h+='</div>';
 }
 if(!st.subjects.length)h+='<div class="empty">'+escapeHtml(L("noSubjects"))+'</div>';
 h+='</div></section><div class="footer-note">'+escapeHtml(L("privacyNote"))+'</div>';
 h+='<div id="saveWarning" class="msg" hidden></div>';
 h+='</div>';
 mount.innerHTML=h;
}
function formField({name,label,type="text",value="",required=false,options=null,helper="",min=null,max=null}){
 const id="field-"+name;let field='';
 if(type==="textarea")field='<textarea name="'+name+'" id="'+id+'" rows="3" '+(required?"required":"")+'>'+escapeHtml(value)+'</textarea>';
 else if(type==="select")field='<select name="'+name+'" id="'+id+'">'+(options||[]).map(o=>'<option value="'+escapeHtml(o.value)+'" '+(String(value)===String(o.value)?"selected":"")+'>'+escapeHtml(o.label)+'</option>').join("")+'</select>';
 else if(type==="checkbox")field='<label class="toggle-label"><input type="checkbox" name="'+name+'" id="'+id+'" '+(value?"checked":"")+'>'+escapeHtml(label)+'</label>';
 else field='<input type="'+type+'" name="'+name+'" id="'+id+'" value="'+escapeHtml(value)+'" '+(required?"required":"")+' '+(min!==null?'min="'+min+'"':"")+' '+(max!==null?'max="'+max+'"':"")+' '+(type==="number"?'step="5"':"")+' maxlength="'+(name==="note"?700:160)+'">';
 return '<div class="field">'+(type==="checkbox"?"":'<label for="'+id+'">'+escapeHtml(label)+'</label>')+field+(helper?'<small>'+escapeHtml(helper)+'</small>':"")+'</div>';
}
function openModal(title,body,actionsHtml,onSave){
 popup.innerHTML='<div class="dialog-inner"><div class="dialog-title"><h3>'+escapeHtml(title)+'</h3><button type="button" class="close" data-close aria-label="'+escapeHtml(L("close"))+'">×</button></div><form id="plannerForm">'+body+'<div class="dialog-actions">'+actionsHtml+'</div></form></div>';
 popup.querySelector("[data-close]").onclick=()=>popup.close();
 if(onSave){popup.querySelector("#plannerForm").addEventListener("submit",e=>{e.preventDefault();onSave(new FormData(e.target));});}
 if(!popup.open)popup.showModal();
}
function modalActions(deletable=false){
 return (deletable?'<button type="button" class="action danger" id="deleteItem">'+escapeHtml(L("delete"))+'</button>':"")+
 '<button type="button" class="action light" id="cancelItem">'+escapeHtml(L("cancel"))+'</button><button type="submit" class="action">'+escapeHtml(L("save"))+'</button>';
}
function wireModalDelete(onDelete){
 const cancel=popup.querySelector("#cancelItem");if(cancel)cancel.onclick=()=>popup.close();
 const del=popup.querySelector("#deleteItem");if(del)del.onclick=onDelete;
}
function editEvent(id=null,subjectId=""){
 const st=student(),old=st.events.find(e=>e.id===id);
 if(!st.subjects.length){editSubject();return;}
 const initial=old||{title:"",date:doc.selectedDate,start:"",duration:50,note:"",subjectId:subjectId||st.subjects[0].id};
 const opts=st.subjects.map(s=>({value:s.id,label:s.name}));
 let body=formField({name:"title",label:L("activityName"),value:initial.title,required:true});
 body+=formField({name:"subjectId",label:L("subject"),type:"select",value:initial.subjectId,options:opts});
 body+=formField({name:"date",label:L("date"),type:"date",value:initial.date,required:true});
 body+='<div class="field-line">'+formField({name:"start",label:L("time"),type:"time",value:initial.start})+formField({name:"duration",label:L("duration"),type:"number",value:initial.duration,min:5,max:600})+'</div>';
 body+=formField({name:"note",label:L("notes"),type:"textarea",value:initial.note});
 openModal(old?L("editActivity"):L("newActivity"),body,modalActions(!!old),fd=>{
  const title=String(fd.get("title")||"").trim();
  if(!title)return;
  const row={id:old?.id||uid(),title,date:String(fd.get("date")),start:String(fd.get("start")||""),duration:Number(fd.get("duration"))||50,subjectId:String(fd.get("subjectId")),note:String(fd.get("note")||""),done:old?.done||false,proposal:false};
  if(!/^\d{4}-\d{2}-\d{2}$/.test(row.date))return;
  if(old)Object.assign(old,row);else st.events.push(row);
  doc.selectedDate=row.date;save();popup.close();refresh();
 });
 wireModalDelete(()=>{if(!window.confirm(L("confirmDelete")))return;st.events=st.events.filter(e=>e.id!==id);save();popup.close();refresh()});
}
function editSubject(id=null){
 const st=student(),old=st.subjects.find(s=>s.id===id);
 const body=formField({name:"name",label:L("subjectName"),value:old?.name||"",required:true});
 openModal(old?L("editSubject"):L("newSubject"),body,modalActions(!!old),fd=>{
  const name=String(fd.get("name")||"").trim();if(!name)return;
  if(old)old.name=name;else{const sub={id:uid(),code:"",name,topics:[]};st.subjects.push(sub);expanded.add(sub.id)}
  save();popup.close();refresh();
 });
 wireModalDelete(()=>{if(!window.confirm(L("confirmDelete")))return;st.subjects=st.subjects.filter(s=>s.id!==id);
  st.events.forEach(e=>{if(e.subjectId===id)e.subjectId=""});
  save();popup.close();refresh();
 });
}
function editTopic(subjectId,id=null){
 const st=student(),sub=st.subjects.find(s=>s.id===subjectId);if(!sub)return;
 const old=sub.topics.find(t=>t.id===id);
 let body=formField({name:"name",label:L("topicName"),value:old?.name||"",required:true});
 body+=formField({name:"confirmed",label:L("confirmedMaterial"),type:"checkbox",value:old?.confirmed||false});
 body+=formField({name:"link",label:L("materialUrl"),type:"url",value:old?.link||"",helper:L("materialHelper")});
 openModal(old?L("editTopic"):L("newTopic"),body,modalActions(!!old),fd=>{
  const name=String(fd.get("name")||"").trim();if(!name)return;
  const link=String(fd.get("link")||"").trim();
  if(link&&!/^https?:\/\//i.test(link)){window.alert(L("invalidUrl"));return;}
  const topic={id:old?.id||uid(),name,confirmed:fd.get("confirmed")==="on",link};
  if(old)Object.assign(old,topic);else sub.topics.push(topic);
  expanded.add(sub.id);save();popup.close();refresh();
 });
 wireModalDelete(()=>{if(!window.confirm(L("confirmDelete")))return;sub.topics=sub.topics.filter(t=>t.id!==id);save();popup.close();refresh()});
}
function editStudent(id=null){
 const old=id?doc.students.find(s=>s.id===id):null;
 let body=formField({name:"name",label:L("studentName"),value:old?.name||"",required:true});
 openModal(old?L("editStudent"):L("newStudent"),body,modalActions(!!old&&doc.students.length>1),fd=>{
  const name=String(fd.get("name")||"").trim();if(!name)return;
  if(old)old.name=name;
  else{const st=freshStudent(name,{subjects:[]});doc.students.push(st);doc.activeStudentId=st.id;expanded.clear();}
  save();popup.close();refresh();
 });
 wireModalDelete(()=>{if(!window.confirm(L("confirmDeleteStudent")))return;doc.students=doc.students.filter(s=>s.id!==id);doc.activeStudentId=doc.students[0].id;expanded.clear();save();popup.close();refresh()});
}
function studentsPanel(){
 const st=student(),rows=doc.students.map(s=>{
  return '<button type="button" class="panel-person '+(s.id===st.id?"active":"")+'" data-select="'+escapeHtml(s.id)+'"><span>'+escapeHtml(s.name)+'</span><span>'+(s.id===st.id?"✓":"→")+'</span></button>';
 }).join("");
 const html='<div class="dialog-inner"><div class="dialog-title"><h3>'+escapeHtml(L("students"))+'</h3><button class="close" type="button" data-close aria-label="'+escapeHtml(L("close"))+'">×</button></div><div class="panel-list">'+rows+'</div>'+
 '<div class="panel-actions"><button class="action" data-panel="new" type="button">'+escapeHtml(L("newStudent"))+'</button><button class="action light" data-panel="rename" type="button">'+escapeHtml(L("editStudent"))+'</button></div>'+
 '<div class="panel-actions" style="margin-top:9px"><button class="action light" type="button" data-panel="export">'+escapeHtml(L("export"))+'</button><button class="action light" type="button" data-panel="import">'+escapeHtml(L("import"))+'</button></div>'+
 '<div class="panel-foot">'+escapeHtml(L("storageWarning"))+'</div></div>';
 popup.innerHTML=html;if(!popup.open)popup.showModal();
 popup.querySelector("[data-close]").onclick=()=>popup.close();
 popup.querySelectorAll("[data-select]").forEach(b=>b.onclick=()=>{doc.activeStudentId=b.dataset.select;expanded.clear();save();popup.close();refresh()});
 popup.querySelector("[data-panel=new]").onclick=()=>editStudent();
 popup.querySelector("[data-panel=rename]").onclick=()=>editStudent(st.id);
 popup.querySelector("[data-panel=export]").onclick=()=>exportBackup();
 popup.querySelector("[data-panel=import]").onclick=()=>importInput.click();
}
function exportBackup(){
 const file=new Blob([exportJson(doc)],{type:"application/json;charset=utf-8"});
 const href=URL.createObjectURL(file),a=document.createElement("a");
 a.href=href;a.download="planificador-alumnos-"+dateISO(new Date())+".json";document.body.appendChild(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(href),1500);
}
importInput.addEventListener("change",async e=>{
 const f=e.target.files?.[0];if(!f)return;
 try{
  if(f.size>2200000)throw Error("too-large");
  const incoming=importJson(await f.text());
  if(window.confirm(L("confirmImport"))){doc=incoming;expanded.clear();save();popup.close();refresh();}
 }catch(err){window.alert(L("importError"))}
 e.target.value="";
});
mount.addEventListener("click",e=>{
 const b=e.target.closest("button[data-action]");if(!b)return;
 const action=b.dataset.action,id=b.dataset.id||"",sid=b.dataset.subject||"";
 if(action==="students")studentsPanel();
 else if(action==="prev-week"||action==="next-week"){doc.selectedDate=dateISO(addDays(monday(doc.selectedDate),action==="prev-week"?-7:7));save();refresh()}
 else if(action==="date"){doc.selectedDate=b.dataset.date;save();refresh()}
 else if(action==="new-event")editEvent(null,sid);
 else if(action==="edit-event")editEvent(id);
 else if(action==="toggle-event"){const row=student().events.find(x=>x.id===id);if(row){row.done=!row.done;row.proposal=false;save();refresh()}}
 else if(action==="expand"){expanded.has(id)?expanded.delete(id):expanded.add(id);refresh()}
 else if(action==="new-subject")editSubject();
 else if(action==="edit-subject")editSubject(id);
 else if(action==="new-topic")editTopic(id);
 else if(action==="edit-topic")editTopic(sid,id);
});
popup.addEventListener("click",e=>{if(e.target===popup)popup.close()});
window.addEventListener("storage",e=>{if(e.key===STORAGE_KEY&&config){doc=readDocument(config);refresh()}});
async function start(){
 try{
  const configPath=mount.dataset.config||"./config.json";
  const response=await fetch(configPath,{cache:"no-store"});if(!response.ok)throw Error("config unavailable");
  config=await response.json();
  if(!Array.isArray(config.weekdays)||config.weekdays.length!==7||!config.labels)throw Error("invalid config");
  doc=readDocument(config);
  if(!localStorage.getItem(STORAGE_KEY))save();
  render();
 }catch(e){
  mount.innerHTML='<div class="app"><h1>Planificador</h1><p>La configuración no se pudo cargar. Revisá la conexión y recargá la página.</p></div>';
  console.error("Planner bootstrap failed",e);
 }
}
start();
