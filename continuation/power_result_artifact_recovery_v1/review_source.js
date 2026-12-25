return async function reviewFixedPowerArtifactRecovery(IO,H,options){
"use strict";
let checks=0;const checked=[],whole=[];
const need=(v,n)=>{checks++;if(!v)throw Error("Fixed recovery source: "+n);checked.push(n);};
function same(a,b){if(typeof a!==typeof b||Array.isArray(a)!==Array.isArray(b))return false;if(a&&typeof a==="object"){const ka=Object.keys(a),kb=Object.keys(b);return ka.length===kb.length&&ka.every(k=>Object.prototype.hasOwnProperty.call(b,k)&&same(a[k],b[k]));}return a===b;}
function p3(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
async function read(p){need(p&&typeof p.path==="string"&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256),"fixed pin "+p?.path);const raw=await IO.read(p);need(typeof raw==="string"&&same(H.identity(raw),p3(p)),"whole source "+p.path);whole.push(p);return raw;}
function has(raw,text,label){need(raw.includes(text),label);}
function part(raw,start,end){const i=raw.indexOf(start),j=raw.indexOf(end,i+start.length);need(i>=0&&j>i,"complete source region "+start);return raw.slice(i,j);}
const D=JSON.parse(await read(options.design));
need(D.schema==="heptatorch.fixed-power-artifact-evidence-recovery.source-design.v1","source design schema");
const P=await read(D.execution.program),Q=JSON.parse(await read(D.execution.request)),Wraw=await read(D.execution.workflow),W=JSON.parse(Wraw),G=await read(D.post_capture_decoder);
need(same(Q.program,D.execution.program)&&same(Q.target,D.fixed.target)&&same(Q.artifact,D.fixed.artifact)&&same(Q.sources,D.fixed.fixedSources)&&same(Q.transport_limits,D.fixed.limits),"request exact authorities");
need(Q.repository==="TrillionniumFoundation/HeptaTorch"&&Q.schema==="heptatorch.fixed-power-artifact-evidence-recovery.v1.request","single repository/request schema");
need(Q.target.run_id===51796478080&&Q.target.run_attempt===1&&Q.target.job_id===160129559641&&Q.target.head_sha==="925abe07557abfe4e9829b0860a51eafcccce428","original target job");
need(Q.artifact.id===17857324446&&Q.artifact.bytes===5913947156&&Q.artifact.sha256==="471e0528d7715829eb7856915127b456964abaf08c4944b8ec328d777dc97a62","fixed new artifact");
for(const [key,value] of [["TARGET",Q.target],["ARTIFACT",Q.artifact],["FIXED_SOURCES",Q.sources],["LIMITS",Q.transport_limits]]){
 const prefix=key+" = json.loads(",line=P.split("\n").find(x=>x.startsWith(prefix));
 need(!!line,"embedded "+key);need(same(JSON.parse(JSON.parse(line.slice(prefix.length,-1))),value),"program/request "+key);
}
const sources={};for(const [role,p]of Object.entries(Q.sources))sources[role]=JSON.parse(await read(p));
const selection=sources.selection,FI=sources.functional_input,cases=sources.cases;
need(Q.sources.selection.blob_sha==="fc29d059737aca52bbc88d2ad78d37b9ff8a7051","final fc29 selection");
const present=selection.recorded_roles.filter(x=>x.availability!=="MISSING"),missing=selection.recorded_roles.filter(x=>x.availability==="MISSING");
need(selection.recorded_roles.length===415&&new Set(selection.recorded_roles.map(x=>x.role)).size===415&&present.length===403&&missing.length===12&&missing.every(x=>x.identity===null),"403 observed /12 missing among415");
need(selection.extra_outer_process_files.length===3&&new Set([...present.map(x=>x.expected_zip_member),...selection.extra_outer_process_files.map(x=>x.expected_zip_member)]).size===406,"403 plus3 distinct originals");
const initialBytes=present.reduce((n,x)=>n+x.identity.bytes,0)+selection.extra_outer_process_files.reduce((n,x)=>n+x.identity.bytes,0);
need(initialBytes===55900598&&Math.max(...present.map(x=>x.identity.bytes))===15198398,"known original bytes and maximum");
need(selection.archive_layout.expected_upload_roots.length===12&&same(selection.archive_layout.expected_upload_roots,D.selection.expected_upload_roots),"twelve fixed upload roots");
need(same(FI.cases,Q.sources.cases)&&FI.case_count===37&&FI.primary_calls===111&&same(FI.forms,["method","function","operator"])&&cases.cases.length===37,"same original37 by3 population");
const originals={};for(const [key,p]of Object.entries(D.original_full_program_sources))originals[key]=await read(p);
for(const [key,role]of [["S","support"],["N","native"],["F","reference"],["R","runner"]])need(same(FI.programs[role],D.original_full_program_sources[key]),"original fixed program "+role);
for(const p of Object.values(D.existing_acquisition_HTTP_ZIP_sources))await read(p);
await read(D.independent_lossless_JSON_codec);

need(!/\b(?:exec|eval)\s*\(|^import subprocess|^from subprocess|\bPopen\s*\(|\bos\.system\s*\(|\btorch\./m.test(P),"no original execution or subprocess");
has(P,'token = os.environ.pop("GITHUB_TOKEN", "")',"token removed before public context");
const api=part(P,"    def api_response(","    def api_json("),storage=part(P,"    def storage_response(","    def download_once("),download=part(P,"    def download_once(","\ndef bind_metadata(");
has(api,'method == "POST" and path == blob_base',"only blobs POST");
has(api,'blob_base = "/repos/" + REPOSITORY + "/git/blobs"',"fixed write repository");
has(api,'parsed.hostname == "api.github.com"',"exact authenticated API host");
need((P.match(/"Authorization": "Bearer " \+ self\.token/g)||[]).length===1&&!storage.includes("self.token")&&!storage.includes('"Authorization"'),"one API Authorization construction; none in storage");
has(storage,'urllib.request.Request(url, method="GET", headers={',"fresh unauthenticated storage request");
has(P,'urllib.request.ProxyHandler({}), NoRedirect()',"no automatic credential redirect/proxy");
for(const x of [".blob.core.windows.net",".actions.githubusercontent.com",".githubusercontent.com"])has(storage,x,"allowed storage suffix "+x);
for(const x of ["self.download_body_requests == 0","self.download_body_requests == 1",'sha256.hexdigest() == ARTIFACT["sha256"]','self.downloaded_bytes == ARTIFACT["bytes"]',"for _hop in range(4):"])has(download,x,"fixed whole archive "+x);
for(const x of ["exact_successful_target_run_attempt","complete_attempt_specific_job_record","fixed_successful_original_job","fixed_new_Power_artifact_size_digest_and_liveness","new_artifact_original_run_head_repository"])has(P,x,"metadata binding "+x);
const store=part(P,"class RecoveryStore:","\ndef historical_path(");
for(const x of ["unique_ZIP_member_in_exact_upload_roots","ordinary_unencrypted_regular_ZIP_member","ZIP_declared_size_and_unique_header","no_file_is_ZIP_path_ancestor","selected_full_Git_bytes_SHA256_CRC","all_ZIP_members_checked_not_only_selected","exact_complete_original_output_tree_in_new_ZIP"])has(store,x,"complete ZIP "+x);
need(!P.includes(".extractall(")&&!P.includes(".extract("),"no path-substituting extraction");
const restore=part(P,"def restore_original_rosters(","\nclass BlobPublisher:");
for(const [name,role]of [["native","native"],["reference","reference"],["collector","functional"]])has(restore,"store.original_tree("+name+"_prefix, "+role+'["artifacts"], "'+role+'")',"whole original output tree "+role);
for(const [key,text]of [["N",'pins = report["artifacts"]'],["R",'pins = report["artifacts"]'],["F",'report["artifacts"] = S.artifacts(A, custody, output)'],["F",'stem = "observations/%03d-%s"'],["F",'report["actual_power_calls"] += 1']])has(originals[key],text,"actual original field/source "+key+" "+text);
for(const x of ["exact111_before_actual_pairs_recovered","whole_original_case_bodies_and_three_forms","existing111_native_reference_record_pairing_only","original_reference_file_copy_relationships","whole_single_member_gzip_CRC_ISIZE_and_original_Owner_three_identity","all168_previously_visible_Owner_descriptors_preserved","every_original_native_Owner_carrier_restored","original_frame_files_match_captured_transport_sizes_SHA256"])has(restore,x,"complete report expansion "+x);
const ownerKeys='set(item) == {"label", "pointer", "length", "live", "raw", "compressed"}';
has(originals.N,ownerKeys,"original Owner six fields");has(restore,ownerKeys,"same Owner six fields");
has(restore,'decoder.eof and decoder.unused_data == b"" and decoder.unconsumed_tail == b""',"entire gzip without tail/member concatenation");
has(restore,'store.selected_bytes + raw_total <= LIMITS["selected_total_bytes"]',"combined selected plus raw Owner256MiB");
has(restore,'raw_fact = write_new(raw_path, raw)',"original raw Owner physically retained");
const publisher=part(P,"class BlobPublisher:","\ndef no_links(");
for(const x of ["deduplicated_blob_has_all_three_identities","immutable_POST_then_whole_GET_bytes_and_three_identities","whole_UTF8_part_boundary_progress","complete_logical_file_without_omitted_suffix","original_identity=original","encoded_identity=encoded_identity","path_is_manifest_locator_not_created_tree=True"])has(publisher,x,"publication "+x);
has(P,"force_base64=True","raw Owner forced binary encoding");
has(P,'exception_message_and_locals_omitted=True',"safe failure provenance");
has(P,'final_clock = Clock(LIMITS["failure_finalize_seconds"])',"separate finalization clock");
has(P,'failure_publisher = BlobPublisher(network, final_clock)',"failure-only publication");
const run=part(P,"def run_recovery(","\ndef main():");
need(run.indexOf("network.metadata(")<run.indexOf("network.download_once(")&&run.indexOf("network.download_once(")<run.indexOf("RecoveryStore(")&&run.indexOf("store.verify_every_crc()")<run.indexOf("publish_originals("),"whole metadata/archive/ZIP gates before publication");
need(Q.transport_limits.selected_member_bytes===32*1024*1024&&Q.transport_limits.selected_total_bytes===256*1024*1024&&Q.transport_limits.published_unique_bytes===256*1024*1024&&Q.transport_limits.part_bytes===400000&&Q.transport_limits.git_interval_seconds===1.1,"original and encoded transport caps");
Function(G+";return createFixedPowerRecoveryDecoder;")();
for(const x of ["whole encoded three identities","entire original three identities","ordered complete physical Git blob pin","JSON_not_parsed_or_reserialized:true"])has(G,x,"post-capture decoder "+x);

need(same(W.permissions,{actions:"read",contents:"write"})&&Object.keys(W.jobs).join(",")==="recover-power-artifact","only needed permissions and recovery job");
need(same(W.on.push.paths,[D.execution.request.path])&&same(W.on.push.branches,[Q.target.branch])&&Object.keys(W.on.workflow_dispatch).length===0,"fixed request trigger, no variable input");
need(W.concurrency["cancel-in-progress"]===false&&W.concurrency.group.includes("$"+"{{ github.run_id }}"),"separate recovery run group");
const job=W.jobs["recover-power-artifact"],steps=job.steps;
need(job["runs-on"]==="ubuntu-24.04"&&job["timeout-minutes"]===135&&steps.length===3&&same(steps.map(x=>x["timeout-minutes"]),[5,127,1]),"fixed133/135 minute workflow");
const L=Q.transport_limits;
need(L.metadata_seconds+L.download_seconds+L.zip_restore_seconds+L.publication_seconds===7320&&7320<=L.work_seconds&&L.work_seconds+L.failure_finalize_seconds===7560&&7560<127*60,"work/finalization budget inside step");
const sparse=[D.execution.program.path,D.execution.request.path,...Object.values(Q.sources).map(x=>x.path)];
need(steps[0].with["sparse-checkout"]===sparse.map(x=>"/"+x).join("\n")&&new Set(sparse).size===5,"five exact physical checkout paths");
need(steps[0].uses==="actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"&&steps[0].with.ref==="$"+"{{ github.sha }}"&&steps[0].with["persist-credentials"]===false&&steps[0].with["sparse-checkout-cone-mode"]===false,"pinned existing checkout without persistent credential");
need(same(steps[1].env,{GITHUB_TOKEN:"$"+"{{ github.token }}"})&&!steps[0].env&&!steps[2].env,"token only recovery step");
for(const x of ['python3 -I -S -B - "$GITHUB_WORKSPACE"','compile(raw, str(path), "exec", dont_inherit=True, optimize=0)','--request-sha256 "'+D.execution.request.sha256+'"','--output "$output"','>"$driver/consumer.stdout" 2>"$driver/consumer.stderr"'])has(steps[1].run,x,"real shell/preflight "+x);
const line=steps[1].run.split("\n").find(x=>x.startsWith("expected = json.loads("));
need(!!line&&same(JSON.parse(JSON.parse(line.slice("expected = json.loads(".length,-1))),[D.execution.program,D.execution.request]),"whole inline fixed program/request identity table");
need(steps[2].if==="$"+"{{ always() }}"&&!steps[2].run.includes("consumer.stderr"),"always receipt emission without raw stderr");
for(const x of ['assert "GITHUB_TOKEN" not in os.environ',"len(raw) <= 2 << 20","POWER_ARTIFACT_RECOVERY_RECEIPT","else 1)"])has(steps[2].run,x,"bounded receipt "+x);
need(!Wraw.includes("upload-artifact")&&!Wraw.includes("workflow_run")&&!Wraw.includes("gh workflow"),"no added artifact channel or workflow activation");
need(D.validation.CPython_execution===false&&D.validation.artifact_download===false&&D.validation.workflow_activation===false,"execution and download remain pending");
return {schema:"heptatorch.fixed-power-artifact-evidence-recovery.source-review.v1",status:"PASS_FINITE_STATIC_SOURCE_AND_INTERFACE_REVIEW",
checks,whole_sources:whole,whole_source_count:whole.length,whole_source_bytes:whole.reduce((n,p)=>n+p.bytes,0),
execution:D.execution,decoder:D.post_capture_decoder,fixed_artifact:Q.artifact,original_target:Q.target,
selection:{existing_roles:403,missing_roles:12,extra_outer:3,initial_distinct_originals:406,known_original_bytes:initialBytes,known_Owner_raw_bytes:73395840,remaining_full_report_roster_sizes_unknown:true},
contracts:{metadata_then_one_fixed_archive:true,all_ZIP_members_CRC_size:true,original_report_roster_copy_relationships:true,original_encoded_physical_identities_separate:true,API_token_exact_host:true,storage_token_absent:true,Git_blob_only_writes:true,whole_GET_after_each_unique_POST:true},
workflow_budget:{steps:[5,127,1],sum:133,job:135,work_seconds:7500,finalization_seconds:60,receipt_bytes:65536,console_bytes:2097152},
boundaries:{CPython_parser_executed:false,Python_or_native_execution:false,artifact_content_downloaded:false,live_API_metadata_queried:false,actual_runtime_or_full_roster_fit_proven:false,original_Owner_memory_semantics_replayed:false,native_numeric_qualification:false,full_PyTorch_qualification:false},
author_relationship:D.author_relationship,checked_source_conditions:checked};
};