function deriveOriginal35ExecutionContinuation(input, U, UTF8, gitBlob, parseLossless) {
  "use strict";
  const need=(ok,label)=>{if(!ok)throw Error("original35 source continuation: "+label);};
  const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
  const object=o=>o!==null&&typeof o==="object"&&!Array.isArray(o);
  const equal=(a,b)=>{
    if(a===b)return true;
    if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>equal(v,b[i]));
    if(!object(a)||!object(b))return false;
    const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
    return equal(ak,bk)&&ak.every(k=>equal(a[k],b[k]));
  };
  const keys=(o,names)=>object(o)&&equal(Object.keys(o).sort(),names.slice().sort());
  const id=raw=>({blob_sha:gitBlob(raw),...U.identity(raw)});
  const identity=pin=>({bytes:pin.bytes,sha256:pin.sha256});
  const pin=(row,label)=>need(object(row)&&/^[0-9a-f]{40}$/.test(row.blob_sha)&&
    Number.isSafeInteger(row.bytes)&&row.bytes>=0&&/^[0-9a-f]{64}$/.test(row.sha256),label+" whole fixed pin");
  function checked(row,label) {
    need(object(row)&&typeof row.raw==="string",label+" complete source raw");
    pin(row.pin,label);need(equal(id(row.raw),row.pin),label+" entire bytes/SHA/Git");return row.raw;
  }
  function parsed(raw,label,maximum) {
    need(typeof raw==="string"&&U.identity(raw).bytes<=maximum,label+" complete bounded original");
    const result=parseLossless(raw);
    need(result.stats.complete_parse===true&&result.stats.duplicate_keys_rejected===true&&
      result.stats.exact_nonfinite_number_tokens===0,label+" strict exact JSON");
    return result.value;
  }
  function metadata(raw,label,maximum=1048576) {
    const value=parsed(raw,label,maximum);
    function walk(v) {
      if(typeof v==="number")need(Number.isSafeInteger(v),label+" metadata safe integer numbers");
      else if(Array.isArray(v))v.forEach(walk);
      else if(object(v)){need(!own(v,"exact_integer")&&!own(v,"exact_decimal")&&!own(v,"exact_number"),label+" no rounded or tagged metadata number");Object.values(v).forEach(walk);}
    }
    walk(value);return value;
  }
  const ns="tools/current_runtime/main3908_original35_execution_v1";
  const generatorPath="tools/current_runtime/main3908_generator131_v1/contract.json";
  const coordinatorPath="tests/main3908_original35_candidate_v1/coordinator-contract.json";
  const f64Path="tests/main3908_original35_candidate_v1/f64_view.py";
  const checkerPath="tools/current_runtime/main3908_original35_qualification_v1/complete-source-check.py";
  const editsPath="tests/main3908_original35_candidate_v1/coordinator-edits.json";
  const workflowPath=".github/workflows/hia-main3908-original35-native.yml";
  const activationPath=ns+"/actual-source-activation.json";
  const manifestPath="reports/main3908_original35_execution_v1/activation-v1/complete-fixed-execution-inputs.json";
  const expectedPrograms={
    activation:"c4a47be95841461a2ad803ff86bc88a0936cbddd",
    contract:"f2c371a09dff496b6d1df009cd3d695b1827a4c9",
    workflow:"c45815d98231a68e4354adbf985d12f44f5649c1"
  };
  need(input.schema==="heptatorch.main3908.original35.source-continuation-input.v1"&&
    input.base_publication==="20d0af1e44fb44a4b0e3aeb1c641d9b57f2d56ce"&&
    input.original402!==undefined&&keys(input.generators,Object.keys(expectedPrograms)),
    "published disabled base and explicit nullable actual qualification");
  const sources={};
  for(const role of Object.keys(expectedPrograms)){
    sources[role]=checked(input.generators[role],role+" generator");
    need(input.generators[role].pin.blob_sha===expectedPrograms[role],"unchanged published "+role+" generator");
  }
  const deriveActivation=new Function(sources.activation+"\nreturn deriveOriginal35ReceiptActivation;")();
  const deriveContract=new Function(sources.contract+"\nreturn deriveOriginal35ExecutionContract;")();
  const deriveWorkflow=new Function(sources.workflow+"\nreturn deriveOriginal35ExecutionWorkflow;")();
  const base=metadata(checked(input.complete_base_generation_input,"disabled source input"),"disabled source input");
  const oldContract=metadata(checked(input.complete_before_contract_generation,"disabled contract generation"),"disabled contract generation");
  const oldWorkflow=metadata(checked(input.complete_before_workflow_generation,"disabled workflow generation"),"disabled workflow generation");
  const receiptDerivation=metadata(checked(input.complete_receipt_consumer_derivation,"new semantic join derivation"),"new semantic join derivation");
  const generationInput=metadata(checked(input.complete_pending_activation_input,"pending activation input"),"pending activation input");
  need(input.complete_base_generation_input.pin.blob_sha==="45276b831257a663ea19d159dad2987a9f2c5e15"&&
    input.complete_before_contract_generation.pin.blob_sha==="01c4e506d87f9bddf8eeaa7792f32b12d0643fa2"&&
    input.complete_before_workflow_generation.pin.blob_sha==="47d81882d0f0ab79e1908e94b7a2d5b5c2ac5347"&&
    input.complete_pending_activation_input.pin.blob_sha==="e788ccbcd60294407d149c65de9f53584c770ab0",
    "immutable disabled beforeimages are the published final snapshot");
  need(base.activation===null&&base.execution_enabled===false&&
    oldContract.complete_contract.execution_enabled===false&&oldWorkflow.execution_enabled===false&&
    oldWorkflow.source_pin_count===469&&oldWorkflow.exact_step_count===18,
    "the published disabled entry has not been silently activated");
  need(receiptDerivation.schema==="heptatorch.main3908.original35.actual-host-semantic-consumer-derivation.v1"&&
    receiptDerivation.path===ns+"/source_receipts.py"&&receiptDerivation.complete_edits.length===4&&
    equal(receiptDerivation.before,base.sources["source_receipts.py"].pin)&&
    receiptDerivation.complete_before===base.sources["source_receipts.py"].raw&&
    receiptDerivation.after.bytes===33515&&receiptDerivation.after.sha256==="e021a8e543b06e430f1896b5ae3b43d6e71483b799216533b8a26923ec8b923b"&&
    receiptDerivation.Generator64_complete_function_unchanged===true,
    "only the complete original402 semantic consumer is extended");
  let forward=receiptDerivation.complete_before;
  for(const edit of receiptDerivation.complete_edits){
    need(edit.byte_offset===edit.character_offset&&equal(U.identity(forward),edit.complete_input)&&
      forward.slice(edit.character_offset,edit.character_offset+edit.before.length)===edit.before,
      "ordered semantic-consumer source edit");
    forward=forward.slice(0,edit.character_offset)+edit.after+forward.slice(edit.character_offset+edit.before.length);
    need(equal(U.identity(forward),edit.complete_output),"complete semantic-consumer edited identity");
  }
  need(forward===receiptDerivation.complete_after&&equal(id(forward),receiptDerivation.after),"complete semantic-consumer forward");
  for(const edit of receiptDerivation.complete_edits.slice().reverse()){
    need(forward.slice(edit.character_offset,edit.character_offset+edit.after.length)===edit.after,"semantic-consumer reverse span");
    forward=forward.slice(0,edit.character_offset)+edit.before+forward.slice(edit.character_offset+edit.after.length);
  }
  need(forward===receiptDerivation.complete_before,"complete semantic-consumer inverse");
  need(equal(deriveContract(base,U,gitBlob),oldContract)&&
    equal(deriveWorkflow(oldContract,U,gitBlob),oldWorkflow),
    "published full disabled contract and workflow exactly regenerate");
  const parent=metadata(base.parent_coordinator.raw,"whole parent402");
  const generatorTemplate=metadata(base.Generator64_template.raw,"actual Generator64 template");
  need(base.Generator64_template.pin.blob_sha==="aebce8d1274368b44177543c78841246968791ca"&&
    equal(generationInput.Generator64_qualification,generatorTemplate.qualification)&&
    equal(generationInput.Generator64_semantic,generatorTemplate.semantic_evidence)&&
    generatorTemplate.qualification.publication==="a8b6407fea42c129ba1ddadbfb778d7a87bc7835"&&
    generationInput.original402_qualification===null,
    "the real complete Generator64 source evidence remains exactly fixed");
  const baseIdentities={...oldContract.complete_identities,[workflowPath]:oldWorkflow.identity};
  if(input.original402===null) {
    const pending=deriveActivation(generationInput,U.identity,gitBlob);
    need(pending.status==="HOLD_BOTH_COMPLETE_ACTUAL_SOURCE_RECEIPTS_REQUIRED"&&
      equal(pending.missing_complete_receipts,["original402"])&&pending.active_files===null&&
      pending.active_contract_identities===null&&pending.native_execution_enabled===false,
      "missing original402 produces the unchanged exact pending branch");
    return {schema:"heptatorch.main3908.original35.execution-source-continuation.v1",
      status:"HOLD_COMPLETE_PUBLISHED_ORIGINAL402_SOURCE_RECEIPT_REQUIRED",
      base_publication:input.base_publication,missing_complete_receipts:["original402"],
      complete_pending_activation:pending,complete_disabled_before_identities:baseIdentities,
      complete_semantic_consumer_candidate:receiptDerivation.after,
      complete_active_files:null,complete_active_identities:null,complete_execution_contract:null,
      complete_workflow:null,complete_fixed_execution_inputs:null,
      actual_original402_received:false,execution_enabled:false,active_branch_executed:false,
      Python_executed:false,native_executed:false,Torch_executed:false,
      refs_changed:false,workflow_dispatched:false};
  }
  const actual=input.original402;
  need(keys(actual,["qualification","complete_original_bytes"]),"one entire actual qualification and its exact original bodies");
  const qraw=checked(actual.qualification,"published original402 qualification");
  need(/^[\x00-\x7f]*$/.test(qraw),"the fixed qualification metadata is ASCII; source edit byte offsets remain exact");
  const Q=metadata(qraw,"published original402 qualification");
  need(keys(Q,["schema","publication","source_publication","run","job","workflow","attempt",
    "official_files","complete_report","complete_parent_contract","native_qualified","semantic_ready"])&&
    Q.schema==="heptatorch.main3908.original35.actual-source-receipt-input.v1"&&
    /^[0-9a-f]{40}$/.test(Q.publication)&&Q.source_publication==="31e2b01c57b1965f75beb2e89fbe2c5c35129cee"&&
    Q.run===50580806652&&Q.job===156073327693&&Q.workflow===461018680&&Q.attempt===1&&
    Q.native_qualified===false,"one real published source-only original402 qualification");
  const used=new Set(),reads=[];
  function relative(name,label) {
    need(typeof name==="string"&&name.startsWith("reports/")&&!name.includes("\\")&&
      name.split("/").every(p=>p&&p!=="."&&p!==".."),label+" preserved report path");
  }
  function original(row,label,maximum) {
    need(keys(row,["path","blob_sha","bytes","sha256"]),label+" entire original locator");
    relative(row.path,label);pin(row,label);need(row.bytes<=maximum,label+" unchanged byte limit");
    const raw=actual.complete_original_bytes[row.blob_sha];
    need(typeof raw==="string"&&equal(id(raw),{blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256}),label+" complete original read");
    used.add(row.blob_sha);reads.push({role:label,...row});return raw;
  }
  const parentRaw=original(Q.complete_parent_contract,"original parent contract",1048576);
  need(parentRaw===base.parent_coordinator.raw,"actual parent contract is not the future active path");
  need(keys(Q.official_files,["run","jobs","artifacts","whole_log"]),"complete four official files");
  const officials={};for(const name of Object.keys(Q.official_files))officials[name]=original(Q.official_files[name],"official "+name,16*1048576);
  need(keys(Q.complete_report,["identity","parts"])&&Array.isArray(Q.complete_report.parts)&&Q.complete_report.parts.length&&
    keys(Q.complete_report.identity,["bytes","sha256"])&&Number.isSafeInteger(Q.complete_report.identity.bytes)&&
    Q.complete_report.identity.bytes>=0&&Q.complete_report.identity.bytes<=1048576&&
    /^[0-9a-f]{64}$/.test(Q.complete_report.identity.sha256),
    "original report has its full identity and bounded storage ranges");
  let reportRaw="",offset=0;const partPaths=new Set();
  for(let i=0;i<Q.complete_report.parts.length;i++){
    const row=Q.complete_report.parts[i];
    need(keys(row,["index","byte_offset","path","blob_sha","bytes","sha256"])&&
      row.index===i&&row.byte_offset===offset&&!partPaths.has(row.path)&&
      (row.bytes>0||Q.complete_report.parts.length===1&&Q.complete_report.identity.bytes===0),
      "original report complete ordered byte range");
    reportRaw+=original({path:row.path,blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256},"report part "+i,900000);
    offset+=row.bytes;partPaths.add(row.path);
    need(offset<=Q.complete_report.identity.bytes,"report storage cannot exceed its original whole");
  }
  need(equal(U.identity(reportRaw),Q.complete_report.identity)&&offset===Q.complete_report.identity.bytes,
    "whole original report reconstructed without reserializing a number or string");
  const semanticRaw=original(Q.semantic_ready,"whole actual semantic Ready",1048576);
  const report=parsed(reportRaw,"whole original pretty report",1048576);
  const semantic=parsed(semanticRaw,"whole actual semantic Ready",1048576);
  const semanticFields=["schema","status","source_publication","run","job","workflow","attempt",
    "complete_official_identities","complete_parent_contract","complete_checker","complete_coordinator_edits",
    "complete_original_pretty_report","complete_original_compact_report","original_pretty_git_blob",
    "complete_original_report_lossless_view","lossless_view_unsafe_integer_representation",
    "compact_original_line","terminal_original_line","all_number_and_string_lexemes_preserved",
    "lossless_parse_stats","original_repository","complete_source_inputs","compiled_complete_inputs",
    "complete_physical_input_count","complete_loaded_module_count","artifact_descriptor",
    "artifact_ZIP_downloaded","artifact_ZIP_custody_claimed","complete_checks","check_count",
    "CPython_executed_by_host","native_executed_by_host","Torch_executed_by_host",
    "archive_decoded_by_host","old402_receipt_qualifies_active402","native_qualified",
    "numeric_qualified","whole_project_status"];
  need(keys(semantic,semanticFields)&&
    semantic.schema==="heptatorch.main3908.original402.complete-host-source-receipt.v1"&&
    semantic.status==="PASS_COMPLETE_ACTUAL_ORIGINAL402_SOURCE_RECEIPT_ONLY"&&
    ["source_publication","run","job","workflow","attempt"].every(k=>semantic[k]===Q[k]),
    "the actual full host receipt has the same exact official tuple");
  need(equal(semantic.complete_official_identities,Object.fromEntries(Object.entries(officials).map(([k,v])=>[k,U.identity(v)])))&&
    equal(semantic.complete_parent_contract,base.parent_coordinator.pin)&&
    equal(semantic.complete_checker,parent.package_files[checkerPath])&&
    equal(semantic.complete_coordinator_edits,parent.package_files[editsPath]),
    "all official full bytes and three source origins join to the actual host receipt");
  let compact="",inside=false,escaped=false;
  for(const c of reportRaw){
    if(inside){compact+=c;if(escaped)escaped=false;else if(c==="\\")escaped=true;else if(c==='"')inside=false;}
    else if(c==='"'){inside=true;compact+=c;}
    else if(![" ","\t","\r","\n"].includes(c))compact+=c;
  }
  need(!inside&&!escaped&&equal(parsed(compact,"original compact report",1048576),report)&&
    equal(semantic.complete_original_pretty_report,U.identity(reportRaw))&&
    semantic.original_pretty_git_blob===gitBlob(reportRaw)&&
    equal(semantic.complete_original_compact_report,U.identity(compact))&&
    equal(semantic.complete_original_report_lossless_view,report)&&
    semantic.all_number_and_string_lexemes_preserved===true&&
    semantic.lossless_view_unsafe_integer_representation===
      "exact_integer preserves original token text; original report file remains separate unchanged bytes",
    "both original serializations and the entire lossless semantic view match");
  need(object(semantic.lossless_parse_stats)&&semantic.lossless_parse_stats.complete_parse===true&&
    semantic.lossless_parse_stats.duplicate_keys_rejected===true&&
    semantic.lossless_parse_stats.exact_nonfinite_number_tokens===0,
    "complete strict host parse without nonfinite number tokens");
  const lines=officials.whole_log.split(/\r?\n/),first=semantic.compact_original_line,last=semantic.terminal_original_line;
  const payload=line=>line.replace(/^\ufeff?\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z /,"");
  need(Number.isSafeInteger(first)&&Number.isSafeInteger(last)&&first>=1&&first<last&&last<=lines.length&&
    payload(lines[first-1])==="MAIN3908_ORIGINAL35_COMPLETE_SOURCE_REPORT "+compact,
    "actual exact compact log payload and ordered terminal coordinates");
  const terminal=parsed(payload(lines[last-1]),"original source terminal",16384);
  need(keys(terminal,["status","complete_report","runtime_qualified","original35_numerically_complete"])&&
    terminal.status===report.status&&equal(terminal.complete_report,Q.complete_report.identity)&&
    terminal.runtime_qualified===false&&terminal.original35_numerically_complete===false,
    "same full producer terminal identity and source-only scope");
  need(semantic.complete_source_inputs===402&&
    semantic.compiled_complete_inputs===Object.keys(report.compiled_complete_sources).length&&
    semantic.complete_physical_input_count===Object.keys(report.complete_inputs).length&&
    semantic.complete_loaded_module_count===Object.keys(report.complete_loaded_repository_modules).length&&
    semantic.original_repository===report.compiled_complete_sources[checkerPath].co_filename.slice(0,-checkerPath.length-1),
    "every actual source population joins without numeric qualification");
  need(report.schema==="heptatorch.main3908.original35.complete-source-preflight.v1"&&
    report.status==="PASS_MAIN3908_COMPLETE_ORIGINAL35_SOURCE_PREFLIGHT_ONLY"&&
    report.CPython_executed===true&&report.runtime_qualification==="HOLD"&&report.error===null&&
    equal(report.audit_counts,{process_starts:0,Torch_imports:0,network_connections:0,FFI_calls:0}),
    "real CPython source outcome and exact four audit categories");
  for(const key of ["native_executed","Torch_executed","reference_programs_executed",
    "archive_decoded","original35_complete_numerical_qualification"])
    need(report[key]===false,"original source-only report boundary: "+key);
  for(const key of ["artifact_ZIP_downloaded","artifact_ZIP_custody_claimed","CPython_executed_by_host",
    "native_executed_by_host","Torch_executed_by_host","archive_decoded_by_host",
    "old402_receipt_qualifies_active402","native_qualified","numeric_qualified"])
    need(semantic[key]===false,"exact host source-only boundary: "+key);
  need(semantic.whole_project_status==="HOLD"&&Array.isArray(semantic.complete_checks)&&
    semantic.check_count===semantic.complete_checks.length&&semantic.check_count>0&&
    semantic.complete_checks.every(x=>typeof x==="string"&&x),"all original host checks retained");
  const run=parsed(officials.run,"whole official run",16*1048576);
  const jobs=parsed(officials.jobs,"whole official jobs",16*1048576);
  const artifacts=parsed(officials.artifacts,"whole official artifacts",16*1048576);
  need(run.id===Q.run&&run.run_attempt===Q.attempt&&run.workflow_id===Q.workflow&&
    run.head_sha===Q.source_publication&&run.path===".github/workflows/hia-main3908-original35-complete-source-preflight.yml"&&
    run.status==="completed"&&run.conclusion==="success","same complete successful official run");
  need(Array.isArray(jobs.jobs)&&jobs.total_count===jobs.jobs.length&&
    new Set(jobs.jobs.map(x=>x.id)).size===jobs.jobs.length,"entire original official jobs population");
  const selected=jobs.jobs.filter(x=>x.id===Q.job);
  need(selected.length===1&&selected[0].run_id===Q.run&&selected[0].run_attempt===Q.attempt&&
    selected[0].head_sha===Q.source_publication&&selected[0].status==="completed"&&
    selected[0].conclusion==="success","same complete original source job");
  need(Array.isArray(artifacts.artifacts)&&artifacts.total_count===artifacts.artifacts.length,"complete artifact metadata population");
  const ar=artifacts.artifacts.filter(x=>x.name==="hia-main3908-original35-complete-source-50580806652-1");
  need(ar.length===1&&equal(semantic.artifact_descriptor,ar[0]),"original artifact metadata only");
  need(equal(Object.keys(actual.complete_original_bytes).sort(),Array.from(used).sort()),
    "every supplied original byte input is used by identity without hidden substitutes");
  generationInput.original402_qualification=Q;
  const A=deriveActivation(generationInput,U.identity,gitBlob);
  need(A.status==="COMPLETE_SOURCE_DERIVATION_REQUIRES_RUNTIME_RECEIPT_ADMISSION"&&
    keys(A.complete_active_files,[generatorPath,f64Path,coordinatorPath])&&
    A.numerical_qualification_granted===false&&A.native_or_Torch_executed===false,
    "only the exact three source activation outputs are generated");
  const activationRaw=JSON.stringify(A,null,2)+"\n",activationPin=id(activationRaw);
  const next=JSON.parse(JSON.stringify(base));
  next.sources["source_receipts.py"]={raw:receiptDerivation.complete_after,pin:receiptDerivation.after};
  next.activation={path:activationPath,raw:activationRaw,pin:activationPin};
  next.execution_enabled=true;
  const C=deriveContract(next,U,gitBlob),W=deriveWorkflow(C,U,gitBlob);
  need(C.complete_contract.execution_enabled===true&&W.execution_enabled===true&&W.exact_step_count===18&&
    C.complete_contract.original_groups===35&&C.complete_contract.original_comparisons===16365&&
    C.complete_contract.separate_F64_view_comparisons===1124&&C.complete_contract.separate_F64_view_sessions===1175&&
    C.complete_contract.active402_CPython_preflight_required===true&&
    C.complete_contract.original402_source_receipt_reused_as_active402===false,
    "source cascade retains fresh active402 and all original runtime obligations");
  const fixed={},roleLists={};
  function include(path,row,role){
    need(typeof path==="string"&&!path.startsWith("/")&&!path.includes("\\")&&
      path.split("/").every(x=>x&&x!=="."&&x!==".."),"full fixed path");
    const core={blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256};pin(core,"fixed "+path);
    if(own(fixed,path))need(equal(fixed[path],core),"no silent conflicting fixed input: "+path);
    else fixed[path]=core;
    (roleLists[path]||(roleLists[path]=[])).push(role);
  }
  const activeCoordinator=metadata(A.complete_active_files[coordinatorPath],"whole active coordinator");
  for(const [path,row]of Object.entries(parent.original_files))include(path,row,"original402 historical source");
  for(const [path,row]of Object.entries(activeCoordinator.package_files))include(path,row,"active402 package source");
  const assets=metadata(base.runtime_inputs.raw,"complete runtime assets");
  for(const [path,row]of Object.entries(assets.assets))include(path,row,"runtime archive or metadata");
  for(const [path,row]of Object.entries(A.complete_active_identities))include(path,row,"three-file activation");
  include(activationPath,activationPin,"whole reversible activation record");
  const R=metadata(A.complete_active_files[generatorPath],"active Generator contract").actual_source_qualification;
  for(const [q,label]of [[Q,"original402"],[R,"Generator64"]]){
    for(const row of Object.values(q.official_files))include(row.path,row,label+" official");
    if(q.complete_report)for(const row of q.complete_report.parts)include(row.path,row,label+" original report part");
    for(const key of ["complete_parent_contract","semantic_ready"])if(q[key])include(q[key].path,q[key],label+" "+key);
    if(q.complete_original_files)for(const [name,entry]of Object.entries(q.complete_original_files))
      for(const row of entry.parts)include(row.path,row,label+" "+name+" storage part");
  }
  for(const key of ["report","root_admission"]){const row=A.complete_source_activation.Generator64_semantic[key];include(row.path,row,"Generator64 "+key);}
  for(const [path,row]of Object.entries(C.complete_identities))include(path,row,"execution source package");
  need(equal(Object.keys(fixed).sort(),Object.keys(C.complete_workflow_input_pins).sort()),
    "all workflow inputs have independently enumerated complete roles");
  for(const [path,row]of Object.entries(fixed))need(equal(row,{
    blob_sha:C.complete_workflow_input_pins[path].blob_sha,
    bytes:C.complete_workflow_input_pins[path].bytes,
    sha256:C.complete_workflow_input_pins[path].sha256})&&
    equal(W.complete_source_pins[path],identity(row)),"final workflow/source pin: "+path);
  const manifest={schema:"heptatorch.main3908.original35.complete-active-execution-inputs.v1",
    base_publication:input.base_publication,original402_publication:Q.publication,
    complete_qualification:actual.qualification.pin,complete_activation:{path:activationPath,...activationPin},
    complete_fixed_inputs:Object.fromEntries(Object.keys(fixed).sort().map(path=>[path,fixed[path]])),
    complete_input_roles:roleLists,input_count:Object.keys(fixed).length,
    whole_input_bytes:Object.values(fixed).reduce((sum,row)=>sum+row.bytes,0),
    original402_source_inputs:402,active402_source_inputs:402,
    active402_unchanged_source_inputs:400,explicit_F64_Python_repair:1,explicit_Generator_contract_change:1,
    workflow:{path:W.path,...W.identity},workflow_step_count:18,
    workflow_own_bytes_not_in_its_input_pin_dictionary:true,
    this_manifest_is_publication_evidence_not_a_runtime_input:true,
    runtime_source_preflight_still_required:true,native_qualified:false,numeric_qualified:false};
  const manifestRaw=JSON.stringify(manifest,null,2)+"\n";
  const after={...A.complete_active_files,...C.complete_files,[workflowPath]:W.complete_source,
    [activationPath]:activationRaw,[manifestPath]:manifestRaw};
  const before={...oldContract.complete_files,[workflowPath]:oldWorkflow.complete_source,
    [generatorPath]:base.parent_Generator.raw,[coordinatorPath]:base.parent_coordinator.raw,
    [f64Path]:metadata(base.F64_boundary_repair.raw,"whole F64 source repair").complete_before};
  const changes=[],unchanged=[];
  for(const path of Object.keys(after).sort()){
    const now=after[path],old=own(before,path)?before[path]:null;
    need(/^[\x00-\x7f]*$/.test(now)&&(old===null||/^[\x00-\x7f]*$/.test(old)),
      "source-only publication preserves exact ASCII edit coordinates");
    if(old===now){unchanged.push({path,...id(now)});continue;}
    if(old===null){changes.push({path,kind:"new_source_evidence",complete_before:null,complete_after:now,
      before:null,after:id(now),whole_reverse_removes_new_file:true});continue;}
    let at=0;while(at<old.length&&at<now.length&&old[at]===now[at])at++;
    let end=0;while(end<old.length-at&&end<now.length-at&&old[old.length-1-end]===now[now.length-1-end])end++;
    const left=old.slice(at,old.length-end),right=now.slice(at,now.length-end);
    need(old.slice(0,at)+right+old.slice(at+left.length)===now&&
      now.slice(0,at)+left+now.slice(at+right.length)===old,"cascade full forward and inverse");
    changes.push({path,kind:"explicit_whole_source_delta",complete_before:old,complete_after:now,
      before:id(old),after:id(now),complete_edits:[{character_offset:at,byte_offset:UTF8.encode(old.slice(0,at)).length,before:left,after:right}],
      whole_forward:true,whole_reverse:true,whole_second_forward:true});
  }
  need(changes.length===8&&unchanged.length===9&&
    equal(changes.filter(x=>x.complete_before===null).map(x=>x.path).sort(),[activationPath,manifestPath].sort()),
    "three activated sources, one receipt consumer, contract/workflow and two new evidence outputs");
  return {schema:"heptatorch.main3908.original35.execution-source-continuation.v1",
    status:"COMPLETE_REVIEWABLE_ACTIVE_SOURCE_CASCADE_RUNTIME_STILL_REQUIRED",
    base_publication:input.base_publication,complete_actual_qualification:actual.qualification,
    complete_original402_source_reads:reads,complete_original402_host_receipt_identity:id(semanticRaw),
    complete_activation_generation_input:generationInput,complete_activation:A,
    complete_execution_generation_input:next,complete_contract_generation:C,
    complete_workflow_generation:W,complete_fixed_execution_inputs:manifest,
    complete_before_files:before,complete_active_files:after,
    complete_active_identities:Object.fromEntries(Object.entries(after).map(([path,raw])=>[path,id(raw)])),
    complete_cascade:changes,complete_unchanged_execution_files:unchanged,
    complete_runtime_receipt_consumer_derivation:receiptDerivation,
    active_branch_executed:true,execution_enabled:true,
    active402_CPython_executed:false,native_qualified:false,numeric_qualified:false,
    Python_executed:false,native_executed:false,Torch_executed:false,
    refs_changed:false,workflow_dispatched:false};
}
