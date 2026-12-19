async function reviewStreamedLinkerActualFailure(input,identity,parseJSON,readOriginal) {
  "use strict";
  const checks=[],cfg=JSON.parse(input.contract),fixture=JSON.parse(input.fixtures),files=new Map(input.roster.files.map(f=>[f.path.split("/original/")[1],f]));
  function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
  function norm(v){if(Array.isArray(v))return v.map(norm);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])]));return v;}
  function same(a,b,label){need(JSON.stringify(norm(a))===JSON.stringify(norm(b)),label);}
  async function get(path){const f=files.get(path);need(!!f,"complete immutable report "+path);const raw=await readOriginal(f);same(identity(raw),{bytes:f.bytes,sha256:f.sha256},"complete raw report SHA "+path);return parseJSON(raw).value;}
  const source=await get("source/result.json"),cmp=await get("cold-comparison.json"),behavior=await get("behavior/result.json"),custody=await get("custody/result.json");
  same(source.producer_environment,{GITHUB_JOB:"native",GITHUB_REPOSITORY:"TrillionniumFoundation/HeptaTorch",GITHUB_RUN_ATTEMPT:"1",
    GITHUB_RUN_ID:"50450120809",GITHUB_SHA:"45caa9fa0efead05028cb1b1480abf4888e3f765"},"exact real producer environment");
  need(source.status==="PASS_COMPLETE_FIXED_SOURCE_ADMISSION"&&source.qualification==="SOURCE_ONLY"
    &&source.native_executed===false&&source.Torch_executed===false,"actual source receipt does not confer native behavior qualification");
  same(source.whole_candidate,cfg.candidate_source,"complete actual candidate source binding");
  same(source.complete_fixture_binding,fixture,"all eighteen source fixtures and eight expected cases unchanged");
  const expectedInputs={};
  for(const[p,pin]of Object.entries(cfg.baseline_inputs))expectedInputs["baseline/"+p]=pin;
  for(const[p,pin]of Object.entries(cfg.current_inputs))expectedInputs["current/"+p]=pin;
  expectedInputs["current-contract"]=identity(input.contract);expectedInputs["current-workflow"]=identity(input.workflow);
  expectedInputs["upstream-contract"]=cfg.upstream_contract;
  same(Object.keys(source.complete_fixed_inputs).sort(),Object.keys(expectedInputs).sort(),"all230 fixed producer inputs exact population");
  for(const[name,pin]of Object.entries(expectedInputs)){
    const row=source.complete_fixed_inputs[name];same(row.identity,pin,"complete admitted input "+name);
    need(row.physical.st_size===pin.bytes&&typeof row.path==="string","complete input original physical/path preserved "+name);
  }
  const composition=source.complete_candidate_composition;
  same(composition.changed_functions,["f0","f4"],"two selected original HIA body changes only");
  need(composition.functions===44&&composition.complete_unchanged_functions.length===42
    &&composition.whole_forward_and_global_and_coordinate_inverse===true,"all original HIA scope and inverse recorded");
  same(composition.candidate,cfg.candidate_source,"actual composition whole candidate");
  same(composition.parent,cfg.parent_source,"actual full original image16 parent");
  need(cmp.status==="PASS_EXACT_INDEPENDENT_STREAMED_LINKER_COLD_BUILDS"&&cmp.qualification==="BUILD_ONLY_PENDING_FINITE_NATIVE_GATE"
    &&cmp.candidate_application_executed===false&&cmp.Torch_executed===false
    &&cmp.candidate_native_children===8&&cmp.original_control_native_children===4,"build-only cold outcome and true child populations");
  const names=["compile-bootstrap","link-bootstrap","compile-entropy","link-entropy"],coldSummary={};
  for(const label of ["old","cold-a","cold-b"]){
    const rawFact=files.get(label+"/build.json"),report=await get(label+"/build.json"),bound=cmp.complete_builds[label];
    same(bound.complete_build_report,{bytes:rawFact.bytes,sha256:rawFact.sha256},"entire build report in cold comparison "+label);
    need(report.status===(label==="old"?"PASS_NATIVE_IMAGE16_LINKER_BUILD_ONLY":"PASS_UNPINNED_OBJECT_STREAMED_IMAGE16_BUILD")
      &&report.all_inputs_unchanged===true&&report.candidate_executed===false&&report.application_executed===false,
      "original full successful build status "+label);
    same([report.input_bytes,report.application_image_limit,report.workspace_bytes,report.stack_bytes],
      [33554432,16777216,33554432,8388608],"all original native build budgets "+label);
    same(report.processes.map(p=>p.name),names,"four original compiler/linker children "+label);
    need(bound.complete_four_children.length===4,"four complete comparison children "+label);
    for(let k=0;k<4;k++){
      const p=report.processes[k],q=bound.complete_four_children[k];
      same(q.complete_original_receipt,p,"entire actual child receipt retained "+label+"/"+p.name);
      need(p.started===true&&p.exit_code===0&&p.stdout_EOF===true&&p.stderr_EOF===true&&p.timed_out===false
        &&p.stderr_bytes===0&&p.stderr_sha256===identity("").sha256&&p.argv.length===1,"real successful child/EOF "+label+"/"+p.name);
      same(q.stdin,{bytes:p.stdin_bytes,sha256:p.stdin_sha256},"complete child stdin "+label+"/"+p.name);
      same(q.stdout,{bytes:p.stdout_bytes,sha256:p.stdout_sha256},"complete child stdout "+label+"/"+p.name);
      same(q.stderr,{bytes:0,sha256:identity("").sha256},"complete original child empty stderr "+label+"/"+p.name);
      same(bound.complete_products[p.name],q.stdout,"actual object/tool product equals full stdout "+label+"/"+p.name);
      if(p.name.startsWith("compile"))need(p.tool_sha256===cfg.compiler.sha256&&p.stdout_bytes<=1048576,"fixed actual compiler/object cap");
      if(p.name==="compile-entropy")same(q.stdin,label==="old"?cfg.parent_source:cfg.candidate_source,"whole actual linker HIA compile input");
    }
    const native={bytes:report.native_bytes,sha256:report.native_sha256};
    same(bound.native,native,"actual whole native product "+label);same(bound.complete_products["link-entropy"],native,"native equals final complete link stdout "+label);
    coldSummary[label]={native,complete_build_report:bound.complete_build_report,actual_children:4};
    if(label==="old")same(native,cfg.old_linker,"fixed old global32768 binary unchanged");else same(native,cmp.candidate_native,"same unqualified actual candidate native");
  }
  need(cmp.complete_equal_files.length===452&&new Set(cmp.complete_equal_files.map(f=>f.path)).size===452,"all452 complete cold comparison paths");
  for(const f of cmp.complete_equal_files)need(f.complete_bytes_equal===true&&f.identity.bytes>=0&&/^[0-9a-f]{64}$/.test(f.identity.sha256)
    &&f.separate_inodes.length===2&&f.separate_inodes[0]!==f.separate_inodes[1],"separate real cold files whole equality "+f.path);
  need(behavior.status==="FAIL_OR_INCOMPLETE_NATIVE_BOUNDARY_GATE"&&behavior.actual_recorded_child_processes===19
    &&behavior.processes.length===19&&behavior.cases.length===1&&behavior.native_executed===true
    &&behavior.generated_application_executed===false&&behavior.Torch_executed===false,"real finite failure scope, no generated application execution");
  need(behavior.hand_authored_ELF_objects===false&&behavior.per_object32768_native_extreme_executed===false
    &&behavior.original_global_capacity_profile_unchanged===true,"actual input source scope and unexecuted single-object extreme");
  const objectNames=Object.keys(fixture.source_identities_and_metrics);
  same(Object.keys(behavior.objects).sort(),[...objectNames].sort(),"all18 actual native compiler object reports");
  need(objectNames.length===18,"exact18 original sources");
  let allRelocations=0;const objects=[];
  for(const name of objectNames){
    const p=await get("behavior/"+name+".object.json"),f=fixture.source_identities_and_metrics[name],b=behavior.objects[name],pin=files.get("behavior/"+name+".object.json");
    same(identity(await readOriginal(pin)),b.complete_report,"whole object diagnostic report bound by actual behavior "+name);
    same(p.source,f.source,"object exact original HIA source "+name);same(p.source_metrics,f.source_metrics,"complete source metric report "+name);
    same(p.object,b.object,"actual compiler object whole pin "+name);
    need(p.object_bytes_authored_or_modified_by_host===false&&p.relocation_count===b.relocation_count
      &&p.relocation_count===p.complete_external_relocations.length&&p.relocation_count===f.source_metrics.external_call_sites,
      "full reported actual ELF relocation census "+name);
    const rel=p.complete_external_relocations;
    need(rel.every(r=>r.type===4&&r.addend===-4&&r.width===4&&Number.isSafeInteger(r.offset)&&r.offset>=0
      &&Number.isSafeInteger(r.symbol)&&r.symbol>=0&&f.source_metrics.imports.includes(r.name)),
      "all compiler-reported external PLT32 records bind original imports "+name);
    const sorted=[...rel].sort((a,b)=>a.offset-b.offset);
    need(sorted.every((r,i)=>!i||r.offset>=sorted[i-1].offset+4),"all reported relocation fields disjoint "+name);
    const inspect=p.complete_original_stack_and_call_inspection;
    need(inspect.object_sha256===p.object.sha256&&inspect.source_sha256===p.source.sha256
      &&inspect.records.length===inspect.function_count&&inspect.function_count===f.source_metrics.functions,
      "full original stack/call inspector binds exact source and object "+name);
    const child=behavior.processes.find(p=>p.label==="compile-"+name);
    need(!!child,"one actual compiler child for "+name);
    same(child.stdin,p.source,"actual full compiler stdin "+name);same(child.stdout,p.object,"actual full compiler stdout "+name);
    same(child.tool,cfg.compiler,"fixed compiler identity for "+name);
    allRelocations+=rel.length;objects.push({name,source:p.source,object:p.object,actual_relocations:rel.length,complete_original_report:b.complete_report});
  }
  for(let k=0;k<behavior.processes.length;k++){
    const p=behavior.processes[k],raw=await get("behavior/processes/"+p.label+"/receipt.json");
    same(raw,p,"full independently saved process receipt "+k);
    need(p.ordinal===k+1&&p.started===true&&p.stdin_EOF_sent===true&&p.stdout_EOF===true&&p.stderr_EOF===true
      &&p.timed_out===false&&p.output_truncated===false&&p.timeout_seconds===120&&p.stderr.bytes===0
      &&p.stderr.sha256===identity("").sha256&&p.complete_tool_bytes_unchanged===true&&p.tool_physical_unchanged===true,
      "complete actual finite child lifecycle "+k);
    same(p.tool_physical_before,p.tool_physical_after,"entire original executable physical record unchanged "+k);
    same(p.environment,{PATH:""},"unchanged empty PATH native execution "+k);
    need(p.argv.length===1&&p.exit_code===(k<18?0:2),"18 compiler successes then original linker refusal "+k);
    if(k<18)need(p.label.startsWith("compile-"),"actual first18 compiler population");
  }
  const first=behavior.cases[0],p=behavior.processes[18],spec=fixture.complete_specifications[0];
  same(first.specification,spec,"failed first case kept its original positive expectation");
  need(spec.name==="relocations-32767"&&spec.old_accept===true&&spec.candidate_accept===true
    &&first.actual_objects===15&&first.actual_relocations===32767&&Object.keys(first.linkers).length===0&&Object.keys(first.comparisons).length===0,
    "first failed old-linker call precedes every candidate behavior and application comparison");
  same(first.request,p.stdin,"whole failing original request identity");
  same(p.tool,cfg.old_linker,"old fixed original linker was the actual refusal");
  need(p.label==="relocations-32767-old"&&p.stdout.bytes===0&&p.stdout.sha256===identity("").sha256,
    "original linker returned2 and complete empty output");
  need(spec.objects.reduce((n,name)=>n+behavior.objects[name].relocation_count,0)===32767,"actual15 object reports sum to32767");
  const expectedRequestBytes=32+4+spec.objects.reduce((n,name)=>n+8+behavior.objects[name].object.bytes,0);
  need(expectedRequestBytes===first.request.bytes&&expectedRequestBytes===2376628,"whole native request length derived from original object bytes");
  need(behavior.error.includes("original complete acceptance or refusal: relocations-32767/old"),
    "complete actual original traceback identifies first failed positive expectation");
  need(custody.status==="PASS_COMPLETE_AVAILABLE_INPUT_CUSTODY"&&custody.native_gate_outcomes_unchanged===true
    &&custody.snapshots_are_new_physical_files===true,"actual custody retains original failing outcomes and distinct snapshots");
  for(const row of Object.values(custody.complete_inputs))need(row.complete_bytes_equal===true&&row.original_current_physical.st_size===row.original_pin.bytes
    &&row.snapshot==="custody/complete-inputs/"+row.original_pin.sha256+".bin","complete original custody snapshot equality "+row.original_path);
  const requestBody=input.cases.slice(input.cases.indexOf("\ndef request("),input.cases.indexOf("\ndef wire("));
  need(requestBody.includes('raw = (b"HIASTKS1" + struct.pack("<3Q", len(objects), 4, 0) + b"step"'),"actual admitted producer uses wrong stack-profile request magic");
  let expectedMagic="";for(let k=0;k<8;k++)expectedMagic+=String.fromCharCode(Number(3544424472276715848n>>BigInt(8*k)&255n));
  need(expectedMagic==="HIACGS01"&&input.entropy_source.includes('v42:u64 = const() {"value":3544424472276715848}'),
    "whole fixed original entropy HIA first magic guard requires HIACGS01");
  need(input.frozen_generator.includes("image=link(linker,b'HIACGS01',objects,out/'generator-session',entry=b'step')"),
    "original complete producer reference explicitly uses correct entropy envelope");
  return{schema:"heptatorch.streamed-linker.failed-run.complete-semantics.v1",status:"PASS_COMPLETE_FAILURE_EVIDENCE_AUDIT",
    original_workflow_outcome:"FAILURE",qualification:"HOLD",actual_native_behavior_outcome:"FAIL_FIRST_OLD_LINKER_REQUEST_MAGIC",
    actual_builds:coldSummary,actual_finite_compiler_successes:18,actual_finite_linker_attempts:1,
    actual_finite_candidate_linker_attempts:0,actual_generated_application_processes:0,actual_finite_total_processes:19,
    whole_original_object_reports:objects,all_actual_object_report_relocation_rows:allRelocations,
    failed_case:spec.name,original_expected_old_accept:true,actual_old_exit_code:2,actual_request:first.request,
    completed_native_boundary_cases:[],unexecuted_cases:fixture.complete_specifications.slice(1).map(s=>s.name),
    first_case_remaining_candidate_calls_and_applications_unexecuted:true,
    complete_source_inputs:230,complete_cold_equal_files:452,complete_custody_input_files:Object.keys(custody.complete_inputs).length,
    diagnosis:{basis:"Fixed whole producer and first HIA magic guard; actual receipt is consistent with this immediate refusal.",
      actual_native_internal_trace_received:false,original_request_payload_downloaded:false,
      emitted_magic:"HIASTKS1",required_magic:expectedMagic,HIA_change_required_for_this_failure:false},
    original_ZIP_or_ELF_bytes_independently_downloaded:false,
    audit_executed_native:false,audit_executed_HIA:false,audit_executed_Python:false,audit_executed_Torch:false,
    complete_checks:checks,checks:checks.length};
}