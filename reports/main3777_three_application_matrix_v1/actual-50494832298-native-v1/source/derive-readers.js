function deriveCurrent3777MatrixNativeReaders(input,U){
"use strict";
const assertions=[],outputs={},ledgers={};
function need(x,label){if(!x)throw Error(label);assertions.push(label);}
function canon(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return "["+x.map(canon).join(",")+"]";return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";}
function eq(a,b,label){need(canon(a)===canon(b),label);}
function pin(x){return {bytes:x.bytes,sha256:x.sha256};}
function json(x){return JSON.stringify(x);}
need(input.schema==="heptatorch.current3777.matrix.actual-native.reader-derivation-input.v1","exact derivation schema");
need(input.repository==="TrillionniumFoundation/HeptaTorch"&&input.actual_run===50494832298&&input.actual_job===155805203695&&input.actual_attempt===1&&input.actual_head==="0f6e99e3e84aac4d6c0eb3dfcb1734cfe68cc237"&&input.actual_workflow_id===460214570&&input.actual_workflow_path===".github/workflows/hia-main3777-three-application-matrix.yml","one fixed current matrix attempt");
eq(U.identity(input.original_complete_receive_source),{bytes:12665,sha256:"deaf4371dd44aae236cc6651695e865a173c7ede67b237a20a40a1f6fd135e19"},"whole reviewed baseline transport wrapper");
eq(U.identity(input.original_complete_semantic_source),{bytes:70423,sha256:"a31dabb2dfbed65d2ab92aa6bdc3ed125bd8837c3bf2c21c15373cd1111d351c"},"whole reviewed baseline semantic wrapper");
eq(U.identity(input.complete_current_workflow),{bytes:159792,sha256:"9ca28db8a9573533a74f57599e36ab16e68d458738e2d41c2a0a511f63267e61"},"whole executed current workflow");
const fixedOfficial={
run:{bytes:13773,sha256:"2583808ad83697b32c3bef5ae251acab9d43d8f9bc02fc4a097a719ce76fd30c"},
jobs:{bytes:11011,sha256:"33822ea4c5d87812a2d8ef4316a081ab1441e0b1fb05ec2b5c060d603a7ddc02"},
artifacts:{bytes:3053,sha256:"38e2888f8c053b195126c46e11f1379530198a331d7fda0e303abd2ebd5a8a36"}
};
for(const k of Object.keys(fixedOfficial))eq(U.identity(input.complete_current_official[k]),fixedOfficial[k],"whole fixed official "+k);
eq(pin(input.whole_log),{bytes:2278825,sha256:"4b41ff8879977dd6f2c43ddc052442a2cb14f56f77c8fb8eff0f2155216d187c"},"whole original log identity");
const official={run:JSON.parse(input.complete_current_official.run),jobs:JSON.parse(input.complete_current_official.jobs),artifacts:JSON.parse(input.complete_current_official.artifacts)};
need(official.run.id===input.actual_run&&official.run.head_sha===input.actual_head&&official.run.run_attempt===1&&official.run.workflow_id===input.actual_workflow_id&&official.run.path===input.actual_workflow_path&&official.run.conclusion==="success"&&official.run.status==="completed","whole actual run fields");
need(official.jobs.total_count===1&&official.jobs.jobs.length===1,"one actual native job");
const job=official.jobs.jobs[0],a=input.native_artifact;
need(job.id===input.actual_job&&job.run_id===input.actual_run&&job.head_sha===input.actual_head&&job.run_attempt===1&&job.name==="native"&&job.status==="completed"&&job.conclusion==="success","actual complete selected job fields");
eq(job.steps.map(s=>s.number),[...Array.from({length:40},(_,i)=>i+1),74,75,76,77,78,79,80,81],"all48 sparse official step ordinals");
for(const s of job.steps)need(s.status==="completed"&&s.conclusion===(s.number===30?"skipped":"success"),"official entire step outcome "+s.number);
need(official.artifacts.total_count===4&&official.artifacts.artifacts.length===4,"four complete actual artifacts retained");
const artifactPins=official.artifacts.artifacts.map(x=>({id:x.id,name:x.name,bytes:x.size_in_bytes,digest:x.digest,expired:x.expired}));
eq(artifactPins.map(x=>x.id).sort((x,y)=>x-y),[17312899511,17313776420,17313909382,17314211049],"all four immutable official artifact IDs");
eq(official.artifacts.artifacts.filter(x=>x.id===17313776420),[a],"exact selected native artifact whole official record");
need(a.name==="hia-main3777-matrix-native-50494832298-1"&&a.size_in_bytes===122371456&&a.digest==="sha256:842669f36ae95165f9a7ddd6014424aae2d3d758a3313e99c6c8fb7006e0aa7d"&&a.expired===false,"exact selected whole native ZIP identity");
for(const x of official.artifacts.artifacts)need(x.workflow_run.id===input.actual_run&&x.workflow_run.head_sha===input.actual_head&&x.workflow_run.head_branch==="hia/continuation-20261215"&&!x.expired,"all four actual archive run/head bindings "+x.id);
const e=input.complete_native_export_record,h=input.complete_native_archive_record,f=input.complete_native_finalizer_record;
eq(e.value,{complete_files:81,earlier_failures_unchanged:true,encoded_characters:1710804,plan:{bytes:94277,sha256:"f8323098047d054a12195b02f527c5c71145e4c670b81f35cb0f911f1847aeb4"},qualification:"TRANSPORT_ONLY",status:"PASS_COMPLETE_MAIN3777_STREAMED_LINKER_REPORT_EXPORT",streams:87,whole_selected_bytes:8877767},"full native export metadata");
eq(h.value,{application_executed:false,archive:{bytes:124030385,sha256:"536cbcb4e83843a0cecb1748261ec1f93c81e9ac7baab135e97261d472db2443"},complete_files:7705,qualification:"HOLD",status:"PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"},"full exact native archive metadata");
need(e.line===4419&&h.line===4420&&f.line===4480&&e.line<h.line&&h.line<f.line,"actual native export/archive/finalizer ordering");
need(f.value.artifact_id===a.id&&f.value.digest===a.digest.slice(7)&&f.value.earlier_failure_conclusions_changed===false,"full native finalizer identity");
const oldNS="tools/current_runtime/main3777_streamed_linker_native_v1/",newNS="tools/current_runtime/main3777_matrix_native_v1/";
const oldWF=".github/workflows/hia-main3777-qualified-streamed-linker-native.yml",newWF=input.actual_workflow_path;
const oldContract=JSON.parse(input.complete_original_contract),newContract=JSON.parse(input.complete_current_contract);
eq(U.identity(input.complete_original_contract),{bytes:83714,sha256:"8dbc8666aca919f498f9267af76a80386f32bb83d427ee77d0ff445f0590df1a"},"whole baseline contract");
eq(U.identity(input.complete_current_contract),{bytes:83697,sha256:"59e538ee3c424cf3209648ae222d0ba4be7de432bd2d73334763fb50ba9d9e76"},"whole current contract");
need(oldContract.namespace===oldNS.slice(0,-1)&&newContract.namespace===newNS.slice(0,-1)&&oldContract.workflow_path===oldWF&&newContract.workflow_path===newWF,"two precise namespace/workflow changes");
const reverted={...newContract,namespace:oldContract.namespace,workflow_path:oldContract.workflow_path};eq(reverted,oldContract,"entire contract inverse except two exact fields");
const contractChanges=[['"namespace": '+json(oldContract.namespace),'"namespace": '+json(newContract.namespace)],['"workflow_path": '+json(oldWF),'"workflow_path": '+json(newWF)]];
let contractForward=input.complete_original_contract;
for(const [before,after] of contractChanges){need(contractForward.split(before).length===2,"one precise contract field context");contractForward=contractForward.replace(before,after);}
need(contractForward===input.complete_current_contract,"entire contract raw bytes equal after exactly two field changes");
let contractInverse=input.complete_current_contract;
for(const [before,after] of contractChanges.slice().reverse()){need(contractInverse.split(after).length===2,"one precise inverse contract field context");contractInverse=contractInverse.replace(after,before);}
need(contractInverse===input.complete_original_contract,"entire contract raw inverse preserves all historical nested namespaces");
need(input.complete_current_source_bindings.length===14,"fourteen current namespace files");
for(const r of input.complete_current_source_bindings)need(typeof r==="object","whole source binding row present");
function derive(role,original,apply){
 let current=original;const rows=[];
 need(/^[\x00-\x7f]*$/.test(original),role+" complete ASCII source coordinates");
 function edit(label,before,after){
  need(typeof before==="string"&&before.length>0&&typeof after==="string"&&after.length>0&&before!==after,role+" nonempty actual edit "+label);
  const at=current.indexOf(before);need(at>=0&&current.indexOf(before,at+before.length)<0,role+" one exact old context "+label);
  const beforeSource=U.identity(current);current=current.slice(0,at)+after+current.slice(at+before.length);const afterSource=U.identity(current);
  rows.push({ordinal:rows.length,label,at,before,after,before_source:beforeSource,after_source:afterSource});
 }
 apply(edit,()=>current);
 let global=current,coordinate=current;
 for(const row of rows.slice().reverse()){
  const p=global.indexOf(row.after);need(p>=0&&global.indexOf(row.after,p+row.after.length)<0,role+" unique inverse context "+row.ordinal);
  need(coordinate.slice(row.at,row.at+row.after.length)===row.after,role+" coordinate inverse context "+row.ordinal);
  global=global.slice(0,p)+row.before+global.slice(p+row.after.length);
  coordinate=coordinate.slice(0,row.at)+row.before+coordinate.slice(row.at+row.after.length);
  eq(U.identity(global),row.before_source,role+" whole global inverse identity "+row.ordinal);
  eq(U.identity(coordinate),row.before_source,role+" whole coordinate inverse identity "+row.ordinal);
 }
 need(global===original&&coordinate===original,role+" both complete source inverse bytes");
 const compiled=new Function("return ("+current+");")();need(typeof compiled==="function",role+" JavaScript source parses; function not invoked");
 outputs[role]=current;ledgers[role]={original:U.identity(original),current:U.identity(current),coordinate_unit:"ASCII byte and UTF16 offset (sources checked ASCII)",edits:rows,whole_global_inverse:true,whole_coordinate_inverse:true};
}
derive("receive.js",input.original_complete_receive_source,(edit,get)=>{
 edit("distinct current-matrix receive entry","function receiveCurrent3777NativeReports(input, identity, transport, parseJSON, utf8)","function receiveCurrent3777MatrixNativeReports(input, identity, transport, parseJSON, utf8)");
 const start=get().indexOf("  const expected = {"),end=get().indexOf("  for(const [key,wanted]",start);
 edit("entire current immutable official identities",get().slice(start,end),"  const expected = "+json({...fixedOfficial,whole_log:pin(input.whole_log)})+";\n");
 edit("exact current run/job/head",'  const head="060b3dfc11da2e080508d7a435a65191207e0097",runID=50461919395,jobID=155703222548;','  const head='+json(input.actual_head)+",runID="+input.actual_run+",jobID="+input.actual_job+";");
 edit("current workflow ID in run predicate","run.workflow_id===460157265","run.workflow_id==="+input.actual_workflow_id);
 edit("current workflow path in run predicate",'run.path==="'+oldWF+'"','run.path==="'+newWF+'"');
 const s=get().indexOf("  const steps=["),t=get().indexOf("  same(job.steps.map",s);
 edit("all48 current official step names",get().slice(s,t),"  const steps="+json(job.steps.map(x=>x.name))+";\n");
 edit("current whole step-name assertion",'"all20 original official steps and exact order"','"all48 current matrix official steps and exact order"');
 edit("all48 current sparse step ordinals","[...Array.from({length:16},(_,i)=>i+1),30,31,32,33]",json(job.steps.map(x=>x.number)));
 edit("actual optional upload retry ordinal","step.number===15","step.number===30");
 const p=get().indexOf('  need(artifacts.total_count===1'),q=get().indexOf('  const rows=transport.records',p);
 const artifactBlock=`  need(artifacts.total_count===4&&artifacts.artifacts.length===4,"entire official four-artifact census");
  const allArtifactPins=${json(artifactPins)};
  same(artifacts.artifacts.map(a=>({id:a.id,name:a.name,bytes:a.size_in_bytes,digest:a.digest,expired:a.expired})),allArtifactPins,"all four complete current official artifact identities and order");
  for(const a of artifacts.artifacts)need(a.workflow_run.id===runID&&a.workflow_run.head_sha===head&&a.workflow_run.head_branch==="hia/continuation-20261215"&&a.expired===false,"every official archive belongs to this run/head "+a.id);
  const selectedArtifacts=artifacts.artifacts.filter(a=>a.id===17313776420);
  need(selectedArtifacts.length===1,"one exact original native artifact");
  const artifact=selectedArtifacts[0];
  need(artifact.name==="hia-main3777-matrix-native-50494832298-1"&&artifact.size_in_bytes===122371456&&artifact.digest==="sha256:842669f36ae95165f9a7ddd6014424aae2d3d758a3313e99c6c8fb7006e0aa7d"&&artifact.expired===false,"exact finalized official native ZIP identity");
`;
 edit("complete four-artifact census and exact native selection",get().slice(p,q),artifactBlock);
 edit("native archive selection preserves duplicate application record",
`  const exportRow=one("PASS_COMPLETE_MAIN3777_STREAMED_LINKER_REPORT_EXPORT").value;
  const archiveRow=one("PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE").value;
  const final=one("COMPLETE_MAIN3777_STREAMED_LINKER_EVIDENCE_UPLOAD_FINALIZED").value;`,
`  const exportRecord=one("PASS_COMPLETE_MAIN3777_STREAMED_LINKER_REPORT_EXPORT");
  const finalRecord=one("COMPLETE_MAIN3777_STREAMED_LINKER_EVIDENCE_UPLOAD_FINALIZED");
  const allArchiveRecords=rows.filter(r=>r.value.status==="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE");
  need(allArchiveRecords.length===2,"retain both actual native and application archive summaries");
  const nativeArchiveRecords=allArchiveRecords.filter(r=>r.value.application_executed===false);
  need(nativeArchiveRecords.length===1,"one exact native archive summary, separate from application archiver");
  const archiveRecord=nativeArchiveRecords[0];
  same([exportRecord.line,archiveRecord.line,finalRecord.line],[4419,4420,4480],"exact native export/archive/finalizer source lines");
  need(exportRecord.line<archiveRecord.line&&archiveRecord.line<finalRecord.line,"native archive is bounded by its own export and upload finalizer");
  same(archiveRecord.value,${json(h.value)},"complete exact native archive record");
  const exportRow=exportRecord.value,archiveRow=archiveRecord.value,final=finalRecord.value;`);
 edit("actual native export population","exportRow.encoded_characters===1710280&&exportRow.whole_selected_bytes===8889214","exportRow.encoded_characters===1710804&&exportRow.whole_selected_bytes===8877767");
 edit("complete current export index binding",'  pin(exportRow.plan,1048576,"index");','  pin(exportRow.plan,1048576,"index");\n  same(exportRow.plan,'+json(e.value.plan)+',"exact current complete native export index identity");');
 edit("actual archive member census",'archiveRow.complete_files===3322,"full original archive producer scope and all3322 members"','archiveRow.complete_files===7705,"full original native archive producer scope and all7705 members"');
 edit("actual whole native archive pin",'same(archiveRow.archive,{bytes:111355940,sha256:"1f49f47113345f224681beb7e34341488ec1ba1f15f4774ff6109b66846311a2"},"complete archive original producer identity");','same(archiveRow.archive,'+json(h.value.archive)+',"complete archive original producer identity");');
 edit("explicit matrix receipt schema",'"heptatorch.main3777.actual-native-complete-log-receipt.v1"','"heptatorch.main3777.matrix.actual-native-complete-log-receipt.v1"');
 edit("current workflow ID in receipt","head_sha:head,workflow_id:460157265","head_sha:head,workflow_id:"+input.actual_workflow_id);
 edit("preserve all official archive records and scope","official_artifact:artifact,complete_archive_producer_record:archiveRow,","official_artifact:artifact,all_official_artifacts:artifacts.artifacts,all_same_status_archive_records:allArchiveRecords,complete_archive_producer_record:archiveRow,");
 edit("separate matrix application archives", 'native_semantic_qualification_performed_by_this_transport:false,native_executed_here:false,Torch_executed_here:false,qualification:"TRANSPORT_ONLY",','native_semantic_qualification_performed_by_this_transport:false,native_executed_here:false,Torch_executed_here:false,application_archive_payloads_received:false,application_qualification_performed:false,qualification:"TRANSPORT_ONLY",');
});
derive("semantic.js",input.original_complete_semantic_source,(edit,get)=>{
 edit("distinct matrix semantic entry","function reviewCurrent3777NativeReports(input, identity, parseJSON)","function reviewCurrent3777MatrixNativeReports(input, identity, parseJSON)");
 edit("exact current controller namespace",'const NS="'+oldNS+'";','const NS="'+newNS+'";');
 edit("exact current native workspace root",'const root="/home/runner/work/_temp/hia-main3777-qualified-streamed"','const root="/home/runner/work/_temp/hia-main3777-matrix-native"');
 edit("complete current controller contract pin",'{bytes:83714,sha256:"8dbc8666aca919f498f9267af76a80386f32bb83d427ee77d0ff445f0590df1a"}',json(U.identity(input.complete_current_contract)));
 const oldContext='EQ(R.context,{GITHUB_JOB:"native",GITHUB_REF:"refs/heads/hia/continuation-20261215",GITHUB_REPOSITORY:"TrillionniumFoundation/HeptaTorch",GITHUB_RUN_ATTEMPT:"1",GITHUB_RUN_ID:"50461919395",GITHUB_SHA:"060b3dfc11da2e080508d7a435a65191207e0097",GITHUB_WORKFLOW_REF:"TrillionniumFoundation/HeptaTorch/.github/workflows/hia-main3777-qualified-streamed-linker-native.yml@refs/heads/hia/continuation-20261215"},"run: entire actual workflow context");';
 const currentContext={GITHUB_JOB:"native",GITHUB_REF:"refs/heads/hia/continuation-20261215",GITHUB_REPOSITORY:"TrillionniumFoundation/HeptaTorch",GITHUB_RUN_ATTEMPT:"1",GITHUB_RUN_ID:String(input.actual_run),GITHUB_SHA:input.actual_head,GITHUB_WORKFLOW_REF:input.repository+"/"+newWF+"@refs/heads/hia/continuation-20261215"};
 edit("complete actual current execution context",oldContext,'EQ(R.context,'+json(currentContext)+',"run: entire actual workflow context");');
 edit("whole current executed workflow source",'const wf=source("'+oldWF+'");','const wf=source("'+newWF+'");');
 edit("distinct matrix semantic report schema","schema:'heptatorch.current3777.actual-native.independent-report-review.v1'","schema:'heptatorch.current3777.matrix.actual-native.independent-report-review.v1'");
 edit("actual current report run job and head","run_id:50461919395,job_id:155703222548,head_sha:'060b3dfc11da2e080508d7a435a65191207e0097'","run_id:"+input.actual_run+",job_id:"+input.actual_job+",head_sha:'"+input.actual_head+"'");
 edit("explicit reader-only application qualification boundary","qualification:'CURRENT3777_NATIVE_BUILD_ONLY',application_executed:false,Torch_executed:false,whole_artifact_received:false","qualification:'CURRENT3777_NATIVE_BUILD_ONLY',application_executed:false,application_executed_by_reader:false,application_complete_reports_received:false,application_qualification_performed:false,current_native_identity_verified_from_both_current_build_reports:true,baseline_native_identity_alone_is_not_current_qualification:true,Torch_executed:false,whole_artifact_received:false");
});
const oldReceive=input.original_complete_receive_source,newReceive=outputs["receive.js"],oldSemantic=input.original_complete_semantic_source,newSemantic=outputs["semantic.js"];
function cut(raw,start,end){const a=raw.indexOf(start),b=raw.indexOf(end,a+start.length);need(a>=0&&b>a,"complete protected source region");return raw.slice(a,b);}
eq(cut(oldReceive,"  const format=","  need(archiveRow.application_executed"),cut(newReceive,"  const format=","  need(archiveRow.application_executed"),"entire original strict index/chunk/whole-file/physical/EOF receiving loop unchanged");
for(const [start,end]of [["function reviewCurrent3777SourceEvidence(","function reviewCurrent3777ColdEvidence("],["function reviewCurrent3777ColdEvidence(","function reviewCurrent3777LinkerBinding("],["function reviewCurrent3777LinkerBinding(","function reviewCurrent3777FreshLinkerBuilds("],["function reviewCurrent3777FreshLinkerBuilds(","function reviewCurrent3777SupplementaryBindings("],["function reviewCurrent3777SupplementaryBindings(","const X=makeCurrent3777EvidenceContext("]]){
 eq(cut(oldSemantic,start,end),cut(newSemantic,start,end),"entire unchanged original semantic section "+start);
}
const currentNames=input.complete_current_source_bindings;
need(currentNames.filter(r=>r.whole_body_same===true).length===13,"thirteen current controller files remain whole-byte identical");
need(currentNames.filter(r=>r.whole_body_same===false).length===1,"only full current contract changes");
for(const prohibited of ["50461919395","155703222548","060b3dfc11da2e080508d7a435a65191207e0097",oldWF,oldNS,"/home/runner/work/_temp/hia-main3777-qualified-streamed"]){
 need(!newReceive.includes(prohibited)&&!newSemantic.includes(prohibited),"no stale current-context binding "+prohibited);
}
need(newSemantic.includes('const native={bytes:13737984,sha256:"8492f4f85a287332f01fa81be95cf321a75894a6e1b0df86413668edde80e0cd"};'),"unchanged known native identity must still match fresh complete current reports");
return {schema:"heptatorch.current3777.matrix.actual-native.reader-derivation.v1",status:"PASS_SOURCE_ONLY_COMPLETE_NARROW_DERIVATION",complete_files:outputs,complete_source_edits:ledgers,complete_original_contract:U.identity(input.complete_original_contract),complete_current_contract:U.identity(input.complete_current_contract),complete_current_official_identities:fixedOfficial,whole_log:pin(input.whole_log),complete_current_workflow:U.identity(input.complete_current_workflow),complete_current_source_bindings:currentNames,assertions,checks:assertions.length,transport_decode_executed:false,semantic_receiving_executed:false,native_executed_here:false,Python_executed_here:false,Torch_executed_here:false,application_reports_received:false,qualification:"SOURCE_ONLY"};
}