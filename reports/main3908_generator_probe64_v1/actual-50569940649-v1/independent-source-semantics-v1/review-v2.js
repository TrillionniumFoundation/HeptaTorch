async function reviewGenerator64ActualSource(fixed, io, U, G, parseJSON, makeSupport, smallReview, compositionReview) {
  "use strict";
  const S=makeSupport(U,parseJSON),{need,equal,keys}=S;
  const expectedNames=["common.py","compose.py","preflight.py","export.py","contract.json","workflow.yml","builder.py","native-contract.json","original-plan.json","original-generator-manifest.json","original-restore-helper.py","lossless-json.js","byte-ready.json","byte-roster.json","official:run","official:jobs","official:artifacts","transport-reception.json","complete-export-log-line.json","export-EOF-log-line.json","report:syntax.json","report:input-custody-before.json","report:restoration.json","report:original-source.json","report:composition.json","report:qualification-plan.json","report:controls.json","report:source-check.json","report:input-custody-after.json","report:result.json","report:workflow-context.json"];
  need(fixed.schema==="heptatorch.generator64.actual-independent-source-semantics-input.v1"&&fixed.source_publication==="f47a10a14a56d94739ee0e7d3570b08c2a1d01bf"&&fixed.byte_publication==="5334a1e27c3c99a9f5ec080b04848735d4adf5db"&&fixed.run===50569940649&&fixed.job===156039285540&&fixed.workflow===460951084&&fixed.attempt===1,"exact immutable actual input");
  equal(fixed.complete_input_order,expectedNames,"exact full input order");equal(Object.keys(fixed.complete_inputs).sort(),expectedNames.slice().sort(),"exact complete input set");
  equal(fixed.forbidden_reads,["original-job-log","original-streams","original-XZ-or-artifact","aggregate-HIA-parts"],"explicit no-repeat read scope");
  need(fixed.original_logs_read_here===0&&fixed.original_streams_decoded_here===0,"zero original log or stream reads");
  const readRoster=[],seen=new Set();
  async function read(name){
    need(!seen.has(name),"one whole frozen input read "+name);const pin=fixed.complete_inputs[name];need(pin&&/^[a-f0-9]{40}$/.test(pin.blob_sha),"bound whole input Git "+name);
    const raw=await io.read_complete(name,pin);
    need(typeof raw==="string","complete UTF8 frozen input "+name);equal(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256},"whole bytes/SHA "+name);equal(G(raw,U),pin.blob_sha,"whole Git blob "+name);
    readRoster.push({name,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});seen.add(name);return raw;
  }
  const R=Object.create(null),large=new Set(["report:original-source.json","report:qualification-plan.json"]);
  for(const name of expectedNames)if(!large.has(name))R[name]=await read(name);
  const Q=smallReview(R,fixed,S,U,G),{C,P}=Q;
  const composition=compositionReview(S.parse(R["report:composition.json"],"composition.json"),Q.restoration,C,P,S,U);
  let mark=S.audit.check_count,raw=await read("report:original-source.json"),original=S.parse(raw,"original-source.json");raw=null;
  keys(original,["aggregate_is_reassembled_in_memory","aggregate_physical_file_claimed","complete_original_facts","complete_original_source_parts","original64_cold_build_inputs_modified","original_check_sources_called_without_native_main","original_check_sources_summary","original_support_pins","schema","source","whole_original_manifest"],"entire original source report");
  need(original.schema==="heptatorch.main3908.generator-probe64.original-source.v1"&&original.aggregate_is_reassembled_in_memory===true&&original.aggregate_physical_file_claimed===false&&original.original64_cold_build_inputs_modified===false&&original.original_check_sources_called_without_native_main===true,"complete original source-only assertions");
  equal(original.source,C.source,"entire original aggregate identity");equal(original.complete_original_source_parts,C.source_parts,"all five original contiguous parts");
  let offset=0;for(let i=0;i<5;i++){const p=original.complete_original_source_parts[i];need(p.ordinal===i&&p.offset===offset&&p.kind==="aggregate-source","original source part ordering "+i);const pin=C.repository_inputs[p.path];equal({bytes:p.bytes,sha256:p.sha256,blob_sha:p.blob_sha},{bytes:pin.bytes,sha256:pin.sha256,blob_sha:pin.blob_sha},"all aggregate source input pins "+i);offset+=p.bytes;}equal(offset,C.source.bytes,"original complete aggregate EOF");
  equal(original.whole_original_manifest,P.manifest_raw,"entire original manifest preserved");
  equal(original.original_support_pins,{rng03:P.unit_roster[0].source.sha256,owners:C.Owner_source.sha256},"complete original support source identities");
  equal(original.original_check_sources_summary,{source_sha256:C.source.sha256,functions:3908,blocks:P.manifest.runtime.blocks,instructions:P.manifest.runtime.instructions,units_planned:64,complete_core_bodies_matched:3908,global_exports:3919,module_dependencies:P.module_dependencies},"entire original builder source check result");
  let oldFacts=original.complete_original_facts;
  equal(oldFacts.complete_unit_roster,P.unit_roster,"all complete original64 unit facts");equal(oldFacts.complete_unit_call_metrics,P.complete_unit_call_metrics,"all complete original64 call metrics");equal(oldFacts.module_dependencies,P.module_dependencies,"all original dependencies");
  need(P.complete_grouping.local_clones_used===false&&P.complete_grouping.complete_groups.length===62,"unchanged explicit original62 core groups");
  equal(P.complete_grouping.whole_original_topological_function_order,P.whole_original_topological_function_order,"entire independently pinned core DAG order");
  for(let i=0;i<62;i++)equal(P.complete_grouping.complete_groups[i],oldFacts.complete_unit_roster[i+1].complete_defined_function_order,"complete ordered original grouping "+i);
  need(P.unit_storage_receipts.length===64&&P.manifest.units.length===64,"all64 original physical source mappings");
  for(let i=0;i<64;i++){
    const r=P.unit_roster[i],p=P.unit_storage_receipts[i],m=P.manifest.units[i];
    need(p.ordinal===i&&p.name===r.name&&p.path===r.path&&p.whole_readback===true,"original stored unit ordinal "+i);
    equal({bytes:p.bytes,sha256:p.sha256},r.source,"full original unit storage identity "+i);
    equal(m,{name:r.name,path:r.path,sha256:r.source.sha256},"complete original source-manifest row "+i);
    const input=C.repository_inputs["tools/current_runtime/main3884_call_forwarders_source_v1/"+r.path];
    equal({bytes:p.bytes,sha256:p.sha256,blob_sha:p.blob_sha},{bytes:input.bytes,sha256:input.sha256,blob_sha:input.blob_sha},"actual82 custody to all64 storage "+i);
  }
  equal(oldFacts.complete_body_bindings[63].complete_bodies,composition.owner.bodies,"every actual original Owner whole-body fact independently recomputed");
  const originalAudit=S.facts(oldFacts,"all original64 source body ABI call and provider facts",C.packing_limits,C.original_builder_limits,P.whole_original_topological_function_order);
  need(originalAudit.total_native_defined_functions===3936&&originalAudit.global_exports===3919&&originalAudit.source_call_prediction.all_calls===43583&&originalAudit.source_call_prediction.external_calls===32732,"complete original source population");
  const oldSummary=original.original_check_sources_summary;
  S.stage("complete original source report joins",mark,{original_source:C.source,source_parts:original.complete_original_source_parts,original_check_sources_summary:oldSummary,original_support_pins:original.original_support_pins,complete_source_storage:P.unit_storage_receipts,aggregate_source_bytes_reexecuted_here:false});
  original=null;oldFacts=null;
  mark=S.audit.check_count;raw=await read("report:qualification-plan.json");let variant=S.parse(raw,"qualification-plan.json");raw=null;
  keys(variant,["actual_joint_image","actual_joint_object_bytes","complete_original64_unit_storage","complete_original_standalone_probe_facts","complete_variant_source_facts","joint_compile_is_separate_preparation_not_original71_event","joint_source","object_bytes_limit","original_cold_manifest_is_not_replaced","original_owner_unit_unchanged_as_original_input","original_plan","original_reordered_service_unit_order","original_separate_probe_compile_retained","parent_source","schema","scope","status","unchanged63_inputs"],"entire qualification source plan");
  need(variant.schema==="heptatorch.main3908.generator-probe64.qualification-source-plan.v1"&&variant.status==="PASS_COMPLETE_QUALIFICATION_SOURCE_ONLY"&&variant.actual_joint_image===null&&variant.actual_joint_object_bytes===null,"actual qualification source-only boundary");
  equal(variant.scope,Q.scope,"entire qualification scope");equal(variant.parent_source,C.source,"qualification parent source");equal(variant.original_plan,fixed.complete_inputs["original-plan.json"],"whole original plan locator");
  equal(variant.complete_original64_unit_storage,P.unit_storage_receipts,"complete original64 physical storage untouched");equal(variant.unchanged63_inputs,P.unit_storage_receipts.slice(0,63),"all63 unchanged unit source mappings");
  equal(variant.original_owner_unit_unchanged_as_original_input,C.Owner_source,"original Owner input remains separate");equal(variant.original_reordered_service_unit_order,P.unit_roster.map(r=>r.name).reverse(),"original reverse service uses original64");
  need(variant.original_separate_probe_compile_retained===true&&variant.joint_compile_is_separate_preparation_not_original71_event===true&&variant.original_cold_manifest_is_not_replaced===true&&variant.object_bytes_limit===1048576,"all original compile/event/cold/object boundaries retained");
  equal(variant.joint_source,composition.complete_sources.joint,"joint complete source pin");equal(variant.complete_original_standalone_probe_facts,composition.probe,"whole standalone original probe facts");
  let v=variant.complete_variant_source_facts;
  equal(v.complete_unit_roster.slice(0,63),P.unit_roster.slice(0,63),"all first63 unit facts unchanged");equal(v.complete_unit_call_metrics.slice(0,63),P.complete_unit_call_metrics.slice(0,63),"all first63 call tables unchanged");
  equal(v.complete_unit_roster[63],composition.joint.unit,"full actual joint unit facts");equal(v.complete_unit_call_metrics[63],composition.joint.calls,"full actual joint call counts");equal(v.complete_body_bindings[63],{ordinal:63,unit:"owners_probe",complete_bodies:composition.joint.bodies},"every complete actual joint body ABI and callee fact");
  const variantAudit=S.facts(v,"all joint64 source body ABI call and provider facts",C.packing_limits,C.original_builder_limits,P.whole_original_topological_function_order);
  for(let i=0;i<63;i++){equal(variantAudit.complete_unit_audits[i].complete_bodies_identity,originalAudit.complete_unit_audits[i].complete_bodies_identity,"entire unchanged body table "+i);equal(variantAudit.complete_unit_audits[i].unit_row_identity,originalAudit.complete_unit_audits[i].unit_row_identity,"entire unchanged unit row "+i);}
  need(variantAudit.total_native_defined_functions===3937&&variantAudit.global_exports===3920,"joint exact3937 definitions and3920 providers");
  equal(variantAudit.source_call_prediction,{all_calls:43591,external_calls:32739,strict_limit:32768,actual_ELF_rows_received:false},"all joint source calls and strict original cap");
  equal(variantAudit.source_call_prediction.all_calls,originalAudit.source_call_prediction.all_calls+composition.probe.calls.all_call_sites,"all original plus original probe calls");
  equal(variantAudit.source_call_prediction.external_calls,originalAudit.source_call_prediction.external_calls+composition.probe.calls.predicted_external_call_sites-1,"one and only original step call now local");
  const prediction=variantAudit.source_call_prediction,jointUnit=v.complete_unit_roster[63];
  S.stage("qualification variant and all original-to-joint joins",mark,{source_only_status:variant.status,joint_source:variant.joint_source,unchanged_original_units:63,joint_unit:jointUnit,complete_original_standalone_probe:variant.complete_original_standalone_probe_facts,source_call_prediction:prediction,original_compile_events_preserved:11,original_tool_probe_events_preserved:71,additional_joint_compile_ledger:"SEPARATE_FUTURE_PREPARATION",actual_joint_object:null,actual_joint_image:null});
  variant=null;v=null;
  mark=S.audit.check_count;
  const check=S.parse(R["report:source-check.json"],"source-check.json"),result=S.parse(R["report:result.json"],"result.json"),context=S.parse(R["report:workflow-context.json"],"workflow-context.json");
  const expectedCheck={schema:"heptatorch.main3908.generator-probe64.source-check.v1",status:"PASS_COMPLETE_ORIGINAL_AND_JOINT_SOURCES_ONLY",source:C.source,joint_source:composition.complete_sources.joint,complete_original64_sources_checked:true,original3908_core_bodies_equal:true,all_original63_units_unchanged:true,all10_Owner_bodies_equal:true,complete_original_probe_body_equal:true,actual_source_call_prediction:prediction,actual_joint_unit:jointUnit,whole_original_builder_LIMITS:C.original_builder_limits,original_packing_limits:C.packing_limits,original_aggregate_copies_written:0,original11_compile_count_is_not_reexecuted:true,original71_process_count_is_not_reexecuted:true,scope:Q.scope,audit_counters:Q.counter};
  equal(check,expectedCheck,"every field of the complete original source-check report");
  const reportNames=["input-custody-before.json","restoration.json","original-source.json","composition.json","qualification-plan.json","controls.json","source-check.json","input-custody-after.json"],reportPins=Object.create(null);
  for(const name of reportNames){const p=fixed.complete_inputs["report:"+name];reportPins[name]={bytes:p.bytes,sha256:p.sha256};}
  equal(result,{schema:"heptatorch.main3908.generator-probe64.result.v1",status:"PASS_COMPLETE_GENERATOR_PROBE64_SOURCE_PREFLIGHT_ONLY",official_context:Q.context,source_publication:fixed.source_publication,fixed_parent_commit:C.fixed_parent_commit,contract:U.identity(R["contract.json"]),complete_reports:reportPins,parent_source:C.source,joint_source:composition.complete_sources.joint,actual_source_call_prediction:prediction,complete_units:64,all_inputs_unchanged:true,scope:Q.scope,audit_counters:Q.counter},"every field of the complete persisted final result");
  equal(context,{fixed_parent_commit:C.fixed_parent_commit,native_executed:false,official_context:Q.context,qualification:"HOLD",result_exists:true,schema:"heptatorch.main3908.generator-probe64.source-preflight.workflow-context.v1",source_publication:fixed.source_publication},"entire exporter workflow context");
  S.stage("every final source-check/result/context field",mark,{actual_source_result:result,complete_report_identity_joins:reportPins,actual_scope:Q.scope});
  mark=S.audit.check_count;
  const ready=S.parse(R["byte-ready.json"],"Root complete byte Ready"),roster=S.parse(R["byte-roster.json"],"Root complete byte roster"),receipt=S.parse(R["transport-reception.json"],"Root complete byte reception"),exported=S.parse(R["complete-export-log-line.json"],"original complete export metadata"),eof=S.parse(R["export-EOF-log-line.json"],"original export EOF");
  need(ready.status==="PASS_COMPLETE_REPORT_BYTES_SOURCE_SEMANTIC_REVIEW_PENDING"&&ready.original_run===fixed.run&&ready.original_job===fixed.job&&ready.original_head===fixed.source_publication&&ready.official_conclusion==="success","original byte-only receipt retained");
  need(ready.source_semantics_review_complete===false&&ready.Generator131_activation_authorized===false&&ready.native_or_Torch_executed_here===false&&ready.qualification==="HOLD","original byte-only scope not retroactively changed");
  need(ready.original_full_log_read_calls===1&&ready.original_decode_attempts===1&&ready.original_streams_decoded===25&&ready.original_chunks===94&&ready.original_report_count===11&&ready.original_report_bytes===14349252&&ready.encoded_with_complete_manifest===1329751&&ready.complete_all_files_readback===true,"complete original once-only byte receipt");
  for(const name of ["run","jobs","artifacts"])equal(ready.complete_original_official[name],fixed.complete_inputs["official:"+name],"same complete original official "+name);
  equal(ready.complete_contract,fixed.complete_inputs["contract.json"],"same complete original contract");
  const projectRow=pin=>({blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});
  equal(projectRow(ready.complete_roster),fixed.complete_inputs["byte-roster.json"],"same complete byte roster");equal(projectRow(ready.complete_reception),fixed.complete_inputs["transport-reception.json"],"same complete byte reception");
  need(roster.file_count===roster.files.length&&new Set(roster.files.map(p=>p.path)).size===roster.files.length&&roster.total_bytes===roster.files.reduce((n,p)=>n+p.bytes,0),"entire original byte roster metadata");
  need(receipt.schema==="heptatorch.main3908.generator64.complete-actual-source-report-receipt.v1"&&receipt.status==="PASS_ALL_ORIGINAL_SOURCE_REPORT_BYTES"&&receipt.original_run===fixed.run&&receipt.original_job===fixed.job&&receipt.check_count===150&&receipt.complete_checks.length===150,"entire prior byte reception identity and checks");
  need(receipt.original_streams_decoded===25&&receipt.original_chunks===94&&receipt.native_or_Torch_executed_here===false&&receipt.actual_HIA_compiler_or_linker_executed_here===false&&receipt.Generator131_numerically_qualified===false,"prior receipt actual scope");
  const names=C.report_names.filter(n=>n!=="syntax-failure.json"&&n!=="failure.json");
  equal(exported.files.map(f=>f.path),names,"complete original report export order");equal(Object.keys(ready.complete_original_reports).sort(),names.slice().sort(),"all11 frozen original reports");equal(receipt.complete_report_files.map(f=>f.path),names,"all11 received original reports");
  need(exported.schema===C.complete_export_schema&&exported.status==="COMPLETE_MAIN3908_GENERATOR_PROBE64_SOURCE_PREFLIGHT_REPORT_EXPORT"&&exported.result_exists===true&&exported.native_executed===false,"complete source export status");
  equal(exported.missing,["syntax-failure.json","failure.json"],"only original unused failure reports absent");equal(exported.limits,C.limits,"all original fixed export caps");
  let bytes=0,encoded=0,parts=0,chunks=0;const completeReports=[];
  for(let i=0;i<names.length;i++){
    const name=names[i],file=exported.files[i],prior=receipt.complete_report_files[i],pin=fixed.complete_inputs["report:"+name],rp=ready.complete_original_reports[name];
    keys(file,["identity","parts","path","physical"],"entire exported report row "+name);equal(file.identity,{bytes:pin.bytes,sha256:pin.sha256},"every report whole SHA/length "+name);
    equal(projectRow(rp),pin,"entire frozen original report locator "+name);
    const rows=roster.files.filter(row=>row.path===rp.path);need(rows.length===1,"original report unique publication path "+name);equal(projectRow(rows[0]),pin,"original byte-roster whole binding "+name);
    S.physical(file.physical,pin.bytes,"original complete report physical "+name);need(pin.bytes<=C.limits.single_report_bytes,"unchanged single-report cap "+name);
    keys(prior,["path","identity","complete_original_physical","parts","complete_JSON_parse"],"prior complete received row "+name);equal(prior.identity,file.identity,"prior whole report identity "+name);equal(prior.complete_original_physical,file.physical,"prior full physical report "+name);
    need(Array.isArray(file.parts)&&file.parts.length===Math.ceil(pin.bytes/900000)&&prior.parts.length===file.parts.length,"all whole original report parts "+name);
    let at=0;
    for(let j=0;j<file.parts.length;j++){const p=file.parts[j],q=prior.parts[j];keys(p,["chunk_count","compressed_identity","encoded_characters","end","identity","index","start"],"entire original part metadata "+name+"/"+j);
      need(p.index===j&&p.start===at&&p.end===Math.min(at+900000,pin.bytes)&&p.end>at&&p.identity.bytes===p.end-p.start,"complete contiguous report part "+name+"/"+j);
      S.identity(p.identity,"original part "+name+"/"+j);S.identity(p.compressed_identity,"original compressed part "+name+"/"+j);
      need(p.encoded_characters===4*Math.ceil(p.compressed_identity.bytes/3)&&p.chunk_count===Math.ceil(p.encoded_characters/16384),"exact original encoding/chunk population "+name+"/"+j);
      equal(q,{index:p.index,start:p.start,end:p.end,identity:p.identity,compressed_identity:p.compressed_identity,chunks:p.chunk_count,encoded_characters:p.encoded_characters},"entire prior transport part metadata "+name+"/"+j);
      parts++;chunks+=p.chunk_count;encoded+=p.encoded_characters;at=p.end;
    }
    need(at===pin.bytes,"whole original report EOF "+name);bytes+=pin.bytes;
    const parseRow=S.audit.complete_JSON_parses.find(row=>row.name===name);need(!!parseRow,"independent full JSON parse exists "+name);equal(prior.complete_JSON_parse,parseRow.stats,"complete prior/new parse statistics "+name);
    completeReports.push({name,...pin,physical:file.physical,parts:file.parts.length,complete_JSON_parse:parseRow.stats});
  }
  need(parts===25&&chunks===94&&bytes===14349252&&encoded===1312100,"all original report bytes/streams/chunks");
  equal(exported.total_report_bytes,bytes,"export full raw total");equal(exported.total_encoded_characters,encoded,"export full encoded total");
  need(bytes<=67108864&&encoded<=4194304,"unchanged global report caps");
  const wholeManifest=JSON.stringify(S.sorted(exported),null,2)+"\n";need(/^[\x00-\x7f]*$/.test(wholeManifest),"original export metadata ASCII");
  equal(eof,{all_exported_bytes_unchanged:true,files:11,manifest:U.identity(wholeManifest),status:C.EOF_status},"entire EOF and original on-disk manifest identity");
  need(eof.manifest.bytes===17651&&encoded+eof.manifest.bytes===1329751&&encoded+eof.manifest.bytes<=4194304,"entire original metadata included in same4MiB");
  need(receipt.complete_raw_bytes===bytes&&receipt.complete_encoded_characters===encoded&&receipt.complete_encoded_including_manifest===encoded+eof.manifest.bytes,"all prior complete byte totals");
  S.stage("whole original byte receipt and no-repeat transport joins",mark,{complete_reports:completeReports,original_report_bytes:bytes,original_streams:parts,original_chunks:chunks,encoded_characters:encoded,whole_original_export_manifest:eof.manifest,encoded_with_manifest:encoded+eof.manifest.bytes,original_log_and_streams_read_here:0,original_artifact_bytes_read_here:0,complete_frozen_reports_read_here:11,original_first_metadata_failure_preserved:ready.complete_host_sources.first_plan_failure});
  equal([...seen].sort(),expectedNames.slice().sort(),"all31 complete immutable inputs read exactly once");
  return {
    schema:"heptatorch.main3908.generator64.actual-independent-source-semantics.v1",
    status:"PASS_COMPLETE_ACTUAL_CPYTHON_GENERATOR64_SOURCE_SEMANTICS_ONLY",
    source_publication:fixed.source_publication,byte_publication:fixed.byte_publication,
    original_run:fixed.run,original_job:fixed.job,attempt:1,workflow:fixed.workflow,
    complete_input_read_roster:readRoster,
    complete_original_reports:completeReports,
    source_scope_qualified:{original64_complete_source_checks:true,joint64_complete_source_checks:true,all82_input_custody:true,all63_original_generator_source_files:true,whole_Owner_probe_coordinate_and_body_inverses:true,all7_actual_source_controls:true,source_only_preparation_prerequisite_satisfied:true},
    qualification_boundaries:{...Q.scope,Generator131_activation_performed_here:false,actual_HIA_typed_CFG_SSA_checks_reexecuted_here:false,original_HIA_aggregate_reread_here:false,actual_source_Python_reexecuted_here:false,actual_ELF_or_stack_rows_received_here:false,original11_or71_processes_executed_here:false,original_archive_or_log_read_here:false,original_streams_decoded_here:0,repository_refs_changed_here:false,source_qualification_cannot_replace_future_native_probe_tool_or_same_workspace_receipts:true},
    complete_original64_audit:originalAudit,complete_joint64_audit:variantAudit,
    complete_joint_source:composition.complete_sources.joint,
    source_call_prediction:prediction,
    complete_audit:S.audit
  };
}
