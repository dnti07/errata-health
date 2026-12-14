# Synthetic workspace contract

All paths below follow /api/v1. JSON keys use snake_case. GET /session returns {role,csrf} or 401. GET /config returns {demo:boolean}. POST /login accepts {role:"clinician"|"patient"|"laboratory"|"governance", password?:string}, returns {role,csrf} and an HttpOnly session cookie. Demo mode permits role selection on loopback. POST /logout clears the session. All writes except login require X-CSRF-Token. Errors have {detail:string}. Server endpoints below require a matching session. GET /workspace returns a role-specific object. Reload it after successful writes. Responses contain no secret identifiers.

## Clinician

Workspace {cases:Case[],results:Result[],requests:Request[],assistance:boolean}. GET /notes/{id} fetches the current Case with transcript and hints. List entries omit turns and claims.

- Case {id:string,title:string,version:number,state:"draft"|"signed",turns:string[],claims:Claim[],omissions:number[],decisions:Decision[],signed_at:string|null,summary:string[]}. Turns include speaker. Numbers start at one. Claim {id:number,text:string,high_risk:boolean,cues:string[],sources:number[],state:string}. Sources are line numbers. Cue and evidence text is exploratory. Decision {claim_id:number,action:"keep"|"flag"|"edit",text:string,confirmed:boolean}. Only edited decisions need replacement text. 
- PUT /notes/{id} with {version:number,decisions:Decision[]} saves a full set or a partial review, returning {version:number}. POST /notes/{id}/sign with {version:number,attest:boolean,omissions_checked:boolean} signs a complete saved review only. Resolve flags before signing. Confirm each high-risk item. 
- POST /requests/{id}/resolve with {reply:string}. Request {id:number,case_id:string,claim_id:number,reason:string,reply:string|null}. A reply is an addendum, never an overwrite.
- POST /results/{id}/acknowledge with {version:number}.

## Patient

Workspace {notes:Case[],requests:Request[],results:Result[],consent:boolean}. Only signed summaries with stable indices are visible. POST /requests with {case_id:string,claim_id:number,reason:string}. POST /consent with {granted:boolean} controls optional source assistance. Only fictional content may be entered. 

## Laboratory

Workspace {results:Result[]}. Result {id:string,name:string,status:"ordered"|"received"|"verified"|"released",version:number,value:string|null,unit:string,reference:string,urgent:boolean,acknowledged:boolean,events:{status:string,at:string}[]}. POST /results/{id}/advance with {version:number,target:"received"|"verified"|"released"} advances one stage. Only released values are visible to patients. Urgent results require clinician acknowledgement between verification and release. Results are simulated administrative records, never clinical advice.

## Governance

Workspace {assistance:boolean,audit:{id:number,actor:string,action:string,target:string,at:string}[],integrity:boolean,benchmark:object}. POST /assistance with {enabled:boolean} changes the global assistance switch. Governance receives counts and metadata only.

## Session and revision semantics

GET /notes/{id}/history is clinician-only and returns revisions newest first. Each has a version, an ISO timestamp in at, and a decisions array. Each PUT replaces the complete set of decisions and increments the version. Supply the returned version when signing. Both edited text and sensitive items need explicit confirmation. All note and report writes compare versions while holding the database write transaction. A conflict returns 409. Reload and review the current object before a new submission.

The client sends a JSON body with a declared length of at most 65,536 bytes. Send {} for sign-out. Unknown fields and type coercion are rejected. An invalid session returns 401. Access or origin errors return 403. Text fields have a 500-character ceiling. The local cookie expires after 30 minutes and a passphrase change invalidates the role's sessions. The governance log shows the latest 160 events.

The source of truth for request fields and response projections is the committed [OpenAPI description](openapi.json). Rebuild with `python -m scripts.export_api`. Read the same schema from /openapi.json locally. No network documentation scripts are loaded. Standalone HTML has no API.

