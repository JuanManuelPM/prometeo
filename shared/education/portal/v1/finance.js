/* Finance logic is data-only and stores cents, never floating amounts. */
export function parseARS(text){const s=String(text??"").trim().replace(/\s/g,"").replace(/^ARS|^\$/i,"");if(!/^\d{1,9}(?:[.]\d{3})*(?:,\d{1,2})?$|^\d{1,9}(?:,\d{1,2})?$/.test(s))throw Error("Importe inválido. Usá 12500 o 12.500,50.");let [a,b=""]=s.split(",");a=a.replaceAll(".","");const n=BigInt(a)*100n+BigInt((b+"00").slice(0,2));if(n>100000000000n)throw Error("Importe demasiado grande.");return Number(n)}
export function ars(cents){return new Intl.NumberFormat("es-AR",{style:"currency",currency:"ARS",minimumFractionDigits:2}).format(cents/100)}
export function ledger(vault,personId=null){
 const people=vault.people||[],sessions=(vault.sessions||[]).filter(s=>!personId||s.personId===personId);
 const payments=(vault.payments||[]).filter(p=>!personId||p.personId===personId);
 const adjustments=(vault.adjustments||[]).filter(a=>!personId||a.personId===personId);
 const earned=sessions.filter(s=>s.status==="done").reduce((a,s)=>a+(Number.isInteger(s.cents)?s.cents:0),0);
 const received=payments.reduce((a,p)=>a+(Number.isInteger(p.cents)?p.cents:0),0);
 const adjusted=adjustments.reduce((a,v)=>a+(Number.isInteger(v.deltaCents)?v.deltaCents:0),0);
 let available=Math.max(0,received-adjusted),unpaidCount=0,partialCount=0;
 for(const item of sessions.filter(s=>s.status==="done").sort((a,b)=>(a.date||"").localeCompare(b.date||""))){
  const cost=Number.isInteger(item.cents)?item.cents:0;
  const left=Math.max(0,cost-available);
  if(left>0){unpaidCount++;if(available>0)partialCount++}
  available=Math.max(0,available-cost);
 }
 return {earned,received,adjusted,due:earned+adjusted-received,unpaidCount,partialCount,
  planned:sessions.filter(s=>s.status==="planned").length,done:sessions.filter(s=>s.status==="done").length,
  cancelled:sessions.filter(s=>s.status==="cancelled").length,all:sessions.length,people:people.length};
}
export function dateOnly(iso){return /^\d{4}-\d{2}-\d{2}$/.test(iso)?iso:new Date().toISOString().slice(0,10)}
export function nextSessions(vault,from=new Date().toISOString().slice(0,10)){return (vault.sessions||[]).filter(s=>s.status==="planned"&&s.date>=from).sort((a,b)=>(a.date+" "+a.start).localeCompare(b.date+" "+b.start))}
export function capStr(x,length=180){return String(x??"").trim().slice(0,length)}
