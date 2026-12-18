async function reviewCorrectedPrepareHost(subject,identity) {
"use strict";
const checks=[];function need(ok,name,detail=null){if(!ok)throw Error("corrected prepare host peer: "+name);checks.push({name,passed:true,detail});}
function canon(x){return Array.isArray(x)?"["+x.map(canon).join(",")+"]":x!==null&&typeof x==="object"?"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}":JSON.stringify(x);}
const eq=(a,b)=>canon(a)===canon(b),b=subject.complete_binding,old=subject.complete_original_factory,src=b.complete_source;
need(eq(identity(old),{bytes:52286,sha256:"9d53391dd93f8042190c741b4c34482a78b9f851e0570f41cd59fa4b08abaa26"}),"complete original strict failed-run host");
need(eq(identity(src),{bytes:52286,sha256:"a3cff6788d972053e297d0ab6f24262c5d1633a4f2514757b2a879c282ff2ed7"}),"complete corrected single-run host");
need(b.observed_receiving_run===50412297854&&b.observed_receiving_head==="61e1452bc2cceec5e10424aed1174f133df48989","only actual observed successor run and head");
let raw=old;for(const e of b.whole_source_edits){
 need(eq(identity(raw),e.input)&&raw.split(e.before).length===2&&raw.indexOf(e.before)===e.position,"whole source original edit "+e.label);
 const out=raw.replace(e.before,e.after);need(eq(identity(out),e.output)&&out.split(e.after).length===2&&out.replace(e.after,e.before)===raw&&out.slice(0,e.position)+e.before+out.slice(e.position+e.after.length)===raw,"whole source forward and double inverse "+e.label);raw=out;
}need(raw===src&&b.whole_source_edits.length===2,"only pins and observed receiving identity change");
const starts=[...old.matchAll(/^function (\w+)\(/gm)].filter(r=>r[1]!=="createAffinity3434PrepareV2Host"),functionFacts=[];
for(let i=0;i<starts.length;i++){const end=i+1<starts.length?starts[i+1].index:old.indexOf("\nreturn Object.freeze",starts[i].index),body=old.slice(starts[i].index,end);need(src.split(body).length===2,"whole unchanged host function "+starts[i][1]);functionFacts.push({name:starts[i][1],...identity(body)});}
need(functionFacts.length===15,"all15 original host functions byte-identical");
const index=b.source_input_index,refs=subject.fixed_loader_inputs,bank=new Map([[refs.factory.blob,src],[refs.inputs.blob,b.source_input_index_text],[refs.identity.blob,subject.complete_identity_source]]);
for(const row of index.files){need(eq(identity(b.complete_source_inputs[row.path]),{bytes:row.bytes,sha256:row.sha256}),"complete fixed successor input "+row.path);bank.set(row.blob,b.complete_source_inputs[row.path]);}
need(index.files.length===31&&index.file_count===31&&index.receiving_run===50412297854&&index.receiving_head===b.observed_receiving_head,"exact31 index and observed successor identity");
let l=subject.complete_original_loader;for(const e of subject.complete_loader_edits){
 need(eq(identity(l),e.input)&&l.split(e.before).length===2&&l.indexOf(e.before)===e.position,"whole loader original edit "+e.label);const out=l.replace(e.before,e.after);
 need(eq(identity(out),e.output)&&out.replace(e.after,e.before)===l&&out.slice(0,e.position)+e.before+out.slice(e.position+e.after.length)===l,"whole loader forward and double inverse "+e.label);l=out;
}
need(l===subject.complete_loader&&subject.complete_loader_edits.length===3,"only loader frozen refs and observed run/head changed");
const reads=[],loader=new Function("return ("+l+");")();
const loaded=await loader(async req=>{need(req.repository_full_name==="TrillionniumFoundation/HeptaTorch"&&bank.has(req.blob_sha),"entire immutable loader input "+req.blob_sha);const raw=bank.get(req.blob_sha);reads.push({blob:req.blob_sha,identity:identity(raw)});return raw;});
need(reads.length===34&&loaded.complete_read_receipt.total_complete_blob_reads===34,"loader actual34 in-memory pinned immutable-source reads");
need(eq(loaded.admitted,b.complete_source_admission)&&loaded.admitted.complete_input_count===31&&loaded.admitted.qualification==="HOLD","loader complete source-admission output equality");
need(loaded.complete_read_receipt.actual_receiving_run===50412297854&&loaded.complete_read_receipt.actual_receiving_head===b.observed_receiving_head&&loaded.complete_read_receipt.diagnostic_receive_executed===false,"loader returns real successor identity without receiving");
let mismatch=null;try{loaded.host.admitSources(subject.complete_original_source_inputs);}catch(e){mismatch=String(e.message);}
need(mismatch&&mismatch.includes("whole identity tools/affinity3434_application_reports_prepare_v2/receive.py"),"old producer bytes refused by corrected host pins",mismatch);
const at=src.indexOf("function receivingMetadata("),end=src.indexOf("\nfunction ",at+8),metadataBody=src.slice(at,end);
need(old.includes(metadataBody),"entire actual metadata refusal body unchanged");
const NS="tools/affinity3434_application_reports_prepare_v2",s={json:JSON.parse,c:JSON.parse(b.complete_source_inputs[NS+"/source-contract.json"]),workflow:JSON.parse(b.complete_source_inputs[".github/workflows/hia-affinity3434-application-report-prepare-v2.yml"])};
const refuse=(x,why)=>{if(!x)throw Error(why);},metadata=new Function("need","eq","identity","RECEIVING","return ("+metadataBody+");")(refuse,eq,identity,{run_id:50412297854,head:b.observed_receiving_head});
let oldFailure=null;try{metadata(s,subject.complete_original_failed_official);}catch(e){oldFailure=String(e.message);}
need(oldFailure==="fixed actually successful preparation run and complete official workflow identity","complete actual old failed metadata refuses before payload decode",oldFailure);
const r=JSON.parse(subject.complete_new_official_run);
need(r.id===50412297854&&r.head_sha===b.observed_receiving_head&&r.status==="queued"&&r.conclusion===null&&eq(identity(subject.complete_new_official_run),b.observed_official_run_identity),"complete directly received official queued snapshot remains exact");
need(metadataBody.includes('run.status==="completed"&&run.conclusion==="success"')&&metadataBody.includes('job.status==="completed"&&job.conclusion==="success"')&&metadataBody.includes("job.steps.length===names.length")&&metadataBody.includes("arts.total_count===2"),"unchanged actual terminal success/all9 steps/two finalized archives gates");
need(src.includes('status:"PASS_COMPLETE_ACTUAL_DIAGNOSTIC_AND_PART_INDEX_BYTES_ONLY"')&&src.includes("original_full_report_intervals_received_by_host:false")&&src.includes("whole_archive_independently_recomputed_by_host:false")&&src.includes('final_all_application_certification:"UNKNOWN"'),"exact limited receipt scope and full-report/archive UNKNOWN retained");
return {schema:"heptatorch.affinity3434.prepare-corrected-host.source-review.v1",status:"PASS_FIXED_SUCCESSOR_SOURCE_ONLY",original_failed_run:50404835444,actual_successor_run:50412297854,actual_successor_head:b.observed_receiving_head,complete_official_snapshot:identity(subject.complete_new_official_run),snapshot_status:"queued",snapshot_conclusion:null,complete_factory:identity(src),complete_loader:identity(l),complete_source_index:identity(b.source_input_index_text),whole_unchanged_functions:functionFacts,source_edits:2,loader_edits:3,complete_source_admission:b.complete_source_admission,complete_in_memory_loader_reads:reads,old_producer_refusal:mismatch,old_actual_failure_refusal:oldFailure,checks,check_count:checks.length,remote_readback_34_not_repeated_in_this_loader_test:true,actual_receive_called:false,actual_diagnostics_received:false,full_original_reports_received:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
