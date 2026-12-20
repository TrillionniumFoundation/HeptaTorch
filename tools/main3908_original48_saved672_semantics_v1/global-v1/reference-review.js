function createMain3908Original48ReferenceReview(U,P,T,K,fixed){
"use strict";
const {need,same}=K,C=K.C,BAD=["timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"];
function root(profile){need(["f32step16","f64step16"].includes(profile),"one original step reference");return K.A+"/historical-reference/"+profile+(profile==="f32step16"?"/original":"/restored/original/reference-step-word");}
function original(profile,docs,name,binary=false){
 const want=C.profiles[profile].reference_originals.complete_original_files[name],d=docs[name];
 need(want&&d&&d.identity,"complete fixed original reference file "+name);same(d.identity,want,"entire historical reference member identity");same(K.local(root(profile)+"/"+name),want,"fixed archive and exact historical reference identity");
 if(binary){need(d.bytes instanceof Uint8Array,"complete arbitrary original reference bytes");same(U.identity(d.bytes),want,"whole received original reference bytes");return d.bytes;}
 need(typeof d.raw==="string","whole original reference JSON text");same(U.identity(d.raw),want,"whole original reference text");return d.value===undefined?P.parse(d.raw,name).value:d.value;
}
function terminal(r,profile,docs){
 need(r&&r.started===true&&r.exit_code===0&&r.stdout_EOF===true&&r.stderr_EOF===true&&r.stderr_bytes===0&&r.timeout_seconds===1200,"all unchanged original fixed-reference process predicates");
 for(const k of BAD)need(!K.truth(r[k]),"all original fixed-reference process refusals "+k);
 for(const n of ["stdout","stderr"]){const b=original(profile,docs,"process/runner."+n,true);same(U.identity(b),{bytes:r[n+"_bytes"],sha256:r[n+"_sha256"]},"entire actual original reference process stream");}
 need(Number.isSafeInteger(r.pid)&&r.pid>0,"original reference actual process identity");
 return r;
}
function reviewProfile(profile,mathMetadata,rowMetadata,docs,restorationRows){
 const spec=C.profiles[profile],r=spec.reference_originals,expected=r.complete_original_files;
 same(Object.keys(docs).sort(),Object.keys(expected).sort(),"all ten complete original reference files without substitution");
 need(Object.keys(docs).length===10&&Object.values(expected).reduce((n,x)=>n+x.bytes,0)===r.complete_original_bytes,"full original reference byte population");
 for(const [name,want]of Object.entries(expected)){const d=docs[name];need(d,"all ten complete original reference documents");same(d.identity,want,"every exact historical reference original");same(K.local(root(profile)+"/"+name),want,"every complete historical original was selected in this exact archive");}
 const outer=original(profile,docs,"report.json"),eleven=original(profile,docs,"actual-provenance/report.json"),runner=original(profile,docs,"process/runner.json"),request=original(profile,docs,"process/request-intent.json");
 need(outer.status===r.outer_status,"exact complete original outer reference status");K.flags(outer,{entire_before_after_custody_equal:true,lock_released_before_native_join:true});
 if(profile==="f32step16")need(outer.all_inputs_unchanged===true,"complete original F32 source inputs unchanged");
 else{
  same([outer.cases,outer.cycles,outer.snapshots,outer.private_files,outer.official_members],[16,128,3168,17467,12567],"all original F64 reference and environment population");
  same(runner,outer.process,"entire separately received original F64 process");same(request,outer.request_intent,"entire separately received original F64 request");
  terminal(outer.process,profile,docs);same(docs["actual-provenance/report.json"].identity,outer.actual_eleven_report,"whole original F64 eleven report");
  same(mathMetadata.actual_process,eleven.actual_process,"same complete original F64 observation process");
 }
 need(eleven.status==="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES","entire original eleven predicate status");
 const checks=eleven.oracle_provenance?.checks;need(checks&&Object.keys(checks).length===11&&Object.values(checks).every(v=>v===true),"all eleven complete unchanged original reference predicates");
 terminal(runner,profile,docs);
 const before=original(profile,docs,"complete-private-before.json",true),after=original(profile,docs,"complete-private-after.json",true);
 need(before.length===after.length,"complete original private snapshot lengths");let firstDifferent=-1;for(let i=0;i<before.length;i++)if(before[i]!==after[i]){firstDifferent=i;break;}need(firstDifferent===-1,"every original private snapshot byte unchanged",{firstDifferent});
 same(U.identity(before),r.historical_custody,"whole fixed historical private snapshot");
 const m=mathMetadata;need(m.status===spec.reference_status&&m.inputs_unchanged===true&&m.rng_unchanged===true,"complete fixed mathematical reference and unchanged inputs");
 same([m.cases,m.cycles,m.snapshots,rowMetadata.length],[16,128,3168,16],"entire fixed reference population");same(m.audit,{process_attempts:0},"complete reference read-only audit");same(m.original_audit,m.audit,"same entire original read-only audit");same(m.case_source,spec.cases,"whole original reference case source");
 same(rowMetadata.map(x=>x.spec),fixed.plans[profile].cases,"every complete original fixed reference case object");
 need(rowMetadata.every(x=>x.status==="PASS_COMPLETE_REFERENCE_OBSERVATION"),"all sixteen complete original reference observations");
 const restored=profile==="f32step16"?[["reassemble","PASS_ALL_TRANSPORT_AND_WHOLE_ARCHIVE_BYTES"],["verify","PASS_ALL10_COMPLETE_REFERENCE_ORIGINALS"]]:[["restore","PASS_COMPLETE_ORIGINALS_REASSEMBLED_AND_RESTORED"]];
 need(Array.isArray(restorationRows)&&restorationRows.length===restored.length,"all actual original restoration reports");
 for(let i=0;i<restored.length;i++){const row=restorationRows[i];need(row.name===restored[i][0]&&row.complete_report.status===restored[i][1],"complete original restoration outcome and order");}
 if(profile==="f64step16"){
  const q=restorationRows[0].complete_report;same([q.records,q.parts,q.unique_blobs],[10,46,9],"all original F64 archive records and parts");
  same(q.audit,{process_attempts:0,Torch_import_attempts:0},"entire original F64 restoration process/import audit");
  K.flags(q,{producer_executed:false,Torch_executed:false,native_executed:false,new_numeric_qualification_granted:false});
 }
 return {profile,root:K.roots().gate+"/"+root(profile),files:Object.fromEntries(Object.entries(expected)),original_outer_report:outer,complete_eleven_predicate_report:eleven,original_process:runner,restoration:restorationRows,historical_physical_records_preserved:true,historical_absolute_paths_preserved:true,current_inodes_claimed_equal_to_history:false,independent_review:{complete_original_reports:10,complete_original_bytes:r.complete_original_bytes,all_original_private_snapshot_bytes_equal:true,historical_private_files_rechecked_here:false,historical_private_environment_recreated:false,actual_Torch_reexecuted:false,archived_reference_fields:14,current_public_fields_qualified_by_this_module:0,global_qualification:"HOLD"}};
}
function restoration(v,profiles){
 K.status(v,"heptatorch.step3884.complete-historical-reference-restoration.v1","PASS_COMPLETE_HISTORICAL_REFERENCE_BYTES_AND_SOURCE_ONLY");
 K.flags(v,{original_qualification_inherited:false,Torch_executed:false,current_native_executed:false,historical_private_files_rechecked_here:false,historical_physical_identity_recreated:false,all_current_restoration_inputs_unchanged:true});
 need(v.original_complete_files===20&&v.original_complete_bytes===58095591&&!K.own(v,"complete_failure"),"all original reference restoration files and byte count");
 T.keys(v.complete_references,["f32step16","f64step16"],"both original restored mathematical references");
 T.keys(v.complete_original_reference_reports,["f32step16","f64step16"],"both complete original restored context sets");
 for(const profile of ["f32step16","f64step16"]){
  const p=C.profiles[profile],r=p.reference_originals,review=profiles[profile];need(review&&review.profile===profile,"complete independent original reference scope");
  const expected={path:K.roots().gate+"/"+root(profile)+"/"+r.mathematics_relative_path,identity:p.reference,historical_publication:C.historical_publication,original_reports:10,complete_original_bytes:r.complete_original_bytes,source_cases:p.cases,original_private_custody:r.historical_custody,fresh_Torch_executed:false,historical_private_environment_recreated:false};
  same(v.complete_references[profile],expected,"every original restored reference descriptor field");
  const comparable={...review};delete comparable.independent_review;delete comparable.profile;
  same(v.complete_original_reference_reports[profile],comparable,"all separately read original reference reports equal whole restoration embedding");
 }
 return {status:"PASS_ALL20_COMPLETE_ORIGINAL_REFERENCE_REPORTS_AND_RESTORATION_ONLY",whole_original_restoration:K.local(K.A+"/historical-reference/report.json"),complete_references:v.complete_references,complete_profile_reviews:profiles,complete_input_census:K.inputMap(v.complete_inputs),actual_Torch_reexecuted:false,historical_environment_reopened:false,historical_only:true,application_numeric_qualification:false,global_qualification:"HOLD"};
}
function original16(m,rows,documents){
 const sub=fixed.original16_contract,prefix=K.A+"/original-adam16/historical-reference",expected=sub.reference_observed_files;
 same(Object.keys(documents).sort(),Object.keys(expected).sort(),"all seven complete original Adam16 reference files");
 function doc(name,binary=false){const d=documents[name];need(d&&d.identity,"complete original16 reference member");same(d.identity,expected[name],"exact original16 reference file identity");same(K.local(prefix+"/"+name),expected[name],"same whole archive original16 reference member");
  if(binary){need(d.bytes instanceof Uint8Array,"whole original16 reference stream");same(U.identity(d.bytes),d.identity,"entire original16 reference stream bytes");return d.bytes;}
  need(typeof d.raw==="string","whole original16 reference JSON");same(U.identity(d.raw),d.identity,"whole original16 reference JSON identity");return d.value===undefined?P.parse(d.raw,name).value:d.value;}
 const o=doc("report.json"),p=doc("actual-provenance/report.json"),runner=doc("process/runner.json"),request=doc("process/request-intent.json");
 need(o.status==="PASS_FIXED_TORCH_ADAM_DEFAULT_STEP_PUBLIC16_AND_FULL_CUSTODY","complete historical original16 outer report");
 K.flags(o,{all_inputs_unchanged:true,entire_before_after_custody_equal:true,lock_released_before_native_join:true});
 same([o.private_files,o.official_members,o.cases,o.cycles,o.snapshots],[17467,12567,16,128,3104],"entire historical original16 reference population");
 same(o.source_manifest,sub.files["reference-source/source-index.json"],"whole original16 fixed reference source index");
 same(runner,o.process,"whole original16 saved process");same(request,o.request_intent,"whole original16 saved request");
 need(runner.started===true&&runner.exit_code===0&&runner.stdout_EOF===true&&runner.stderr_EOF===true&&runner.stderr_bytes===0&&runner.timeout_seconds===1200,"all original16 reference process predicates");
 for(const k of BAD)need(!K.truth(runner[k]),"all historical original16 process refusals "+k);
 for(const n of ["stdout","stderr"])same(U.identity(doc("process/runner."+n,true)),{bytes:runner[n+"_bytes"],sha256:runner[n+"_sha256"]},"entire original16 reference process stream");
 const custody={bytes:12793915,sha256:"8b2bd029ee375d5f916a118fed2ee74b9b013433216cc327682c9bd086ba64fd"};
 same({bytes:o.before.bytes,sha256:o.before.sha256},custody,"whole originally recorded private-before identity");same({bytes:o.after.bytes,sha256:o.after.sha256},custody,"whole originally recorded private-after identity");
 same(documents["actual-provenance/report.json"].identity,o.actual_eleven_report,"whole historical original16 eleven report");same(sub.fixed_reference,o.actual_adam_default_step_report,"entire unchanged original16 mathematical reference");
 const a=p.actual_process;
 need(p.status==="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES","all eleven original16 reference predicates status");
 same(m.actual_process,a,"same entire actual reference process");same(m.original_eleven_report,o.actual_eleven_report,"same complete original eleven identity");
 need(a.pid===runner.pid,"same actual original reference process PID");same(a.argv,runner.argv,"whole original actual/runner argv");same(a.argv,request.argv,"whole original actual/intent argv");same(a.cwd,request.cwd,"same original actual working directory");
 same(a.flags,{dont_write_bytecode:1,isolated:0,no_site:0,optimize:0},"entire original private reference interpreter flags");
 const checks=p.oracle_provenance?.checks;need(checks&&Object.keys(checks).length===11&&Object.values(checks).every(x=>x===true)&&p.oracle_provenance.status==="PASS","all eleven complete unchanged historical predicates");
 need(p.all_complete_source_inputs_unchanged===true&&p.actual_cpu_capability==="AVX2"&&p.torch_threads===1,"original16 historical complete-input and CPU predicates");same(p.audit,{process_attempts:0},"entire original16 provenance audit");
 need(p.oracle_provenance.observed.version==="2.15.0+cpu"&&p.oracle_provenance.observed.git_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","whole original fixed official build distinct from inventory commit");
 need(m.status==="OBSERVED_FIXED_TORCH_ADAM_DEFAULT_STEP_PUBLIC16"&&m.cases===16&&m.cycles===128&&m.snapshots===3104&&rows.length===16,"all complete original16 mathematical observations");same(m.case_source,sub.fixed_case_source,"whole original16 reference plan");same(m.audit,{process_attempts:0},"entire original16 math audit");same(m.original_audit,m.audit,"entire original16 original audit");
 same(m.source_manifest,o.source_manifest,"same original reference source index");same(m.observer,sub.files["reference-source/driver.py"],"complete original reference observer");same(m.original_tensor_fields,fixed.plans.original16.original_tensor_fields,"all fourteen original reference fields");
 need(m.rng_unchanged===true&&m.inputs_unchanged===true,"original16 RNG and inputs unchanged");same(m.runtime_profile,o.runtime_profile,"complete original recorded runtime custody");
 same(rows.map(r=>r.spec),fixed.plans.original16.cases,"all complete original16 reference case objects");need(rows.every(r=>r.status==="PASS_COMPLETE_REFERENCE_OBSERVATION"),"all complete original16 successful reference rows");
 return {status:"PASS_ALL7_COMPLETE_ORIGINAL16_HISTORICAL_REFERENCE_REPORTS_ONLY",complete_historical_scope:{fixed_complete_reference:sub.fixed_reference,fixed_complete_outer:expected["report.json"],private_custody_identity:custody,complete_original_private_before:o.before,complete_original_private_after:o.after,original_reported_private_files:17467,original_reported_official_members:12567,actual_Torch_reexecuted:false,original_private_environment_reopened:false,original_process_paths_relocated:false,historical_only:true,source_fields_and_numeric_policy_unchanged:true},complete_eleven_predicates:p.oracle_provenance,complete_original_runner:runner,complete_original_request:request,original_private_snapshot_bodies_in_seven_file_set:false,current_private_environment_revalidated:false,application_numeric_qualification:false,global_qualification:"HOLD"};
}
return Object.freeze({root,reviewProfile,restoration,original16});
}
