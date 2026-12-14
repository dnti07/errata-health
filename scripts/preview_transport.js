/* In-memory walkthrough for the single-file handout. No server or access controls.
 * The Python service is authoritative. This adapter never makes network requests.
 */
export class ApiError extends Error {
  constructor(message, status) { super(message); this.status = status; }
}
export const messageOf = e => e instanceof ApiError ? e.message : "Reopen the offline walkthrough.";
const {notes, reports, benchmark} = EXERCISE_FIXTURES;
const history = {}, requests = [], audit = [];
const clock = () => new Date().toISOString();
const reject = (message, status = 409) => { throw new ApiError(message, status); };
let role = null, assistance = true, consent = true;
function log(action, target) {
  audit.unshift({id:audit.length+1,actor:role||"exercise",action,target,at:clock()});
}
function snapshot(n) {
  (history[n.id] ||= []).unshift({at:clock(),version:n.version,decisions:structuredClone(n.decisions)});
}
notes.forEach(snapshot);
function describe(n) {
  if (assistance && consent) return n;
  return {...n,claims:n.claims.map(c=>({...c,high_risk:true,sources:[],state:"Manual review",cues:["Confirm manually"]})),
    omissions:n.turns.map((_, i)=>i+1)};
}
function view() {
  log("walkthrough.opened",role);
  if (role==="governance") return {role,assistance,audit,benchmark,integrity:true};
  const results=reports.map(r=>{
    if (role==="patient" && r.status!=="released") return {...r,value:null,unit:"",reference:"",urgent:false,acknowledged:false,events:r.events.filter(e=>e.status!=="acknowledged")};
    if (role==="clinician" && ["ordered","received"].includes(r.status)) return {...r,value:null,urgent:false};
    return r;
  });
  if (role==="laboratory") return {role,results};
  if (role==="patient") return {role,results,consent,requests,notes:notes.filter(n=>n.state==="signed").map(({id,state,title,version,signed_at,summary})=>({id,state,title,version,signed_at,summary}))};
  return {role,results,requests,assistance:consent&&assistance,cases:notes.map(({id,title,state,version})=>({id,title,state,version}))};
}
function local(path, data, method) {
  if (path==="/config") return {demo:true};
  if (path==="/login") {role=data.role;log("role.opened",role);return {role,csrf:"walkthrough"};}
  if (!role) reject("Choose a role.",401);
  if (path==="/session") return {role,csrf:"walkthrough"};
  if (path==="/workspace") return view();
  if (path==="/logout") {log("role.closed",role);role=null;return {ended:true};}
  if (path==="/consent"||path==="/assistance") {
    const before=consent&&assistance;
    if (path==="/consent") consent=data.granted;
    else assistance=data.enabled;
    if (before!==(consent&&assistance)) {
      notes.filter(n=>n.state==="draft").forEach(n=>{
        n.version++;n.decisions.forEach(d=>{d.confirmed=false;});snapshot(n);
      });
    }
    log("settings.changed",path.slice(1));
    return {consent,assistance};
  }
  const [,area,id,action]=path.split("/");
  if (area==="notes") {
    const n=notes.find(x=>x.id===id);
    if (!n) reject("Unknown exercise.",404);
    if (method==="GET") return action==="history" ? {revisions:history[id]} : describe(n);
    if (n.state==="signed"||data.version!==n.version) reject("This note changed. Reload it.");
    if (action==="sign") {
      if (!data.attest || !data.omissions_checked) reject("Complete the final checks.");
      n.summary=describe(n).claims.map(c=>{
        const d=n.decisions.find(x=>x.claim_id===c.id);
        if (!d||d.action==="flag"||((c.high_risk||d.action==="edit")&&!d.confirmed)) reject("Review all the statements first.");
        return d.action==="edit"?d.text:c.text;
      });
      n.state="signed";n.signed_at=clock();
    } else {
      n.decisions=data.decisions.map(d=>({...d,text:d.action==="edit"?d.text.trim():""}));
    }
    n.version++;snapshot(n);log(action==="sign"?"review.signed":"review.saved",id);
    return {version:n.version,signed_at:n.signed_at};
  }
  if (area==="requests") {
    if (action==="resolve") {
      const q=requests.find(x=>x.id===Number(id));
      if (!q||q.reply) reject("No open question.");
      q.reply=data.reply;log("correction.answered",q.case_id);return {id:q.id,resolved:true};
    }
    if (requests.some(q=>!q.reply&&q.case_id===data.case_id&&q.claim_id===data.claim_id)) reject("A question is already open for this statement.");
    const next=requests.length+1;
    requests.unshift({...data,id:next,reply:null});log("correction.requested",data.case_id);return {id:next};
  }
  if (area==="results") {
    const r=reports.find(r=>r.id===id);
    if (!r||data.version!==r.version) reject("This report changed. Refresh it.");
    if (action==="acknowledge") {
      if (r.status!=="verified"||!r.urgent||r.acknowledged) reject("Nothing to acknowledge.");
      r.acknowledged=true;
    } else {
      if (({ordered:"received",received:"verified",verified:"released"})[r.status]!==data.target) reject("Complete the current stage.");
      if (data.target==="released"&&r.urgent&&!r.acknowledged) reject("A clinician must acknowledge this training report.");
      r.status=data.target;
    }
    r.version++;
    const status=action==="acknowledge"?"acknowledged":r.status;
    r.events.push({status,at:clock()});log("report."+status,id);return {id,version:r.version};
  }
  reject("Unavailable in this exercise.",404);
}
export async function api(path, csrf, payload, method=payload===undefined?"GET":"POST", signal) {
  if(signal?.aborted) throw new DOMException("Aborted","AbortError");
  return structuredClone(local(path,payload,method));
}

