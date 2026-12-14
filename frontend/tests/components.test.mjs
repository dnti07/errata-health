import {test} from "node:test";
import assert from "node:assert/strict";
import {mkdtemp, rm} from "node:fs/promises";
import {createRequire} from "node:module";
import {resolve} from "node:path";
import {build} from "esbuild";
import {createElement} from "react";
import {renderToStaticMarkup} from "react-dom/server";

// Bundle the actual TSX components, leaving React external so hooks share one renderer.
const tmp=await mkdtemp(resolve("node_modules/.component-check-"));
const output=resolve(tmp,"components.cjs");
const require=createRequire(import.meta.url);
async function loadComponents(){
  try{
    await build({
      stdin:{resolveDir:process.cwd(),loader:"tsx",contents:`
        export {Entry} from "./src/Entry";
        export {Statement, canSign} from "./src/ReviewDesk";
        export {nextStage, ResultCard} from "./src/Results";
        export {PatientNotes, Consent, Requests} from "./src/Patient";
        export {GovernanceView} from "./src/Governance";
      `},
      outfile:output,bundle:true,platform:"node",format:"cjs",packages:"external",jsx:"automatic"
    });
    return require(output);
  }finally{await rm(tmp,{recursive:true,force:true})}
}
const {Entry,Statement,canSign,nextStage,ResultCard,PatientNotes,Consent,Requests,GovernanceView}=await loadComponents();
const render=(component,props)=>renderToStaticMarkup(createElement(component,props));
const controls=role=>({session:{role,csrf:"test"},busy:false,save:()=>{},reload:()=>{}});
const claim={id:1,text:"Draft line",high_risk:true,sources:[2],cues:["Possible change"],state:"Changed fact"};
const keep={claim_id:1,action:"keep",text:"",confirmed:false};
const props={claim,turns:["A: Previous","B: Original","A: After","B: Unrelated"],assist:true,open:true,busy:false};
const report={id:"R01",name:"Example",version:3,status:"verified",urgent:true,acknowledged:false,events:[]};
const notes=[{id:"C03",title:"A fictional visit",summary:["A signed line"],signed_at:"2026-01-01T00:00:00Z"}];
const request={id:1,case_id:"C03",claim_id:1,reason:"Please check",reply:null};

test("Entry shows all four roles and labels the limits of the simulation",()=>{
  const html=render(Entry,{demo:true,notice:""});
  for(const role of ["clinician","patient","laboratory","governance"]){
    assert.ok(html.includes('data-testid="role-'+role+'"'));
  }
  assert.match(html,/Fictional cases only/);
  assert.match(render(Entry,{demo:false,notice:""}),/Local sign-in/);
});

test("A sensitive statement waits for the first decision before exposing hints",()=>{
  const blocked=render(Statement,props);
  assert.match(blocked,/Decide first/);
  assert.doesNotMatch(blocked,/Original|Possible change|Changed fact/);
  const reviewed=render(Statement,{...props,decision:keep});
  assert.match(reviewed,/Changed fact/);
  assert.match(reviewed,/Suggested.+Original/);
  assert.match(reviewed,/Context.+Previous/);
  assert.match(reviewed,/Context.+After/);
  assert.doesNotMatch(reviewed,/Unrelated/);
  assert.match(reviewed,/data-testid="confirm-1"/);
});

test("Manual review suppresses automated hints even with a prior decision",()=>{
  const html=render(Statement,{...props,decision:keep,assist:false});
  assert.doesNotMatch(html,/source-1|Possible change|Changed fact|Original/);
  assert.match(html,/data-testid="confirm-1"/);
});

test("An empty candidate list reports the missing match explicitly",()=>{
  const html=render(Statement,{...props,claim:{...claim,high_risk:false,sources:[],state:"Missing source"}});
  assert.match(html,/No matching line/);
  assert.doesNotMatch(html,/Suggested/);
});

test("Editing a low risk statement adds a confirmation and escapes free text",()=>{
  const text="<script>unexpected()</script>";
  const html=render(Statement,{...props,claim:{...claim,high_risk:false},decision:{...keep,action:"edit",text}});
  assert.match(html,/data-testid="confirm-1"/);
  assert.match(html,/&lt;script&gt;/);
  assert.doesNotMatch(html,/<script>/);
});

test("Signing requires complete decisions with all flags resolved and sensitive or edited statements confirmed",()=>{
  const note={claims:[claim,{...claim,id:2,high_risk:false}]};
  const second={...keep,claim_id:2};
  const checked={...keep,confirmed:true};
  assert.equal(canSign({claims:[]},[]),false);
  assert.equal(canSign(note,[checked]),false);
  assert.equal(canSign(note,[keep,second]),false);
  assert.equal(canSign(note,[checked,{...second,action:"flag"}]),false);
  assert.equal(canSign(note,[checked,{...second,action:"edit",text:"Revised"}]),false);
  assert.equal(canSign(note,[checked,{...second,action:"edit",text:"Revised",confirmed:true}]),true);
  assert.equal(canSign(note,[checked,second]),true);
});

test("Reports advance in order with a separate urgent acknowledgement gate",()=>{
  assert.equal(nextStage({...report,status:"ordered"}),"received");
  assert.equal(nextStage({...report,status:"received"}),"verified");
  assert.equal(nextStage(report),null);
  assert.equal(nextStage({...report,acknowledged:true}),"released");
  assert.equal(nextStage({...report,urgent:false}),"released");
  assert.equal(nextStage({...report,status:"released"}),null);
  assert.equal(nextStage({...report,status:"invalid"}),null);
});

test("Only the clinician sees acknowledgement and only the laboratory sees release",()=>{
  const card=(role,result=report)=>render(ResultCard,{controls:controls(role),result});
  assert.doesNotMatch(card("laboratory"),/advance-|acknowledge-/);
  assert.match(card("clinician"),/data-testid="acknowledge-R01"/);
  assert.match(card("laboratory",{...report,acknowledged:true}),/advance-R01-released/);
  assert.doesNotMatch(card("patient"),/acknowledge-|advance-/);
});

test("A pending question prevents accidental duplicates and replies remain separate from signed text",()=>{
  const read=requests=>render(PatientNotes,{patient:{notes,requests},controls:controls("patient")});
  assert.match(read([]),/request-C03-1/);
  assert.doesNotMatch(read([request]),/request-C03-1/);
  assert.match(read([request]),/Question sent/);
  const answered=read([{...request,reply:"Additional context"}]);
  assert.match(answered,/A signed line/);
  assert.match(answered,/Clinician addendum/);
  assert.match(answered,/Additional context/);
  assert.match(render(Requests,{rows:[request],controls:controls("clinician")}),/reply-1/);
  assert.doesNotMatch(render(Requests,{rows:[request],controls:controls("patient")}),/reply-1/);
});

test("Patient consent state is exposed to assistive technology",()=>{
  for(const granted of [true,false]){
    const html=render(Consent,{granted,controls:controls("patient")});
    assert.match(html,/<input[^>]*type="checkbox"/);
    assert.equal(html.includes('checked=""'),granted);
    assert.match(html,/Allow suggested source links/);
  }
});

test("Governance exposes retrieval counts with the denominator and flags integrity failures",()=>{
  const benchmark={n:12,top1:9,bm25:8,overlap:7,flawed:0,flawed_hits:0};
  const html=render(GovernanceView,{controls:controls("governance"),data:{integrity:false,assistance:true,benchmark,audit:[]}});
  assert.match(html,/Integrity check failed/);
  assert.match(html,/Human review performance remains untested/);
  assert.match(html,/9 \/ 12/);
  assert.doesNotMatch(html,/NaN|Infinity|0 \/ 0/);
});

