function buildV2DiagnosticSourceShapeCorrection(input, identity) {
"use strict";
const NS="tools/affinity3434_application_reports_prepare_v2",WF=".github/workflows/hia-affinity3434-application-report-prepare-v2.yml";
const FAIL={bytes:66064,sha256:"f7386a9b974d26f84989c0b128812bbcc27855c673519bc68ae31384b6fd9413"};
const PIN={
 "receive.py":{bytes:76417,sha256:"db8d20e3a7d79d5c1d28eaf23bb86550f0766ec2cb18bccd72b2ea70a712f146"},
 "diagnostic-source-provenance.json":{bytes:156947,sha256:"a62d3d72637553dd54138b65e974dacab54de46fdb77d9d601f259f05ae1fc46"},
 "source-lock.json":{bytes:4770,sha256:"8113c68f767f56d04df8fd7904803a6664fb65a63d909737da894ae8710db8dc"},
 "source-contract.json":{bytes:47094,sha256:"47985bd56118d8ad87dc42762f1a683791d5d3b16678bf210b98394a76e9ce9a"},
 "receiver-derivation.json":{bytes:94288,sha256:"2d5cb224cbd49057d6d536cf306016f4ababba55d8fa16f282571fd56c541898"},
 "README.md":{bytes:6581,sha256:"bf5a9e59142242f38dd99a81de6080fca5a6a67381cd64457d92f1475343450b"}
};
const checks=[];function ck(ok,name,detail=null){if(!ok)throw Error("V2 source-shape correction: "+name);checks.push({name,passed:true,detail});}
function canon(x){if(Array.isArray(x))return "["+x.map(canon).join(",")+"]";if(x!==null&&typeof x==="object")return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";return JSON.stringify(x);}
const eq=(a,b)=>canon(a)===canon(b),json=x=>JSON.stringify(x,null,2)+"\n",files={...input.complete_original_files},edits=[];
function apply(raw,before,after,label){
 ck(!/[^\x00-\x7f]/.test(raw+before+after),"ASCII byte coordinates "+label);
 const n=raw.split(before).length-1;ck(n>0&&raw.split(after).length-1===0,"exact old-only interval "+label,n);
 const out=raw.split(before).join(after),positions=[];let cursor=0,shift=0;
 while(true){let at=raw.indexOf(before,cursor);if(at<0)break;positions.push({before_byte_offset:at,after_byte_offset:at+shift});cursor=at+before.length;shift+=after.length-before.length;}
 ck(out.split(after).length-1===n&&out.split(after).join(before)===raw,"complete global inverse "+label);
 let back=out;for(const p of [...positions].reverse()){let at=p.after_byte_offset;ck(back.slice(at,at+after.length)===after,"coordinate interval "+label,at);back=back.slice(0,at)+before+back.slice(at+after.length);}
 ck(back===raw,"complete coordinate inverse "+label);
 return {raw:out,edit:{label,before,after,count:n,input:identity(raw),output:identity(out),positions}};
}
function replay(ledger,raw,expected){
 ck(eq(identity(raw),ledger.input),"entire original receiver donor");
 const stages=[];
 for(const e of ledger.edits){
  ck(eq(identity(raw),e.input),"original stage input "+e.label);
  const r=apply(raw,e.before,e.after,e.label);
  ck(eq(r.edit,e),"whole original and appended ledger "+e.label);
  raw=r.raw;stages.push({label:e.label,input:e.input,output:e.output,count:e.count,positions:e.positions});
 }
 ck(raw===expected&&eq(identity(raw),ledger.output),"entire original9 plus correction receiver replay");
 return stages;
}
ck(eq(identity(input.complete_actual_failure),FAIL),"complete actual failed run capsule");
const fail=JSON.parse(input.complete_actual_failure),run=JSON.parse(fail.complete_official.run),jobs=JSON.parse(fail.complete_official.jobs),arts=JSON.parse(fail.complete_official.artifacts);
ck(run.id===50404835444&&run.run_attempt===1&&run.head_sha==="92c8e9334f58983e8cbb0e1d9d820a61ae5e0f64"&&run.status==="completed"&&run.conclusion==="failure","original actual failure retained");
ck(jobs.jobs.length===1&&jobs.jobs[0].id===155516217167&&jobs.jobs[0].conclusion==="failure","actual failed source-check job");
ck(arts.total_count===1&&arts.artifacts.length===1&&arts.artifacts[0].id===17277131649&&arts.artifacts[0].size_in_bytes===454,"actual only454-byte failure artifact");
ck(fail.complete_official_job_log.includes('KeyError: \'bytes\'')&&fail.complete_official_job_log.includes('dict(bytes=row["bytes"], sha256=row["sha256"])')&&fail.first_failure.archive_download_reached===false&&fail.first_failure.original_diagnostics_recovered===false,"actual failing expression and no received archive");
for(const[k,p]of Object.entries(PIN))ck(eq(identity(files[NS+"/"+k]),p),"whole original fixed source "+k);
const oldLock=JSON.parse(files[NS+"/source-lock.json"]),contract=JSON.parse(files[NS+"/source-contract.json"]);
ck(Object.keys(oldLock.files).length===24&&Object.keys(files).length===26,"all26 original producer inputs");
for(const[p,want]of Object.entries(oldLock.files))ck(eq(identity(files[p]),want),"whole original lock "+p);
const oldWF=JSON.parse(files[WF]);ck(eq(identity(files[WF]),{bytes:13677,sha256:"9f61f3fc466e1592ce6c5cec9d83c1855d37b8623c212523ea005c745390fba7"}),"whole actual workflow");
const subject=JSON.parse(files[NS+"/diagnostic-source-provenance.json"]);
const expectedNames=["native22/qualify.py","native22/native.py","native22/torch_case.py","retained/qualify.py","retained/native.py","retained/torch_case.py"];
ck(eq(Object.keys(subject.complete_original_sources),expectedNames),"all six exact original diagnostic rows and order");
const baseKeys=["repository","commit","path","blob","identity","complete_text"].sort(),flatKeys=[...baseKeys,"bytes","sha256"].sort();
const rows=[];
function indexed(o,k){if(!Object.hasOwn(o,k))throw Error("KeyError: "+k);return o[k];}
function exactRow(name,row,old){
 const [role,leaf]=name.split("/");
 const expectedPath=contract.profile_spec[role].namespace+"/"+leaf;
 ck(row.commit===contract.run_head&&row.repository===contract.repository&&row.path===expectedPath,"complete fixed source provenance "+name);
 const rawID=identity(row.complete_text),flat=(old||leaf!=="torch_case.py")?{bytes:indexed(row,"bytes"),sha256:indexed(row,"sha256")}:{bytes:indexed(row.identity,"bytes"),sha256:indexed(row.identity,"sha256")};
 if(!eq(rawID,row.identity)||!eq(row.identity,flat)||!eq(row.identity,contract.application_archives[role].complete_staged_input_pins["staged-repository/"+expectedPath]))throw Error("complete source identity rejected");
 return flat;
}
for(const name of expectedNames){
 const row=subject.complete_original_sources[name],torch=name.endsWith("/torch_case.py");
 ck(eq(Object.keys(row).sort(),torch?baseKeys:flatKeys),"actual exact row schema "+name);
 let previous;try{exactRow(name,row,true);previous={status:"PASS_ALL_OLD_ROW_IDENTITIES"};}catch(e){previous={status:"FAIL",error:String(e.message)};}
 ck(torch?previous.error==="KeyError: bytes":previous.status==="PASS_ALL_OLD_ROW_IDENTITIES","old actual source-row predicate "+name);
 const corrected=exactRow(name,row,false);
 rows.push({name,actual_keys:Object.keys(row),original_predicate:previous,corrected_predicate:"PASS_ALL_EXACT_ROW_IDENTITIES",identity:corrected,complete_source_bytes_preserved:true});
}
const before='dict(bytes=row["bytes"], sha256=row["sha256"])';
const after='dict(bytes=row["identity"]["bytes"] if leaf == "torch_case.py" else row["bytes"],\n                         sha256=row["identity"]["sha256"] if leaf == "torch_case.py" else row["sha256"])';
const correction=apply(files[NS+"/receive.py"],before,after,"read the two original Torch source identities from their actual nested fields; preserve all four original flat-row comparisons");
ck(correction.edit.count===1,"one exact whole expression; two field reads");
files[NS+"/receive.py"]=correction.raw;edits.push({path:NS+"/receive.py",...correction.edit});
const ledger=JSON.parse(files[NS+"/receiver-derivation.json"]);ck(ledger.edits.length===9,"original nine receiver transformations retained");
ledger.edits.push(correction.edit);ledger.output=identity(correction.raw);
files[NS+"/receiver-derivation.json"]=json(ledger);
const stages=replay(ledger,files[NS+"/original_gate_receiver.py"],files[NS+"/receive.py"]);
const oldSrc=input.complete_original_files[NS+"/receive.py"],fnStarts=[...oldSrc.matchAll(/^def ([A-Za-z0-9_]+)\(/gm)];
const changed=[],unchanged=[];
for(let i=0;i<fnStarts.length;i++){
 const name=fnStarts[i][1],start=fnStarts[i].index,end=i+1<fnStarts.length?fnStarts[i+1].index:oldSrc.length,body=oldSrc.slice(start,end);
 const at=correction.raw.indexOf("def "+name+"("),nxt=correction.raw.indexOf("\ndef ",at+5),newBody=correction.raw.slice(at,nxt<0?correction.raw.length:nxt+1);
 if(name==="admit_diagnostic"){ck(body.split(before).join(after)===newBody,"only diagnostic admission body changes");changed.push({name,original:identity(body),corrected:identity(newBody)});}
 else {ck(body===newBody,"whole unmodified receiver function "+name);unchanged.push({name,identity:identity(body)});}
}
const refusal=[];
for(const [label,name,change] of [
 ["changed full source","native22/torch_case.py",r=>{r.complete_text+="\n";}],
 ["changed nested identity","retained/torch_case.py",r=>{r.identity.sha256="0".repeat(64);}],
 ["changed old flat identity","native22/native.py",r=>{r.bytes++;}]
]){
 const row=JSON.parse(JSON.stringify(subject.complete_original_sources[name]));change(row);let error=null;
 try{exactRow(name,row,false);}catch(e){error=String(e.message);}ck(error==="complete source identity rejected","corrected original source rejection "+label);
 refusal.push({label,name,status:"REFUSED",error});
}
const readmeAppend="\n## Actual source-row admission correction\n\nThe original preparation run 50404835444 at 92c8e9334f58983e8cbb0e1d9d820a61ae5e0f64 failed in admit_diagnostic before downloading any archive. Its complete official failure capsule is 51f15c908bdf3286f33df989052def13e8e1f926 (66064 bytes, SHA256 f7386a9b974d26f84989c0b128812bbcc27855c673519bc68ae31384b6fd9413).\n\nThe immutable diagnostic provenance contains four qualifier/native rows with both flat and nested identities, and two torch_case.py rows with nested identities only. The correction reads the two Torch identities from their existing nested fields. All four original flat/nested comparisons remain, as do all six complete-source hashes, exact repository/commit/path checks and independent staged-archive source pins. Diagnostic bodies, archive decoders, metadata rules, byte budgets, lossless parts and original application outcomes are unchanged.\n\nThe whole receiver derivation now includes the original nine edits followed by this one expression correction. The source lock and workflow pin the corrected complete bytes. This source review does not execute Python, receive an archive, rerun any application or claim that the corrected preparation has succeeded. A subsequent real receiving run and head must be observed before its strict host can be bound; the failed attempt is never relabelled.\n";
files[NS+"/README.md"]+=readmeAppend;
const lock=JSON.parse(input.complete_original_files[NS+"/source-lock.json"]);
for(const p of Object.keys(lock.files))lock.files[p]=identity(files[p]);
files[NS+"/source-lock.json"]=json(lock);
const oldWorkflowRaw=input.complete_original_files[WF],oldWFPins={...oldLock.files,[NS+"/source-lock.json"]:identity(input.complete_original_files[NS+"/source-lock.json"])};
const oldBlock="\npins="+JSON.stringify(oldWFPins,null,2)+"\nroot=",newBlock="\npins="+JSON.stringify({...lock.files,[NS+"/source-lock.json"]:identity(files[NS+"/source-lock.json"])},null,2)+"\nroot=";
const workflow=JSON.parse(oldWorkflowRaw),wEdits=[];
const oldLockSHA=identity(input.complete_original_files[NS+"/source-lock.json"]).sha256,newLockSHA=identity(files[NS+"/source-lock.json"]).sha256;
const originalVerify=workflow.jobs.prepare.steps[1].run;
ck(originalVerify.split(oldBlock).length===2,"one complete workflow25 pin dictionary");
let updatedVerify=originalVerify.replace(oldBlock,newBlock);
ck(updatedVerify.split(oldLockSHA).length===2,"only original CLI pin remains after pin dictionary update");
updatedVerify=updatedVerify.replace(oldLockSHA,newLockSHA);
let r=apply(originalVerify,originalVerify,updatedVerify,"complete source verification body with25 pins and CLI");
workflow.jobs.prepare.steps[1].run=r.raw;wEdits.push({step:1,...r.edit});
const originalPrepare=workflow.jobs.prepare.steps[2].run;
ck(originalPrepare.split(oldLockSHA).length===2,"one original actual prepare CLI pin");
r=apply(originalPrepare,originalPrepare,originalPrepare.replace(oldLockSHA,newLockSHA),"complete prepare CLI body");
workflow.jobs.prepare.steps[2].run=r.raw;wEdits.push({step:2,...r.edit});
files[WF]=json(workflow);
const wholeWorkflowCorrection=apply(oldWorkflowRaw,oldWorkflowRaw,files[WF],"entire workflow source correction");
wEdits.push({whole_workflow:true,...wholeWorkflowCorrection.edit});
ck(workflow.jobs.prepare.steps.length===6&&eq(workflow.permissions,oldWF.permissions)&&workflow.jobs.prepare["timeout-minutes"]===30,"unchanged six steps/read-only permissions/30-minute budget");
for(const i of [0,3,4,5])ck(eq(workflow.jobs.prepare.steps[i],oldWF.jobs.prepare.steps[i]),"whole unmodified workflow step "+i);
for(const k of Object.keys(oldWF))if(k!=="jobs")ck(eq(workflow[k],oldWF[k]),"unchanged workflow root "+k);
const actualChanged=Object.keys(files).filter(p=>files[p]!==input.complete_original_files[p]);
ck(eq(actualChanged.slice().sort(),[NS+"/README.md",NS+"/receive.py",NS+"/receiver-derivation.json",NS+"/source-lock.json",WF].sort()),"only five concrete producer files change");
const completeChanged=actualChanged.map(path=>({path,content:files[path],identity:identity(files[path]),original_identity:identity(input.complete_original_files[path])}));
const report={schema:"heptatorch.affinity3434.application-prepare.actual-source-shape-correction.v1",status:"PASS_COMPLETE_FIXED_SOURCE_CORRECTION_ONLY",original_failed_run:50404835444,original_failed_job:155516217167,original_failure_capsule:FAIL,exact_source_rows:rows,corrected_source_refusals:refusal,whole_receiver_stages:stages,changed_function:changed,unchanged_functions:unchanged,corrected_workflow_edits:wEdits,complete_changed_files:completeChanged.map(({content,...r})=>r),unchanged_complete_files:Object.keys(files).filter(p=>!actualChanged.includes(p)).map(path=>({path,...identity(files[path])})),checks,check_count:checks.length,Python_executed:false,archive_received:false,native_executed:false,Torch_executed:false,original_application_results_changed:false,new_receiving_run:null,new_receiving_head:null,actual_success_claimed:false,qualification:"HOLD"};
return {files:completeChanged,complete_updated_files:files,complete_receiver_correction:correction.edit,report};
}
