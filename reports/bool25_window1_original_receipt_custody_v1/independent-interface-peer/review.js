function reviewBoolWindow1CustodyInterfaces(input,U){
"use strict";
const checks=[],facts=[];
function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error(label);}
function eq(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ka=Object.keys(a),kb=Object.keys(b);return ka.length===kb.length&&ka.every(k=>Object.prototype.hasOwnProperty.call(b,k)&&eq(a[k],b[k]));}
function pin(raw,expected,label){const fact=U.identity(raw);if(Object.prototype.hasOwnProperty.call(expected,"blob")){need(eq(Object.keys(expected).sort(),["blob","bytes","sha256"])&&/^[0-9a-f]{40}$/.test(expected.blob),label+" exact locator shape");need(eq(fact,{bytes:expected.bytes,sha256:expected.sha256}),label+" entire bytes/SHA");}else need(eq(fact,expected),label+" entire bytes/SHA");}
function occurrences(raw,part){const out=[];let at=0;while((at=raw.indexOf(part,at))>=0){out.push(at);at+=part.length;}return out;}
function has(raw,part,label){need(raw.includes(part),label);}
const p=JSON.parse(input.core_raw),wf=JSON.parse(input.workflow_raw),lock=JSON.parse(input.lock_raw);
pin(input.core_raw,{bytes:858363,sha256:"1cd973a2fc86732907299b2f2ea1187d958ba6f735a67514788e79d1a10e11fd"},"frozen whole core");
pin(input.workflow_raw,{bytes:8399,sha256:"90b08481f4aff9d2890fdc27a7744fc3e9e807177e2a3161d080cb45f268a872"},"frozen final workflow");
pin(input.lock_raw,{bytes:2419,sha256:"7ed4391a609607391f2b266d4e16db221bc9ec8e50487c510ff10418de3373fe"},"frozen final lock");
const c=JSON.parse(p.complete_contract),body=JSON.parse(p.complete_original_writer_contract),
basis=JSON.parse(p.complete_original_failed_inventory),diagnostic=JSON.parse(p.complete_original_failed_diagnostic),
oldWF=JSON.parse(p.complete_original_writer_workflow),official=Object.fromEntries(Object.entries(p.complete_official).map(([k,v])=>[k,JSON.parse(v)])),
ns="tools/bool25_window1_original_receipt_custody_v1",capture=p.complete_capture,meta=p.complete_receipt_metadata;
need(p.schema==="heptatorch.bool25-window1.original-receipt-custody-core-source.v1","fixed full core schema");
pin(capture,p.capture_identity,"complete capture source");
pin(meta,p.receipt_metadata_identity,"complete receipt-metadata source");
pin(p.complete_contract,p.contract_identity,"complete contract source");
need(c.namespace===ns&&c.schema==="heptatorch.bool25-window1-original-receipt-custody.contract.v1","independent namespace and contract");
const whole={
"capture.py":capture,"receipt_metadata.py":meta,"contract.json":p.complete_contract,
"original-run.json":p.complete_official.run,"original-jobs.json":p.complete_official.jobs,
"original-artifacts.json":p.complete_official.artifacts,"original-dedicated-log-failure.json":p.complete_official["dedicated-failure"],
"original-body-receive.py":p.complete_original_writer,"original-body-contract.json":p.complete_original_writer_contract,
"original-body-workflow.json":p.complete_original_writer_workflow,
"original-failed-export-inventory.json":p.complete_original_failed_inventory,
"original-transport-bound-diagnostic.json":p.complete_original_failed_diagnostic,
"original_zip_receiver.py":p.complete_original_ZIP_reader,"original_download.py":p.complete_original_downloader
};
need(Object.keys(whole).length===14&&Object.keys(lock.files).length===16,"fourteen entire payload sources and sixteen lock records");
for(const[name,raw]of Object.entries(whole))pin(raw,lock.files[name],"whole locked "+name);
need(eq(lock.files["original-body-source-lock.json"],c.original_source_lock),"original body source lock remains exact declared pin");
const pinsLine=wf.jobs.custody.steps[1].run.split("\n").find(s=>s.startsWith("pins = "));
need(!!pinsLine,"one complete workflow input literal");
const pins=JSON.parse(pinsLine.slice(7));
need(Object.keys(pins).length===17,"all seventeen workflow source pins");
for(const[name,id]of Object.entries(lock.files))need(eq(pins[ns+"/"+name],id),"whole lock/workflow declaration "+name);
need(eq(pins[ns+"/source-lock.json"],U.identity(input.lock_raw)),"full lock is pinned by workflow");
let prefix=p.complete_parent_capture.slice(0,p.complete_parent_capture.indexOf("\ndef metadata("));
const oldPrefix=prefix,history=[];
need(p.capture_prefix_edits.length===9,"nine exact inherited capture-prefix edits");
for(const [i,e]of p.capture_prefix_edits.entries()){
const at=occurrences(prefix,e.before);need(at.length===e.count&&eq(at,e.offsets),"capture exact edit offsets "+i);
const before=prefix;prefix=prefix.split(e.before).join(e.after);history.push({before,after:prefix,e});
}
need(prefix===capture.slice(0,capture.indexOf("\ndef fixed_official(")),"full inherited capture prefix derived exactly");
let back=prefix;
for(const {before,e}of history.slice().reverse()){back=back.split(e.after).join(e.before);need(back===before,"complete inherited capture edit inverse "+e.offsets[0]);}
need(back===oldPrefix,"whole capture prefix inverse restored");
const d=p.metadata_derivation;
need(d.names.length===14&&d.edits.length===26,"fourteen complete inherited metadata definitions and twenty-six edits");
let unchanged=0;
for(const name of d.names){
const old=d.original[name],cur=d.current[name];need(p.complete_parent_metadata_source.includes(old),"whole original metadata definition "+name);
need(meta.includes(cur),"whole current metadata definition "+name);
let value=old;const steps=[];
for(const e of d.edits.filter(e=>e.name===name)){
const at=occurrences(value,e.before);need(at.length===e.count&&eq(at,e.offsets),"metadata exact edit coordinates "+name+"@"+e.offsets[0]);
const before=value;value=value.split(e.before).join(e.after);steps.push({before,e});
}
need(value===cur,"complete metadata forward "+name);
for(const {before,e}of steps.reverse()){value=value.split(e.after).join(e.before);need(value===before,"complete metadata inverse "+name+"@"+e.offsets[0]);}
need(value===old,"whole original metadata restored "+name);if(old===cur)unchanged++;
}
need(unchanged===12,"twelve original metadata functions/classes unchanged");
need(p.metadata_new_code.header+d.names.map(n=>d.current[n]).join("")+p.metadata_new_code.suffix===meta,"entire metadata source assembled without omission");
pin(p.complete_parent_capture,{bytes:c.source_derivation.capture_parent.bytes,sha256:c.source_derivation.capture_parent.sha256},"whole inherited capture source");
pin(p.complete_parent_metadata_source,{bytes:c.source_derivation.metadata_parent.bytes,sha256:c.source_derivation.metadata_parent.sha256},"whole inherited metadata source");
need(c.receipt_run===50469059923&&c.receipt_attempt===1&&c.receipt_head==="36d210adf67441623f4514cfc8145156dd431588","fixed original receipt run tuple");
need(official.run.id===c.receipt_run&&official.run.head_sha===c.receipt_head&&official.run.status==="completed"&&official.run.conclusion==="success"&&official.run.run_attempt===1,"full frozen successful receiving run");
need(official.jobs.total_count===2&&official.jobs.jobs.length===2&&official.artifacts.total_count===2&&official.artifacts.artifacts.length===2,"full original two-job/two-artifact metadata remains included");
const win=c.windows[0],job=official.jobs.jobs.find(x=>x.id===155725689462),artifact=official.artifacts.artifacts.find(x=>x.id===17305098098);
need(c.windows.length===1&&win.index===1&&win.job_id===job.id&&win.artifact_id===artifact.id,"one exact window1 target");
need(eq(job,win.complete_fixed_job)&&eq(artifact,win.complete_fixed_artifact),"complete fixed original job and artifact records");
need(eq(job.steps.map(x=>x.number),[1,2,3,4,5,6,7,14,15])&&job.steps.every(s=>s.status==="completed"&&s.conclusion==="success"),"all original noncontiguous nine successful steps");
need(win.zip.bytes===30646374&&win.zip.sha256==="addb41bf7436e7b1703a98ca39d9fb57df95ca025a75db71f578e7cfd9b361b0","entire window1 ZIP pin");
need(artifact.size_in_bytes===win.zip.bytes&&artifact.digest==="sha256:"+win.zip.sha256,"whole official artifact size/digest binding");
need(eq(win.original_selection,{index:1,start:188,end:206}),"original full-file ordinal188 through205 window");
need(eq(c.original_body_limits,body.limits),"all original application/export limits unchanged");
need(eq(c.original_failed_global_inventory,U.identity(p.complete_original_failed_inventory))&&eq(c.original_failed_global_diagnostic,U.identity(p.complete_original_failed_diagnostic)),"whole original global failure inputs");
need(basis.file_count===206&&basis.files.length===206&&basis.selected_original_members.length===187,"complete206 files and187 original selections");
const names=basis.files.map(r=>r.path);
need(new Set(names).size===206&&eq(names.slice(0,19),c.expected_original_metadata),"all original19 metadata paths in exact order");
need(eq(names.slice(19),basis.selected_original_members.map(n=>"selected/"+n)),"all187 original full selected paths");
need(eq(c.metadata_member_paths,[...c.expected_original_metadata,"export-inventory.json","result.json","workflow-context.json"]),"all and only22 complete metadata paths");
need(c.metadata_member_paths.length===22&&new Set(c.metadata_member_paths).size===22,"metadata exact population no duplicates");
need(win.expected_receipt_members===209&&win.expected_all_original_files===206&&win.expected_export_files===18,"209 wholeZIP members versus18 emitted files");
for(let i=0;i<206;i++){
need(basis.files[i].ordinal===i,"original global ordinal "+i);
need(typeof basis.files[i].identity.bytes==="number"&&typeof basis.files[i].identity.sha256==="string","whole original measured identity "+i);
}
need(diagnostic.total_encoded_characters===41244248&&diagnostic.total_encoded_characters>33554432&&eq(diagnostic.failed_bounds,["encoded_characters"]),"original actual global encoded bound failure preserved");
need(diagnostic.original_acceptance_changed===false&&diagnostic.original_report_payload_emitted===false,"no old failure upgraded");
need(eq(c.fixed_receipt_member_exceptions_manifest,body.manifest)&&eq(c.fixed_receipt_member_exceptions,{["selected/"+body.exact_original_member_size_exception.path]:body.exact_original_member_size_exception.identity}),"one exact manifest/path/whole-identity size exception");
need(c.limits.maximum_receipt_member_bytes===67108864&&c.limits.maximum_combined_expanded_bytes===402653184,"unchanged64MiB member and384MiB total ZIP limits");
has(meta,'all187_original_bodies_checked_inside_ZIP=True,original187_body_bytes_exported=False',"whole187 body verification without duplicate body export");
has(meta,'selected==contract["expected_original_metadata"]+["export-inventory.json","result.json","workflow-context.json"]',"actual metadata selection tied to all22 names");
has(meta,'D.download(dict(repository=contract["repository"],artifact_id=window["artifact_id"],zip=window["zip"]),token,zipped)',"real original full download API");
has(p.complete_original_downloader,"def download(contract, token, destination):","original downloader exact API");
has(p.complete_original_downloader,'need(actual == contract["zip"], "all original ZIP bytes and fixed complete SHA-256 through EOF")',"original whole download identity/EOF");
has(meta,'rows,geometry=Z.zip_directory(raw,allnames,ceiling)',"complete original central/local directory interface");
has(meta,'full=Z.whole_zip(raw,allnames,known,ceiling,cache/"ZIP")',"complete original whole ZIP readback interface");
has(p.complete_original_ZIP_reader,"def whole_zip(raw, expected_names, known_pins, maximum, output=None):","original whole ZIP arity");
has(meta,'full["member_count"]==209 and set(full["complete_members"])==set(allnames)',"every actual member verified");
has(meta,'all(receipt_member_within_limit(contract,n,r["identity"]) for n,r in full["complete_members"].items())',"all actual whole uncompressed identities satisfy exact exception");
has(meta,'need(stable(zipped,window["zip"])==(raw,physical)',"original ZIP whole stable after209 verification and22 metadata copies");
has(meta,'inventory["complete_original_order"]==names',"actual inventory retains complete206 original path array");
has(meta,'inventory["selected_original_members"]==basis["selected_original_members"]',"actual selected_original_members remains complete187 array");
has(meta,'[r["path"] for r in files]==names[188:206]',"actual last18 file ordering");
has(meta,"for ordinal,row in enumerate(files,start=188):","actual source ordinals preserved rather than rebased");
has(meta,'original_selected={r["path"]:r["identity"] for r in basis["files"] if r["path"].startswith("selected/")}','all187 whole source pins retained');
has(meta,'set(saved)==set(basis["selected_original_members"])',"whole187 original saved-file map");
has(meta,'set(inputs)==set(contract["complete_original_locked_inputs"])',"exact15 original receiving source census");
has(meta,'inputs[name]["identity"]==pin',"every complete original source identity checked");
has(meta,'context["official_context"]==expected_context',"exact full original workflow context");
need(c.original_workflow_job_key===Object.keys(oldWF.jobs)[0],"exact original workflow job key");
const oldContext=oldWF.jobs[c.original_workflow_job_key].steps.find(s=>(s.run||"").includes("workflow-context.json"));
need(!!oldContext&&oldContext.if==="always()","original metadata context came from always writer step");
for(const k of ["GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_REF","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_WORKFLOW_REF"]){
has(oldContext.run,k,"original workflow writes "+k);has(meta,k,"new metadata reader binds "+k);}
need(eq(c.transport_limits,{raw_part_bytes:675000,maximum_base64_part_characters:900000,maximum_payload_parts_per_partition:32,maximum_partition_text_bytes:33554432,maximum_index_bytes:900000}),"exact separate transport limits");
need(eq(c.transport_profiles.log,{maximum_original_log_bytes:33554432,maximum_all_transfer_raw_bytes:35651584,maximum_transport_partitions:2,expected_complete_files:9}),"bounded whole log profile");
need(eq(c.transport_profiles.metadata,{maximum_original_metadata_bytes:67108864,maximum_all_transfer_raw_bytes:69206016,maximum_transport_partitions:4,expected_complete_files:32}),"bounded complete metadata profile");
need(32*900000+2*900000<=33554432,"maximum payload batch plus own and final bounded indexes fits32MiB");
need(22+3+1+3+3===c.transport_profiles.metadata.expected_complete_files,"metadata22 plus3 proofs plus source plus6 official =32");
need(1+1+1+3+3===c.transport_profiles.log.expected_complete_files,"whole log/download/source plus6 official =9");
for(const[part,label]of [
['MAX_LOG, PART = 33554432, 675000',"unchanged whole32MiB log and explicit part size"],
['response.read(1)==b""',"bounded API complete EOF"],
['need(total<=MAX_LOG',"whole log streaming bound"],
['raw.decode("utf-8",errors="strict").encode("utf-8")==raw',"whole original log UTF8 unchanged"],
['range(0,max(1,len(raw)),PART)',"empty whole file retains one part"],
['recovered==raw',"entire immutable blob readback bytes"],
['identity(recovered)==pin and git_blob(recovered)==sha',"whole blob SHA256 and Git SHA1"],
['state["raw_bytes"]<=profile["maximum_all_transfer_raw_bytes"]',"all raw payload bytes counted"],
['all(a["byte_end"]==b["byte_start"] for a,b in zip(record["parts"],record["parts"][1:]))',"gap-free complete byte intervals"],
['read_file(item["path"],record["identity"])==(raw,fact)',"whole source physical recheck after remote readback"],
['total=entry["encoded_payload_bytes"]+len(index_raw)+(len(raw) if ordinal==len(partitions)-1 else 0)',"own index and final collection fully counted"],
['need(total<=MAX_TRANSPORT_TEXT',"each complete transport32MiB bound"],
['need(before==after',"whole before/after official equality"],
['source_finish(contract,source_rows,extra)',"all complete source bytes and physical states rechecked"],
['result["complete_verified_payload_receipts"]=state["payloads"]',"failure keeps all complete remote payload receipts"],
['result["complete_partial_file_records"]=state["files"]',"failure keeps all partial file evidence"],
['raise SystemExit(1)',"failure returns nonzero"],
['(method=="POST" and path=="/git/blobs")',"only immutable blob writes"],
['/attempts/1/jobs?per_page=100',"exact original attempt jobs endpoint"],
['authorization_forwarded=False,partial_range_requested=False,whole_log_received=True',"no forwarded credential or partial log"],
['partitions_combined_are_not_claimed_to_fit_one32MiB=True',"independent partition scope explicit"],
['refs_trees_commits_written=False',"no ref/tree/commit writes"]
])has(capture,part,label);
need(!capture.includes('"/git/refs')&&!capture.includes('"/git/trees')&&!capture.includes('"/git/commits'),"no mutable Git API endpoint");
need(!meta.includes(".receiver_controls(")&&!capture.includes(".receiver_controls("),"original generic controls not repeated");
need(c.qualification==="HOLD_SOURCE_PREPARATION_ONLY"&&c.source_only===true&&c.Python_executed===false&&c.original_job_log_received===false&&c.original_window1_metadata_received===false,"source-only qualification remains pending");
need(eq(wf.permissions,{actions:"read",contents:"write"})&&wf.concurrency["cancel-in-progress"]===false,"only needed capabilities; no in-progress cancellation");
const jobWF=wf.jobs.custody,steps=jobWF.steps;
need(Object.keys(wf.jobs).length===1&&jobWF["runs-on"]==="ubuntu-24.04"&&jobWF["timeout-minutes"]===30&&!jobWF.env,"fixed one job and no job-level runner or token env");
need(steps.length===6,"exact six final workflow steps");
need(steps[0].uses==="actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"&&steps[0].with["persist-credentials"]===false,"fixed credential-free checkout");
need(steps[1].id==="source"&&steps[1].run.includes("compile(raw,str(path),\"exec\",dont_inherit=True,optimize=0)"),"compile-only complete source gate first");
need(steps[2].id==="log"&&steps[3].id==="metadata"&&steps[3].if==="always() && steps.source.outcome == 'success'","metadata independent of log failure once full source passes");
const expr=s=>"$"+"{{ "+s+" }}";
for(const[i,kind]of [[2,"log"],[3,"metadata"]]){
const s=steps[i];
need(s.env.GH_TOKEN===expr("github.token")&&s.env.CAPTURE_ROOT===expr("runner.temp")+"/bool25-window1-original-receipt/"+kind,"step-local token and disjoint "+kind+" output");
need(s.run.endsWith(' --output "$CAPTURE_ROOT" --kind '+kind+"\n"),"exact "+kind+" fixed CLI");
need(s.run.includes("--source-lock-sha256 "+U.identity(input.lock_raw).sha256),"whole final lock fixed in "+kind+" CLI");
need((s.run.match(/--[a-z][a-z0-9-]*/g)||[]).join(",")==="--source-lock-sha256,--output,--kind","only three fixed "+kind+" CLI options");
}
need(steps.filter(s=>s.env&&"GH_TOKEN"in s.env).length===2,"credential scoped to two read/immutable-write steps");
need(steps[4].id==="evidence"&&steps[4].if==="always()"&&steps[4].uses==="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02","always full success/failure artifact");
need(steps[4].with.path===expr("runner.temp")+"/bool25-window1-original-receipt/"&&steps[4].with["include-hidden-files"]===true&&steps[4].with["if-no-files-found"]==="error","both complete outputs retained");
has(capture,'"bool25-window1-fixed-receipt-metadata-cache"',"separate cache outside upload root");
has(capture,"not cache.is_relative_to(output)","cache outside mode output");
need(steps[5].if==="always() && steps.evidence.outputs.artifact-id != ''"&&steps[5].env.CAPTURE_ARTIFACT_DIGEST===expr("steps.evidence.outputs.artifact-digest"),"whole artifact identity even after acquisition failure");
return {schema:"heptatorch.bool25-window1-original-receipt-custody.interface-peer.v1",status:"PASS_FINITE_SOURCE_INTERFACES_ACTUAL_ACQUISITION_PENDING",checks:checks.length,complete_checks:checks,complete_input_identities:{core:U.identity(input.core_raw),workflow:U.identity(input.workflow_raw),lock:U.identity(input.lock_raw)},complete_capture_identity:U.identity(capture),complete_receipt_metadata_identity:U.identity(meta),complete_contract_identity:U.identity(p.complete_contract),fixed_original_receipt:{run:c.receipt_run,head:c.receipt_head,attempt:c.receipt_attempt,job:job.id,artifact:artifact.id,zip:win.zip,full_original_job:job,full_original_artifact:artifact},scope:{whole_payload_sources_directly_bound:14,source_lock_declared_files:16,workflow_pins:17,metadata_complete_files:22,whole_original_ZIP_members:209,original_bodies_verified_but_not_duplicate_exported:187,original_window_ordinals:[188,206],new_transfer_file_counts:{log:9,metadata:32},original_global_encoded_failure_preserved:41244248,full_original_inventory_paths:names,workflow_steps:6,capture_prefix_edits:9,metadata_edits:26,metadata_definitions_unchanged:12},limitations:{actual_Python_executed:false,actual_original_log_received:false,actual_window1_ZIP_received:false,actual_metadata_files_received:false,archived_code_executed:false,native_or_Torch_executed:false,full_original_application_qualification:false,README_and_original_body_source_lock_fulltexts_not_in_this_limited_input:true,those_two_declared_pins_crosschecked_in_complete_lock_and_workflow:true,old_generic_controls_rerun:false},production_files_changed:false,findings:"No confirmed production interface blocker in these frozen sources. Actual full log/ZIP/metadata acquisition and application semantics remain separate."};
}