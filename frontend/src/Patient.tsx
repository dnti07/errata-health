import {useState} from "react";
import {api} from "./api";
import type {Controls,Inquiry,Patient} from "./types";
import {Badge,Empty,Heading,Icon,isoTime,pad,Toggle} from "./common";

export function PatientNotes({patient,controls}:{patient:Patient;controls:Controls}){
  const {save,session,busy}=controls;
  const [target,setTarget]=useState("");
  const [reason,setReason]=useState("");
  async function ask(caseId:string,claim:number){
    if(await save(()=>api("/requests",session.csrf,{case_id:caseId,claim_id:claim,reason:reason.trim()}),"Question sent to the clinician workspace.")){
      setReason("");setTarget("");
    }
  }
  return <>
    <Heading kicker="Patient record" title="Your visit notes" desc="Read signed summaries and ask for a correction on the exact line that concerns you."/>
    {!patient.notes.length&&<Empty title="No signed notes yet">Your summaries will appear here after clinician sign-off.</Empty>}
    <div className="reading stack">{patient.notes.map(n=>
      <article className="surface" key={n.id}>
        <div className="panel-head row">
          <div><small>{n.id} · {isoTime(n.signed_at)}</small><h2>{n.title}</h2></div>
          <Badge tone="good">Clinician signed</Badge>
        </div>
        {n.summary.map((s,i)=>{
          const id=n.id+"-"+(i+1);
          const thread=patient.requests.filter(r=>r.case_id===n.id&&r.claim_id===i+1);
          const pending=thread.some(r=>!r.reply);
          return <section key={id} className="statement">
            <div className="row quote-line">
              <div className="claim book"><span>{pad(i+1)}</span>{s}</div>
              {pending?<Badge>Question sent</Badge>:
                <button className="plain" data-testid={"request-"+id} disabled={busy} aria-expanded={target===id}
                  onClick={()=>{setReason("");setTarget(target===id?"":id)}}>
                  <Icon name="requests"/>{target===id?"Cancel":"Request correction"}
                </button>}
            </div>
            {thread.filter(r=>r.reply).map(r=><p key={r.id} className="reference"><b>Clinician addendum</b> {r.reply}</p>)}
            {target===id&&!pending&&<form onSubmit={e=>{e.preventDefault();ask(n.id,i+1)}}>
              <label className="field">What needs to change? Use fictional details only.
                <textarea data-testid="reason" maxLength={500} rows={3} disabled={busy} required value={reason} onChange={e=>setReason(e.target.value)}/>
              </label>
              <button className="primary" data-testid="send-request" type="submit" disabled={busy||!reason.trim()}>Send request <Icon name="arrow"/></button>
            </form>}
          </section>
        })}
        <p className="tip">This summary is a signed version of a simulated AI draft. Corrections appear as separate replies.</p>
      </article>
    )}</div>
  </>
}

export function Consent({granted,controls}:{granted:boolean;controls:Controls}){
  const {busy,session,save}=controls;
  return <>
    <Heading kicker="Patient preferences" title="Consent" desc="Choose how the clinician can check your fictional conversations."/>
    <section className="surface reading setting">
      <div className="row"><h2>Source assistance</h2><Badge tone={granted?"good":"soft"}>{granted?"Allowed":"Off"}</Badge></div>
      <p>When allowed, the review desk may use local text matching to suggest relevant lines. A clinician must check every statement. The governance workspace can turn suggestions off for everyone.</p>
      <Toggle id="consent" label="Allow suggested source links" checked={granted} disabled={busy} onChange={v=>
        save(()=>api("/consent",session.csrf,{granted:v}),v?"Permission granted.":"Permission withdrawn.")}/>
      <p className="subtle">This setting takes effect immediately on the server. Open drafts may need a fresh review. Signed notes remain unchanged.</p>
    </section>
  </>
}

function RequestRow({request:r,controls}:{request:Inquiry;controls:Controls}){
  const {session,busy,save}=controls;
  const [reply,setReply]=useState("");
  const clinician=session.role==="clinician";
  return <article className="surface setting">
    <div className="row"><h2>{r.case_id} · Statement {pad(r.claim_id)}</h2>
      {r.reply?<Badge tone="good">Answered</Badge>:<Badge>Awaiting reply</Badge>}</div>
    <small>Request {pad(r.id)}</small>
    <p className="book">{r.reason}</p>
    {r.reply?<div className="reference"><b>Clinician addendum</b> {r.reply}</div>:clinician?
      <form onSubmit={e=>{e.preventDefault();save(()=>api(`/requests/${r.id}/resolve`,session.csrf,{reply:reply.trim()}),"Reply appended to the patient record.")}}>
        <label className="field">Reply to the patient · fictional information only
          <textarea data-testid={"reply-"+r.id} maxLength={500} required rows={3} value={reply} disabled={busy} onChange={e=>setReply(e.target.value)}/>
        </label>
        <button className="primary" data-testid={"resolve-"+r.id} type="submit" disabled={!reply.trim()||busy}>Send addendum <Icon name="arrow"/></button>
      </form>:null}
  </article>
}
export function Requests({rows,controls}:{rows:Inquiry[];controls:Controls}){
  return <>
    <Heading kicker="Follow-up" title="Corrections" desc="Each question is attached to a signed statement. Replies preserve the original text."/>
    {rows.length===0?<Empty title="No correction requests">Questions sent from a signed visit summary will appear here.</Empty>:
      <div className="reading stack">{rows.map(r=><RequestRow key={r.id} request={r} controls={controls}/>)}</div>}
  </>
}

