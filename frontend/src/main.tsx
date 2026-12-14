import {useEffect, useState} from "react";
import {createRoot} from "react-dom/client";
import {api, ApiError, messageOf} from "./api";
import {Brand, ErrorBox} from "./common";
import {Entry} from "./Entry";
import {WorkspaceView} from "./Workspace";
import type {Session} from "./types";

function App(){
  const [config,setConfig]=useState<{demo:boolean}|null>(null);
  const [session,setSession]=useState<Session|null>(null);
  const [error,setError]=useState("");
  const [notice,setNotice]=useState("");
  const [attempt,setAttempt]=useState(0);

  useEffect(()=>{
    const controller = new AbortController();
    async function start(){
      setError("");
      const signal=controller.signal;
      const mode=await api<{demo:boolean}>("/config",undefined,undefined,"GET",signal);
      try{
        const restored=await api<Session>("/session",undefined,undefined,"GET",signal);
        if(!signal.aborted) setSession(restored);
      }catch(e){
        if (!(e instanceof ApiError && e.status===401)) throw e;
      }
      if(!signal.aborted) setConfig(mode);
    }
    start().catch(e=>{if(!controller.signal.aborted)setError(messageOf(e))});
    return ()=>controller.abort();
  },[attempt]);

  useEffect(()=>{
    window.scrollTo(0,0);
    if(!session) document.title="Errata Health · Research workspace";
  },[session]);

  if(!config) return <>
    <header className="mast"><div className="shell row"><Brand/></div></header>
    <main className="shell entry" id="main">{error?<ErrorBox message={error} retry={()=>setAttempt(n=>n+1)}/>:<p role="status">Preparing the workspace…</p>}</main>
  </>;
  return <>
    <a className="skip" href="#main">Skip to content</a>
    {session?<WorkspaceView session={session} end={msg=>{setSession(null);setNotice(msg)}}/>:
      <Entry demo={config.demo} onLogin={setSession} notice={notice}/>}
    <footer className="footer">
      <div className="shell row">
        <span>Errata Health <span aria-hidden="true"> · </span> Research prototype</span>
        <span>Fictional records only. No clinical use.</span>
        <span>Mohammad Hammad Faridi</span>
      </div>
    </footer>
  </>;
}
createRoot(document.getElementById("root")!).render(<App/>);

