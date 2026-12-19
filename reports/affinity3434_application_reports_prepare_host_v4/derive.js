function deriveAttempt2PreparationHost(parent,official,identity){
 "use strict";
 let checks=0;const need=(v,m)=>{checks++;if(!v)throw Error("attempt2 host binding: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(eq(identity(parent),{bytes:52286,sha256:"a3cff6788d972053e297d0ab6f24262c5d1633a4f2514757b2a879c282ff2ed7"}),"whole published parent factory");
 const run=JSON.parse(official.run),jobs=JSON.parse(official.jobs),arts=JSON.parse(official.artifacts);
 need(run.id===50412297854&&run.head_sha==="61e1452bc2cceec5e10424aed1174f133df48989"&&run.run_attempt===2,"exact actual retry run");
 need(jobs.total_count===1&&jobs.jobs.length===1,"one actual retry job");
 const job=jobs.jobs[0];
 need(job.id===155576342134&&job.run_id===run.id&&job.head_sha===run.head_sha&&job.run_attempt===2&&job.name==="prepare","exact actual retry job identity");
 need(run.status==="queued"&&run.conclusion===null&&job.status==="queued"&&job.conclusion===null&&arts.total_count===0&&arts.artifacts.length===0,"actual preparation remains queued without output");
 const rows=[
 ["exact observed attempt and job constant",'const RECEIVING=Object.freeze({run_id:50412297854,head:"61e1452bc2cceec5e10424aed1174f133df48989"});','const RECEIVING=Object.freeze({run_id:50412297854,head:"61e1452bc2cceec5e10424aed1174f133df48989",attempt:2,job_id:155576342134});'],
 ["successful receiving run attempt",'run.conclusion==="success"&&run.run_attempt===1&&Number.isSafeInteger(run.workflow_id)','run.conclusion==="success"&&run.run_attempt===RECEIVING.attempt&&Number.isSafeInteger(run.workflow_id)'],
 ["successful receiving job exact identity",'Number.isSafeInteger(job.id)&&job.id>0&&job.run_id===run.id&&job.head_sha===run.head_sha&&job.run_attempt===1&&job.name==="prepare"','Number.isSafeInteger(job.id)&&job.id>0&&job.id===RECEIVING.job_id&&job.run_id===run.id&&job.head_sha===run.head_sha&&job.run_attempt===RECEIVING.attempt&&job.name==="prepare"'],
 ["actual output artifact attempt suffix",'a.name===prefix+run.id+"-1"','a.name===prefix+run.id+"-"+RECEIVING.attempt'],
 ["complete handoff plan attempt",'plan.preparing_run===m.run.id&&plan.preparing_attempt===1&&plan.preparing_head===m.run.head_sha','plan.preparing_run===m.run.id&&plan.preparing_attempt===RECEIVING.attempt&&plan.preparing_head===m.run.head_sha'],
 ["complete result attempt",'result.current_run_attempt===1&&result.original_run===c.run_id','result.current_run_attempt===RECEIVING.attempt&&result.original_run===c.run_id']
 ];
 let source=parent;const edits=[];
 for(const[label,before,after]of rows){const at=source.indexOf(before);need(at>=0&&source.lastIndexOf(before)===at,"one exact old interval "+label);const prior=identity(source),next=source.slice(0,at)+after+source.slice(at+before.length);need(next.indexOf(after)===at&&next.lastIndexOf(after)===at,"one exact new interval "+label);need(next.replace(after,before)===source&&next.slice(0,at)+before+next.slice(at+after.length)===source,"both intermediate inverses "+label);edits.push({label,at,before,after,original:prior,derived:identity(next)});source=next;}
 let global=source,coordinate=source;for(const e of [...edits].reverse()){need(eq(identity(coordinate),e.derived),"exact inverse stage");global=global.replace(e.after,e.before);need(coordinate.slice(e.at,e.at+e.after.length)===e.after,"exact reverse coordinate");coordinate=coordinate.slice(0,e.at)+e.before+coordinate.slice(e.at+e.after.length);need(global===coordinate&&eq(identity(coordinate),e.original),"whole reversed source stage");}
 need(global===parent&&coordinate===parent,"entire previous source recovered");
 const originalMetadata=s=>s.slice(s.indexOf("function originalMetadata("),s.indexOf("function admitSources("));
 need(originalMetadata(source)===originalMetadata(parent),"original production run and first-attempt predicates entirely unchanged");
 const sourceAdmission=s=>s.slice(s.indexOf("function admitSources("),s.indexOf("function receivingMetadata("));
 need(sourceAdmission(source)===sourceAdmission(parent),"all31 complete source inputs and full source admission unchanged");
 const pins=s=>s.slice(s.indexOf("const PINS="),s.indexOf("for(const p of Object.values(PINS))"));
 need(pins(source)===pins(parent),"entire31 immutable source pin map unchanged");
 new Function("return ("+source+");");
 return{schema:"heptatorch.affinity3434.prepare-host-attempt2-binding.v4",status:"SOURCE_ONLY_EXACT_RETRY_JOB_BOUND",complete_source:source,original:identity(parent),current:identity(source),complete_edits:edits,checks,actual_retry:{run_id:run.id,head:run.head_sha,attempt:2,job_id:job.id,status:run.status},complete_official_identities:Object.fromEntries(Object.entries(official).map(([k,v])=>[k,identity(v)])),original_production_predicates_unchanged:true,all31_source_admission_bytes_unchanged:true,queued_run_accepted:false,terminal_success_received:false,source_receipt_received:false,original_report_received:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}