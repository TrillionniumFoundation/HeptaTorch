(function createInstalledGzipEvidenceReview(H) {
"use strict";
return function review(data) {
 const tally={}; let section="inputs";
 function need(ok,message){tally[section]=(tally[section]||0)+1;if(!ok)throw Error("installed-gzip-readback: "+message);}
 function equal(a,b){
  if(a===b)return true;
  if(a===null||b===null||typeof a!==typeof b)return false;
  if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>equal(x,b[i]));
  if(typeof a==="object"){const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return equal(ak,bk)&&ak.every(k=>equal(a[k],b[k]));}
  return false;
 }
 function same(a,b,message){need(equal(a,b),message);}
 function identity(a,b,message){need(a&&b&&["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]),message);}
 function pair(a,b,message){need(a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256,message);}
 function pinOnly(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
 function noError(x,message){need(!("error" in x)||x.error===null,message+" no error");need(!("retention_error" in x)||x.retention_error===null,message+" no retention error");}
 const input=data.input,raws=data.raws,read=pin=>{need(typeof raws[pin.path]==="string","whole input "+pin.path);identity(H.identity(raws[pin.path]),pin,"whole source/input "+pin.path);return raws[pin.path];};
 const strict=Function(read(input.strict_json)+";return createStoppedDiagnosticSourceDecoder")()(H);
 const parse=(raw)=>strict.parseBody(raw);
 const capture=parse(read(input.capture)).value,transport=parse(read(input.transport)).value;
 const W=parse(read(input.workflow_input)).value,oldW=parse(read(input.original_workflow_input)).value;
 const I=parse(read(input.profile_input)).value;
 const sourceFacts=input.sources.map(pin=>(read(pin),pin));
 const manifest=parse(read(input.terminal_manifest)).value;
 let offset=0;const joined=capture.terminal.parts.map((row,i)=>{
  need(row.ordinal===i&&row.byte_offset===offset,"terminal complete contiguous part "+i);
  const raw=read(row.pin);offset+=H.identity(raw).bytes;return raw;
 }).join("");
 same(joined,data.terminal,"exact supplied complete terminal");
 identity(H.identity(joined),capture.terminal.identity,"whole joined terminal three identities");
 identity(capture.terminal.manifest,input.terminal_manifest,"capture manifest identity");
 same(manifest.parts,capture.terminal.parts,"whole terminal manifest part list");
 identity(manifest.whole_identity,capture.terminal.identity,"whole manifest identity");
 need(manifest.whole_forward_join_verified===true&&manifest.partial_body_not_substituted===true,"whole manifest explicit join contract");
 need(offset===2181311&&capture.terminal.parts.length===6,"actual six complete terminal parts");
 same([capture.run,capture.job,capture.head,capture.original_job_conclusion,capture.original_run_conclusion],
 [51764083101,160025792379,"ce5f8ef1269ecc3fbf828265dd2b190729c398c2","success","success"],"exact captured actual success");
 need(capture.log_GET_count===1&&capture.maximum_log_GETs===1,"one original captured retrieval; this reviewer makes none");
 same(capture.original_failure_steps,[],"no failed actual step in captured metadata");
 need(capture.workflow_path===".github/workflows/hia-installed-profile-isolated-reader-gzip.yml"&&capture.job_name==="installed-profile-isolated","exact isolated gzip workflow and job");
 section="wire";
 const decoded=data.decoded,all=[...decoded.rows,...decoded.binary],byRole=new Map(),values={},unsafe={};
 const gzipReader=Function("return "+read(input.gzip_reader))()(H);
 read(input.console_decoder);
 for(const row of all){
  need(!byRole.has(row.role),"unique complete role "+row.role);byRole.set(row.role,row);
  const bytes=row.raw===undefined?gzipReader.decodeBase64(row.base64):H.utf8(row.raw);
  identity(H.identity(bytes),row.identity,"whole original decoded role "+row.role);
  identity(row.identity,row.declared_identity,"original header identity "+row.role);
  if(row.wire_encoding==="gzip")need(row.compression_level===9&&row.gzip_mtime===0&&row.encoded_identity.bytes<=(2<<20),"separate bounded gzip identity "+row.role);
  if(row.raw!==undefined){
   if(row.raw.length===0){values[row.role]="";unsafe[row.role]=[];continue;}
   if(row.role.endsWith(".jsonl")||row.role==="recovery-parent-runner.stdout"||row.role==="recovery-driver-runner.stdout"){
    const lines=row.raw.trimEnd().split("\n");values[row.role]={complete_jsonl:lines.map(line=>parse(line))};unsafe[row.role]=values[row.role].complete_jsonl.flatMap(x=>x.unsafe_integer_lexemes);
   }else{const p=parse(row.raw);values[row.role]=p.value;unsafe[row.role]=p.unsafe_integer_lexemes;}
  }
 }
 function row(role){need(byRole.has(role),"complete original role available "+role);return byRole.get(role);}
 function value(role){need(Object.prototype.hasOwnProperty.call(values,role),"complete parsed role "+role);return values[role];}
 const wireLines=joined.split("\n").map(line=>line.replace(/\x1b\[[0-9;]*m/g,"").replace(/^\ufeff?\d{4}-\d\d-\d\dT\S+Z /,"")).filter(line=>line.startsWith("OWNED_LEAF-"));
 const wire=wireLines.map(line=>{const at=line.indexOf(" ");need(at>0,"complete wire kind");const parsed=parse(line.slice(at+1));return{kind:line.slice(11,at),...parsed};});
 const counts={};for(const f of wire)counts[f.kind]=(counts[f.kind]||0)+1;
 const packetBytes=H.identity(wireLines.join("\n")+"\n").bytes;
 same(counts,{COMPLETE:124,PART:180,MISSING:51,INDEX_ONLY:13},"all existing frame populations");
 need(packetBytes===2089860&&packetBytes<=W.console_bytes&&W.console_bytes===2097152,"exact shared 2MiB actual packet");
 same([decoded.rows.length,decoded.binary.length,decoded.indexes.length,decoded.missing.length],[117,7,13,51],"all actual complete/index/missing roles");
 const indexes=wire.filter(x=>x.kind==="INDEX_ONLY").map(x=>x.value),missing=wire.filter(x=>x.kind==="MISSING").map(x=>x.value);
 need(new Set([...all,...indexes,...missing].map(x=>x.role)).size===188,"one disposition for each original188 logical role");
 need(W.emission_roles.length===188&&W.required_complete_reader_roles.length===49,"original188 roles and49 complete-required roles");
 same(W.required_complete_reader_roles,oldW.required_complete_reader_roles,"all49 original required role names and order unchanged");
 for(const role of W.required_complete_reader_roles)row(role);
 need(all.filter(x=>x.wire_encoding==="gzip").length===71,"71 explicit whole-file gzip records");
 same(transport.console_bytes,packetBytes,"root transport packet cross-check");
 same(transport.required_count,49,"root transport required count");
 need(transport.status==="ACTUAL49_REQUIRED_WHOLE_ROLES_DECODED_WITHIN_ORIGINAL_CONSOLE","root transport status");
 same([transport.whole_utf8,transport.whole_binary],[117,7],"root transport complete-kind counts");
 for(const r of transport.required){
  const actual=row(r.role);identity(actual.identity,r.identity,"root transport whole role cross-check "+r.role);
 }
 section="common";
 identity(H.identity(data.common.raw),input.common_original,"whole expanded current common original");
 identity(data.common.identity,input.common_original,"fixed decoder expanded identity");
 identity(data.common.compressed_identity,row("common-profile-readback-gzip").identity,"compressed file original identity");
 need(data.common.five_complete_identities_bound===true,"fixed alias consumer validated all five bodies");
 const commonParsed=parse(data.common.raw),C=commonParsed.value,alias=value("common-readback-alias");
 same(data.common.complete_alias,alias,"complete alias body");
 need(alias.members.length===5&&alias.complete_originals_and_copies_preserved&&alias.original_json_rewritten===false&&alias.qualification_transferred===false,"original physical copies preserved, no qualification promotion");
 identity(alias.common_uncompressed_identity,input.common_original,"alias original identity");
 identity(alias.complete_install_readback,input.common_original,"initial installed readback same original");
 const profile="operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1";
 need(C.profile===profile&&C.status==="PASS_COMPLETE_STOPPED_OPERATOR_PROFILE_BUILD_ONLY"&&C.schema==="heptatorch.integrated-operator-profile.readback.v1","complete fixed profile readback");
 same(C.runtime_counts,{blocks:43460,functions:4230,instructions:199786},"actual4230 profile census");
 need(C.units===53&&C.external_calls===22463,"actual53-module profile and22463 relocation domain");
 identity(C.source_runtime,I.after_runtime,"source runtime fixed input identity");
 identity(C.source_runtime,{blob_sha:"86c827b0aca6be4d5d16339d5561e58e693a7b3c",bytes:14699158,sha256:"a6db68ebca65cdb42885885a1c56202950eebe3ef5c8f215fd11990d36dc6c12"},"actual old86 source remains separate from4396");
 const binary={blob_sha:"ff71fd4839257ec9ab1445b3351c47aa10045fa2",bytes:16236544,sha256:"108730aa4f4e899e5c0f3c610976f0e44ed6d0e217c634da9b77120c765bad15"};
 identity(C.binary,binary,"recorded original executable identity");
 const profileReport=C.full_report.value,source=profileReport.source.value;
 need(profileReport.status==="PASS_COMPLETE_OPERATOR_PROFILE_TWO_COLD_BUILD_ONLY"&&profileReport.profile===profile,"reported successful two-cold producer domain");
 identity(profileReport.input,W.inputs.build,"producer fixed input identity");
 need(profileReport.input.path===C.repository+"/"+W.inputs.build.path,"producer exact input absolute path");
 same(C.qualification,profileReport.qualification,"full readback preserves qualification");
 need(C.qualification.actual_Torch===false&&C.qualification.native_numeric_qualification===false&&C.qualification.full_PyTorch_qualification===false,"no wholeTorch or unrelated native promotion");
 same(source.runtime,C.source_runtime,"source report original runtime");
 same(source.all14_limits,I.limits,"original complete14 limits retained");
 need(Object.keys(I.limits).length===14&&Object.keys(source.after_source71).length===71&&Object.keys(source.unit_records).length===53,"complete old source descriptor domain");
 same(Object.keys(C.complete_client14).sort(),Object.keys(I.client14).sort(),"all14 client names");
 for(const name of Object.keys(I.client14)){
  identity(C.complete_client14[name],I.client14[name],"actual client identity "+name);
  identity(source.complete_client14[name],I.client14[name],"source client identity "+name);
 }
 need(profileReport.cold_builds.length===2,"two actual cold report entries");
 for(const cold of profileReport.cold_builds){
  const b=cold.complete_build;
  need(["cold-a","cold-b"].includes(cold.label),"original cold label");
  same(b.limits,I.limits,"cold full14 limits "+cold.label);
  need(Object.keys(b.products).length===57&&b.unchanged_object_count===44&&b.all54_started_exit_zero_full_streams&&b.all57_whole_products_read&&b.all_unchanged_objects_exact&&b.all_current_source_external_relocations_exact,"recorded original cold gates "+cold.label);
  identity(b.products.heptatorch,binary,"cold executable identity "+cold.label);
  identity(profileReport.observed_images[cold.label],binary,"cold image observation "+cold.label);
 }
 const productsA=profileReport.cold_builds[0].complete_build.products,productsB=profileReport.cold_builds[1].complete_build.products;
 same(Object.keys(productsA).sort(),Object.keys(productsB).sort(),"both57 product key sets");
 for(const name of Object.keys(productsA))identity(productsA[name],productsB[name],"recorded complete product equality "+name);
 const installation=value("installation");
 same(installation.profile,profile,"installation exact requested profile");
 same(installation.repository,C.repository,"installation actual repository");
 same(installation.profile_root,C.profile_root,"installation actual build profile");
 same(installation.reader,W.programs.build,"installed complete producer identity");
 same(installation.input,W.inputs.build,"installed complete input identity");
 identity(installation.complete_install_readback,input.common_original,"installed readback full raw identity");
 identity(installation.programs["_isolated_reader.py"],W.programs.isolated_reader,"installed child helper");
 identity(installation.programs["_supervisor.py"],W.programs.supervisor,"original installed supervisor");

 section="supervision";
 const stopFacts=[],seconds={
  "stage-python-source-runner.json":300,"stage-build-runner.json":4200,
  "stage-read-runner.json":600,"stage-install-runner.json":600,"stage-functional-runner.json":600,
  "cold-a-runner.json":330,"cold-b-runner.json":330,"recovery-parent-runner.json":2040,
  "source-parent-runner.json":600,"recovery-driver-runner.json":900,
  "recovery-recovered-restore-process-runner.json":600,"parent-supervisor-json":6600};
 for(const phase of ["install","functional"])for(let i=0;i<(phase==="install"?3:2);i++)seconds[phase+"-reader-"+String(i).padStart(3,"0")+"-supervisor-runner.json"]=600;
 function streamRole(role,name){return role==="parent-supervisor-json"?"parent-supervisor-"+name:role.replace(/runner\.json$/,"runner."+name);}
 for(const [role,cap]of Object.entries(seconds)){
  const r=value(role);
  need(r.started===true&&Number.isSafeInteger(r.pid)&&r.pid>0&&r.exit_code===0,"actual successful process "+role);
  need(r.stdout_EOF===true&&r.stderr_EOF===true&&r.forced_cleanup===false&&r.stderr_mirrored===false&&!r.timed_out&&!r.execution_error,"original normal EOF and no forced cleanup "+role);
  same(r.cleanup_errors,[],"empty cleanup errors "+role);same(r.terminated_process_groups,[],"no cleanup signal group "+role);
  same(r.running_descendants_after_cleanup,[],"no running descendant reported "+role);
  need(r.termination_method==="exact-PID-starttime-and-pidfd-signals"&&r.timeout_seconds===cap,"exact original supervision and cap "+role);
  need(Array.isArray(r.tracked_processes)&&new Set(r.tracked_processes.map(x=>x.pid)).size===r.tracked_processes.length
   &&r.tracked_processes.some(x=>x.pid===r.pid&&Number.isSafeInteger(x.start_ticks)),"tracked root incarnation "+role);
  for(const stream of ["stdout","stderr"]){
   const rr=row(streamRole(role,stream));
   pair(rr.identity,{bytes:r[stream+"_bytes"],sha256:r[stream+"_sha256"]},"whole original process stream "+role+" "+stream);
  }
  need(r.stderr_bytes===0,"all observed successful supervisor stderr empty "+role);
  if(role.startsWith("stage-"))same(row(role.replace("runner.json","supervisor-mirror.stdout")).raw,row(streamRole(role,"stdout")).raw,"complete phase stdout mirror "+role);
  stopFacts.push({role,receipt:row(role).identity,pid:r.pid,timeout_seconds:r.timeout_seconds,
   elapsed_seconds:r.elapsed_seconds,tracked_incarnations:r.tracked_processes.length,
   stdout:row(streamRole(role,"stdout")).identity,stderr:row(streamRole(role,"stderr")).identity,
   stopped_and_EOF_recorded:true,live_process_table_requeried_by_this_reader:false});
 }
 function stopBinding(proof,role,label){
  need(proof.all_exact_incarnations_stopped===true,label+" recorded exact stop");
  identity(proof.receipt,row(role).identity,label+" whole receipt");
  same(proof.value,value(role),label+" full receipt value");
  for(const stream of ["stdout","stderr"])identity(proof.complete_streams[stream],row(streamRole(role,stream)).identity,label+" whole "+stream);
 }
 const parent=value("parent-supervision-report"),job=value("current-job-json"),workflow=parent.complete_workflow_report.value;
 need(parent.status==="PASS_COMPLETE_STOPPED_ORDINARY_SITE_PROFILE_WORKFLOW"&&parent.seconds===6600,"actual outer parent success and original6600");
 stopBinding(parent.complete_stop,"parent-supervisor-json","parent");
 identity(parent.complete_original_outer_receipt,row("parent-supervisor-json").identity,"parent original receipt identity");
 same(parent.complete_original_outer_receipt.value,value("parent-supervisor-json"),"parent original full receipt");
 same(parent.current_job,job,"actual current ten-field environment");
 same(workflow.current_job,job,"workflow actual context remains parent context");
 need(Object.keys(job).length===10&&job.GITHUB_RUN_ID===String(capture.run)&&job.GITHUB_RUN_ATTEMPT==="1"&&job.GITHUB_SHA===capture.head&&job.GITHUB_JOB===capture.job_name&&job.GITHUB_REPOSITORY==="TrillionniumFoundation/HeptaTorch","exact captured current context");
 need(C.repository===job.GITHUB_WORKSPACE+"/.installed-profile-isolated-current"&&C.profile_root===job.GITHUB_WORKSPACE+"/installed-profile-isolated-"+capture.run+"-1/profile","actual separate current checkout and profile scope");
 same(parent.complete_workflow_summary.value,value("workflow-summary"),"whole workflow summary value");
 identity(parent.complete_workflow_summary,row("workflow-summary").identity,"whole workflow summary identity");
 need(workflow.status==="PASS_ACTUAL_OPTIONAL_PROFILE_AND_THREE_PUBLIC_EXAMPLES"&&workflow.phases.length===5,"five original phases complete");
 same(workflow.phases.map(p=>p.label),["python-source","build","read","install","functional"],"original five-phase order");
 for(const phase of workflow.phases){
  need(phase.status==="PASS"&&phase.seconds===W.phase_seconds[phase.label],"original phase success and cap "+phase.label);
  same(phase.argv,value("stage-"+phase.label+"-runner.json").argv,"phase exact argv "+phase.label);
  stopBinding(phase.terminal,"stage-"+phase.label+"-runner.json","workflow phase "+phase.label);
  same(phase.stdout,value("stage-"+phase.label+"-runner.stdout"),"whole phase summary "+phase.label);
 }
 need(value("preflight-exit")===0&&value("workflow-exit")===0,"original preflight and workflow exit zero");
 const phaseByName=Object.fromEntries(workflow.phases.map(p=>[p.label,p]));
 for(const [field,role]of [["recovery_parent","recovery-parent-runner.json"],["source_parent","source-parent-runner.json"]])stopBinding(profileReport[field],role,"common "+field);
 stopBinding(profileReport.recovery_terminals.driver,"recovery-driver-runner.json","common recovery driver");
 stopBinding(profileReport.recovery_terminals.restore,"recovery-recovered-restore-process-runner.json","common restore");
 for(const cold of profileReport.cold_builds)stopBinding(cold.outer_original_supervisor,cold.label+"-runner.json","common "+cold.label);
 const sourceControls=value("python-source-report");
 need(sourceControls.total===21&&sourceControls.controls.length===21&&sourceControls.actual_CPython===true&&sourceControls.source_only===true&&sourceControls.status==="PASS_COMPLETE_PROFILE_PYTHON_LOADER_SOURCE_ONLY","actual original21 SOURCE controls");
 need(sourceControls.actual_HIA_execution===false&&sourceControls.actual_Torch_execution===false&&sourceControls.actual_profile_build_readback_executed===false,"SOURCE stub/reader domain remains explicit");
 same(phaseByName["python-source"].evidence.value,sourceControls,"original21 report whole value");identity(phaseByName["python-source"].evidence,row("python-source-report").identity,"original21 whole report identity");
 section="five_readers";
 const BASE3={LANG:"C.UTF-8",LC_ALL:"C.UTF-8",PATH:"/bin:/usr/bin"},CHILD_FLAGS={dont_write_bytecode:1,isolated:1,no_site:1,optimize:0};
 const ordinary=value("ordinary-site-entry"),installEvidence=value("installation-three-reader-evidence"),readerFacts=[],readerPids=[];
 need(ordinary.status==="PASS_ORDINARY_SITE_ENABLED_THREE_EXAMPLES"&&ordinary.original_exit_code===0&&ordinary.additional_numerical_cases===0&&ordinary.original_examples_modified===false,"actual ordinary caller executed unchanged three examples");
 same(ordinary.flags,{dont_write_bytecode:0,isolated:0,no_site:0,optimize:0},"ordinary site-enabled actual caller flags");
 same(ordinary.environment,BASE3,"ordinary actual BASE3 environment");
 need(ordinary.pid===value("stage-functional-runner.json").pid&&ordinary.ppid===value("parent-supervisor-json").pid&&ordinary.cwd===C.repository,"ordinary actual parent/PID/cwd");
 same(value("stage-functional-runner.json").argv,[ordinary.executable,...ordinary.argv],"ordinary caller has no -I/-S/-B flags");
 same(ordinary.retention_errors,[],"ordinary complete retention success");
 identity(ordinary.functional,W.programs.functional,"unchanged actual finite example program");
 need(ordinary.complete_reader_evidence.length===2&&installEvidence.complete_reads.length===3&&installEvidence.individual_child_seconds===600&&installEvidence.ordinary_public_body_deadline_added===false,"actual3 installation and2 public-context reads, no body deadline");
 const fileSuffixes={"request.json":"request.json","reader.stdout":"reader.stdout","reader.stderr":"reader.stderr",
  "child-report.json":"child-report.json","supervisor/runner.json":"supervisor-runner.json",
  "supervisor/runner.stdout":"supervisor-runner.stdout","supervisor/runner.stderr":"supervisor-runner.stderr","reader-proof.json":"reader-proof.json"};
 for(const phase of ["install","functional"]){
  const count=phase==="install"?3:2,ret=value(phase+"-isolated-readers"),evidence=phase==="install"?installEvidence.complete_reads:ordinary.complete_reader_evidence;
  need(ret.status==="PASS_COMPLETE_STOPPED_READER_RETENTION"&&ret.expected_complete_reads===count&&ret.readers.length===count,"original complete reader retention "+phase);
  same(ret.errors,[],"reader retention errors "+phase);same(ret.unrelated_new_paths,[],"no unrelated captured new paths "+phase);
  need(ret.one_read_replaced_by_saved_report===false&&ret.original_files_removed===false&&ret.qualification_transferred===false,"original fresh reads and files preserved "+phase);
  const evidenceRole=phase==="install"?"installation-three-reader-evidence":"ordinary-site-entry";
  identity(ret.phase_evidence,row(evidenceRole).identity,"whole phase reader evidence identity "+phase);
  identity(phaseByName[phase].isolated_readers,row(phase+"-isolated-readers").identity,"whole retained phase identity "+phase);
  same(phaseByName[phase].isolated_readers.value,ret,"whole retained phase value "+phase);
  for(let i=0;i<count;i++){
   const prefix=phase+"-reader-"+String(i).padStart(3,"0")+"-",request=value(prefix+"request.json"),child=value(prefix+"child-report.json"),proof=value(prefix+"reader-proof.json");
   const runnerRole=prefix+"supervisor-runner.json",r=value(runnerRole),saved=ret.readers[i];
   const member=alias.members.find(x=>x.phase===phase&&x.ordinal===i);
   need(member&&saved.ordinal===i&&saved.original_root===request.output&&saved.retained_root===member.retained_copy.path.replace(/\/complete-profile-readback\.json$/,""),"exact five physical roots "+prefix);
   need(request.schema==="heptatorch.installed-profile.reader-request.v1"&&request.profile===profile&&request.read_seconds===600,"frozen child request contract "+prefix);
   same(request.reader,W.programs.build,"request original65b "+prefix);same(request.input,W.inputs.build,"request originale76 "+prefix);
   need(request.repository===C.repository&&request.profile_root===C.profile_root&&request.output.startsWith("/tmp/heptatorch-profile-reader-"),"request actual independent roots "+prefix);
   identity(request.helper,W.programs.isolated_reader,"whole actual child helper "+prefix);
   identity(request.supervisor,W.programs.supervisor,"whole original d434 "+prefix);
   const helperBase=phase==="install"?C.repository+"/continuation/installed_profile_isolated_reader_v1/python/heptatorch_integrated":installation.installation_root+"/heptatorch_integrated";
   need(request.helper.path===helperBase+"/_isolated_reader.py"&&request.supervisor.path===helperBase+"/_supervisor.py","source/install helper domain "+prefix);
   same(child.environment,BASE3,"actual child BASE3 "+prefix);same(child.flags,CHILD_FLAGS,"actual child strict isolation "+prefix);
   need(child.status==="PASS_COMPLETE_ISOLATED_PROFILE_READER"&&child.pid===r.pid&&child.ppid===value("stage-"+phase+"-runner.json").pid&&child.cwd===C.repository,"actual successful child identity "+prefix);
   for(const key of ["profile","profile_root","repository","reader","input","helper","supervisor","interpreter"])same(child[key],request[key],"complete request/child field "+prefix+key);
   identity(child.request,row(prefix+"request.json").identity,"whole request actual raw "+prefix);
   need(child.request.path===request.output+"/request.json","exact original request path "+prefix);
   same(child.argv,[request.helper.path,"--request",child.request.path,"--request-sha256",child.request.sha256],"actual child argument receipt "+prefix);
   same(r.argv,[request.interpreter.path,"-I","-S","-B",...child.argv],"real strict child command "+prefix);
   same(proof.argv,r.argv,"proof full command "+prefix);same(proof.request,child.request,"proof request identity "+prefix);
   need(proof.status==="PASS_COMPLETE_ISOLATED_PROFILE_READER"&&proof.read_seconds===600&&proof.body_deadline_added===false&&proof.prior_report_used_as_new_read===false&&proof.producer_source_assertions_changed===false,"original proof success/no saved replacement "+prefix);
   noError(proof,prefix);noError(child,prefix);
   identity(proof.complete_child,row(prefix+"child-report.json").identity,"proof complete child raw "+prefix);same(proof.complete_child.value,child,"proof complete child value "+prefix);
   stopBinding(proof.complete_stop,runnerRole,"proof "+prefix);
   identity(child.complete_profile_readback,input.common_original,"child complete common identity "+prefix);
   same(proof.complete_profile_readback,child.complete_profile_readback,"proof complete readback pin "+prefix);
   same(member.original,child.complete_profile_readback,"complete alias original path and identity "+prefix);
   for(const name of ["stdout","stderr"]){
    identity(child.complete_internal_streams[name],row(prefix+"reader."+name).identity,"full original internal stream "+prefix+name);
    need(child.complete_internal_streams[name].bytes===0&&r[name+"_bytes"]===0,"all original inner and outer streams empty "+prefix+name);
   }
   need(Object.keys(proof.complete_evidence_files).length===8&&Object.keys(saved.files).length===9,"all original eight evidence files plus final proof "+prefix);
   for(const [filename,pairing]of Object.entries(saved.files)){
    const original=filename==="complete-profile-readback.json"?input.common_original:row(prefix+fileSuffixes[filename]).identity;
    identity(pairing.original,original,"whole saved original "+prefix+filename);
    identity(pairing.retained_copy,original,"whole saved copy "+prefix+filename);
    identity(pairing.original_file.identity,original,"full original physical fact "+prefix+filename);
    need(pairing.original.path===request.output+"/"+filename&&pairing.retained_copy.path===saved.retained_root+"/"+filename,"exact original and copied paths "+prefix+filename);
    if(filename!=="reader-proof.json")same(proof.complete_evidence_files[filename],pairing.original,"proof whole evidence map "+prefix+filename);
    need(pairing.original_file.path===pairing.original.path&&pairing.original_file.stat.st_size===String(original.bytes)&&pairing.original_file.stat.st_nlink==="1","actual single original file fact "+prefix+filename);
   }
   same(saved.files["complete-profile-readback.json"].retained_copy,member.retained_copy,"common alias copied path "+prefix);
   need(saved.status==="PASS_COMPLETE_STOPPED_ISOLATED_READER","saved complete reader success "+prefix);same(saved.errors,[],"no saved reader error "+prefix);
   const verified=saved.complete_verification;
   need(verified.current_reader_source_executed_in_actual_isolated_child===true&&verified.original_parent_custody_unchanged===true&&verified.fresh_reader_pid===r.pid&&verified.stage_pid===child.ppid,"complete independent stopped retention "+prefix);
   same(verified.proof.value,proof,"complete retained proof value "+prefix);
   identity(verified.proof,row(prefix+"reader-proof.json").identity,"complete retained proof identity "+prefix);
   same(verified.complete_stop,proof.complete_stop,"same stopped receipt through retention "+prefix);same(verified.full_readback,child.complete_profile_readback,"same entire readback through retention "+prefix);
   same(evidence[i].value,proof,"original phase evidence whole proof "+prefix);identity(evidence[i].pin,row(prefix+"reader-proof.json").identity,"original phase evidence proof identity "+prefix);
   for(const [path,fact]of Object.entries(proof.complete_parent_custody)){
    need(fact.path===path&&Object.keys(fact.stat).length===9&&fact.stat.st_size===String(fact.identity.bytes)&&fact.stat.st_nlink==="1","original complete nine-field custody "+prefix);
    need(Object.values(fact.stat).every(x=>typeof x==="string"&&/^\d+$/.test(x)),"exact decimal physical fields retained "+prefix);
   }
   for(const original of [request.helper,request.supervisor,request.interpreter,{...request.reader,path:C.repository+"/"+request.reader.path},{...request.input,path:C.repository+"/"+request.input.path}])
    identity(proof.complete_parent_custody[original.path].identity,original,"same frozen program/executable custody "+prefix);
   const tracked=value("stage-"+phase+"-runner.json").tracked_processes;
   need(tracked.some(x=>x.pid===r.pid&&x.ppid===child.ppid&&x.start_ticks===r.tracked_processes.find(z=>z.pid===r.pid).start_ticks),"parent tracks exact child incarnation "+prefix);
   readerPids.push(r.pid);
   readerFacts.push({phase,ordinal:i,pid:r.pid,parent_pid:child.ppid,flags:child.flags,environment:child.environment,
    request:row(prefix+"request.json").identity,child:row(prefix+"child-report.json").identity,
    runner:row(runnerRole).identity,proof:row(prefix+"reader-proof.json").identity,
    original_root:request.output,retained_root:saved.retained_root,complete_original:pinOnly(child.complete_profile_readback),
    full_child_seconds:600,observed_seconds:r.elapsed_seconds,inner_and_outer_empty_streams:true,original_body_deadline_added:false});
  }
 }
 need(new Set(readerPids).size===5,"five actual separate child PIDs");
 same(phaseByName.functional.ordinary_site_entry.value,ordinary,"workflow complete ordinary entry value");
 identity(phaseByName.functional.ordinary_site_entry,row("ordinary-site-entry").identity,"workflow complete ordinary entry identity");

 section="original_three_cases";
 const functional=value("functional-report"),caseFacts=[],frameFacts=[];
 const originalCases=[
  {name:"f32_square_sum_default_backward",dtype:"float32",format:"f",values:[2],loss:4,gradient:[4],selected:false},
  {name:"f64_square_sum_default_backward",dtype:"float64",format:"d",values:[1.5,-2],loss:6.25,gradient:[3,-4],selected:false},
  {name:"f32_square_sum_selected_leaf_backward",dtype:"float32",format:"f",values:[-3,0,2],loss:13,gradient:[-6,0,4],selected:true}
 ];
 const caseNames=originalCases.map(x=>x.name);
 same(caseNames,W.workloads.original_case_names,"only original3 population");
 same(functional.expected_case_names,caseNames,"actual original3 case labels");
 need(functional.status==="PASS_INSTALLED_PROFILE_FUNCTIONAL_SMOKE"&&functional.passed_cases===3&&functional.native_processes_observed===3&&functional.cases.length===3,"three actual finite cases completed");
 need(functional.error===null&&functional.complete_trace_readback===true&&functional.profile_context_closed_normally===true,"whole ordinary context and trace success");
 need(functional.actual_Torch_execution===false&&functional.source506_qualification===false&&functional.complete_native_workload_qualification===false&&functional.full_PyTorch_qualification===false&&functional.new_protocol_test_cases===false&&functional.new_memory_stress_cases===false,"original finite result scope");
 same(functional.profile_qualification_before,C.qualification,"qualification before public body");same(functional.profile_qualification_after,C.qualification,"qualification after public body");
 need(functional.original_profile_qualification_unchanged===true,"profile qualification unchanged by examples");
 identity(functional.profile_binary,binary,"functional original executable identity");
 pair(functional.program,W.programs.functional,"whole functional program identity");
 pair(functional.loader,installation.programs["__init__.py"],"actual installed loader identity");
 need(functional.loader.path===installation.installation_root+"/heptatorch_integrated/__init__.py","actual installed package origin");
 identity(phaseByName.functional.evidence,row("functional-report").identity,"workflow whole functional report");
 same(phaseByName.functional.evidence.value,functional,"workflow complete functional value");
 function packedHex(format,values){
  const width=format==="f"?4:8,b=new Uint8Array(values.length*width),dv=new DataView(b.buffer);
  values.forEach((x,i)=>format==="f"?dv.setFloat32(i*width,x,true):dv.setFloat64(i*width,x,true));
  return Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
 }
 let allFrames=0;
 for(let i=0;i<originalCases.length;i++){
  const expected=originalCases[i],name=expected.name,r=value(name+"-case"),f=functional.cases[i],obs=r.observed,t=value(name+"-transport");
  const full={...f};delete full.complete_case_report;
  same(full,r,"whole original case versus parent "+name);pair(f.complete_case_report,row(name+"-case").identity,"whole original case raw "+name);
  same(r.expected,expected,"original complete expected values "+name);
  need(r.status==="PASS"&&r.error===null&&r.retention_errors.length===0&&r.session_closed_after_context===true,"original case success and close "+name);
  same(obs.loss_shape,[],"scalar shape "+name);same(obs.gradient_shape,[expected.values.length],"original gradient shape "+name);
  need(obs.loss_dtype===expected.dtype&&obs.gradient_dtype===expected.dtype&&obs.gradient_present===true&&obs.backward_returned_none===true,"actual original metadata and None return "+name);
  same(obs.loss_bytes_hex,packedHex(expected.format,[expected.loss]),"exact original loss IEEE bytes "+name);
  same(obs.gradient_bytes_hex,packedHex(expected.format,expected.gradient),"exact original gradient IEEE bytes "+name);
  same(parse(obs.loss_item_repr).value,expected.loss,"original observed loss value "+name);
  same(parse(obs.gradient_values_repr).value,expected.gradient,"original observed gradient values "+name);
  same(expected.loss,expected.values.reduce((s,x)=>s+x*x,0),"original finite analytic sum-of-squares "+name);
  same(expected.gradient,expected.values.map(x=>2*x),"original finite analytic derivative "+name);
  need(Object.keys(r.checks).length===13&&Object.values(r.checks).every(x=>x===true),"all original13 numeric/metadata checks "+name);
  same(r.transport.original_report,t,"whole original transport value "+name);
  pair(r.transport.original_transport,row(name+"-transport").identity,"whole original transport raw "+name);
  need(t.pid===r.pid&&t.exit_code===0&&t.process_stopped===true&&t.clean_eof===true&&t.error===null&&t.automatic_request_retry===false,"actual original native process/EOF/no retry "+name);
  same(t.cleanup_errors,[],"no original native cleanup errors "+name);
  pair(t.binary_before,binary,"same original native bytes before "+name);pair(t.binary_after,binary,"same original native bytes after "+name);pair(r.binary_before,binary,"case original binary before "+name);
  need(Object.values(r.transport.checks).every(x=>x===true),"all original transport checks "+name);
  const traceFields={"frames.jsonl":"frames.jsonl","requests.frames.bin":"requests.frames.bin","responses.frames.bin":"responses.frames.bin","stderr.bin":"stderr","stdout-after-responses.bin":"stdout_after_responses"};
  for(const [filename,field]of Object.entries(traceFields)){
   pair(row(name+"-"+filename).identity,t[field],"whole original trace raw "+name+"/"+filename);
   pair(row(name+"-"+filename).identity,r.transport.complete_trace_files[filename],"whole original trace copied record "+name+"/"+filename);
  }
  need(row(name+"-stderr.bin").identity.bytes===0&&row(name+"-stdout-after-responses.bin").identity.bytes===0,"no unread native tail "+name);
  const events=value(name+"-frames.jsonl").complete_jsonl.map(x=>x.value);
  need(events.length===t.attempted_frames&&events.length===t.completed_frames&&events.length===[33,40,38][i],"all original actual frame counts "+name);
  const requests=gzipReader.decodeBase64(row(name+"-requests.frames.bin").base64),responses=gzipReader.decodeBase64(row(name+"-responses.frames.bin").base64);
  let requestOffset=0,responseOffset=0;
  for(let j=0;j<events.length;j++){
   const event=events[j];need(event.frame===j+1&&event.status===0&&!event.transport_error,"original complete frame observation "+name+"/"+j);
   need(Number.isSafeInteger(event.request.bytes)&&event.request.bytes>0&&requestOffset+event.request.bytes<=requests.length,"bounded original request span "+name+"/"+j);
   need(Number.isSafeInteger(event.response.bytes)&&event.response.bytes>0&&responseOffset+event.response.bytes<=responses.length,"bounded original response span "+name+"/"+j);
   const qi=H.identity(requests.slice(requestOffset,requestOffset+event.request.bytes)),ri=H.identity(responses.slice(responseOffset,responseOffset+event.response.bytes));
   pair(qi,event.request,"entire recorded request frame "+name+"/"+j);pair(ri,event.response,"entire recorded response frame "+name+"/"+j);
   frameFacts.push({case:name,frame:j+1,request_offset:requestOffset,response_offset:responseOffset,request:qi,response:ri,status:0});
   requestOffset+=event.request.bytes;responseOffset+=event.response.bytes;
  }
  need(requestOffset===requests.length&&responseOffset===responses.length,"every original request/response byte consumed by existing frame identities "+name);
  allFrames+=events.length;
  caseFacts.push({name,expected,observed:obs,pid:r.pid,case_identity:row(name+"-case").identity,transport_identity:row(name+"-transport").identity,
    frames:events.length,trace_files:Object.fromEntries(Object.keys(traceFields).map(k=>[k,row(name+"-"+k).identity])),
    exact_existing_numeric_metadata_checks_recomputed:true,original_native_binary:binary});
 }
 need(allFrames===111&&new Set(caseFacts.map(x=>x.pid)).size===3,"exact original111 frames and3 native process observations");
 section="limits_and_visibility";
 const aliasCovered=["install-complete-readback",...alias.members.map(x=>x.phase+"-reader-"+String(x.ordinal).padStart(3,"0")+"-complete-profile-readback.json")];
 for(const role of aliasCovered){const index=indexes.find(x=>x.role===role);need(index,"original direct INDEX entry preserved "+role);identity(index.fact.identity,input.common_original,"index body independently available via complete common alias "+role);}
 for(const x of missing)need(!W.required_complete_reader_roles.includes(x.role),"no required body inferred from MISSING");
 for(const x of indexes)need(!W.required_complete_reader_roles.includes(x.role),"no required body inferred from INDEX_ONLY");
 const wireUnsafe=wire.flatMap(x=>x.unsafe_integer_lexemes),wholeUnsafe=Object.values(unsafe).flat();
 need(commonParsed.unsafe_integer_lexemes.length===420,"all420 unsafe original common integer lexemes retained");
 const sourceAssertions={
  original_three_case_program:W.programs.functional,
  original_isolated_reader:W.programs.isolated_reader,
  original_reader_retention:W.programs.reader_retention,
  ordinary_entry:W.programs.ordinary_entry,
  original65b_reader:W.programs.build,
  original_d434_supervisor:W.programs.supervisor,
  native_frame_logger:input.native_logger
 };
 const readPins=[input.capture,input.transport,input.workflow_input,input.original_workflow_input,input.profile_input,input.strict_json,input.console_decoder,input.gzip_reader,input.terminal_manifest,...input.sources,...capture.terminal.parts.map(x=>x.pin)];
 const distinct=new Map();for(const pin of readPins)distinct.set(pin.path,pin);
 for(const pin of distinct.values())read(pin);
 const wholeLedger=all.map(x=>({role:x.role,identity:x.identity,parts:x.part_count,
  wire_encoding:x.wire_encoding||"raw",...(x.encoded_identity?{encoded_identity:x.encoded_identity}:{}),
  logical_kind:x.raw===undefined?"binary":"UTF8"})).sort((a,b)=>a.role.localeCompare(b.role));
 const requiredLedger=W.required_complete_reader_roles.map(role=>wholeLedger.find(x=>x.role===role));
 const lexemes=xs=>[...new Set(xs.map(x=>typeof x==="string"?x:JSON.stringify(x)))].sort();
 return {
  schema:"heptatorch.actual-installed-gzip.five-readers-three-original-cases.v1",
  status:"PASS_VISIBLE_WHOLE49_FIVE_ISOLATED_READERS_THREE_ORIGINAL_CASES",
  author_scope:{gzip_emission_component_author:true,prior_smoke_caller_fix_author:true,
   current_observation_independent_of_own_fix_claim:false,
   evidence_scope:"Only the fixed captured execution and complete available bytes; no new execution."},
  capture:{pin:input.capture,run:capture.run,job:capture.job,head:capture.head,workflow:capture.workflow_path,
   captured_job_conclusion:capture.original_job_conclusion,captured_run_conclusion:capture.original_run_conclusion},
  terminal:{identity:capture.terminal.identity,manifest:input.terminal_manifest,parts:capture.terminal.parts},
  original_console:{limit:2097152,actual_bytes:packetBytes,unused_bytes:2097152-packetBytes,frame_lines:wire.length,kinds:counts,
   whole_UTF8:decoded.rows.length,whole_binary:decoded.binary.length,wire_gzip_whole:all.filter(x=>x.wire_encoding==="gzip").length,
   required_count:49,required_roles_unchanged:true,whole_required:requiredLedger},
  full_current_common:{compressed_file:row("common-profile-readback-gzip").identity,
   original:input.common_original,alias:row("common-readback-alias").identity,complete_alias_members:alias.members,
   complete_source_json_rewritten:false,strict_unsafe_integer_occurrences:commonParsed.unsafe_integer_lexemes.length,
   strict_unsafe_integer_lexemes:lexemes(commonParsed.unsafe_integer_lexemes),
   original_full_report_identity_is_declared_inside_common:pinOnly(C.full_report),
   original_profile_report_direct_INDEX_not_relabelled_as_standalone_whole:true},
  actual_context:job,ordinary_caller:{pid:ordinary.pid,parent_pid:ordinary.ppid,flags:ordinary.flags,environment:ordinary.environment,
   original_program:ordinary.functional,body_deadline_added:false},
  isolated_readers:readerFacts,
  complete_original_supervision:stopFacts,
  original_SOURCE21:{identity:row("python-source-report").identity,total:21,status:sourceControls.status,
   original_control_names:sourceControls.controls.map(x=>x.case),actual_HIA_execution:false,actual_Torch_execution:false},
  original_cases:caseFacts,original_complete_frames:frameFacts,
  profile:{name:profile,source_runtime:C.source_runtime,runtime_counts:C.runtime_counts,units:53,external_calls:22463,
   binary,complete_client14:C.complete_client14,original14_limits:I.limits,recorded_cold_product_pairs_compared:57,
   recorded_unchanged_object_count:44,raw_native_executable_or_objects_not_retrieved:true,
   qualification_unchanged:C.qualification},
  visibility:{all_whole_roles:wholeLedger,index_only:indexes,missing:missing.map(x=>x.role),
   index_roles_with_full_body_available_only_by_verified_common_alias:aliasCovered,
   remaining_direct_index_roles_not_reconstructed:indexes.filter(x=>!aliasCovered.includes(x.role)).map(x=>x.role),
   raw_original_JSON_not_reserialized:true,strict_wire_unsafe_occurrences:wireUnsafe.length,strict_whole_role_unsafe_occurrences:wholeUnsafe.length,
   strict_wire_unsafe_lexemes:lexemes(wireUnsafe),strict_whole_role_unsafe_lexemes:lexemes(wholeUnsafe)},
  source_interfaces_read:sourceAssertions,
  complete_fixed_inputs:[...distinct.values()].sort((a,b)=>a.path.localeCompare(b.path)),
  complete_fixed_input_count:distinct.size,complete_fixed_input_bytes:[...distinct.values()].reduce((s,p)=>s+p.bytes,0),
  checks:Object.values(tally).reduce((a,b)=>a+b,0),checks_by_section:tally,
  boundaries:{
   actual_programs_reexecuted_here:false,new_numeric_cases:0,new_protocol_cases:0,new_memory_cases:0,
   additional_Actions_log_or_artifact_requests:0,refs_written:false,
   original_3_plus_2_read_success_observed:true,original_outer600_worst_case_fit_claimed:false,
   public_with_body_global600_added:false,default_profile_changed:false,
   qualification_for_4396_or_later_source:false,qualification_for_frozen31a_PyTorch:false,
   broader_F64_Heaviside_pow_or_original_full_populations_qualified:false,
   raw_INDEX_or_MISSING_bodies_reconstructed:false,
   stopped_process_gates_checked_from_original_complete_receipts_not_new_live_PID_queries:true
  }
 };
};
})