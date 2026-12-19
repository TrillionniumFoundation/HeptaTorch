return function buildBoolWindow1Custody(I,U){
const checks=[];const id=U.identity;const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function need(v,n,d){checks.push({name:n,pass:!!v,...(d===undefined?{}:{detail:d})});if(!v)throw Error(n);}
function extract(s,n){const m=new RegExp("^(?:def|class) "+n+"(?:\\(|:)","m").exec(s);need(!!m,"complete parent definition "+n);const re=/^(?:def|class) /gm;re.lastIndex=m.index+1;const end=re.exec(s);return s.slice(m.index,end?end.index:s.length);}
function edit(s,e){need(s.split(e.before).length-1===e.count,"exact occurrence count");const offsets=[];for(let p=s.indexOf(e.before);p>=0;p=s.indexOf(e.before,p+e.before.length))offsets.push(p);need(equal(offsets,e.offsets),"complete forward coordinates");let out=s;for(let i=offsets.length-1;i>=0;i--)out=out.slice(0,offsets[i])+e.after+out.slice(offsets[i]+e.before.length);let back=out,shift=0;const after=[];for(const p of offsets){after.push(p+shift);shift+=e.after.length-e.before.length;}for(let i=after.length-1;i>=0;i--){need(back.slice(after[i],after[i]+e.after.length)===e.after,"complete changed range");back=back.slice(0,after[i])+e.before+back.slice(after[i]+e.after.length);}need(back===s,"full coordinate inverse");return out;}
for(const[n,v]of Object.entries(I.basis))need(equal(id(v.raw),v.identity),"entire basis "+n);
const parent=I.basis.capture.raw,oldMeta=I.basis.metadata.raw;let prefix=parent.slice(0,parent.indexOf("def metadata("));for(const e of I.prefix_edits)prefix=edit(prefix,e);
const capture=prefix+I.new_capture_suffix;
const oldDefs={},defs={};for(const n of I.names)oldDefs[n]=defs[n]=extract(oldMeta,n);for(const e of I.metadata_edits)defs[e.name]=edit(defs[e.name],e);
const metadata=I.metadata_header+I.names.map(n=>defs[n]).join("")+I.metadata_suffix;
need(equal(I.names.filter(n=>oldDefs[n]!==defs[n]),["expected_receipt","verify_original_inventory"]),"only two metadata definitions change");
need(I.names.filter(n=>oldDefs[n]===defs[n]).length===12,"twelve complete definitions unchanged");
const C=JSON.parse(I.contract),B=JSON.parse(I.unchanged["original-body-contract.json"]),P=JSON.parse(I.basis.contract.raw);
const R=JSON.parse(I.unchanged["original-run.json"]),J=JSON.parse(I.unchanged["original-jobs.json"]),A=JSON.parse(I.unchanged["original-artifacts.json"]),F=JSON.parse(I.unchanged["original-failed-export-inventory.json"]),W=C.windows[0];
need(R.id===50469059923&&R.run_attempt===1&&R.head_sha==="36d210adf67441623f4514cfc8145156dd431588"&&R.status==="completed"&&R.conclusion==="success","exact original successful run");
need(J.total_count===2&&J.jobs.length===2&&A.total_count===2&&A.artifacts.length===2,"two complete original jobs and artifacts");
need(W.index===1&&W.job_id===155725689462&&W.artifact_id===17305098098,"only fixed original window1");
need(equal(W.complete_fixed_job,J.jobs.find(x=>x.id===W.job_id)),"whole exact original selected job");
need(equal(W.complete_fixed_artifact,A.artifacts.find(x=>x.id===W.artifact_id)),"whole exact original selected artifact");
need(equal(W.zip,{bytes:30646374,sha256:"addb41bf7436e7b1703a98ca39d9fb57df95ca025a75db71f578e7cfd9b361b0"}),"entire fixed ZIP identity");
need(equal(W.complete_fixed_job.steps.map(s=>s.number),[1,2,3,4,5,6,7,14,15])&&W.complete_fixed_job.steps.every(s=>s.status==="completed"&&s.conclusion==="success"),"nine original noncontiguous successful steps");
need(equal(C.original_body_limits,B.limits)&&equal(C.original_body_limits,P.original_body_limits),"all original application budgets unchanged");
need(equal(C.limits,P.limits),"all original receipt ZIP budgets unchanged");
need(equal(C.fixed_receipt_member_exceptions,P.fixed_receipt_member_exceptions)&&equal(C.fixed_receipt_member_exceptions_manifest,B.manifest),"only original exact manifest/path/identity exception");
need(F.file_count===206&&F.files.length===206&&F.selected_original_members.length===187,"whole206 file inventory and187 originals");
need(equal(F.files.map(x=>x.ordinal),Array.from({length:206},(_,i)=>i)),"all complete original ordinal positions");
need(equal(F.files.slice(0,19).map(x=>x.path),C.expected_original_metadata),"exact19 metadata paths");
need(equal(F.files.slice(19).map(x=>x.path),F.selected_original_members.map(p=>"selected/"+p)),"all187 original body paths");
need(equal(C.metadata_member_paths,C.expected_original_metadata.concat(["export-inventory.json","result.json","workflow-context.json"]))&&new Set(C.metadata_member_paths).size===22,"all and only22 metadata members");
need(equal(W.original_selection,{index:1,start:188,end:206})&&F.files.slice(188).length===18,"18 whole original files in second window");
need(metadata.includes('enumerate(files,start=188)')&&metadata.includes('prefix="bool25-application-report-receive/window-1/"')&&metadata.includes('names[19:188]'),"original global ordinals and169 other full-body validations");
const originalWF=JSON.parse(I.unchanged["original-body-workflow.json"]),context=originalWF.jobs.receive.steps.find(s=>s.name==="Retain exact receiver workflow context and any original failure");
need(context.run.includes('(root/"workflow-context.json").open("x")')&&!context.run.includes("print("),"window1 context is stored only in original artifact");
need(I.unchanged["original-body-receive.py"].includes('print(json.dumps(result,sort_keys=True,separators=(",",":")),flush=True)')&&I.unchanged["original-body-receive.py"].includes('for row in initial:\n        print(json.dumps(row,sort_keys=True,separators=(",",":")),flush=True)'),"original log prints inventory and final result");
need(JSON.parse(I.unchanged["original-dedicated-log-failure.json"]).complete_tool_result.isError===true,"whole original connector failure preserved");
need(32*900000+2*900000<33554432,"every partition can contain32 maximum parts and two maximum indexes");
need(capture.includes('MAX_LOG, PART = 33554432, 675000')&&capture.includes('total=entry["encoded_payload_bytes"]+len(index_raw)+(len(raw) if ordinal==len(partitions)-1 else 0)'),"actual unchanged log bound and complete index accounting");
need(C.transport_profiles.log.expected_complete_files===9&&C.transport_profiles.metadata.expected_complete_files===32&&2+1+3+3===9&&22+3+1+3+3===32,"all output-file census includes source and both official captures");
need(capture.indexOf('upload_files(client,files,output,state')<capture.indexOf('after,after_files=metadata('),"after custody follows complete primary upload");
need(capture.includes('complete_verified_payload_receipts')&&capture.includes('write_new(output/("readbacks/part-"'),"failed attempts preserve every verified part");
need(capture.includes('read_file(item["path"],record["identity"])==(raw,fact)')&&capture.includes('read_file(r["path"],r["identity"])[1]==r["physical"]'),"whole-byte and physical rechecks on complete files");
need(metadata.includes('full=Z.whole_zip(raw,allnames,known,ceiling,cache/"ZIP")')&&metadata.includes('full["member_count"]==209'),"original complete ZIP validator retained");
need(metadata.includes('set(selected)==set(allnames)-set("selected/"+n for n in basis["selected_original_members"])')&&metadata.includes('full_original_ZIP_bytes_exported=False'),"exact metadata-only export and host ZIP boundary");
const files={...I.unchanged,"capture.py":capture,"receipt_metadata.py":metadata,"contract.json":I.contract,"README.md":I.readme};
need(Object.keys(files).length===16,"all16 complete source inputs");
const lock={schema:C.schema.replace(".contract.",".source-lock."),files:{}};
for(const n of I.order){need(n in files,"source-order member "+n);lock.files[n]=id(files[n]);}
need(I.order.length===16&&new Set(I.order).size===16,"complete source-lock order");
files["source-lock.json"]=JSON.stringify(lock,null,2)+"\n";
const wf=JSON.parse(I.workflow_template),pins=Object.fromEntries(I.order.map(n=>[C.namespace+"/"+n,id(files[n])]));
pins[C.namespace+"/source-lock.json"]=id(files["source-lock.json"]);
wf.jobs.custody.steps[1].run=wf.jobs.custody.steps[1].run.replace("__COMPLETE_SOURCE_PINS__",JSON.stringify(pins));
for(const s of wf.jobs.custody.steps)if(s.id==="log"||s.id==="metadata")s.run=s.run.replace("__WHOLE_SOURCE_LOCK_SHA__",id(files["source-lock.json"]).sha256);
files[C.workflow_path]=JSON.stringify(wf,null,2)+"\n";
for(const[n,p]of Object.entries(I.expected)){need(n in files&&equal(id(files[n]),p),"whole generated output "+n);}
need(wf.jobs.custody.steps.length===6&&wf.jobs.custody.steps[1].id==="source","six complete workflow steps");
need(wf.jobs.custody.steps[3].if==="always() && steps.source.outcome == 'success'","metadata after log failure requires source success");
need(wf.jobs.custody.steps[4].if==="always()"&&wf.jobs.custody.steps[4].with.path==="$"+"{{ runner.temp }}/bool25-window1-original-receipt/","always archive complete log and metadata evidence");
need(Object.keys(pins).length===17&&equal(wf.permissions,{actions:"read",contents:"write"}),"17 complete source pins and exact permissions");
need(wf.jobs.custody.steps.filter(s=>s.env&&s.env.GH_TOKEN).length===2,"token only in two acquisition steps");
need(wf.jobs.custody.steps[2].run.includes("--kind log")&&wf.jobs.custody.steps[3].run.includes("--kind metadata"),"two exact CLI modes");
for(const[n,r]of Object.entries(I.unchanged))need(files[n]===r,"entire original input preserved "+n);
const result={schema:"heptatorch.bool25-window1.original-receipt-source-review.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",checks,check_count:checks.length,complete_source_identities:Object.fromEntries(Object.entries(files).map(([n,r])=>[n,id(r)])),metadata_member_paths:C.metadata_member_paths,original_body_limits:C.original_body_limits,new_transport_profiles:C.transport_profiles,original_dedicated_failure_reclassified:false,original_global_failure_reclassified:false,Python_executed:false,actual_log_received:false,actual_ZIP_received:false,native_executed:false,qualification:"HOLD"};
const derivation={complete_original_capture_prefix:parent.slice(0,parent.indexOf("def metadata(")),complete_new_capture_prefix:prefix,capture_prefix_edits:I.prefix_edits,complete_original_metadata_definitions:oldDefs,complete_new_metadata_definitions:defs,metadata_edits:I.metadata_edits,complete_old_contract:I.basis.contract.raw,complete_new_contract:I.contract,complete_old_workflow:I.basis.workflow.raw,complete_new_workflow:files[C.workflow_path]};
return {files,result,derivation};
};