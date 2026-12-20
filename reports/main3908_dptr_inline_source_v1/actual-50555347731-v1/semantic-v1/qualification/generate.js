function createDptr3908SourceQualificationTools(U, parseExactJSON) {
"use strict";
const need=(ok,message)=>{if(!ok)throw Error("source qualification: "+message);};
const pin=x=>({bytes:x.bytes,sha256:x.sha256});
const json=raw=>parseExactJSON(raw).value;
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const requiredRoles=["official/run","official/jobs","official/artifacts","official/whole_log","review/transport","review/semantic","review/report_roster"];
function prepare(input) {
 need(input.schema==="heptatorch.main3908.dptr-inline.pending-qualification-input.v1","fixed input schema");
 const values={}, whole={};
 for(const [role,row]of Object.entries(input.complete_documents)){
  need(typeof row.raw==="string"&&eq(U.identity(row.raw),pin(row)),"whole supplied document "+role);
  whole[role]=pin(row);values[role]=json(row.raw);
 }
 const run=values.run,jobs=values.jobs,artifacts=values.artifacts;
 const fixed=values.fixed,result=values.result,transport=values.transport,semantic=values.semantic,roster=values.roster;
 need(run.id===50555347731&&run.head_sha==="4dc5adb46558401ec5e4897fb404423ec44a1e4e"&&run.run_attempt===1&&run.status==="completed"&&run.conclusion==="success","fixed original successful run");
 need(jobs.total_count===1&&jobs.jobs.length===1,"entire original one-job response");
 const job=jobs.jobs[0];need(job.id===155993416928&&job.run_id===run.id&&job.head_sha===run.head_sha&&job.run_attempt===1&&job.status==="completed"&&job.conclusion==="success","fixed original job");
 need(job.steps.length===10&&job.steps.every(s=>s.status==="completed"&&s.conclusion==="success"),"all ten original steps");
 need(artifacts.total_count===1&&artifacts.artifacts.length===1&&artifacts.artifacts.every(a=>a.workflow_run.id===run.id&&a.workflow_run.head_sha===run.head_sha),"whole original artifact response");
 need(semantic.status==="PASS_COMPLETE_ACTUAL_MAIN3908_DPTR_INLINE_SOURCE_SEMANTICS_ONLY"&&semantic.checks===510479&&semantic.complete_stage_results.length===6,"complete six-stage semantic receipt");
 need(semantic.complete_stage_results.reduce((n,x)=>n+x.checks,0)===semantic.checks,"every complete stage counted");
 need(eq(semantic.source,fixed.source)&&eq(semantic.parent,fixed.parent)&&eq(semantic.Owner_source,fixed.Owner_source)&&eq(semantic.RNG_source,fixed.RNG_source),"source family");
 need(result.status==="PASS_COMPLETE_MAIN3908_DPTR_INLINE_PYTHON_SOURCE_PREFLIGHT_ONLY"&&result.source_publication===run.head_sha&&eq(result.source,fixed.source)&&result.native_executed===false&&result.Torch_executed===false&&result.qualification==="HOLD","complete original result source-only");
 need(transport.status==="PASS_COMPLETE_ORIGINAL_SOURCE_REPORT_TRANSPORT"&&transport.checks===2335&&transport.counts.files===17&&transport.counts.parts===31&&transport.counts.chunks===168,"complete original transport");
 need(eq(transport.complete_export.missing,["prepared/failure.json"]),"successful original missing failure path retained");
 need(roster.complete_original_files.length===17&&roster.original_bytes===16398643&&roster.storage_parts===31&&roster.original_report_content_changed===false,"entire original storage roster");
 let count=0,bytes=0;const names=new Set(),storagePins={};
 for(const r of roster.complete_original_files){
  need(!names.has(r.path)&&r.path.length>0&&r.path[0]!=="/"&&!r.path.split("/").includes(".."),"unique normalized original path");names.add(r.path);
  let offset=0;need(r.complete_parts.length>0,"nonempty original part list");
  for(let n=0;n<r.complete_parts.length;n++){
   const p=r.complete_parts[n],s=p.storage;
   need(p.index===n&&p.start===offset&&Number.isSafeInteger(p.end)&&p.end>p.start&&p.end-p.start<=900000,"complete ordered bounded original ranges");
   need(eq(p.identity,pin(s))&&s.bytes===p.end-p.start&&typeof s.path==="string"&&s.path[0]!=="/"&&!s.path.split("/").includes(".."),"whole original stored piece");
   need(!Object.hasOwn(storagePins,s.path)||eq(storagePins[s.path],pin(s)),"unique compatible repository part pin");storagePins[s.path]=pin(s);
   offset=p.end;count++;
  }need(offset===r.identity.bytes,"whole original report range");bytes+=offset;
 }
 need(bytes===16398643&&count===31,"all original bytes and parts");
 need(input.evidence.length===7&&eq(input.evidence.map(x=>x.role).sort(),requiredRoles.slice().sort()),"all exact evidence roles");
 const sourceRoles={"official/run":"run","official/jobs":"jobs","official/artifacts":"artifacts","review/transport":"transport","review/semantic":"semantic","review/report_roster":"roster"};
 for(const row of input.evidence){
  need(typeof row.path==="string"&&row.path[0]!=="/"&&!row.path.split("/").includes(".."),"normalized fixed evidence path");
  need(eq(pin(row),row.role==="official/whole_log"?input.complete_original_job_log:whole[sourceRoles[row.role]]),"full evidence identity "+row.role);
 }
 const qualification={
  schema:"heptatorch.main3908.dptr-inline.fixed-complete-actual-source-preflight-qualification.v1",
  status:"PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_DPTR_INLINE_SOURCE_REPORTS_ONLY",
  publication:null,
  source_publication:run.head_sha,
  source:fixed.source,Owner_source:fixed.Owner_source,RNG_source:fixed.RNG_source,
  actual_CPython_source_report_qualification:true,complete_reports_independently_received:true,
  old_image_qualification_transferred:false,current_native_image:null,
  run_id:run.id,workflow_id:run.workflow_id,job_id:job.id,head_sha:run.head_sha,attempt:run.run_attempt,
  workflow_path:run.path,job_name:job.name,
  original_required_job_steps:job.steps.map(s=>({name:s.name,number:s.number})),
  complete_artifact_metadata:artifacts.artifacts,
  complete_original_reports:roster.complete_original_files,
  complete_evidence:input.evidence.map(x=>({...x})),
  complete_original_job_log:input.complete_original_job_log,
  complete_transport_receipt:whole.transport,complete_semantic_receipt:whole.semantic,
  exact_transport_status:transport.status,exact_semantic_status:semantic.status,
  original_counts:{raw_bytes:16398643,storage_parts:31,original_transport_parts:31,original_transport_chunks:168,original_transport_encoded_characters:2434456,original_report_files:17},
  original_missing_reports:transport.complete_export.missing,
  original_export_EOF:transport.complete_export_EOF,
  complete_official_context:result.official_context
 };
 const raw=JSON.stringify(qualification,null,2)+"\n";
 const repository_inputs={};
 for(const row of input.evidence)repository_inputs[row.path]=pin(row);
 for(const [path,p]of Object.entries(storagePins))repository_inputs[path]=p;
 return {qualification,raw,identity:U.identity(raw),required_repository_inputs:repository_inputs,
  source_preflight_manifest:{path:input.source_preflight_manifest_path,...whole.fixed},
  original_source_consumer:input.complete_original_source_consumer,
  status:"PASS_COMPLETE_SOURCE_QUALIFICATION_TEMPLATE_PUBLICATION_PENDING",
  publication:null,publication_must_be_supplied_by_root_after_actual_evidence_commit:true,
  native_workflow_activated:false,native_image:null,source_check_only:true};
}
function finalize(pendingRaw, publication) {
 need(typeof pendingRaw==="string","whole pending original text");
 need(typeof publication==="string"&&/^[0-9a-f]{40}$/.test(publication),"actual Root evidence publication");
 const value=json(pendingRaw);
 need(value.schema==="heptatorch.main3908.dptr-inline.fixed-complete-actual-source-preflight-qualification.v1"&&value.publication===null,"only the pending template");
 const before='  "publication": null,',after='  "publication": "'+publication+'",';
 need(pendingRaw.split(before).length===2,"unique exact publication field");
 const current=pendingRaw.replace(before,after);
 need(current.replace(after,before)===pendingRaw&&current.split(after).length===2,"complete exact inverse");
 const expected={...value,publication};
 need(eq(json(current),expected),"one metadata field only; exact original remainder");
 return {raw:current,identity:U.identity(current),publication,
  edit:{before,after,character_offset:pendingRaw.indexOf(before)},
  complete_before:U.identity(pendingRaw),complete_after:U.identity(current),
  complete_inverse:true,only_publication_changed:true,native_execution:false};
}
return {prepare,finalize};
}
