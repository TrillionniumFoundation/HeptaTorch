return function deriveDptrFixedMetadata(input,U){
 "use strict";
 const checks=[],edits=[],serial=v=>JSON.stringify(v,null,2)+"\n",same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const need=(ok,label)=>{if(!ok)throw Error("dptr metadata source: "+label);checks.push({label,pass:true});};
 const raw=key=>{const r=input.complete_sources[key];need(!!r&&typeof r.raw==="string","complete source "+key);need(same(U.identity(r.raw),{bytes:r.origin.bytes,sha256:r.origin.sha256}),"whole input identity "+key);return r.raw;};
 const P={};for(const key of Object.keys(input.complete_sources))P[key]=raw(key);
 need(input.repository==="TrillionniumFoundation/HeptaTorch","repository");
 need(input.parent_publication==="0e140413a32c4e7b28e2caa855d0f230ba1db8c5","complete fixed parent publication");
 need(input.actual_source_publication==="e40a5a28ec24898d6cdaec5b0925b8fc8e356282","actual source publication");
 const run=JSON.parse(P["actual/run.json"]),jobs=JSON.parse(P["actual/jobs.json"]),arts=JSON.parse(P["actual/artifacts.json"]);
 const tuple={run_id:50565526262,job_id:156025504997,head:"e40a5a28ec24898d6cdaec5b0925b8fc8e356282",attempt:1,workflow_id:460899990,path:".github/workflows/hia-main3908-dptr-inline-native.yml",event:"push",conclusion:"success",skipped_steps:[18],complete_original_artifact_ids:[17344668147],complete_step_numbers:[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,35,36,37,38,39]};
 for(const [k,v] of Object.entries({id:tuple.run_id,head_sha:tuple.head,run_attempt:1,workflow_id:tuple.workflow_id,path:tuple.path,event:"push",status:"completed",conclusion:"success"}))need(run[k]===v,"actual run "+k);
 need(jobs.total_count===1&&jobs.jobs.length===1,"entire official single job");
 const job=jobs.jobs[0];for(const[k,v]of Object.entries({id:tuple.job_id,head_sha:tuple.head,run_id:tuple.run_id,run_attempt:1,status:"completed",conclusion:"success"}))need(job[k]===v,"actual job "+k);
 need(same(job.steps.map(s=>s.number),tuple.complete_step_numbers),"all original step numbers");
 for(const step of job.steps)need(step.status==="completed"&&step.conclusion===(step.number===18?"skipped":"success"),"actual step "+step.number);
 need(arts.total_count===1&&arts.artifacts.length===1,"entire official artifact population");
 const artifact=arts.artifacts[0],zip={bytes:194576333,sha256:"ef4f4c848c9733ed88dd47abe78d0b879133e9d5d8481ed66dc80cc91ec29b2e"};
 for(const[k,v]of Object.entries({id:17344668147,name:"hia-main3908-dptr-inline-50565526262-1",size_in_bytes:zip.bytes,digest:"sha256:"+zip.sha256,expired:false}))need(artifact[k]===v,"actual artifact "+k);
 need(artifact.workflow_run.id===tuple.run_id&&artifact.workflow_run.head_sha===tuple.head,"artifact complete source lineage");
 const log=P["actual/job.log"],lines=log.split(/\r?\n/),literal=[];
 for(let i=0;i<lines.length;i++){const t=lines[i].replace(/^\uFEFF/,"").replace(/^\d{4}-\d\d-\d\dT\S+\s+/,"");if(t.startsWith("{")&&t.endsWith("}")){try{const obj=JSON.parse(t);literal.push({line:i+1,raw:t,value:obj});}catch{}}}
 const one=status=>{const a=literal.filter(x=>x.value.status===status);need(a.length===1,"unique complete literal status "+status);return a[0];};
 need(!literal.some(x=>x.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"),"zero original inline chunk records; no decoder used");
 need(!lines.some(s=>/"(?:chunk_index|chunk_count|encoded_bytes|part_index|total_chunks)"\s*:/.test(s)),"no inline transport records hidden among timestamped command or console lines");
 const collectionRecord=one("PASS_COMPLETE_EXPLICIT_REPORT_WINDOWS"),collection=collectionRecord.value;
 const archiveRecords=literal.filter(x=>x.value.status==="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"&&x.value.complete_files===4616);
 need(archiveRecords.length===1,"unique outer archive4616 summary rather than original16 inner314");
 const archive=archiveRecords[0].value;
 const expectedGzip={bytes:190485661,sha256:"8e821d6611fd736b955329f57a34e7a12af34a3b708ad780519f25935333592b"};
 need(same(archive.archive,expectedGzip)&&archive.qualification==="HOLD"&&archive.application_executed===false,"whole outer gzip identity and archive-only qualification boundary");
 const expectedCollection={bytes:130019,sha256:"6493aca5f7c83ec01d7fdd87beb88b82533f6866d26e7f28f58494aa3b327f0f"};
 const expectedWindows=[{identity:{bytes:4061320,sha256:"d4ff48c7cf7ef6e1d755b213208664bd85e6a641411f0d7d089cd17e1d6014b0"},path:"windows/window-0000.log",window:0},{identity:{bytes:3699065,sha256:"c5eaa159e2019ebb51bd5d077bfd121d36d12daf340cbe258c910ce0d516f311"},path:"windows/window-0001.log",window:1}];
 need(same(collection.collection,expectedCollection)&&same(collection.complete_windows,expectedWindows),"both entire window identities and collection recorded in original log");
 need(collection.original_global_encoded_cap===4194304&&collection.original_global_encoded_characters===7376856&&collection.original_global_predicate_passed===false&&collection.original_failure_reclassified===false&&collection.host_received_complete_reports===false&&collection.qualification==="TRANSPORT_ONLY","original global refusal7376856 and no report receipt preserved");
 const finalized=one("COMPLETE_MAIN3908_NATIVE_EVIDENCE_UPLOAD_FINALIZED").value;
 need(finalized.artifact_id===artifact.id&&finalized.digest===zip.sha256&&finalized.earlier_failure_conclusions_changed===false,"full artifact finalization tied to original metadata");
 const behavior=one("PASS_CURRENT3908_DPTR_INLINE_ORIGINAL32_AND_ORIGINAL_ADAM16_ON_BOTH_COLD_IMAGES").value;
 need(behavior.actual_total_native_case_processes===96&&behavior.actual_cycles===768&&behavior.actual_snapshots===18880&&behavior.actual_public_fields===226560&&behavior.actual_frames===75968,"console behavior counts retained as claims, no payload inference");
 const writer=P["actual/archive-writer.py"],nativeArchive=P["actual/native-archive.py"],windowContract=JSON.parse(P["actual/window-contract.json"]);
 const constants=["RAW_PART = 900000","MAX_STREAM = 1 << 20","MAX_ENCODED = 4 << 20","CHUNK = 16384","MAX_FILE = 16 << 20","MAX_SELECTED = 64 << 20","MAX_SPLIT_WINDOWS = 64","WINDOW_INDEX_RAW_CAP = 65536","WINDOW_INDEX_ENCODED_RESERVE = 131072"];
 for(const text of constants)need(writer.includes(text),"unchanged original producer bound "+text);
 const fn=s=>{const start=s.indexOf("def export_reports(");need(start>=0,"full original export function exists");const next=s.indexOf("\ndef ",start+4);return s.slice(start,next<0?undefined:next).replace(/\n+# Explicit successor[\s\S]*$/,"").trimEnd();};
 const parentWriter=P["parent/original-archive-writer.py"];
 need(fn(writer)===fn(parentWriter),"whole original native exporter unchanged including select paths and all limits");
 need(writer.includes('application_bytes_remain_in_original_complete_TAR=True')&&writer.includes('all_application_bytes_in_complete_TAR=True'),"native windows do not substitute application originals");
 need(writer.includes('with tarfile.open(bundle, "x:gz", compresslevel=1) as archive:')&&writer.includes('member.uid = member.gid = member.mtime = 0')&&writer.includes('archive.addfile(member, io.BytesIO(raw))'),"original complete mode-preserving gzip/TAR producer recipe");
 need(writer.includes('member.mode = fact["mode"]')&&writer.includes('return sorted(names)')&&writer.includes('members = archive.getmembers()'),"original manifest path order and whole member mode/readback");
 need(P["actual/workflow.yml"].includes("--contract-sha256 400c4a5612528b71ddd8dfbaa44381340240a331a0c7861b173d578b7462026c --transport-contract-sha256 c8222a023f7b6d838bcfe851c345d20636cc343589fd5f7d03946871691df29c"),"actual workflow exact archive CLI");
 need(windowContract.schema==="heptatorch.main3908.dptr-inline.original48.same-job-window-contract.v1","actual producer window schema");
 const parentContract=JSON.parse(P["parent/contract.json"]),contract=JSON.parse(P["parent/contract.json"]);
 contract.schema="heptatorch.main3908.dptr-inline.original48.complete-report-metadata-receive.v1";
 contract.original=tuple;contract.artifact_id=artifact.id;contract.artifact_name=artifact.name;contract.zip=zip;contract.limits.whole_ZIP_bytes=zip.bytes;
 contract.scope="Entire fixed dptr-inline3908 ZIP and eight complete original metadata members only. Both original windows contain native reports; all96 application-case payloads remain in the unexpanded original TAR. Complete manifest determines later exact member selection and bounded windows. No archived program or native process is executed.";
 contract.original_gzip=expectedGzip;contract.original_collection=expectedCollection;contract.original_window_logs=expectedWindows.map(r=>({window:r.window,path:r.path,identity:r.identity}));contract.original_TAR_member_count=4616;
 contract.actual_producer_sources={publication:tuple.head,complete_archive_writer:U.identity(writer),complete_window_contract:U.identity(P["actual/window-contract.json"])};
 const parentLimits={...parentContract.limits};delete parentLimits.whole_ZIP_bytes;const newLimits={...contract.limits};delete newLimits.whole_ZIP_bytes;
 need(same(parentLimits,newLimits),"all general metadata/export/ZIP expansion limits unchanged");
 for(const field of ["ZIP_members","metadata_members","original_report_limits","original_window_limits"])need(same(parentContract[field],contract[field]),"entire original "+field+" unchanged");
 need(same(contract.original_report_limits,windowContract.original_limits)&&same(contract.original_window_limits,windowContract.window_limits),"whole producer report/window limits agree");
 let receive=P["parent/receive.py"];
 const changes=[
 ["Receive the fixed successful3908 original48 ZIP metadata","Receive the fixed successful3908 dptr-inline original48 ZIP metadata",1],
 ["Native3908 original48 metadata receiver:","Native3908 dptr-inline original48 metadata receiver:",1],
 ["heptatorch.main3908.original48.","heptatorch.main3908.dptr-inline.original48.",6],
 ["original4467 roster","original4616 roster",1],
 ["6732888","7376856",3],
 ["hia-main3908-original48-metadata-","hia-main3908-dptr-inline-original48-metadata-",2],
 ["FAIL_ORIGINAL_MAIN3908_ORIGINAL48_METADATA_RECEIPT","FAIL_ORIGINAL_MAIN3908_DPTR_INLINE_ORIGINAL48_METADATA_RECEIPT",1]];
 for(const[from,to,count]of changes){need(receive.split(from).length-1===count,"exact complete receive replacement count "+from);let at=0;for(let n=0;n<count;n++){const i=receive.indexOf(from,at);edits.push({ordinal:edits.length,start:i,before:from,after:to});receive=receive.slice(0,i)+to+receive.slice(i+from.length);at=i+to.length;}}
 let inverse=receive;for(let i=edits.length-1;i>=0;i--){const e=edits[i];need(inverse.slice(e.start,e.start+e.after.length)===e.after,"full reverse coordinate "+i);inverse=inverse.slice(0,e.start)+e.before+inverse.slice(e.start+e.after.length);}need(inverse===P["parent/receive.py"],"entire parent receiver restored byte for byte");
 const dir="tools/main3908_dptr_inline_report_metadata_receive_v1";
 const wfPath=".github/workflows/hia-main3908-dptr-inline-report-metadata-receive.yml";
 const readme="# Fixed dptr-inline3908 native and original48 artifact metadata\n\n"+
 "This independent read-only receiver binds original run50565526262, job156025504997, attempt1, source e40a5a28ec24898d6cdaec5b0925b8fc8e356282 and artifact17344668147. It verifies the complete194576333-byte ZIP, every central/local/descriptor extent, all eleven members, their complete CRC32/SHA-256 and raw-deflate EOF. It never opens the gzip/TAR payload or executes archived code.\n\n"+
 "Eight original metadata members are retained byte for byte: complete archive manifest, native export plan, preserved original inline attempt, both native window indices, complete window collection and the original empty stdout/stderr. The gzip190485661-byte payload and native window logs4061320/3699065 bytes are hashed as complete ZIP members. Their bodies are not substituted for full application-case files.\n\n"+
 "The complete original log records4616 TAR members and96 application-case processes. These are original producer declarations until the complete manifest and case payloads are received and independently checked. The actual number and total bytes of required case/support originals remain unknown here. In particular no old1071-member or672-case-file population is reused. Original global7376856>4194304 encoded refusal stays FAIL; the two explicit windows never reclassify it.\n\n"+
 "All three original download, ZIP and export helpers are byte-identical. The complete producer writer and window contract are source-owned inputs; producer Python is compiled for syntax only, not executed. General16MiB metadata-member,64MiB selected,256-file,384MiB raw export,1MiB stream,16KiB chunk,4MiB encoded and512MiB expanded-ZIP bounds are unchanged. Only the independently fixed ZIP's exact extent changes. Complete metadata plus export inventory must fit all bounds before any chunk prints. Every refusal preserves whole cache and full failure.\n\n"+
 "The five-step CPython3.12.3 -I -S -B workflow admits all twelve source files, receives once, always attempts complete bounded export and always uploads the complete receipt and original ZIP cache. It has contents/actions read permissions. Root alone publishes refs. This source package has not executed Python, downloaded a ZIP or decoded an application report.\n\n"+
 "Next admission requires the whole4616-row manifest, original native plan and both complete window indices. Then an explicitly fixed member/part plan can cover all required native, ELF/stack, Owner/process,96-case wire/JSON/journal and reference originals within unchanged per-window bounds. Counts and oversized identities must come from those original bytes. Numerical/ELF/stack/custody qualification remains HOLD; no native or Torch rerun is authorized.\n";
 const files={
  [dir+"/receive.py"]:receive,[dir+"/contract.json"]:serial(contract),
  [dir+"/original_controller.py"]:P["helpers/original_controller.py"],
  [dir+"/original_download.py"]:P["helpers/original_download.py"],
  [dir+"/original_zip.py"]:P["helpers/original_zip.py"],
  [dir+"/original-run.json"]:P["actual/run.json"],[dir+"/original-jobs.json"]:P["actual/jobs.json"],[dir+"/original-artifacts.json"]:P["actual/artifacts.json"],
  [dir+"/original-archive-writer.py"]:writer,[dir+"/original-window-contract.json"]:P["actual/window-contract.json"],[dir+"/README.md"]:readme
 };
 const lock={schema:"heptatorch.main3908.dptr-inline.original48.metadata-receiver-source-lock.v1",files:{}};
 for(const[path,text]of Object.entries(files))lock.files[path.slice(dir.length+1)]=U.identity(text);
 files[dir+"/source-lock.json"]=serial(lock);
 const wf=JSON.parse(P["parent/workflow.yml"]),oldDir="tools/main3908_original48_report_metadata_receive_v1",oldWf=".github/workflows/hia-main3908-original48-report-metadata-receive.yml",oldLock=U.identity(P["parent/source-lock.json"]).sha256,newLock=U.identity(files[dir+"/source-lock.json"]).sha256;
 wf.name="HIA fixed dptr-inline3908 complete native and original48 artifact metadata";
 wf.on.push.paths=[wfPath,dir+"/**"];
 const steps=wf.jobs.receive.steps;need(steps.length===5,"exact original five steps");
 steps[0].with["sparse-checkout"]=dir+"\n"+wfPath;
 const newPins=Object.fromEntries(Object.entries(files).map(([p,t])=>[p,U.identity(t)]));
 const admission=steps[1].run;const matches=[...admission.matchAll(/^PINS=(.+)$/gm)];need(matches.length===1,"unique whole source pin map");
 steps[1].run=admission.replace(matches[0][0],"PINS="+JSON.stringify(newPins)).replace("PASS_COMPLETE_FIXED_NATIVE3908_ORIGINAL48_METADATA_SOURCE_ONLY","PASS_COMPLETE_FIXED_NATIVE3908_DPTR_INLINE_ORIGINAL48_METADATA_SOURCE_ONLY");
 for(const i of [2,3])steps[i].run=steps[i].run.split(oldDir).join(dir).split(oldLock).join(newLock).split("hia-main3908-original48-metadata-").join("hia-main3908-dptr-inline-original48-metadata-");
 steps[4].with.name="hia-main3908-dptr-inline-report-metadata-${{ github.run_id }}-${{ github.run_attempt }}";
 steps[4].with.path=steps[4].with.path.split("hia-main3908-original48-metadata-").join("hia-main3908-dptr-inline-original48-metadata-");
 files[wfPath]=serial(wf);
 need(Object.keys(files).length===13&&Object.keys(lock.files).length===11&&Object.keys(newPins).length===12,"complete13 production /12 admitted /11 locked source population");
 for(const [name,pin]of Object.entries(lock.files))need(same(pin,U.identity(files[dir+"/"+name])),"whole source lock "+name);
 for(const [name,pin]of Object.entries(newPins))need(same(pin,U.identity(files[name])),"whole workflow input "+name);
 need(same(wf.permissions,{contents:"read",actions:"read"})&&wf.jobs.receive["timeout-minutes"]===20&&wf.jobs.receive["runs-on"]==="ubuntu-24.04","original readonly execution budget and runner");
 need(steps[3].if==="always()"&&steps[4].if==="always()"&&steps[2].env.GH_TOKEN==="${{ github.token }}"&&!wf.jobs.receive.env,"complete failure export and cache retained; token step scoped");
 const oldPrefix="tools/main3908_original48_report_metadata_receive_v1";const parentFiles={};
 for(const [key,name]of [["parent/receive.py","receive.py"],["parent/contract.json","contract.json"],["helpers/original_controller.py","original_controller.py"],["helpers/original_download.py","original_download.py"],["helpers/original_zip.py","original_zip.py"],["parent/original-run.json","original-run.json"],["parent/original-jobs.json","original-jobs.json"],["parent/original-artifacts.json","original-artifacts.json"],["parent/original-archive-writer.py","original-archive-writer.py"],["parent/original-window-contract.json","original-window-contract.json"],["parent/README.md","README.md"],["parent/source-lock.json","source-lock.json"]])parentFiles[oldPrefix+"/"+name]=P[key];
 parentFiles[oldWf]=P["parent/workflow.yml"];
 const sourcePlan={schema:"heptatorch.main3908.dptr-inline.original48.receipt-plan.v1",status:"SOURCE_READY_ACTUAL_METADATA_PENDING",fixed_original:tuple,artifact:{id:artifact.id,name:artifact.name,...zip},complete_log:input.complete_sources["actual/job.log"].origin,original_literal_collection:collectionRecord,original_literal_archive:archiveRecords[0],original_literal_finalized:one("COMPLETE_MAIN3908_NATIVE_EVIDENCE_UPLOAD_FINALIZED"),console_application_claims:behavior,original_log_inline_chunks:0,metadata_members:contract.metadata_members,all_ZIP_members:contract.ZIP_members,expected_gzip:expectedGzip,expected_collection:expectedCollection,expected_native_window_logs:contract.original_window_logs,original_TAR_member_count_declared:4616,complete_required_payload_file_count:null,complete_required_payload_total_bytes:null,complete_application_case_payload_count:null,actual_manifest_received:false,actual_report_decoding:false,full_original_qualification:false,old_global_refusal_preserved:true,next_steps:["Receive complete fixed ZIP metadata under the unchanged five-step read-only receiver.","Bind complete manifest order/modes/byte hashes and original native85-or-other population only from original plan; no prior count is substituted.","Build an exact bounded all-required-originals plan from the complete manifest, including all96 case JSON/wire/journal/Owner/reference files without treating arbitrary bytes as UTF8.","After explicit Root review/GO receive fixed canonical base64 parts with complete per-file SHA/EOF and original failure provenance; then separately replay native/source/ELF/stack/application predicates."]};
 return {schema:"heptatorch.main3908.dptr-inline.original48.metadata-source-derivation.v1",status:"PASS_COMPLETE_METADATA_SOURCE_DERIVATION_ONLY",qualification:"SOURCE_ONLY",original_failure_reclassified:false,actual_ZIP_downloaded:false,actual_TAR_opened:false,actual_reports_decoded:false,Python_executed:false,native_executed:false,Torch_executed:false,check_count:checks.length,checks,complete_parent_files:parentFiles,complete_files:files,receiver_edits:edits,complete_receiver_inverse:inverse,complete_receipt_plan:sourcePlan};
};
