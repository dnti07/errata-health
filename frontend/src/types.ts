export type Role = "clinician" | "patient" | "laboratory" | "governance";
export type Session = { role: Role; csrf:string };
export type Screen = "notes" | "results" | "requests" | "audit" | "consent";
export type Action = "keep" | "flag" | "edit";
export type Decision = {claim_id:number; action:Action; text:string; confirmed:boolean};
export type Claim = {id:number; text:string; high_risk:boolean; cues:string[]; sources:number[]; state:string};
export type CaseRef = {id:string; title:string; version:number; state:"draft"|"signed"};
export type Visit = CaseRef & {signed_at:string|null;summary:string[]};
export type Note = Visit & {turns:string[]; claims:Claim[]; omissions:number[]; decisions:Decision[]};
export type Stage = "ordered"|"received"|"verified"|"released";
export type Result = {
  id:string; name:string; status:Stage; version:number; value:string|null; unit:string;
  reference:string; urgent:boolean; acknowledged:boolean; events:{status:string;at:string}[];
};
export type Inquiry = {id:number;case_id:string;claim_id:number;reason:string;reply:string|null};
export type AuditEvent = {id:number;actor:string;action:string;target:string;at:string};
export type Benchmark = {
  n:number;top1:number;overlap:number;flawed:number;flawed_hits:number;
  bm25:number;context_hits:number;context_lines:number;
};
export type Clinic = {cases:CaseRef[]; results:Result[]; requests:Inquiry[]; assistance:boolean};
export type Patient = {notes:Visit[]; requests:Inquiry[]; results:Result[]; consent:boolean};
export type Lab = {results:Result[]};
export type Governance = {assistance:boolean; audit:AuditEvent[]; integrity:boolean; benchmark:Benchmark};
export type Workspace = Clinic | Patient | Lab | Governance;
export type Save = (task:()=>Promise<unknown>, success:string)=>Promise<boolean>;
export type Controls = {session:Session; busy:boolean; save:Save; reload:()=>void};
