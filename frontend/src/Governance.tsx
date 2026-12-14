import {api} from "./api";
import {Badge,Heading,isoTime,Toggle} from "./common";
import type {Controls,Governance} from "./types";

export function GovernanceView({data,controls}:{data:Governance;controls:Controls}){
  const {busy,save,session}=controls;
  const b=data.benchmark;
  const methods:[string,number,number][]=[
    ["TF–IDF",b.top1,b.n],["Word overlap",b.overlap,b.n],
    ["BM25",b.bm25,b.n],["TF–IDF · flawed statements",b.flawed_hits,b.flawed]
  ];
  return <>
    <Heading kicker="Governance" title="Oversight" desc="Review access events, check record integrity and control source suggestions."/>
    <div className="report-grid">
      <section className="surface setting"><h2>Source assistance</h2>
        <p>Turning this off removes automated hints and requires manual confirmation. Patient permission also applies. Changing effective access resets draft confirmations.</p>
        <Toggle id="assistance" label="Enable source suggestions" checked={data.assistance} disabled={busy}
          onChange={v=>save(()=>api("/assistance",session.csrf,{enabled:v}),v?"Suggestions enabled where consent allows.":"Manual review enabled.")}/>
      </section>
      <section className="surface setting"><h2>Source matching</h2>
        <p className="subtle">First match against the reference line on synthetic development cases.</p>
        {methods.filter(([,a,n])=>Number.isFinite(a)&&n>0).map(([name,a,n])=>
          <div className="bar" key={name}>
            <div className="row"><span>{name}</span><b>{a} / {n}</b></div>
            <progress aria-label={name} max={n} value={a}/>
          </div>)}
        <small>These counts measure retrieval only. Human review performance remains untested.</small>
      </section>
    </div>
    <section className="surface audit">
      <div className="panel-head row"><h2>Audit trail</h2>
        {data.integrity?<Badge tone="good">Integrity check passed</Badge>:<Badge tone="alert">Integrity check failed</Badge>}
      </div>
      <p className="tip">Recent events only. Local checks cover the hash chain and signed snapshots.</p>
      <div className="scroll-table" tabIndex={0} role="region" aria-label="Recent audit events">
        <table>
          <thead><tr>{["Event","Time","Role","Action","Target"].map(v=><th key={v} scope="col">{v}</th>)}</tr></thead>
          <tbody>{data.audit.map(row=><tr key={row.id}><td>{row.id}</td><td>{isoTime(row.at)}</td><td>{row.actor}</td><td>{row.action}</td><td>{row.target}</td></tr>)}</tbody>
        </table>
      </div>
    </section>
  </>
}

