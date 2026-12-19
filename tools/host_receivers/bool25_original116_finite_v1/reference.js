function createBool25ReferenceComparison(S, Owner) {
 "use strict";
 const {need,same,keys,id,hex,unhex,q,pack}=S;
 const FIELDS=Owner.FIELDS;
 const CHECK_NAMES=["python_matches","platform_matches","version_backend_matches","git_matches_oracle_build_pin","distribution_version_matches","direct_url_matches","direct_url_archive_sha256_matches","pip_report_url_matches","pip_report_archive_sha256_matches","pip_report_version_matches","pip_report_requested"];
 function originalEleven(report,lock){
  const p=report.oracle_provenance,o=p.observed,e=lock.oracle,d=o.direct_url||{},download=(o.install_report||{}).download_info||{};
  need(p.status==="PASS"&&p.metadata_error===null&&p.lock_sha256==="ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"&&same(p.expected,e)&&same(p.release_source_equivalence,lock.release_source_equivalence),"exact original reported oracle lock and provenance");
  const checks={
   python_matches:o.python.implementation===e.python.implementation&&same(o.python.version,e.python.version),
   platform_matches:same(o.platform,e.platform),
   version_backend_matches:o.version===e.version&&same(o.backend_versions,e.backend_versions),
   git_matches_oracle_build_pin:o.git_commit===e.git_commit,
   distribution_version_matches:o.distribution_version===e.version,
   direct_url_matches:d.url===e.wheel.url,
   direct_url_archive_sha256_matches:((d.archive_info||{}).hashes||{}).sha256===e.wheel.sha256,
   pip_report_url_matches:download.url===e.wheel.url,
   pip_report_archive_sha256_matches:((download.archive_info||{}).hashes||{}).sha256===e.wheel.sha256,
   pip_report_version_matches:(o.install_report||{}).metadata_version===e.version,
   pip_report_requested:(o.install_report||{}).requested===true
  };
  keys(p.checks,CHECK_NAMES,"all original eleven reported predicate names");
  need(same(p.checks,checks)&&Object.values(checks).every(x=>x===true),"all eleven unchanged predicates recomputed over complete reported observed values");
  return{original_check_names:CHECK_NAMES,complete_checks:checks,input_boundary:"The original complete report's observed metadata and fixed original lock; raw installed wheel/environment inputs are not re-read in this116-member pass.",original_eleven_checks_recomputed_from_reported_observed_values:true,original_eleven_checks_recomputed_from_raw_inputs:false};
 }
 function independentMath(item){
  const r=item.recipe;
  function gather(row,width){
   const raw=unhex(row.physical_hex),count=row.shape.reduce((a,b)=>a*b,1),out=new Uint8Array(count*width);
   need(Number.isSafeInteger(count)&&count>=0&&count<=10000&&row.shape.length===row.strides.length,"fixed original finite geometry");
   for(let i=0;i<count;i++){let remain=i,at=row.offset*width;for(let axis=row.shape.length-1;axis>=0;axis--){need(row.shape[axis]>0,"fixed nonempty gather axis");at+=(remain%row.shape[axis])*row.strides[axis]*width;remain=Math.floor(remain/row.shape[axis]);}need(remain===0&&at>=0&&at+width<=raw.length,"independent whole logical gather extent");out.set(raw.subarray(at,at+width),i*width);}return out;
  }
  const b=gather(r.bool_input,1),logical=Uint8Array.from(b,x=>x===0?1:0),physical=new Uint8Array(r.bool_output.storage_elements);
  for(let i=0;i<logical.length;i++){let remain=i,at=r.bool_output.offset;for(let axis=r.bool_output.shape.length-1;axis>=0;axis--){at+=(remain%r.bool_output.shape[axis])*r.bool_output.strides[axis];remain=Math.floor(remain/r.bool_output.shape[axis]);}need(remain===0&&at>=0&&at<physical.length,"independent Bool output scatter extent");physical[at]=logical[i];}
  need(hex(b)===r.bool_input_logical_hex&&hex(logical)===r.bool_output.logical_hex&&hex(physical)===r.bool_output.physical_hex,"independent Bool zero nonzero complement keeps noncanonical input and exact transposed output");
  const i64=gather(r.i64_input,8),result=pack(Array.from({length:i64.length/8},(_,i)=>BigInt.asUintN(64,~q(i64,i*8))));
  need(hex(result)===r.i64_output.physical_hex&&hex(result)===r.i64_output.logical_hex,"independent full64-bit complement including INT64_MIN");
  return{Bool_input_logical_hex:hex(b),Bool_output_logical_hex:hex(logical),Bool_output_physical_hex:hex(physical),I64_output_hex:hex(result),integer_values_never_converted_through_floating_point:true,mathematics_used_only_as_reader_oracle:true};
 }
 function referenceScope(report,lock,diagnostic,item){
  need(report.schema==="heptatorch.bool-not25.reference.v1"&&report.status==="PASS_BOOL_NOT25_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORY"&&report.Torch_executed===true&&report.native_executed===false&&report.allow_unverified_local===false&&report.cpu_capability==="AVX2"&&report.c10_cpu_capability==="AVX2"&&report.actual_threads===1&&report.actual_version==="2.15.0+cpu"&&report.actual_git_version==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"&&report.complete_official_wheel_after_numerical_program===true,"entire original reference report scope and declared completion");
  need(report.complete_declared_recipes===1&&report.complete_tensor_observations===5&&report.actual_semantic_reference_exceptions===1&&report.native_wire_refusals_retained_without_Torch_translation===2&&report.trajectories.length===1,"entire original reference finite population");
  const checks=originalEleven(report,lock),t=report.trajectories[0],r=item.recipe,labels=item.plan.complete_tensor_observation_labels;
  need(t.name===r.name&&same(t.observations.map(x=>x.label),labels)&&t.complete_constructors.length===3&&t.complete_publication_release_roles.length===5&&t.negative_events.length===3&&t.actual_fixed_Torch_executed===true&&t.native_wire_refusals_not_fabricated===true&&t.unsafe_version_setter_used===false&&t.native_reference_count_qualified_by_Python===false,"entire original fixed Torch trajectory and explicit limits");
  need(same(t.complete_constructors.map(x=>x.role),["bool_input","i64_input","f32_input"]),"whole original constructor roles");
  for(const c of t.complete_constructors){
   const row=r[c.role],b=c.complete_backing,v=c.complete_intermediate_view,a=c.complete_leaf;
   need(c.exact_input_bytes_hex===row.physical_hex&&same(c.operations,["torch.frombuffer(bytearray(physical),dtype)","backing.as_strided(shape,strides,offset)","view.detach()"])&&c.unsafe_version_setter_used===false&&c.original_expected_values_modified===false,"entire original literal constructor provenance");
   need(a.storage_bytes_hex===row.physical_hex&&a.storage_bytes===row.physical_hex.length/2&&same(a.shape,row.shape)&&same(a.strides,row.strides)&&a.storage_offset_elements===row.offset&&a.version===0&&a.requires_grad===false&&a.is_leaf===true&&a.is_view===false,"entire original frombuffer strided detach fields");
   need(b.storage_identity===v.storage_identity&&v.storage_identity===a.storage_identity&&v.is_view===true,"original intermediate view and shared reference storage");
  }
  const input=t.observations[0].tensor,output=t.observations[1].tensor,after=t.observations[2].tensor,survivor=t.observations[4].tensor;
  need(same(input,after)&&input.tensor_identity!==output.tensor_identity&&input.storage_identity!==output.storage_identity&&same(survivor,output)&&t.complete_input_unchanged_by_not===true&&t.output_survived_input_release===true,"complete reference input identity and independent output lifetime");
  need(same(t.complete_publication_release_roles.map(x=>x.role),["f32_input","i64_input","i64_output","bool_input","bool_output"])&&t.complete_publication_release_roles.every(x=>x.action==="del last fixture-owned Tensor reference"&&typeof x.actual_tensor_identity==="string"),"all original reference release roles without interpreting Python counts as native counts");
  const expectedRoles=["reject-reserved-word4","reject-Bool-non-not-action","reject-F32-bitwise-not"];
  need(same(t.negative_events.map(x=>x.label),expectedRoles)&&t.negative_events.every(x=>x.expected_native_status===7)&&t.negative_events.slice(0,2).every(x=>x.wire_protocol_refusal_not_translated_to_Torch===true&&!Object.hasOwn(x,"actual_exception")),"two exact wire-only refusals are not fabricated Torch exceptions");
  const e=t.negative_events[2];need(e.actual_exception.is_RuntimeError===true&&typeof e.actual_exception.type==="string"&&e.actual_exception.type.length>0&&typeof e.actual_exception.message==="string"&&e.actual_all_tensors_unchanged===true&&same(e.actual_all_tensors_before,e.actual_all_tensors_after)&&e.native_status_not_invented_for_Torch===true,"whole actual semantic F32 refusal and every observed field");
  keys(e.actual_all_tensors_before,["bool_input","bool_output","i64_input","i64_output","f32_input"],"all five live tensors observed around reference refusal");
  for(const [role,index] of [["bool_input",0],["bool_output",1],["i64_output",3]])need(same(e.actual_all_tensors_before[role],t.observations[index].tensor),"whole reference refusal field association "+role);
  const old=report.original_observer_reproductions;
  need(Array.isArray(old)&&old.length===1&&old[0].status==="ORIGINAL_ASSERTION_REPRODUCED"&&old[0].original_verdict_reclassified===false&&old[0].failure.message===diagnostic.original_reference_failure.message,"original failed observer remains original failure");
  const first=old[0].complete_original_observation,saved=diagnostic.complete_original_first_observation,partial=old[0].complete_partial_lifecycle;
  need(first.label===saved.label&&first.label==="bool-input-before"&&FIELDS.every(k=>same(first.tensor[k],saved.tensor[k]))&&first.tensor.device==="cpu"&&saved.tensor.device==="cpu","all original failed fourteen fields preserved separately");
  need(partial.status==="IN_PROGRESS"&&partial.observations.length===1&&partial.negative_events.length===0&&partial.complete_publication_release_roles.length===0&&partial.complete_constructors.length===1,"whole original failed lifecycle stopped before bitwise-not");
  return{reference_report_scope_rechecked:true,complete_original_eleven_reported_predicates:checks,complete_original_failed_observer:first,old_failure_reclassified:false,private_environment_and_official_wheel_raw_custody_recomputed:false};
 }
 function compareTrajectory(actual,reference,item){
  const labels=item.plan.complete_tensor_observation_labels;
  need(actual.name===reference.name&&actual.name===item.recipe.name&&same(actual.observations.map(x=>x.label),labels)&&same(reference.observations.map(x=>x.label),labels),"every original native reference observation role");
  const tensorRows=[];
  for(let i=0;i<labels.length;i++){
   const a=actual.observations[i].comparison,b=reference.observations[i].tensor,fields={};
   for(const k of FIELDS){need(Object.hasOwn(a,k)&&Object.hasOwn(b,k)&&same(a[k],b[k]),"original whole tensor field "+k);fields[k]={native:a[k],reference:b[k],equal:true};}
   need((a.grad_fn!==null)===(b.grad_fn!==null)&&b.device==="cpu","original history presence and actual reference CPU");
   tensorRows.push({label:labels[i],complete_original14_field_comparisons:fields,graph_history_presence_equal:true,reference_device:"cpu"});
  }
  need(actual.public_frames===26&&actual.public_commands===25&&actual.rollback_frames===3&&actual.releases.length===5&&actual.all_three_refusals_atomic===true&&actual.output_survived_input_release===true&&reference.output_survived_input_release===true&&Object.keys(actual.final_empty.seen).length===0&&actual.final_empty.live_nodes.length===0,"all original transport refusals lifetime and empty Owner predicates");
  need(same(actual.refusals.map(x=>[x.label,x.status]),reference.negative_events.map(x=>[x.label,x.expected_native_status])),"every original refusal role without fabricated Torch status");
  const e=reference.negative_events[2];
  need(e.actual_exception.is_RuntimeError===true&&e.actual_all_tensors_unchanged===true&&same(e.actual_all_tensors_before,e.actual_all_tensors_after),"original whole F32 exception state");
  need(reference.unsafe_version_setter_used===false&&reference.complete_constructors.every(x=>x.unsafe_version_setter_used===false&&x.original_expected_values_modified===false),"all original constructor Version policies");
  return{comparison:{compared_complete_tensors:5,compared_original14_fields_per_tensor:14,actual_semantic_reference_exceptions:1,native_wire_only_refusals:2,complete_refusal_roles_compared:true,complete_lifetime_roles_compared:true,new_image_only:true},complete_tensor_rows:tensorRows};
 }
 return Object.freeze({independentMath,referenceScope,compareTrajectory,CHECK_NAMES});
}
