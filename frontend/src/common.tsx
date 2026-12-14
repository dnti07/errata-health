import {useEffect, useRef, type ReactNode} from "react";
import type {Role,Screen} from "./types";

const glyphs = {
  clinician:"M7 4h-3v6a5 5 0 0 0 10 0V4h-3M9 15v1a5 5 0 0 0 10 0v-4M17 10a2 2 0 1 0 4 0a2 2 0 1 0-4 0M7 3v2m4-2v2",
  patient:"M12 21S2 14 2 8.5C2 3 9 1 12 6c3-5 10-3 10 2.5C22 14 12 21 12 21Zm-4-10h2l2-3 2 6 1-3h2",
  laboratory:"M8 3h8M10 3v6L4 18a2 2 0 0 0 2 3h12a2 2 0 0 0 2-3l-6-9V3M7 14h10M12 17h.3",
  governance:"M12 2 3.5 5v5c0 5 3 9 8.5 12 5.5-3 8.5-7 8.5-12V5L12 2Zm-4 9 3 3 5-5",
  notes:"M6 2h9l4 4v16H5V2h1Zm8 0v5h5M8 11h8m-8 4h8m-8 4h4",
  requests:"M3 4h18v13H9l-6 4V4Zm5 5h8m-8 4h5",
  audit:"M12 4a8 8 0 1 1-7.6 10M4 4v6h6M4 10a8 8 0 0 1 8-6M12 8v5l3 2",
  results:"M4 4v16h16M8 16v-5m5 5V5m5 11V9",
  consent:"M5 10h14v11H5zM8 10V7a4 4 0 0 1 8 0v3m-4 4v3",
  sun:"M7 12a5 5 0 1 0 10 0 5 5 0 1 0-10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5",
  moon:"M20 15A9 9 0 0 1 9 3a9 9 0 1 0 11 12Z",
  close:"M5 5l14 14M5 19 19 5",
  arrow:"M3 12h18m-7-7 7 7-7 7",
  down:"M6 9l6 6 6-6",
  external:"M6 18 18 6M6 6h12v12",
  refresh:"M20 11A8 8 0 1 0 19 16M20 5v6h-6",
  flag:"M5 21V4m0 1c5-6 9 5 15-1v10c-6 6-10-5-15 1",
  keep:"m4 12 5 5L20 6",
  edit:"m4 16 13-13 4 4L8 20l-5 1 1-5Zm10-10 4 4",
  link:"m9 15 6-6m-5 0 4-4a4 4 0 0 1 6 6l-4 4m-2 0-4 4a4 4 0 0 1-6-6l4-4",
  exit:"M10 4H3v16h7M8 12h13m-5-5 5 5-5 5",
  caution:"M12 3 2 21h20L12 3Zm0 6v5m0 3v.4",
  info:"M3 12a9 9 0 1 0 18 0 9 9 0 1 0-18 0M12 11v5m0-9v.5",
  clock:"M3 12a9 9 0 1 0 18 0 9 9 0 1 0-18 0M12 7v5l4 2"
};
export function Icon({name,size=18}:{name:keyof typeof glyphs;size?:number}){
  return <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true" className="icon">
    <path d={glyphs[name]}/></svg>
}
export const roles: Record<Role,{label:string;desc:string;tabs:Screen[]}>={
  clinician:{label:"Clinician",desc:"Check drafts, sign notes and respond to corrections.",tabs:["notes","results","requests"]},
  patient:{label:"Patient",desc:"Read your summary, check results and request changes.",tabs:["notes","results","requests","consent"]},
  laboratory:{label:"Laboratory",desc:"Track reports from receipt to verification and release.",tabs:["results"]},
  governance:{label:"Governance",desc:"Inspect the audit trail and manage source assistance.",tabs:["audit"]}
};
export function Brand(){
  return <div className="brand"><svg width="36" height="36" viewBox="0 0 48 48" aria-hidden="true">
    <g fill="none" stroke="currentColor" strokeWidth="1.2">
      {Array.from({length:8},(_,i)=><path key={i} d="M24 24C9 13 21 6 24 1Q38 14 24 24ZM24 6V24" transform={`rotate(${i*45} 24 24)`}/>)}
      <circle cx="24" cy="24" r="3" fill="currentColor"/>
    </g></svg>
    <span>ERRATA <span>HEALTH</span></span></div>
}
export function Badge({tone="soft",children}:{tone?:"soft"|"good"|"alert"|"warn";children:ReactNode}){
  return <span className={`badge ${tone}`}><Icon name={tone==="good"?"keep":tone==="soft"?"clock":"caution"} size={15}/>{children}</span>
}
export function Dialog({title,onClose,children}:{title:string;onClose:()=>void;children:ReactNode}){
  const ref=useRef<HTMLDialogElement>(null);
  useEffect(()=>{
    const el=ref.current!;
    const opener=document.activeElement;
    el.showModal();
    return ()=>{
      el.close();
      if(opener instanceof HTMLElement && opener.isConnected)opener.focus();
    };
  },[]);
  return <dialog ref={ref} aria-labelledby="dialog-heading" onCancel={e=>{e.preventDefault();onClose()}}>
    <div className="row"><h2 id="dialog-heading">{title}</h2>
      <button className="square" aria-label="Close" onClick={onClose}><Icon name="close"/></button></div>
    {children}
  </dialog>
}
export const pad=(n:number)=>String(n).padStart(2,"0");
export function isoTime(iso:string|null) {
  if (!iso || Number.isNaN(Date.parse(iso))) return "Time unavailable";
  return new Intl.DateTimeFormat("en-GB",{day:"numeric",month:"short",year:"numeric",hour:"2-digit",minute:"2-digit",timeZone:"UTC"}).format(new Date(iso))+" UTC";
}
export function Empty({title,children}:{title:string;children:ReactNode}){
  return <section className="surface empty"><Icon name="notes" size={32}/><h2>{title}</h2><p>{children}</p></section>
}
export function ErrorBox({message,retry}:{message:string;retry?:()=>void}){
  return <div className="errorbox" role="alert"><Icon name="caution"/><div>{message}</div>
    {retry&&<button className="plain" onClick={retry}>Retry</button>}</div>
}
export function Heading({kicker,title,desc,children}:{kicker:string;title:string;desc:string;children?:ReactNode}){
  return <div className="page-heading row">
    <div><div className="eyebrow">{kicker}</div><h1>{title}</h1><p>{desc}</p></div>{children}
  </div>
}
export function Toggle({id,label,checked,disabled,onChange}:{id:string;label:string;checked:boolean;disabled:boolean;onChange:(v:boolean)=>void}){
  return <label className="toggle">
    <input data-testid={id} type="checkbox" checked={checked} disabled={disabled} onChange={e=>onChange(e.target.checked)}/>
    <span aria-hidden="true" className="switch"/><span>{label}</span>
  </label>
}

