import {useState} from "react";
import {api, messageOf} from "./api";
import {Brand, Dialog, ErrorBox, Icon, roles} from "./common";
import type {Role,Session} from "./types";

type Props = {demo:boolean;onLogin:(session:Session)=>void;notice:string};
export function Entry({demo,onLogin,notice}:Props){
  const [about,setAbout]=useState(false);
  const [busy,setBusy]=useState(false);
  const [error,setError]=useState("");
  const [selected,setSelected]=useState<Role|null>(null);
  const [password,setPassword]=useState("");
  async function login(role:Role){
    if (busy) return;
    setBusy(true); setError("");
    try{
      const session=await api<Session>("/login",undefined,{role,...(demo?{}:{password})});
      onLogin(session);
    }catch(e){setError(messageOf(e));setBusy(false);}
  }
  return <>
    <header className="mast"><div className="shell row">
      <Brand/>
      <div className="flex meta"><span className="safe"><Icon name="consent" size={16}/>Synthetic records only</span>
        <button className="about" onClick={()=>setAbout(true)}><Icon name="info" size={17}/>About the study</button>
      </div>
    </div></header>
    <main id="main">
      <section className="hero" aria-label="Research introduction">
        <div className="hero-art" aria-hidden="true"/>
        <div className="shell">
          <div className="eyebrow ornament">Human-centred healthcare AI</div>
          <h1>AI drafts.<br/><em>Humans verify.</em></h1>
          <p>Trace a statement back to the conversation. Follow a report from the laboratory to the person waiting for it.</p>
        </div>
      </section>
      <section className="shell entry" id="workspaces" aria-labelledby="enter-title">
        <div className="row">
          <h2 id="enter-title">Choose a workspace</h2>
          <span className="subtle">{demo?"Local demo · Fictional cases only":"Local sign-in · Fictional cases only"}</span>
        </div>
        {notice&&<p role="status">{notice}</p>}
        {error&&!selected&&<ErrorBox message={error}/>}
        <div className="role-grid" aria-busy={busy}>
          {(Object.keys(roles) as Role[]).map(role=>
            <button data-testid={"role-"+role} className="role-card" key={role} disabled={busy}
              onClick={()=>demo?login(role):setSelected(role)}>
              <span className="row"><Icon name={role} size={30}/><Icon name="arrow" size={23}/></span>
              <span className="name">{roles[role].label}</span>
              <span className="desc">{roles[role].desc}</span>
            </button>)}
        </div>
        {busy&&<p role="status">Opening workspace…</p>}
      </section>
    </main>
    {about&&<Dialog title="About the study" onClose={()=>setAbout(false)}>
      <p>Errata Health follows a question in Mohammad Hammad Faridi’s healthcare AI preprint. When an AI system drafts a note, what does it take to verify it?</p>
      <p>These scripted notes let you review a draft, follow the source and ask for a correction. The software suggests lines by matching words. A link may point to an unrelated passage or miss a condition.</p>
      <p>The prototype uses fictional records. It has no clinical validation. Never enter personal information or use it to make care decisions.</p>
      <a className="primary" href="https://doi.org/10.5281/zenodo.20707263" target="_blank" rel="noreferrer">Read the preprint <Icon name="external"/></a>
    </Dialog>}
    {selected&&<Dialog title={roles[selected].label+" sign-in"} onClose={()=>{if(!busy){setSelected(null);setPassword("");setError("");}}}>
      <form onSubmit={e=>{e.preventDefault();login(selected)}}>
        <label className="field">Workspace password
          <input required type="password" autoComplete="current-password" value={password} onChange={e=>setPassword(e.target.value)}/>
        </label>
        {error&&<ErrorBox message={error}/>}
        <button className="primary" disabled={!password||busy}>{busy?"Opening…":"Sign in"}</button>
      </form>
    </Dialog>}
  </>
}

