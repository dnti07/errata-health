import {api} from "./api";
import type {Controls,Result,Stage} from "./types";
import {Badge,Empty,Heading,Icon,isoTime} from "./common";

const stages:Stage[]=["ordered","received","verified","released"];
const labels:Record<Stage,string>={ordered:"Ordered",received:"Received",verified:"Verified",released:"Released"};
const actions:Record<Stage,string>={ordered:"",received:"Record receipt",verified:"Verify report",released:"Release report"};

export function nextStage(row:Result){
  const next=stages[stages.indexOf(row.status)+1];
  if(!stages.includes(row.status)||!next||(next==="released"&&row.urgent&&!row.acknowledged))return null;
  return next;
}
export function ResultCard({result:r,controls}:{result:Result;controls:Controls}){
  const {busy,session,save}=controls;
  const next=nextStage(r);
  const waiting=r.urgent && r.status==="verified" && !r.acknowledged;
  const stage=stages.indexOf(r.status);
  const patient=session.role==="patient";
  return <article className="surface result-card">
    <div className="panel-head row">
      <div><small>{r.id} · Version {r.version}</small><h2>{r.name}</h2></div>
      <Badge tone={r.status==="released"?"good":"soft"}>{labels[r.status]}</Badge>
    </div>
    <div className="result-body">
      <ol className="progress" aria-label="Report status">
        {stages.map((s,i)=><li className={i<=stage?"reached":""} key={s} aria-current={stage===i?"step":undefined}>
          <span>{i<=stage?<Icon name="keep" size={14}/>:i+1}</span>{labels[s]}
        </li>)}
      </ol>
      {r.value!=null?<div className="measurement row">
        <div><small>Fictional value</small><div><b>{r.value}</b> {r.unit}</div></div>
        <div><small>Illustrative range</small><div>{r.reference} {r.unit}</div></div>
      </div>:<p className="pending">The value will appear after {patient?"release":"verification"}.</p>}
      {r.urgent&&<div className="critical">
        <Icon name="caution"/>
        <div><b>Urgent training report</b>
          <p>{r.acknowledged?"Clinician acknowledgement recorded.":waiting?"A clinician must acknowledge this report before release.":"After verification, a clinician must acknowledge this report."}</p>
        </div>
      </div>}
      {r.value!=null&&patient&&<p className="subtle">This fictional index demonstrates the reporting process. It has no medical meaning.</p>}
      <details><summary>Report history</summary>
        <ol className="timeline">{r.events.map((event,i)=><li key={i}><b>{event.status}</b> <span>{isoTime(event.at)}</span></li>)}</ol>
      </details>
      {session.role==="laboratory"&&next&&<button className="primary" disabled={busy} data-testid={`advance-${r.id}-${next}`}
        onClick={()=>save(()=>api(`/results/${r.id}/advance`,session.csrf,{version:r.version,target:next}),r.id+" · "+labels[next])}>
        {actions[next]} <Icon name="arrow"/>
      </button>}
      {session.role==="clinician"&&waiting&&
        <button className="primary" type="button" disabled={busy} data-testid={"acknowledge-"+r.id}
          onClick={()=>save(()=>api(`/results/${r.id}/acknowledge`,session.csrf,{version:r.version}),"Acknowledgement recorded. Laboratory release is now available.")}>
          Acknowledge report <Icon name="keep"/></button>}
    </div>
  </article>
}
export function Results({rows,controls}:{rows:Result[];controls:Controls}){
  const lab=controls.session.role==="laboratory", patient=controls.session.role==="patient";
  return <>
    <Heading kicker="Report tracking" title={lab?"Laboratory worklist":patient?"Your results":"Results inbox"}
      desc={lab?"Record receipt, verify and release fictional reports in sequence.":patient?"Follow your report from order to release.":"Check verified reports and acknowledge urgent items before release."}/>
    {!rows.length?<Empty title="No reports yet">Reports will appear when ordered.</Empty>:
      <div className="report-grid">{rows.map(r=><ResultCard key={r.id} result={r} controls={controls}/>)}</div>}
  </>
}

