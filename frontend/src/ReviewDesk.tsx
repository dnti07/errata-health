import {useEffect,useState} from "react";
import {api,messageOf} from "./api";
import type {Claim,Clinic,Controls,Decision,Note} from "./types";
import {Badge,Dialog,Empty,ErrorBox,Heading,Icon,isoTime,pad} from "./common";

type Props={clinic:Clinic;controls:Controls;setDirty:(v:boolean)=>void;canLeave:()=>boolean;onError:(e:unknown)=>void};
type HistoryData={revisions:{version:number;decisions:Decision[];at:string}[]};
function History({id,close}:{id:string;close:()=>void}){
  const [data,setData]=useState<HistoryData>();
  const [error,setError]=useState("");
  useEffect(()=>{api<HistoryData>(`/notes/${id}/history`).then(setData).catch(e=>setError(messageOf(e)))},[id]);
  return <Dialog title={"History · "+id} onClose={close}>
    {error?<ErrorBox message={error}/>:!data?<p role="status">Loading revisions…</p>:
      data.revisions.map(r=><article key={r.version} className="revision">
        <h3>Version {r.version}</h3><small>{isoTime(r.at)}</small>
        {!r.decisions.length&&<p>No recorded decisions.</p>}
        {r.decisions.map(d=><p key={d.claim_id}>{pad(d.claim_id)} · {d.action} {d.confirmed?" · confirmed":""} {d.text}</p>)}
      </article>)}
  </Dialog>
}

export function ReviewDesk(props:Props){
  const {clinic,controls,canLeave,setDirty,onError}=props;
  const [id,select]=useState(clinic.cases.find(c=>c.id==="C05")?.id||clinic.cases[0]?.id||"");
  const [note,setNote]=useState<Note>();
  const [history,setHistory]=useState(false);
  const selected=clinic.cases.find(c=>c.id===id);
  useEffect(()=>{
    const controller=new AbortController();
    if(id)api<Note>("/notes/"+id,undefined,undefined,"GET",controller.signal)
      .then(n=>{if(!controller.signal.aborted)setNote(n)})
      .catch(e=>{if(!controller.signal.aborted)onError(e)});
    return ()=>controller.abort();
  },[id,selected?.version,onError]);
  if(!selected)return <Empty title="No notes assigned">Check again when a fictional encounter is available.</Empty>;
  return <>
    <Heading kicker="Clinical documentation" title="Review desk" desc="Compare each draft statement with the entire conversation.">
      <label className="picker">Encounter
        <select data-testid="case-picker" value={id} disabled={controls.busy}
          onChange={e=>{if(e.target.value!==id&&canLeave()){select(e.target.value);setDirty(false);setNote(undefined)}}}>
          {clinic.cases.map(c=><option key={c.id} value={c.id}>{c.id} · {c.title} · {c.state}</option>)}
        </select>
      </label>
    </Heading>
    {note && note.id===id && note.version===selected.version?<>
      <div className="case-strip row">
        <div className="flex"><span className="micro">{note.id}</span><h2>{note.title}</h2></div>
        <div className="flex">
          {note.state==="signed"?<Badge tone="good">Clinician signed</Badge>:<Badge>Simulated AI draft</Badge>}
          <button className="plain" onClick={()=>setHistory(true)}><Icon name="audit"/>History · v{note.version}</button>
        </div>
      </div>
      <Editor key={id+"-"+note.version} note={note} {...props}/>
      {history&&<History id={id} close={()=>setHistory(false)}/>}
    </>:<p role="status">Retrieving note…</p>}
  </>
}

export function canSign(note:Note, marks:Decision[]){
  return note.claims.length>0 && note.claims.every(c=>{
    const d=marks.find(dec=>dec.claim_id===c.id);
    return d && d.action!=="flag" && (!(c.high_risk || d.action==="edit") || d.confirmed);
  });
}

function Lines({turns,selected}:{turns:string[];selected:number[]}){
  return <ol className="transcript">
    {turns.map((line,i)=>{
      const cut=line.indexOf(": ");
      return <li key={i} className={selected.includes(i+1)?"matched":""}>
        <span aria-label={"Line "+(i+1)}>{pad(i+1)}</span>
        <div>{cut>0&&<b>{line.slice(0,cut)}</b>}{line.slice(cut>0?cut+2:0)}</div>
      </li>
    })}
  </ol>
}

function Editor({note,controls,clinic,setDirty}:Props&{note:Note}){
  const {save,session,busy}=controls;
  const [marks,setMarks]=useState(note.decisions);
  const [changed,setChanged]=useState(false);
  const [attest,setAttest]=useState(false);
  const [checked,setChecked]=useState(false);
  const [active,setActive]=useState<number>();
  const [overlay,setOverlay]=useState(false);
  const highlighted=note.claims.find(c=>c.id===active)?.sources||[];
  const draft=note.state==="draft";
  const ready=!changed && canSign(note,marks);
  const flags=marks.filter(m=>m.action==="flag").length;
  const invalid=marks.some(m=>m.action==="edit"&&(!m.text.trim()||m.text.trim()===note.claims.find(c=>c.id===m.claim_id)?.text));
  function update(d:Decision){
    setChanged(true);setDirty(true);setAttest(false);setChecked(false);
    setMarks(old=>[...old.filter(x=>x.claim_id!==d.claim_id),d].sort((a,b)=>a.claim_id-b.claim_id));
  }
  async function persist(){
    await save(()=>api("/notes/"+note.id,session.csrf,{version:note.version,decisions:marks},"PUT"),"Review saved.");
  }
  async function sign(){
    await save(()=>api(`/notes/${note.id}/sign`,session.csrf,{version:note.version,attest,omissions_checked:checked}),"Note signed and available in the patient workspace.");
  }
  return <div className="desk">
    <div className="left-column">
      <section className="surface">
        <div className="panel-head row"><h3>Conversation</h3><small>{note.turns.length} lines</small></div>
        <Lines turns={note.turns} selected={highlighted}/>
      </section>
      {draft&&<section className="surface coverage">
        <h3>{clinic.assistance?"Possible omissions":"Manual coverage"}</h3>
        <p>{clinic.assistance?"These lines may be missing from the draft. Check whether they change its meaning.":"Check every line while suggestions are off."}</p>
        {note.omissions.length===0?<small>No unmatched lines identified. Check the full conversation.</small>:
          note.omissions.map(n=><p key={n}><b>{pad(n)}</b> {note.turns[n-1]}</p>)}
      </section>}
    </div>
    <section className="surface draft">
      <div className="panel-head row"><h3>{draft?"Review statements":"Signed summary"}</h3>
        <small>{draft?marks.length+" / "+note.claims.length+" reviewed":isoTime(note.signed_at)}</small>
        <button className="secondary mobile-only" onClick={()=>setOverlay(true)}><Icon name="notes"/>Transcript</button>
      </div>
      {draft?<><p className="tip">{clinic.assistance?"Links are suggestions. Check the context before deciding. Sensitive items need a first decision before hints appear.":"Source assistance is off. Check and confirm each statement manually."}</p>
        {note.claims.map(c=><Statement key={c.id} claim={c} turns={note.turns} assist={clinic.assistance} busy={busy}
          decision={marks.find(m=>m.claim_id===c.id)} open={c.id===active}
          reveal={()=>setActive(c.id===active?undefined:c.id)} update={update}/>)}
        <div className="savebar row">
          <span>{invalid?"Change the wording of each edit.":changed?"Unsaved changes":flags?`Resolve ${flags} flagged item(s).`:"Saved · v"+note.version}</span>
          <button className="secondary" data-testid="save-note" disabled={busy||!changed||invalid} onClick={persist}>Save review</button>
        </div>
        <div className="signbox">
          <h3>Sign and share</h3>
          <p>{ready?"Signing locks this version and shares it with the simulated patient.":"Save every decision, resolve all flags and confirm sensitive or edited statements to unlock signing."}</p>
          <label className="check"><input type="checkbox" data-testid="omissions-checked" disabled={!ready||busy} checked={checked} onChange={e=>setChecked(e.target.checked)}/>I checked the conversation for omissions.</label>
          <label className="check"><input type="checkbox" data-testid="attest" disabled={!ready||busy} checked={attest} onChange={e=>setAttest(e.target.checked)}/>I accept responsibility for this simulated note.</label>
          <button className="primary" data-testid="sign-note" disabled={!ready||busy||!attest||!checked} onClick={sign}>Sign note <Icon name="keep"/></button>
        </div></>:<>
          {note.summary.map((text,i)=><article className="statement" key={i}>
            <div className="claim"><span>{pad(i+1)}</span>{text}</div>
            {note.claims[i]&&text!==note.claims[i].text&&<p className="original">Original draft · <del>{note.claims[i].text}</del></p>}
          </article>)}
          <p className="tip">Signed text is locked. Patient questions and addenda appear under Corrections.</p>
        </>}
    </section>
    {overlay&&<Dialog title="Conversation" onClose={()=>setOverlay(false)}><Lines turns={note.turns} selected={highlighted}/></Dialog>}
  </div>
}

type StatementProps={claim:Claim;decision?:Decision;turns:string[];update:(d:Decision)=>void;open:boolean;reveal:()=>void;assist:boolean;busy:boolean};
export function Statement({claim:c,decision:d,turns,update,open,reveal,assist,busy}:StatementProps){
  const ids=c.sources;
  const context=turns.map((t,i)=>({t,n:i+1})).filter(({n})=>ids.some(x=>Math.abs(n-x)<=1));
  const allowed=!c.high_risk||d!==undefined;
  return <article className="statement" aria-labelledby={"st-"+c.id}>
    <div id={"st-"+c.id} className="claim"><span>{pad(c.id)}</span>{c.text}</div>
    {c.high_risk&&<span className="risk"><Icon name="caution" size={15}/>Explicit check required</span>}
    <div className="row choices">
      <div className="flex">
        {(["keep","flag","edit"] as const).map(action=><button key={action} data-testid={action+"-"+c.id}
          className={"choice "+action} disabled={busy} aria-pressed={d?.action===action}
          onClick={()=>{if(d?.action!==action)update({claim_id:c.id,action,text:action==="edit"?c.text:"",confirmed:false})}}>
          <Icon name={action} size={16}/>{action[0].toUpperCase()+action.slice(1)}</button>)}
      </div>
      {assist&&<button className="plain hint" data-testid={"source-"+c.id} disabled={!allowed} aria-expanded={open} onClick={reveal}>
        <Icon name="link" size={16}/>{!allowed?"Decide first":open?"Hide context":!ids.length?"No source found":"Check sources"}
      </button>}
    </div>
    {open&&allowed&&assist&&<div className="reference">
      <b>Draft cue · {c.state}</b>
      {c.cues.length>0&&<div className="subtle">{c.cues.join(" · ")}</div>}
      {context.length===0?<p>No matching line. Read the full exchange.</p>:context.map(({n,t})=>
        <p key={n}><b>{pad(n)} {ids.includes(n)?"· Suggested":"· Context"}</b> {t}</p>)}
    </div>}
    {d?.action==="edit"&&<label className="field">Replacement · fictional information only
      <textarea data-testid={"edit-text-"+c.id} maxLength={500} value={d.text} rows={3} disabled={busy}
        onChange={e=>update({...d,confirmed:false,text:e.target.value})}/>
    </label>}
    {d&&d.action!=="flag"&&(d.action==="edit"||c.high_risk)&&
      <label className="check"><input type="checkbox" disabled={busy} data-testid={"confirm-"+c.id} checked={d.confirmed}
        onChange={e=>update({...d,confirmed:e.target.checked})}/>I checked statement {c.id} against the conversation.</label>}
  </article>
}

