function auditSaved6ManifestMetadata(documents,C,lock,sourceReceipt,official,producerResult,inventory) {
 "use strict";
 const counters=Object.create(null);let count=0;
 const need=(value,label,subject="")=>{if(!value)throw Error("Saved6 manifest audit: "+label+(subject?" ["+subject+"]":""));count++;counters[label]=(counters[label]||0)+1;};
 const obj=v=>v!==null&&typeof v==="object"&&!Array.isArray(v);
 const keys=(v,names)=>obj(v)&&Object.keys(v).sort().join("\0")===names.slice().sort().join("\0");
 function equal(a,b){if(a===b)return true;if(typeof a!==typeof b||a===null||b===null)return false;
  if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>equal(v,b[i]));
  return typeof a==="object"&&keys(a,Object.keys(b))&&Object.keys(a).every(k=>equal(a[k],b[k]));}
 function natural(value){if(typeof value==="number"){need(Number.isSafeInteger(value)&&value>=0,"exact nonnegative integer");return BigInt(value);}
  need(keys(value,["exact_integer"])&&typeof value.exact_integer==="string"&&/^(0|[1-9][0-9]*)$/.test(value.exact_integer),"lossless original large nonnegative integer");return BigInt(value.exact_integer);}
 function pin(value){need(keys(value,["bytes","sha256"])&&Number.isSafeInteger(value.bytes)&&value.bytes>=0&&value.bytes<=8589934592&&typeof value.sha256==="string"&&/^[0-9a-f]{64}$/.test(value.sha256),"whole original byte identity");return value;}
 const fields=["st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"];
 function physical(value,expected,asText){need(keys(value,fields),"all seven original physical fields");const parsed={};
  for(const key of fields){const v=value[key];if(asText){need(typeof v==="string"&&/^(0|[1-9][0-9]*)$/.test(v),"canonical transport physical decimal");parsed[key]=BigInt(v);}else parsed[key]=natural(v);}
  need(parsed.st_nlink===1n&&(parsed.st_mode&61440n)===32768n&&parsed.st_size===BigInt(expected),"ordinary independent whole physical file");return parsed;}
 function pythonCompare(a,b){let i=0,j=0;while(i<a.length&&j<b.length){const x=a.codePointAt(i),y=b.codePointAt(j);if(x!==y)return x<y?-1:1;i+=x>65535?2:1;j+=y>65535?2:1;}return i<a.length?1:j<b.length?-1:0;}
 function safeName(name){need(typeof name==="string"&&name.length>0&&!name.startsWith("/")&&!name.includes("\\")&&!name.includes("\0")&&name.split("/").every(v=>v!==""&&v!=="."&&v!==".."),"normalized complete original manifest path",name);
  for(let i=0;i<name.length;i++){const c=name.charCodeAt(i);if(c>=55296&&c<=56319){need(i+1<name.length&&name.charCodeAt(i+1)>=56320&&name.charCodeAt(i+1)<=57343,"valid paired Unicode path scalar",name);i++;}else need(!(c>=56320&&c<=57343),"no isolated Unicode path scalar",name);}return name;}
 const get=name=>{need(Object.prototype.hasOwnProperty.call(documents,name),"complete required metadata file",name);return documents[name].value;};
 const originalManifest=get("complete-original-manifest.json");
 need(equal(documents["complete-original-manifest.json"].identity,C.manifest),"entire exact original manifest bytes received");
 need(originalManifest.schema==="heptatorch.current-f32-small-reduce.whole-native-evidence.v1"&&obj(originalManifest.files)&&originalManifest.file_count===C.original_file_count&&originalManifest.file_bytes===C.original_file_bytes&&originalManifest.root===C.original_application_root,"fixed complete original manifest schema/root/population");
 const names=Object.keys(originalManifest.files);
 need(names.length===63024&&C.original_file_count<=65536&&C.original_file_bytes<=8589934592,"entire original member census within original archive bounds");
 let total=0,previous=null;
 for(const name of names){
  safeName(name);need(previous===null||pythonCompare(previous,name)<0,"strict original sorted unique member order",name);previous=name;
  const row=originalManifest.files[name];need(keys(row,["identity","physical","mode"]),"entire original manifest row fields",name);pin(row.identity);
  const p=physical(row.physical,row.identity.bytes,false);
  need(Number.isSafeInteger(row.mode)&&row.mode>=0&&BigInt(row.mode)===(p.st_mode&4095n),"full original permission mode",name);total+=row.identity.bytes;
 }
 need(total===C.original_file_bytes&&total===3243132332,"sum of every original file extent");
 need(equal(get("original-checksums.json"),{archive:C.archive,manifest:C.manifest})&&equal(documents["original-checksums.json"].identity,C.checksums),"entire original checksums bytes and values");
 need(equal(get("original-archive-readback.json"),C.complete_original_archive_readback),"entire original pre-existing archive readback");
 const zipped=get("complete-ZIP-readback.json");
 need(zipped.schema==="heptatorch.guarded2487.pure-values.complete-fixed-ZIP-readback.v1"&&zipped.status==="PASS_COMPLETE_FIXED_ZIP_MEMBER_BYTES_ONLY"&&equal(zipped.ZIP,C.zip)&&zipped.member_count===4&&keys(zipped.complete_members,C.zip_members),"whole fixed ZIP report and complete exact four-member census");
 for(const flag of ["complete_ZIP_received","all_member_names_modes_offsets_sizes_and_CRC_verified","every_compressed_member_through_deflate_EOF","every_retained_member_rehashed_in_full"])need(zipped[flag]===true,"original ZIP complete receipt flag "+flag);
 for(const flag of ["archived_code_executed","compiler_executed","native_executed","actual_Torch_executed","original_source_gate_reexecuted","original_join_reexecuted","original_failure_reclassified","original_guard_predicate_outcomes_inferred"])need(zipped[flag]===false,"original ZIP scope "+flag);
 for(const [name,row]of Object.entries(zipped.complete_members)){
  pin(row.identity);need(row.complete_compressed_extent===true&&row.complete_uncompressed_extent_CRC32_and_SHA256===true,"entire original compressed/uncompressed member received",name);
  need((row.raw_deflate_EOF_verified===true&&row.stored_payload_extent_verified===false)||(row.raw_deflate_EOF_verified===false&&row.stored_payload_extent_verified===true),"exact original ZIP storage method receipt",name);
  need(row.original_ZIP_metadata.name===name&&row.original_ZIP_metadata.expanded===row.identity.bytes,"complete original ZIP named member extent",name);
 }
 for(const [name,p]of [["manifest.json",C.manifest],["checksums.json",C.checksums],["evidence.tar.xz",C.archive]])need(equal(zipped.complete_members[name].identity,p),"complete independently pinned ZIP member "+name);
 need(equal(documents["original-archive-readback.json"].identity,zipped.complete_members["readback.json"].identity),"whole original readback bytes bound by complete ZIP");
 const controls=get("source-admission/controls.json");
 need(keys(controls,["ZIP","XZ_PAX"]),"complete original parser-control groups");
 const zx=controls.ZIP;
 need(zx.positive_count===3&&zx.rejection_count===12&&zx.complete_positive_fixtures.length===3&&zx.complete_rejections.length===12&&zx.actual_fixed_artifact_executed_by_controls===false,"complete original ZIP generic control census only");
 need(equal(zx.complete_positive_fixtures.map(v=>v.name),["ordinary","streaming-descriptors","streaming-ZIP64-local-and-descriptors"]),"all original positive ZIP fixtures");
 const zNames=["trailing-ZIP-byte","wrong-complete-member-census","wrong-member-name","duplicate-expected-name","encrypted-central-flag","symlink-central-mode","overlapping-local-offset","wrong-central-CRC","reserved-raw-deflate-block","trailing-byte-inside-compressed-member","wrong-fixed-whole-member-identity","complete-member-size-over-bound"];
 need(equal(zx.complete_rejections.map(v=>v.name),zNames),"all original negative ZIP fixture names");
 for(const row of zx.complete_positive_fixtures)need(row.fixture_not_actual_archive===true,"ZIP synthetic scope retained");
 for(const row of zx.complete_rejections)need(row.rejected===true&&row.fixture_not_actual_archive===true&&typeof row.error_type==="string"&&typeof row.message==="string","complete actual ZIP refusal record");
 const xx=controls.XZ_PAX,xc=["complete ordinary PAX TAR fixture","entire CRC64 XZ fixture","trailing XZ byte","second XZ stream","truncated XZ footer","changed XZ footer CRC","fixed compressed SHA mismatch","bounded expanded extent","changed original header checksum","changed complete original payload","nonzero original file padding","nonzero trailing TAR bytes","missing final TAR record","changed complete original mode","changed complete original census","repeated original TAR name"];
 need(xx.schema==="heptatorch.application.xz-pax-reader-controls.v1"&&xx.status==="PASS_COMPLETE_XZ_PAX_READER_CONTROLS_ONLY"&&xx.check_count===16&&equal(xx.complete_checks.map(v=>v.name),xc),"complete actual XZ/PAX synthetic parser checks");
 xx.complete_checks.forEach((row,i)=>need(i<2?row.pass_===true:row.rejected===true,"original XZ/PAX check outcome"));
 need(xx.synthetic_parser_fixtures_only===true&&xx.original_artifact_received===false&&xx.native_executed===false&&xx.Torch_executed===false&&xx.qualification==="HOLD","no parser-control qualification transfer");
 const admission=get("source-admission/report.json");
 need(admission.schema==="heptatorch.saved6-native22.application-manifest-receive.source-admission.v1"&&admission.status==="PASS_FIXED_SAVED6_NATIVE22_MANIFEST_RECEIVER_SOURCE_ONLY","complete actual receiving source report");
 need(admission.current_run===50458661266&&admission.current_head==="5322964a86d856ef7cb8030c7c5d6fb5c01318b6"&&admission.current_attempt===1,"actual receiving source admitted at fixed head");
 need(admission.original_run===C.run_id&&admission.original_head===C.run_head&&admission.original_job===C.job_id&&admission.original_attempt===1,"actual source report original execution binding");
 need(equal(admission.source_lock,sourceReceipt.source_lock)&&keys(admission.complete_fixed_inputs,Object.keys(lock.files))&&Object.keys(lock.files).length===30,"entire actual locked receiving source set");
 for(const [path,p]of Object.entries(lock.files)){const row=admission.complete_fixed_inputs[path];need(keys(row,["identity","physical"])&&equal(row.identity,p),"complete original locked source identity",path);physical(row.physical,p.bytes,true);}
 physical(admission.complete_source_lock_physical,sourceReceipt.source_lock.bytes,true);
 need(equal(admission.complete_parser_controls,controls)&&admission.archived_code_executed===false&&admission.native_executed===false&&admission.Torch_executed===false&&admission.qualification==="HOLD","source controls and receiving scope cross-binding");
 function originalOfficial(phase){
  const run=get("official/"+phase+"/run.json"),jobs=get("official/"+phase+"/jobs.json"),arts=get("official/"+phase+"/artifacts.json"),artifact=get("official/"+phase+"/artifact.json");
  need(run.id===C.run_id&&run.head_sha===C.run_head&&run.run_attempt===1&&run.status==="completed"&&run.conclusion==="success"&&run.event==="push"&&run.workflow_id===C.workflow_id&&run.path===C.original_workflow&&run.head_branch===C.branch,"complete original official run "+phase);
  need(run.repository.id===C.repository_id&&run.head_repository.id===C.repository_id&&run.repository.full_name===C.repository&&run.head_repository.full_name===C.repository,"entire original repository binding "+phase);
  need(jobs.total_count===1&&jobs.jobs.length===1,"original entire single job page "+phase);
  const job=jobs.jobs[0];need(job.id===C.job_id&&job.run_id===C.run_id&&job.run_attempt===1&&job.head_sha===C.run_head&&job.status==="completed"&&job.conclusion==="success"&&equal(job.steps,C.complete_original_steps),"entire original successful job and all original steps "+phase);
  need(arts.total_count===2&&arts.artifacts.length===2&&equal(arts,C.complete_fixed_artifacts)&&equal(artifact,C.complete_fixed_artifact)&&arts.artifacts.filter(v=>v.id===C.artifact_id).length===1&&equal(arts.artifacts.find(v=>v.id===C.artifact_id),artifact),"entire original artifact page and exact selected artifact "+phase);
  need(artifact.expired===false&&artifact.size_in_bytes===C.zip.bytes&&artifact.digest==="sha256:"+C.zip.sha256,"complete exact available original ZIP "+phase);
  return {original_run:run.id,original_job:job.id,original_head:run.head_sha,original_attempt:1,original_status:run.status,original_conclusion:run.conclusion,complete_original_steps:job.steps,complete_original_artifact:artifact};
 }
 const before=originalOfficial("before"),after=originalOfficial("after");
 for(const role of ["run","jobs","artifacts","artifact"])need(equal(get("official/before/"+role+".json"),get("official/after/"+role+".json")),"whole original official object unchanged through first-manifest receipt "+role);
 const custody=get("complete-official-custody.json");
 need(equal(custody.before,before)&&equal(custody.after,after)&&equal(before,after)&&custody.complete_original_metadata_equal===true&&equal(custody.complete_fixed_source_inputs,admission.complete_fixed_inputs),"complete reported before/after official and source custody");
 const binding=get("complete-original-source-binding.json");
 need(binding.schema==="heptatorch.saved6-native22.application-original-manifest-bindings.v1"&&binding.status==="PASS_ORIGINAL47_STAGED_IDENTITIES_IN_COMPLETE_MANIFEST_ONLY"&&equal(binding.complete_expected_staged_inputs,C.expected_staged_inputs)&&Object.keys(C.expected_staged_inputs).length===47,"entire fixed47 original staged source roster");
 need(keys(binding.complete_actual_original_staged_rows,Object.keys(C.expected_staged_inputs)),"exact original47 manifest source row set");
 for(const [path,p]of Object.entries(C.expected_staged_inputs)){
  need(Object.prototype.hasOwnProperty.call(originalManifest.files,path)&&equal(originalManifest.files[path].identity,p),"every original staged source identity in whole manifest",path);
  need(equal(binding.complete_actual_original_staged_rows[path],originalManifest.files[path]),"every original staged full physical row cross-bound",path);
 }
 need(equal(binding.original_source,C.original_source)&&equal(binding.original_Owner,C.original_Owner)&&equal(binding.reported_image_identity_to_check_after_complete_binding_receipt,C.reported_native_image),"fixed source/Owner and explicitly future image identity");
 need(equal(binding.original_manifest,C.manifest)&&equal(binding.whole_original_ZIP,C.zip)&&equal(binding.whole_original_XZ,C.archive),"all source-binding archive identities");
 for(const flag of ["source_and_Owner_bytes_received_in_this_profile","current_actual_image_identities_received_in_this_profile","original_XZ_decoded","original_TAR_member_bytes_received","archived_code_executed","native_executed","Torch_executed"])need(binding[flag]===false,"source binding retains first-manifest scope "+flag);
 need(binding.qualification==="HOLD","no source identity claim promotes current images");
 const plan=get("complete-selection-diagnostic.json"),required=new Set(C.required_original_members),rows=originalManifest.files,chosen=new Set();
 need(required.size===C.required_original_members.length&&required.size===324,"entire unique original required report population");
 const own=(n)=>Object.prototype.hasOwnProperty.call(rows,n);
 for(const n of required)if(own(n))chosen.add(n);
 const recipe=C.additional_original_selection;
 for(const n of names)if(n.startsWith(recipe.all_native_files_below)||n.startsWith(recipe.all_process_receipts_below)||n.startsWith(recipe.source_process_receipts_below)||(n.startsWith(recipe.reference_custody_json_below)&&(n.endsWith(".json")||n.endsWith(".jsonl"))))chosen.add(n);
 const selected=[...chosen].sort(pythonCompare),missing=[...required].filter(n=>!own(n)).sort(pythonCompare);
 let selectedBytes=0,largest=0;const oversized=[];
 for(const n of selected){need(!n.startsWith("application/cold-binding/images/")&&!n.startsWith("application/private-file-snapshots/"),"selected report population excludes native image and installed private snapshots",n);
  const p=rows[n].identity;selectedBytes+=p.bytes;largest=Math.max(largest,p.bytes);if(p.bytes>C.limits.maximum_original_member_bytes)oversized.push({path:n,identity:p});}
 const bounds={required_original_members:missing.length===0,selected_file_count:selected.length<=C.limits.maximum_selected_file_count,original_member_bytes:oversized.length===0,selected_original_bytes:selectedBytes<=C.limits.maximum_selected_original_bytes};
 const failed=Object.keys(bounds).filter(k=>!bounds[k]).sort(pythonCompare);
 need(plan.schema==="heptatorch.saved6-native22.complete-selection-diagnostic.v1"&&plan.status==="COMPLETE_ACTUAL_MANIFEST_AND_REPORT_SELECTION_ONLY"&&plan.original_run===C.run_id&&plan.original_job===C.job_id&&plan.original_artifact===C.artifact_id,"whole current selection schema and original binding");
 need(equal(plan.original_manifest,C.manifest)&&equal(plan.whole_original_ZIP,C.zip)&&equal(plan.unchanged_limits,C.limits),"complete original selection archive/limits");
 need(plan.chosen_files.length===selected.length&&plan.chosen_file_count===selected.length&&plan.chosen_total_bytes===selectedBytes&&plan.chosen_maximum_member_bytes===largest,"independent whole original selection cardinality and byte sums");
 for(let i=0;i<selected.length;i++)need(keys(plan.chosen_files[i],["path","identity"])&&plan.chosen_files[i].path===selected[i]&&equal(plan.chosen_files[i].identity,rows[selected[i]].identity),"every selected original complete path/identity",selected[i]);
 need(equal(plan.missing_required_members,missing)&&equal(plan.failed_bounds,failed)&&equal(plan.complete_bounds,bounds),"all independent missing-role and failed-bound facts without suppression");
 for(const flag of ["original_selection_derived_from_complete_manifest","all_complete_original_member_identities_received"])need(plan[flag]===true,"complete selection facts scope "+flag);
 for(const flag of ["original_selected_report_bytes_received","original_XZ_decoded","original_limits_changed","native_executed","Torch_executed","archived_code_executed"])need(plan[flag]===false,"original selection remains metadata-only "+flag);
 need(plan.qualification==="HOLD","selection metadata retains HOLD");
 need(equal(producerResult.complete_selection_plan,documents["complete-selection-diagnostic.json"].identity)&&producerResult.selected_file_count===selected.length&&producerResult.selected_total_bytes===selectedBytes&&producerResult.selected_maximum_member_bytes===largest&&equal(producerResult.missing_required_members,missing)&&equal(producerResult.failed_selection_bounds,failed),"whole original producer final counts reproduce entire actual manifest selection");
 return {schema:"heptatorch.saved6-native22.complete-manifest-independent-audit.v1",status:"PASS_METADATA_ONLY",
  check_count:count,check_families:counters,whole_original_manifest:C.manifest,
  complete_manifest_files:names.length,complete_manifest_file_bytes:total,complete_staged_source_rows:47,
  entire_original_receiving_inputs:30,original_ZIP:C.zip,original_XZ:C.archive,
  receiving_run:official.run.id,receiving_job:official.job.id,original_run:C.run_id,
  complete_actual_selection:{chosen_file_count:selected.length,chosen_total_bytes:selectedBytes,chosen_maximum_member_bytes:largest,missing_required_members:missing,failed_bounds:failed,complete_bounds:bounds,complete_oversized_members:oversized,complete_selection_original_file:{path:"complete-selection-diagnostic.json",identity:documents["complete-selection-diagnostic.json"].identity,all_original_selected_rows_preserved:true}},
  original_limits:C.limits,ready_for_exact_body_profile:missing.length===0&&failed.length===0,
  reported_native_image_is_only_future_binding:C.reported_native_image,
  original_XZ_decoded_here:false,original_member_bodies_received_here:false,
  original_qualification_recomputed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
