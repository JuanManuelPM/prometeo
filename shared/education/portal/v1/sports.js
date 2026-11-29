/* Versioned sports reader; no team or fixture is embedded in a student HTML file. */
const esc=x=>String(x??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const safeURL=x=>{try{let u=new URL(x);return u.protocol==="https:"?u.href:""}catch{return ""}};
function dateText(iso){try{return new Intl.DateTimeFormat("es-AR",{day:"2-digit",month:"short"}).format(new Date(iso+"T12:00:00"))}catch{return ""}}
export function sportsCard(snapshot,catalog,open=false){
 if(!snapshot||!catalog)return '<section class="section"><div class="section-head"><h2>Fútbol</h2></div><p class="muted">Datos todavía no disponibles.</p></section>';
 const byId=new Map((catalog.teams||[]).map(t=>[t.id,t]));
 const primary=byId.get(snapshot.teamId);
 const logo=safeURL(primary?.crest);
 let h='<section class="section" id="football"><div class="section-head"><h2>Fútbol</h2><small>ESTUDIANTES</small></div>';
 h+='<div class="sport">'+(logo?'<img class="crest" src="'+esc(logo)+'" alt="Escudo de '+esc(primary.name)+'" loading="lazy">':'<span class="team-badge">EDLP</span>')+
 '<div><h3 class="sporttitle">'+esc(primary?.name||"Estudiantes de La Plata")+'</h3><div class="sport-sub">'+(snapshot.next?esc("Próximo: "+snapshot.next.date):'Próximo partido sin confirmar')+'</div></div><button type="button" class="sport-open" data-action="toggle-sports" aria-label="'+(open?"Cerrar":"Abrir")+' resultados y posiciones">'+(open?"−":"+")+'</button></div>';
 if(open){
  h+='<div class="sport-panel"><div class="mini">RESULTADOS RECIENTES</div>';
  for(const m of (snapshot.recent||[]).slice(0,5)){
   const home=byId.get(m.home)||{name:m.home||"?",short:m.home||"?",crest:null},away=byId.get(m.away)||{name:m.away||"?",short:m.away||"?",crest:null};
   const teams=[home,away].map(t=>{const logo=safeURL(t.crest);return '<span class="team-badge" title="'+esc(t.name)+'">'+(logo?'<img src="'+esc(logo)+'" alt="'+esc(t.name)+'" loading="lazy">':esc((t.short||t.name).split(" ").map(x=>x[0]).join("").slice(0,3).toUpperCase()))+'</span>'}).join("");
   h+='<div class="match"><div class="matchdate">'+esc(dateText(m.date))+'</div><div class="matchteams">'+teams+'<div class="matchnames"><strong>'+esc(home.short||home.name)+'</strong><div>'+esc(away.short||away.name)+'</div><div class="source">'+esc(m.competition)+'</div></div></div><div class="score">'+Number(m.homeScore)+' — '+Number(m.awayScore)+'</div></div>';
  }
  h+='<div class="row"><div><strong>Posiciones y próximos partidos</strong><div class="row-sub">Fuente oficial · Torneo Clausura 2026</div></div><a class="readmore" target="_blank" rel="noopener noreferrer" href="'+esc(safeURL(snapshot.standingsUrl)||"https://www.ligaprofesional.ar/")+'">Ver tabla ↗</a></div>';
  h+='<p class="source">Actualizado: '+esc(snapshot.asOf||"Sin fecha")+'. '+esc(snapshot.note||"");
  h+=' Datos informativos, no en vivo. <a href="'+esc(safeURL(snapshot.fixturesUrl)||"https://www.ligaprofesional.ar/")+'" target="_blank" rel="noopener noreferrer">Fixture oficial ↗</a></p></div>';
 }
 return h+'</section>';
}

/* Compact disclosure: no oversized football hero, no duplicate page header. */
export function sportsCompact(snapshot,catalog,open=false){
 const teams=new Map((catalog?.teams||[]).map(t=>[t.id,t]));
 const club=teams.get(snapshot?.teamId);
 const crest=safeURL(club?.crest);
 let out='<section class="student-section student-football">';
 out+='<button type="button" class="student-fold" data-action="expand" data-id="__football" aria-expanded="'+!!open+'">';
 out+='<span class="student-football-title">'+(crest?'<img src="'+esc(crest)+'" class="student-smallcrest" alt="" loading="lazy">':'')+'<span>'+esc(club?.short||"Estudiantes")+'</span></span>';
 out+='<span class="student-chevron" aria-hidden="true">'+(open?"−":"+")+'</span></button>';
 if(open){
  out+='<div class="student-sports-detail">';
  if(snapshot?.next){
   const match=snapshot.next,opponent=teams.get(match.home===snapshot.teamId?match.away:match.home);
   out+='<div class="student-sport-next">'+esc(dateText(match.date))+' · '+esc(opponent?.short||"Rival")+'</div>';
  }
  const recent=(snapshot?.recent||[]).slice(0,4);
  for(const m of recent){
   const home=teams.get(m.home)||{short:"Local"},away=teams.get(m.away)||{short:"Visitante"};
   const crestHTML=team=>{const u=safeURL(team.crest);return u?'<img class="student-matchcrest" loading="lazy" src="'+esc(u)+'" alt="">':'<span class="student-matchfallback">'+esc((team.short||"?").slice(0,2).toUpperCase())+'</span>'};
   out+='<div class="student-result"><span class="student-result-date">'+esc(dateText(m.date))+'</span><span class="student-result-teams">'+crestHTML(home)+'<span>'+esc(home.short)+'</span><strong>'+Number(m.homeScore)+'–'+Number(m.awayScore)+'</strong><span>'+esc(away.short)+'</span>'+crestHTML(away)+'</span></div>';
  }
  const link=safeURL(snapshot?.standingsUrl);
  if(link)out+='<a class="student-standing-link" href="'+esc(link)+'" target="_blank" rel="noopener noreferrer">Fixture / tabla ↗</a>';
  if(snapshot?.asOf)out+='<span class="student-sport-date">'+esc(snapshot.asOf)+'</span>';
  out+='</div>';
 }
 return out+'</section>';
}
