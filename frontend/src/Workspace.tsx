import {useCallback, useEffect, useRef, useState} from "react";
import type {Controls, Screen, Session, Workspace, Save} from "./types";
import {api, ApiError, messageOf} from "./api";
import {Brand, ErrorBox, Icon, roles} from "./common";
import {ReviewDesk} from "./ReviewDesk";
import {PatientNotes, Consent, Requests} from "./Patient";
import {Results} from "./Results";
import {GovernanceView} from "./Governance";

type Props={session:Session; end:(notice:string)=>void};
export function WorkspaceView({session,end}:Props){
  const {role,csrf}=session, profile=roles[role];
  const [active,setActive]=useState<Screen>(profile.tabs[0]);
  const [work,setWork]=useState<Workspace|null>(null);
  const [busy,setBusy]=useState(false);
  const [error,setError]=useState("");
  const [status,setStatus]=useState("");
  const [dark,setDark]=useState(false);
  const [revision,setRevision]=useState(0);
  const [dirty,setDirty]=useState(false);
  const running=useRef(false);
  const names:Record<Screen,string>={
    notes:role==="patient"?"Visit notes":"Review desk",
    results:role==="clinician"?"Results inbox":role==="laboratory"?"Worklist":"Results",
    requests:"Corrections", consent:"Consent", audit:"Oversight"
  };

  const handleError=useCallback((e:unknown)=>{
    if(e instanceof ApiError && (e.status===401||e.status===403)){
      end("Session ended or access changed. Select your workspace again.");
      return;
    }
    setError(messageOf(e));
  },[end]);
  const refresh=useCallback(async (signal?:AbortSignal)=>{
    const updated=await api<Workspace & {role?:string}>("/workspace",undefined,undefined,"GET",signal);
    if(signal?.aborted)return;
    if(updated.role && updated.role!==role){
      end("The active workspace changed in another tab. Sign in again.");
      return;
    }
    setWork(updated);
  },[role,end]);
  useEffect(()=>{
    const controller=new AbortController();
    refresh(controller.signal).catch(e=>{if(!controller.signal.aborted)handleError(e)});
    return ()=>controller.abort();
  },[refresh,handleError]);
  useEffect(()=>{
    if(!dirty)return;
    function warn(e:BeforeUnloadEvent){e.preventDefault();e.returnValue=true;}
    window.addEventListener("beforeunload",warn);
    return ()=>window.removeEventListener("beforeunload",warn);
  },[dirty]);
  useEffect(()=>{
    document.title=names[active]+" · Errata Health";
    window.scrollTo(0,0);
  },[active,role]);
  useEffect(()=>{
    if(!status)return;
    const expiry=window.setTimeout(()=>setStatus(""),5300);
    return ()=>window.clearTimeout(expiry);
  },[status]);

  const canLeave=()=>!dirty||window.confirm("Discard unsaved review changes?");
  const save:Save=async(task,success)=>{
    if(running.current)return false;
    running.current=true;setBusy(true);setError("");setStatus("");
    let committed=false;
    try{
      await task();
      committed=true;
      setDirty(false);
      await refresh();
      setStatus(success);
    }catch(e){
      if(committed && e instanceof ApiError && ![401,403].includes(e.status)){
        setWork(null);
        setError("The change was saved. Reload the workspace to see it.");
      }else handleError(e);
    }finally{
      running.current=false;
      setBusy(false);
    }
    return committed;
  };
  function reload(){
    if(!canLeave()||running.current)return;
    setDirty(false);
    setWork(null);
    setError("");
    setStatus("");
    setRevision(k=>k+1);
    refresh().catch(handleError);
  }
  async function logout(){
    if(!canLeave()||running.current)return;
    setBusy(true);
    try{
      await api("/logout",csrf,{});
      end("Signed out.");
    }catch(e){handleError(e);setBusy(false)}
  }
  const controls:Controls={session,busy,save,reload};
  return <div className={`workspace ${dark?"dark":""} ${role}`}>
    <header className="mast">
      <div className="shell row">
        <div className="flex brand-group"><Brand/><span className="role-label">{profile.label}</span></div>
        <div className="flex mast-actions">
          <span className="safe"><Icon name="consent" size={16}/>Synthetic records</span>
          <button className="square" aria-label={dark?"Use light theme":"Use dark theme"} onClick={()=>setDark(v=>!v)}>
            <Icon name={dark?"sun":"moon"} size={19}/>
          </button>
          <button data-testid="logout" className="sign-out" disabled={busy} onClick={logout}><Icon name="exit"/>Sign out</button>
        </div>
      </div>
    </header>
    <div className="tabs">
      <div className="row shell">
        <nav aria-label={profile.label+" sections"}>
          {profile.tabs.map(tab=>
            <button key={tab} data-testid={"tab-"+tab} aria-current={active===tab?"page":undefined} disabled={busy}
              onClick={()=>{if(tab!==active&&canLeave()){setDirty(false);setActive(tab);setError("");setStatus("")}}}>
              <Icon name={tab}/>{names[tab]}
            </button>)}
        </nav>
        <button className="reload square" disabled={busy} onClick={reload} aria-label="Refresh workspace" title="Refresh workspace">
          <Icon name="refresh"/></button>
      </div>
    </div>
    <main className="shell content" id="main" aria-busy={busy}>
      <div className="notifications">
        {error&&<ErrorBox message={error} retry={reload}/>}
        {status&&<div className="notice" role="status"><Icon name="keep"/>{status}</div>}
      </div>
      {!work&&!error&&<p role="status" className="loading">Loading workspace…</p>}
      {work&&<>
        {active==="notes"&&"cases" in work&&<ReviewDesk key={revision} clinic={work} controls={controls} setDirty={setDirty} canLeave={canLeave} onError={handleError}/>}
        {active==="notes"&&"notes" in work&&<PatientNotes patient={work} controls={controls}/>}
        {active==="results"&&"results" in work&&<Results rows={work.results} controls={controls}/>}
        {active==="requests"&&"requests" in work&&<Requests rows={work.requests} controls={controls}/>}
        {active==="consent"&&"consent" in work&&<Consent granted={work.consent} controls={controls}/>}
        {active==="audit"&&"audit" in work&&<GovernanceView data={work} controls={controls}/>}
      </>}
    </main>
  </div>
}

