function review3908DptrNativeInterfaces(I,U){
"use strict";
const checks=[],id=x=>U.identity(x),canon=x=>JSON.stringify(sort(x)),eq=(a,b)=>canon(a)===canon(b);
function sort(x){return Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x;}
function ck(v,label,detail){if(!v){const e=new Error(label);e.completed=checks.length;e.detail=detail;throw e;}checks.push({label,ok:true,...(detail===undefined?{}:{detail})});}
function includes(raw,fragments,label){for(const s of fragments)ck(raw.includes(s),label+" / "+s);}
function body(raw,name){
 const marker="def "+name+"(",at=raw.indexOf(marker);ck(at>=0&&raw.indexOf(marker,at+1)<0,"one complete Python function "+name);
 const start=raw.lastIndexOf("\n",at)+1;let end=raw.length,afterHeader=raw.indexOf("\n",at)+1;
 for(let p=afterHeader;p<raw.length;){const q=raw.indexOf("\n",p),e=q<0?raw.length:q+1,line=raw.slice(p,e);if(line.trim()&& !/^[ \t]/.test(line)&&!line.startsWith("#")){end=p;break;}p=e;}
 return raw.slice(start,end).trimEnd()+"\n";
}
function inverse(label,row){
 let f=row.complete_before, r=row.complete_after;
 ck(typeof f==="string"&&typeof r==="string",label+" complete before/after");
 for(const e of row.edits){
  const prior=e.before_source||e.whole_before,next=e.after_source||e.whole_after;
  ck(eq(id(f),prior),label+" full forward input "+checks.length);
  if(Number.isInteger(e.at)){ck(f.slice(e.at,e.at+e.before.length)===e.before,label+" exact forward coordinate");f=f.slice(0,e.at)+e.after+f.slice(e.at+e.before.length);}
  else {let positions=[],at=0;while((at=f.indexOf(e.before,at))>=0){positions.push(at);at+=e.before.length;}ck(eq(positions,e.positions)&&positions.length===e.occurrences,label+" all exact occurrences");f=f.split(e.before).join(e.after);}
  ck(eq(id(f),next),label+" full forward output");
 }
 ck(f===row.complete_after,label+" whole forward");
 for(const e of [...row.edits].reverse()){
  ck(eq(id(r),e.after_source||e.whole_after),label+" full reverse input");
  if(Number.isInteger(e.at)){ck(r.slice(e.at,e.at+e.after.length)===e.after,label+" exact reverse coordinate");r=r.slice(0,e.at)+e.before+r.slice(e.at+e.after.length);}
  else {const delta=e.after.length-e.before.length;for(let j=e.positions.length-1;j>=0;j--){const at=e.positions[j]+j*delta;ck(r.slice(at,at+e.after.length)===e.after,label+" reverse occurrence");r=r.slice(0,at)+e.before+r.slice(at+e.after.length);}}
  ck(eq(id(r),e.before_source||e.whole_before),label+" full reverse output");
 }
 ck(r===row.complete_before,label+" whole reverse");
}
const S=I.stages,ns=I.namespaces;
const N=S.contract.result.complete_files,A=S.app.result.complete_files,X=S.archive.result.complete_files,W=S.workflow.result;
const nc=JSON.parse(N["contract.json"]),ac=JSON.parse(A["contract.json"]),xc=JSON.parse(X["contract.json"]);
const oldn=JSON.parse(S.contract.input.complete_parent_contract),olda=JSON.parse(S.app.input.complete_parent_files["contract.json"]),oldx=JSON.parse(S.archive.input.complete_parent_contract);
const q=JSON.parse(N["source-qualification.json"]),plan=JSON.parse(I.source.plan),manifest=JSON.parse(I.source.preflight_manifest);
ck(eq(S.core.result.complete_files,S.contract.input.complete_core_files),"all16 core outputs are exact contract inputs");
ck(S.app.input.complete_native_contract===N["contract.json"],"app consumes whole native contract");
ck(S.archive.input.complete_native_contract===N["contract.json"]&&S.archive.input.complete_application_contract===A["contract.json"],"archive binds both complete current contracts");
ck(eq(S.archive.input.complete_application_files,A),"archive all55 application source inputs");
ck(eq(S.workflow.input.native_files,N)&&eq(S.workflow.input.app_files,A)&&eq(S.workflow.input.archive_files,X),"workflow derives from all79 exact production inputs");
const all=[...Object.entries(N).map(([name,raw])=>({path:ns.native+"/"+name,raw})),...Object.entries(A).map(([name,raw])=>({path:ns.app+"/"+name,raw})),...Object.entries(X).map(([name,raw])=>({path:ns.archive+"/"+name,raw})),{path:ns.workflow,raw:W.complete_after}];
ck(Object.keys(N).length===19&&Object.keys(A).length===55&&Object.keys(X).length===5&&all.length===80,"exact19+55+5+1 full production population");
ck(I.production_roster.length===80&&new Set(I.production_roster.map(r=>r.path)).size===80,"unique80 immutable output paths");
for(let i=0;i<all.length;i++){
 const r=I.production_roster[i];ck(r.path===all[i].path&&eq({bytes:r.bytes,sha256:r.sha256},id(all[i].raw))&&/^[0-9a-f]{40}$/.test(r.blob),"complete source output path and identity "+i,{path:r.path,identity:id(all[i].raw)});
}
ck(I.roster_correction.production_body_changes===0&&I.roster_correction.complete_changes.length===24&&eq(I.roster_correction.complete_after,I.production_roster),"all24 old publication paths corrected without source changes");
for(const[prefix,files,c]of[[ns.native,N,nc],[ns.app,A,ac],[ns.archive,X,xc]]){
 ck(Object.keys(c.local_inputs).length===Object.keys(files).length-1,"all local inputs except contract "+prefix);
 for(const[n,p]of Object.entries(c.local_inputs))ck(eq(id(files[n]),p),"whole local contract pin "+prefix+"/"+n);
}
for(const[n,row]of Object.entries(S.core.result.complete_derivations)){ck(row.complete_before===(n==="source_preflight.py"?S.core.input.current_preflight:S.core.input.native[n]),"core exact complete parent "+n);ck(row.complete_after===N[n],"core exact complete current "+n);inverse("native "+n,row);}
ck(N["qualified-linker.json"]===S.core.input.native["qualified-linker.json"]&&N["native-build-edits.json"]===S.core.input.native["native-build-edits.json"],"complete original qualified linker and builder delta retained");
for(const key of ["base_inputs","limits","source_partition_limits","source_packing_limits","compiler","linker","qualified_streamed_linker","streamed_linker_source","recorded_builder","source_checker_tools","original_scoped_parser","complete_forwarder_names","Owner_source","RNG_source","Owner_imports","original_toolchain_phase_timeout_seconds","outer_phase_timeout_seconds","native_tool_timeout_seconds","job_timeout_minutes","expected_application_compiler_linker_children","current_fresh_linker_native_children","units","total_native_defined_functions","functions","global_exports","original_protocols_64_65_66_unchanged"])
 ck(eq(nc[key],oldn[key]),"unchanged entire native bound "+key);
ck(nc.functions===3908&&nc.units===64&&nc.total_native_defined_functions===3936&&nc.Owner_imports===21,"exact original core/support/Owner populations");
ck(eq(nc.candidate,plan.source)&&eq(nc.candidate,ac.source)&&eq(nc.candidate,xc.source),"one entire candidate source throughout");
ck(nc.source_call_prediction.all_calls===43583&&nc.source_call_prediction.external_calls===31671&&nc.source_call_prediction.original_strict_threshold===32768&&nc.source_call_prediction.original_global_prediction_accepted===true,"unchanged strict source prediction with actual new count");
ck(nc.parent_original_global_source_prediction.external_calls===32732&&nc.parent_original_global_source_prediction.accepted===true&&nc.historical3884_original_global_source_prediction.external_calls===40265&&nc.historical3884_original_global_source_prediction.accepted===false,"distinct original3908 accepted and3884 refused source");
ck(nc.capacity_boundary.maximum_additional_external_calls_before_rejection===1096&&nc.capacity_boundary.objects_used===nc.capacity_boundary.objects_limit&&nc.capacity_boundary.future_extension_capacity_qualified===false,"capacity bound remains64 objects with1096 call margin only");
ck(nc.dptr_inline_cost.extra_source_calls===0&&nc.dptr_inline_cost.inline_sites===1061&&nc.dptr_inline_cost.edited_functions===642&&nc.dptr_inline_cost.current_instructions-nc.dptr_inline_cost.original_instructions===10610&&nc.dptr_inline_cost.speedup_claim===false&&nc.dptr_inline_cost.same_workload_performance===null,"explicit instruction increase and unmeasured runtime costs");
ck(Object.keys(manifest.inputs).length===294,"complete294 source-preflight input population");
for(const[p,pin]of Object.entries(manifest.inputs))ck(eq(nc.repository_inputs[p],pin),"native preserves full preflight input "+p);
ck(Object.keys(nc.repository_inputs).length===340&&Object.keys(W.complete_native_source_pins).length===359,"all340 repository plus19 native workflow inputs");
for(const[p,pin]of Object.entries(nc.repository_inputs))ck(eq(W.complete_native_source_pins[p],pin),"workflow exact repository pin "+p);
for(const[n,raw]of Object.entries(N))ck(eq(W.complete_native_source_pins[ns.native+"/"+n],id(raw)),"workflow exact native output pin "+n);
ck(nc.source_publication_commit===null&&nc.source_preparation_publication_commit===null&&nc.native_execution_enabled===false&&ac.execution_enabled===false&&W.workflow_enabled===false,"disabled source publication/actual/native state");
ck(eq(q,nc.source_preflight_actual_receipt)&&eq(q,ac.source_preflight_actual_receipt)&&q.publication===null&&q.actual_CPython_source_report_qualification===false&&q.complete_reports_independently_received===false,"full pending source receipt is not official-status qualification");
for(const file of ["archive.py","cold.py","compose.py","custody.py","linker.py","native_build.py","relocations.py","run.py","source.py","source_receipt.py","stage.py"]){
 ck(N[file].includes('hashlib.sha256(_common_raw).hexdigest() != "'+id(N["common.py"]).sha256+'"'),"complete native common pin "+file);
}
const context=JSON.parse(N["source-preflight-context-edits.json"]);
ck(context.edits.length===2,"only two original supervised-context edits");
ck(S.core.input.current_preflight===I.source.verify,"corrected source verifier entire beforeimage");
ck(I.source.verify.includes('raise ValueError("main3908 dptr-inline source preflight: " + reason)'),"corrected preflight quote retained");
includes(N["compose.py"],["receipt_reader.verify(inputs, contract)","verifier.before(common.ROOT, output, manifest)","status = preparer.main()","finally:\n        sys.argv = original_argv","verifier.after(common.ROOT, output, manifest)",'report["complete_fixed_inputs"] == 294','report["actual_dptr_inline_composition_executed"] is True'],"whole original source invocation");
includes(I.source.prepare,['parent_module.main()','source_report, source_parts = C.compose(parent_source, source_output, inputs)','build_status = P.build.main(build_argv)','source_report=source_parts["whole"]','complete_original_partition_report=partition_report','complete_original_build_report=build_report','parent_original_global_prediction_accepted=True'],"actual preparer provider fields");
includes(N["source.py"],['report["complete_parent_unit_bindings"] == composition["complete_original_units"] == expected_parent','report["complete_candidate_unit_bindings"] == composition["complete_candidate_units"] == expected_current','changed=row["source"] != parent_plan["unit_roster"][i]["source"]','sum(row["changed"] for row in expected_current) == 23','prepared["source_report_parts"] == parts["complete_index"]','report["current_facts_raw"] == identity(facts_raw)','report["current_facts_canonical"] == identity(facts_canonical)','old_fact["ABI"] == new_fact["ABI"]','len(expected_rows) == 3936','prepared["original_parent_inputs"] == expected_parent_rows','historical["original_global_prediction_accepted"] is False'],"complete source consumer fields");
includes(I.source.compose,['unit_bindings.append(dict(ordinal=ordinal,name=row["name"],source=pin(raw),changed=changed))','complete_original_units=old_unit_bindings','complete_candidate_units=unit_bindings','complete_parent_unit_bindings=old_unit_bindings','complete_candidate_unit_bindings=unit_bindings','current_facts_raw=pin(inputs["facts.json"])','current_facts_canonical=pin(encode(rebuilt))','complete_scoped_calls=calls','complete_support=dict(owners=OWNER,rng03=RNG,Owner_imports=21)'],"actual composer provider fields");
includes(N["source_receipt.py"],['len(roster["complete_original_files"]) == 17','set(reports) == set(REPORTS)','q["source_publication"] == contract["source_publication_commit"]','run["head_sha"] == q["head_sha"] == q["source_publication"]','identity(whole) == row["identity"]','q["original_missing_reports"] == ["prepared/failure.json"]','q["original_export_EOF"]["files"] == 17','q["exact_transport_status"].startswith("PASS_")','q["exact_semantic_status"].startswith("PASS_")','complete_original_reports=report_pins, complete_evidence=evidence_pins','native_image=None, native_executed=False'],"complete actual source qualification boundary");
ck((N["source_receipt.py"].slice(N["source_receipt.py"].indexOf("REPORTS = ("),N["source_receipt.py"].indexOf("\n\n\ndef verify")) .match(/"[^"]+\.json"/g)||[]).length===17,"all17 exact actual report names");
for(const s of ["functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies","source_sha256"])ck(N["source.py"].includes('"'+s+'"'),"complete original partition field "+s);
includes(N["run.py"],['NORMAL = ("source", "linker-source", "toolchain", "streamed-a", "streamed-b", "linker-bind", "cold")','"custody": ("custody/result.json", "PASS_ATTEMPTED_TOOLCHAIN_INPUT_CUSTODY")','PASS_MAIN3908_DPTR_INLINE_FROZEN64_SOURCE_ADMISSION_ONLY','PASS_EXACT_MAIN3908_DPTR_INLINE_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY','PASS_COMPLETE_MAIN3908_DPTR_INLINE_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY'],"seven original native stages then custody");
includes(N["cold.py"],['actual_ELF_relocation_rows"] == 31671','actual_ELF_relocation_rows_per_cold=31671','application_compiler_linker_children=total','contract["expected_application_compiler_linker_children"] == 130'],"new full actual ELF/source population");
includes(N["relocations.py"],['31671','32768'],'actual unchanged strict relocation gate');
const ledger=S.app.result.complete_source_derivation,oldfiles=S.app.input.complete_parent_files;
for(const row of ledger.complete_derived_sources){ck(row.complete_before===oldfiles[row.name]&&row.complete_after===A[row.name],"complete app parent/current "+row.name);inverse("application "+row.name,row);}
ck(ledger.complete_derived_sources.length===16&&ledger.complete_unchanged_sources.length===36,"exact16 changed and36 unchanged parent application inputs");
for(const n of ledger.complete_unchanged_sources)ck(A[n]===oldfiles[n],"entire unchanged application source "+n);
ck(eq(JSON.parse(A["inline-source-derivation.json"]),ledger),"complete inline source ledger retained in production");
for(const profile of ["f32step16","f64step16","original16"]){
 ck(A[profile+"/cases.json"]===oldfiles[profile+"/cases.json"],"all original cases exact "+profile);
 ck(body(A[profile+"/native.py"],"observe")===body(oldfiles[profile+"/native.py"],"observe"),"entire original numeric observer "+profile);
}
for(const key of ["comparison","public_fields","archived_reference_fields","original_resource_limits","effective_resource_child_timeout_seconds","outer_phase_timeout_seconds","original_wire_request_response_timeout_seconds","original_wire_finish_timeout_seconds","original_comparator_negative_controls","profiles","historical_inputs","historical_git_blobs","historical_sparse_paths","historical_reference","expected_populations","combined_expected_populations"])
 ck(eq(ac[key],olda[key]),"complete original behavior bound "+key);
ck(ac.combined_expected_populations.both_images.cases===96&&ac.combined_expected_populations.both_images.cycles===768&&ac.combined_expected_populations.both_images.snapshots===18880&&ac.combined_expected_populations.both_images.fields===226560&&ac.combined_expected_populations.both_images.frames===75968,"entire original48x2 numerical population");
ck(eq(ac.native_producer.contract,id(N["contract.json"]))&&eq(ac.source_contract,id(N["contract.json"]))&&ac.native_producer.namespace===ns.native,"whole current app native contract and namespace");
for(const profile of ["f32step16","f64step16"]){const l=JSON.parse(A[profile+"/source-lock.json"]);ck(l.files.length===6,"complete six-file profile "+profile);for(const r of l.files)ck(eq({bytes:r.bytes,sha256:r.sha256},id(A[profile+"/"+r.path])),"current whole profile lock "+profile+"/"+r.path);}
const sub=JSON.parse(A["original16/contract.json"]),oldsub=JSON.parse(oldfiles["original16/contract.json"]);
ck(Object.keys(sub.files).length===23&&eq(Object.keys(sub.files).sort(),Object.keys(oldsub.files).sort()),"all23 original16 inputs");
for(const[n,p]of Object.entries(sub.files))ck(eq(id(A["original16/"+n]),p),"whole original16 file "+n);
for(const key of ["reference_observed_files","fixed_reference","fixed_case_source","original_reference_source_commit","original_reference_files","historical_reference_only","original_private_environment_reopened","actual_Torch_reexecuted","original_observer","original_strict_reader","original_wire","original_resource_runner","staged_source_map","comparison","original_resource_limits","original_observer_outer_timeout_seconds","original_public_command_timeout_seconds","original_public_EOF_timeout_seconds","current_controller_outer_phase_timeout_seconds","planned_per_image","planned_images","planned_native_case_processes","planned_actual_reference_processes","actual_native_case_processes","actual_comparison_reports","original_profile_publication","original_profile_contract","original_c55d_failure_reclassified"])
 ck(eq(sub[key],oldsub[key]),"entire original16 source/reference/resource field "+key);
ck(eq(sub.native_contract,id(N["contract.json"]))&&eq(sub.actual_source_preflight,q)&&sub.execution_enabled===false,"new original16 source lineage remains disabled");
for(const name of ["original16/controller.py","original16/archive.py"])ck(A[name].includes(id(A["original16/build_admission.py"]).sha256)&&A[name].includes(String(id(A["original16/build_admission.py"]).bytes)),"complete original16 binding consumer "+name);
includes(A["build_admission.py"],['len(R.NORMAL)==7','runtime_compiler_linker_children=130','fresh_linker_children=8','units_per_cold=64','len(compared)==132','actual_ELF_relocation_rows_bound_per_cold=31671','actual_ELF_relocation_rows_independently_counted_here=False'],"full behavior image/readback interface");
includes(A["controller.py"],["PASS_CURRENT3908_DPTR_INLINE_ORIGINAL32_AND_ORIGINAL_ADAM16_ON_BOTH_COLD_IMAGES",'"'+ns.app+'"'],"new application registry status");
includes(A["check_source.py"],['old["local_inputs"]==parent["files"]','len(parent["files"])==53','len(c["local_inputs"])==54','original.main()','finally:sys.argv=previous','prior["status"]=="PASS_COMPLETE_MAIN3908_ORIGINAL48_APPLICATION_SOURCE_ONLY"','q["complete_reports_independently_received"] is True','sub["source_preflight_publication"]==q["publication"]'],"exact parent source gate and complete new actual receipt");
inverse("archive full driver",S.archive.result.complete_driver_derivation);
inverse("archive complete source check",S.archive.result.complete_source_check_derivation);
for(const n of ["files_below","bounded_read","ranges","encode","chunks","export_reports"])ck(body(X["archive_windows.py"],n)===body(N["archive.py"],n),"entire original archive function "+n);
ck(body(X["archive_windows.py"],"source_controls")===body(S.archive.input.complete_parent_driver,"source_controls"),"all original32 source-control cases unchanged");
ck(eq(xc.original_limits,oldx.original_limits)&&eq(xc.window_limits,oldx.window_limits)&&xc.source_controls_expected===32,"all original file/total/stream/chunk and each-window budgets unchanged");
ck(xc.original_limits.global_encoded_characters===4194304&&xc.window_limits.encoded_characters_including_all_indices===4194304&&xc.window_limits.index_raw_bytes===65536&&xc.window_limits.index_encoded_reserve===131072,"strict4MiB including complete indices and reserved index encoding");
ck(xc.original_global_refusal_reclassified===false&&xc.old_native_runs_reclassified===false&&xc.original_native_archive_changed===false&&xc.all_application_bytes_retained_in_original_TAR===true,"prior global refusal and entire actual TAR population retained");
ck(eq(xc.native_contract,id(N["contract.json"]))&&eq(xc.application_contract.identity,id(A["contract.json"])),"both exact archive contract pins");
for(const[n,r]of Object.entries(A))ck(eq(xc.complete_repository_inputs[ns.app+"/"+n],id(r)),"archive whole application source "+n);
for(const[n,r]of Object.entries(X))ck(eq(W.complete_window_source_pins[ns.archive+"/"+n],id(r)),"workflow all5 window source pins "+n);
ck(Object.keys(W.complete_historical_source_pins).length===135,"entire135 original historical inputs retained");
let inv=W.complete_after;
for(const r of [...W.complete_step_derivations].reverse()){ck(eq(id(r.complete_before),r.before)&&eq(id(r.complete_after),r.after),"whole workflow step identities "+r.ordinal);ck(inv.split(r.complete_after).length===2,"unique complete workflow reverse step "+r.ordinal);inv=inv.replace(r.complete_after,r.complete_before);}
ck(inv.split(W.header.complete_after).length===2,"whole workflow header reverse");inv=inv.replace(W.header.complete_after,W.header.complete_before);
ck(inv===W.complete_before&&W.complete_before===S.workflow.input.complete_parent_workflow,"whole18-step workflow inverse");
ck(W.complete_original_step_count===18&&W.complete_current_step_count===18&&eq(W.exact_unchanged_steps,[2,3,4,18]),"all18 steps and four entirely unchanged original steps");
includes(W.complete_after,['if: "false"','timeout-minutes: 360','contents: "read"','--contract-sha256 '+id(N["contract.json"]).sha256,'--transport-contract-sha256 '+id(X["contract.json"]).sha256,'--contract-sha256 '+id(A["contract.json"]).sha256,'--contract-sha256 '+id(X["contract.json"]).sha256,'python3 -I -S -B','compile(raw','PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_DPTR_INLINE_SOURCE_REPORTS_ONLY'],"complete workflow disabled and exact CLI/first compilation pins");
ck(W.complete_after.indexOf("--phase cold")<W.complete_after.indexOf(ns.app+"/controller.py")&&W.complete_after.indexOf(ns.app+"/controller.py")<W.complete_after.indexOf("--phase custody")&&W.complete_after.indexOf("--phase custody")<W.complete_after.indexOf(ns.archive+"/archive_windows.py --base"),"original normal-build then behavior then always-custody/archive ordering");
ck((W.complete_after.match(/if: "always\(\)"/g)||[]).length>0&&W.complete_after.includes("if-no-files-found"),"complete failure-preserving archival path retained");
ck(S.core.result.actual_Python_executed===false&&S.app.result.actual_Python_executed===false&&S.archive.result.actual_archive_executed===false&&W.actual_native_executed===false,"SOURCE review makes no runtime claim");
return {schema:"heptatorch.main3908.dptr-inline.native-original48.finite-interface-source-review.v1",status:"PASS_FINITE_COMPLETE_DPTR_NATIVE_ORIGINAL48_SOURCE_INTERFACES_ONLY",checks,check_count:checks.length,complete_production_files:all.map(r=>({path:r.path,identity:id(r.raw)})),complete_production_roster:id(JSON.stringify(I.production_roster,null,2)+"\n"),source:nc.candidate,original48_case_objects_unchanged:true,original_numeric_observers_and_readers_unchanged:true,original_limits_unchanged:true,complete_source_receipt_required:true,publication_path_correction_preserved:true,actual_Python_executed:false,actual_HIA_executed:false,actual_native_executed:false,actual_Torch_executed:false,actual_archive_executed:false,source_preflight_qualification:"PENDING_COMPLETE_NEW_ACTUAL_REPORTS",native_qualification:"HOLD",numeric_qualification:"HOLD",performance:"NOT_MEASURED",limitations:["This is a complete source derivation and finite interface review; actual CPython parsing and native behavior are not executed here.","Existing whole source HIA/SSA proof is pinned and consumed, not rerun by this interface review.","Future activation must bind the complete new17-report actual source receipt, update every dependent full contract/workflow pin, and retain all old failures."]};
}
