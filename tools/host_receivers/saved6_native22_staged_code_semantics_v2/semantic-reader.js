function createSaved6ApplicationSemanticReader(D,Index,Cases,Reference,Binding,Custody,MathReview,UTF8,fixed){
"use strict";
const{need,eq,same,identity,bytesEqual,parse,canonical,bigint,safe}=D,C=fixed.contract,F=fixed.fixture,rows=fixed.selection.chosen_files;
const EXPECTED={cases:22,native_processes:44,frames:4270,owner_reads:5418,tensors:906,errors:574,atomic_refusals:570,prefix_commits:4,paired_owners:2709};
need(rows.length===4861&&new Set(rows.map(r=>r.path)).size===4861,"whole frozen4861 original selection");
const pins=new Map(rows.map(r=>[r.path,r.identity]));
const qpath="application/qualification/report.json",apath="application/report.json";
function requirements(available){
 need(Array.isArray(available),"explicit available original-member inventory");const seen=new Set();
 for(const r of available){need(r&&typeof r.path==="string"&&pins.has(r.path)&&!seen.has(r.path),"unique original selected path");seen.add(r.path);eq(r.identity,pins.get(r.path),"whole original available-member identity");}
 const missing=rows.map((r,i)=>({...r,original_ordinal:i,window:Math.floor(i/2048)})).filter(r=>!seen.has(r.path));
 return{schema:"heptatorch.saved622.semantic.required-original-bytes.v1",all4861_original_members_available:missing.length===0,complete_original_selection_count:4861,available_original_members:seen.size,missing_original_members:missing,windows:[0,1,2].map(w=>({window:w,expected:rows.slice(w*2048,Math.min(rows.length,(w+1)*2048)).length,available:rows.slice(w*2048,Math.min(rows.length,(w+1)*2048)).filter(r=>seen.has(r.path)).length})),actual_semantic_counts:null,qualification:"HOLD",original_failed_window2_not_reclassified:true,fixed01_receipt_not_full_application_qualification:true};
}
function createReadCustody(processInfo){
 const all=new Map(),counts={},unselected=new Map();let selectedRows=0,fixedSourceRows=0,totalRows=0;
 const stage=processInfo.staged_repository,app=processInfo.application,ns=C.dedicated_namespace,sourcePins=new Map();
 for(const [n,p]of Object.entries(C.local_inputs))sourcePins.set(stage+"/"+ns+"/"+n,p);
 sourcePins.set(stage+"/"+ns+"/contract.json",fixed.contract_identity);
 for(const [n,p]of Object.entries(C.original_stage_inputs))sourcePins.set(stage+"/"+n,p);
 sourcePins.set(stage+"/"+fixed.original_common_path,fixed.original_common_identity);
 function ingest(label,map){
  need(map&&typeof map==="object"&&!Array.isArray(map),"complete original read-custody object "+label);let local=0;
  for(const [path,row]of Object.entries(map)){
   need(Custody.absolute(path),"whole canonical historical path");eq(Object.keys(row).sort(),["identity","physical"],"whole original read row");eq(Object.keys(row.identity).sort(),["bytes","sha256"],"whole original identity");
   need(Number.isSafeInteger(row.identity.bytes)&&row.identity.bytes>=0&&/^[0-9a-f]{64}$/.test(row.identity.sha256),"bounded complete file identity");
   const p=row.physical;eq(Object.keys(p).sort(),["st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"].sort(),"seven original physical fields");
   for(const v of Object.values(p))need(typeof v==="bigint"||Number.isSafeInteger(v),"exact original physical integers");need(safe(p.st_size,"size")===row.identity.bytes&&bigint(p.st_ino)>0n&&bigint(p.st_dev)>=0n&&bigint(p.st_nlink)>0n&&(safe(p.st_mode,"mode")&0xf000)===0x8000,"original regular-file physical role");
   if(all.has(path))eq(all.get(path),row,"same-execution repeated whole read metadata");else all.set(path,row);
   const relative=path.startsWith(app+"/")?"application/"+path.slice(app.length+1):path===stage+"/stage-custody.json"?"staged-repository/stage-custody.json":null;
   if(relative&&pins.has(relative)){eq(row.identity,pins.get(relative),"whole actual original selected-byte pin");selectedRows++;}
   else if(sourcePins.has(path)){eq(row.identity,sourcePins.get(path),"whole fixed original source pin");fixedSourceRows++;}
   else unselected.set(path,row.identity);
   local++;totalRows++;
  }counts[label]=local;return local;
 }
 function finish(){return{complete_report_custody_rows:totalRows,complete_distinct_original_paths:all.size,complete_report_row_counts:counts,complete_selected_member_row_bindings:selectedRows,complete_fixed_source_row_bindings:fixedSourceRows,all_repeated_original_identity_and_physical_rows_equal:true,historical_physical_metadata_not_current_host_stat:true,complete_unselected_original_path_requirements:[...unselected].map(([path,identity])=>({path,identity})),unselected_original_raw_inputs_not_claimed_reopened:true};}
 return Object.freeze({ingest,finish});
}
function compareStagedOriginalCode(role,expected,actual,staging,admissionReads,nativeReads,stagedRepository){
 const roles={runner:"tests/rankn_expand_v1/run.py",protocol:"tests/differentiable_view_native_review/protocol.py",owner:"tests/differentiable_view_native_review/owner_client.py"};
 const fields=["co_argcount","co_posonlyargcount","co_kwonlyargcount","co_nlocals","co_stacksize","co_flags","co_code","co_consts","co_names","co_varnames","co_filename","co_name","co_qualname","co_firstlineno","co_lnotab","co_linetable","co_exceptiontable","co_freevars","co_cellvars"];
 const physicalFields=["st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"];
 const object=v=>v!==null&&typeof v==="object"&&!Array.isArray(v);
 need(Object.hasOwn(roles,role),"fixed original code role");
 const relative=roles[role],pin=C.original_stage_inputs[relative],r=staging.files[relative];
 need(object(pin)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>0&&/^[0-9a-f]{64}$/.test(pin.sha256),"whole fixed original code source");
 need(object(r),"complete original code staging record "+role);
 eq(Object.keys(r).sort(),["identity","original_path","current_path","original_physical","current_physical"].sort(),"complete original code staging fields "+role);
 eq(r.identity,pin,"complete original code source identity "+role);
 need(Custody.absolute(stagedRepository)&&Custody.absolute(r.original_path)&&Custody.absolute(r.current_path)&&r.original_path.endsWith("/"+relative)&&r.current_path===stagedRepository+"/"+relative&&r.original_path!==r.current_path,"exact recorded original and staged code paths "+role);
 function physical(p,label){
  need(object(p),"complete physical object "+label);
  eq(Object.keys(p).sort(),physicalFields.slice().sort(),"seven complete original physical fields "+label);
  for(const value of Object.values(p))need((typeof value==="bigint"&&value>=0n)||(Number.isSafeInteger(value)&&value>=0),"whole nonnegative physical integer "+label);
  need(safe(p.st_size,"original source size")===pin.bytes&&bigint(p.st_dev)>=0n&&bigint(p.st_ino)>0n&&bigint(p.st_nlink)>0n&&(safe(p.st_mode,"original source mode")&0xf000)===0x8000,"regular complete original source physical role "+label);
 }
 physical(r.original_physical,role+":original");physical(r.current_physical,role+":staged");
 need(!(same(r.original_physical.st_dev,r.current_physical.st_dev)&&same(r.original_physical.st_ino,r.current_physical.st_ino)),"original and staged code remain separate files "+role);
 eq(safe(r.original_physical.st_mode,"original mode")&0xfff,safe(r.current_physical.st_mode,"staged mode")&0xfff,"complete staged source mode retained "+role);
 need(object(admissionReads)&&object(nativeReads)&&Object.hasOwn(admissionReads,r.original_path)&&Object.hasOwn(nativeReads,r.current_path),"both actual recorded source reads "+role);
 const originalRead=admissionReads[r.original_path],currentRead=nativeReads[r.current_path];
 for(const row of [originalRead,currentRead]){need(object(row),"whole actual source read "+role);eq(Object.keys(row).sort(),["identity","physical"],"whole actual source read fields "+role);eq(row.identity,pin,"whole original source bytes at both reads "+role);}
 eq(originalRead.physical,r.original_physical,"entire source-admission physical row "+role);
 eq(currentRead.physical,r.current_physical,"entire native staged physical row "+role);
 need(object(expected)&&object(actual)&&Object.keys(expected).length>0,"complete original CodeType proof maps "+role);
 eq(Object.keys(expected).sort(),Object.keys(actual).sort(),"entire original top-level function census "+role);
 let terminalValues=0,unchangedTerminalValues=0;
 const codeRows=[],filenameRows=[];
 function walk(left,right,path){
  if(left===null||right===null||typeof left!=="object"||typeof right!=="object"){
   terminalValues++;eq(left,right,"entire unchanged original CodeType value "+role+" "+JSON.stringify(path));unchangedTerminalValues++;return;
  }
  need(Array.isArray(left)===Array.isArray(right),"same original code container "+role);
  const keys=Object.keys(left).sort();eq(keys,Object.keys(right).sort(),"all original code keys "+role+" "+JSON.stringify(path));
  if(Array.isArray(left)){need(left.length===right.length&&keys.length===left.length,"entire dense original code array "+role);for(let i=0;i<left.length;i++)walk(left[i],right[i],path.concat(i));return;}
  if(Object.hasOwn(left,"code")){
   eq(keys,["code"],"exact original CodeType wrapper "+role);
   need(object(left.code)&&object(right.code),"complete CodeType field maps "+role);
   eq(Object.keys(left.code).sort(),fields.slice().sort(),"all nineteen expected CodeType fields "+role);
   eq(Object.keys(right.code).sort(),fields.slice().sort(),"all nineteen actual CodeType fields "+role);
   const codePath=path.concat("code");codeRows.push({path:codePath,complete_nineteen_fields:fields.slice()});
   for(const field of fields.slice().sort()){
    if(field!=="co_filename"){walk(left.code[field],right.code[field],codePath.concat(field));continue;}
    const before=left.code.co_filename,after=right.code.co_filename;
    need(object(before)&&object(after),"typed original filename values "+role);
    eq(Object.keys(before).sort(),["type","value"],"whole expected typed filename "+role);
    eq(Object.keys(after).sort(),["type","value"],"whole actual typed filename "+role);
    eq(before,{type:"str",value:r.original_path},"exact original recorded compile filename "+role);
    eq(after,{type:"str",value:r.current_path},"exact staged recorded compile filename "+role);
    walk(before.type,after.type,codePath.concat("co_filename","type"));terminalValues++;
    filenameRows.push({path:codePath.concat("co_filename","value"),expected:before.value,actual:after.value,expected_UTF8_identity:identity(UTF8.encode(before.value)),actual_UTF8_identity:identity(UTF8.encode(after.value))});
   }
   return;
  }
  for(const key of keys)walk(left[key],right[key],path.concat(key));
 }
 for(const name of Object.keys(expected).sort()){
  need(object(expected[name])&&object(actual[name]),"whole original top-level function code "+role);
  eq(Object.keys(expected[name]),["code"],"one expected top-level CodeType "+role);
  eq(Object.keys(actual[name]),["code"],"one actual top-level CodeType "+role);
  walk(expected[name],actual[name],[name]);
 }
 need(codeRows.length>=Object.keys(expected).length&&filenameRows.length===codeRows.length&&terminalValues===unchangedTerminalValues+filenameRows.length,"all nested original code fields retained "+role);
 return{
  role,relative_source:relative,source_identity:pin,
  complete_staging_record:r,complete_actual_source_admission_read:originalRead,complete_actual_native_read:currentRead,
  complete_expected_canonical_code_identity:identity(UTF8.encode(canonical(expected))),
  complete_actual_canonical_code_identity:identity(UTF8.encode(canonical(actual))),
  original_whole_proofs_equal_without_staging:same(expected,actual),
  top_level_function_count:Object.keys(expected).length,complete_nested_CodeType_count:codeRows.length,
  complete_original_nineteen_CodeType_fields:fields,complete_CodeType_paths:codeRows,
  compared_terminal_values:terminalValues,unchanged_terminal_values:unchangedTerminalValues,
  exact_staged_filename_values:filenameRows.length,complete_exact_filename_comparisons:filenameRows,
  all_other_original_code_fields_equal:true,all_original_filename_fields_checked_against_custody:true,
  original_metadata_modified:false,global_filename_normalization_applied:false
 };
}
function noFailure(report,label){need(!Object.hasOwn(report,"failure")&&!Object.hasOwn(report,"evidence_errors"),"no failure evidence suppressed "+label);}
async function receive(options){
 need(options&&typeof options.readOriginal==="function"&&typeof options.persist==="function","explicit complete-byte reader and durable result callback");
 const requirement=requirements(options.available),verified=new Map(),durable=[],completed=[];let stage="requirements",originalBytes=0;
 async function save(name,value){const raw=canonical(value)+"\n",pin=identity(UTF8.encode(raw)),receipt=await options.persist(name,raw,Object.freeze({...pin}));durable.push({name,identity:pin,receipt:receipt===undefined?null:JSON.parse(JSON.stringify(receipt))});return pin;}
 async function signal(value){if(options.onProgress)await options.onProgress(canonical(value));}
 async function read(path){need(pins.has(path),"read is restricted to exact original4861 selection");const supplied=await options.readOriginal(path,Object.freeze({...pins.get(path)}));need(supplied instanceof Uint8Array,"complete original Uint8Array");const raw=new Uint8Array(supplied);eq(identity(raw),pins.get(path),"whole original bytes "+path);if(!verified.has(path)){verified.set(path,pins.get(path));originalBytes+=raw.length;}return raw;}
 const json=async path=>parse(await read(path));
 const boundaries={archived_code_executed:false,Python_executed:false,HIA_executed:false,native_executed_by_reader:false,Torch_executed_by_reader:false,runtime_qualified:false,full_pytorch_rewrite_complete:false,original_failed_window2_not_reclassified:true,old_source_and_image_not_replaced:true,private_snapshot_and_wheel_raw_requalification:false};
 if(!requirement.all4861_original_members_available){const result={schema:"heptatorch.saved622.actual-semantic-reception.v1",status:"MISSING_REQUIRED_ORIGINAL_REPORT_BYTES",qualification:"HOLD",requirements:requirement,...boundaries};await save("required-original-bytes.json",result);return{...result,complete_durable_results:durable};}
 try{
  await save("required-original-bytes.json",requirement);
  stage="fixed-source-and-mathematics";const mathematics=MathReview.review(F);eq(identity(UTF8.encode(canonical(mathematics))),fixed.math_canonical_identity,"complete independently reproduced fixture mathematics");await save("complete-fixture-mathematics.json",mathematics);
  stage="complete-main-report-inputs";
  const bindingRaw=await read("application/cold-binding/binding.json"),binding=parse(bindingRaw),native=await json("application/native/report.json"),reference=await json("application/reference/report.json"),referenceReceipt=await json("application/reference/reference-custody/reference-inputs.json");
  const bindingResult=Binding.bind(binding,native);eq(native.binding_identity,identity(bindingRaw),"same whole actual cold binding");Reference.referenceScope(reference,referenceReceipt);
  need(native.schema==="heptatorch.rankn-f32-dag22-saved6-native3445.native.v1"&&native.status==="PASS_ALL_TWENTYTWO_SAVED6_3445_DOUBLE_COLD_NATIVE_TRAJECTORIES"&&native.native_executed===true&&native.Torch_executed===false&&native.numerical_qualified===false&&native.runtime_qualified===false&&native.qualification==="HOLD"&&native.original_finish_EOF_for_all_44===true,"entire original bounded native result");
  need(native.cases.length===44&&native.completed_successful_processes===44,"all44 actual completed native processes");eq(native.unattempted_original_cases,[],"no omitted native case");
  eq(native.complete_original_execution_population,["a","b"].flatMap(side=>F.cases.map((item,index)=>({variant:side,index,name:item.recipe.name,status:"PASS_NATIVE_TRAJECTORY",launch_attempted:true}))),"entire original44 population");
  need(native.public_frames===4270&&native.complete_owner_observations===5418&&native.original_protocol_refusals===574&&native.complete_atomic_refusals===570&&native.saved6_prefix_commits===4,"actual complete native population");
  need(reference.trajectories.length===22&&reference.complete_declared_recipes===22&&reference.complete_tensor_observations===453&&reference.actual_semantic_reference_exceptions===29&&reference.native_wire_refusals_retained_without_Torch_translation===0&&reference.runtime_qualified===false&&reference.qualification==="HOLD","whole original reference population");
  eq(native.source_and_image_custody,native.captured_input_reads,"native complete final custody");eq(reference.input_custody,reference.captured_inputs,"reference complete final custody");
  noFailure(native,"native");noFailure(reference,"reference");await save("complete-cold-and-source-binding.json",bindingResult);
  let applicationBytes=await read(apath),applicationIndex=Index.index(applicationBytes,pins.get(apath).bytes);
  const appHead={};for(const name of["schema","status","qualification","native_executed","Torch_executed","native_launch_attempted","reference_launch_attempted","runtime_qualified","full_pytorch_rewrite_complete","bounded_declared22_finite_matmul_qualified","complete_private_environment_unchanged","complete_private_environment_retained_as_readonly_byte_snapshots"])appHead[name]=applicationIndex.field(name);
  need(appHead.schema==="heptatorch.rankn-f32-dag22-saved6-native3445.application.v1"&&appHead.status===C.actual_success_status&&appHead.qualification===C.bounded_qualification_status&&appHead.native_executed===true&&appHead.Torch_executed===true&&appHead.native_launch_attempted===true&&appHead.reference_launch_attempted===true&&appHead.runtime_qualified===false&&appHead.full_pytorch_rewrite_complete===false&&appHead.bounded_declared22_finite_matmul_qualified===true&&appHead.complete_private_environment_unchanged===true&&appHead.complete_private_environment_retained_as_readonly_byte_snapshots===true&&!applicationIndex.has("failure")&&!applicationIndex.has("evidence_errors"),"original application success predicates retained");
  const processes=await Custody.processReports(read,applicationIndex.field("actual_process_receipts")),readCustody=createReadCustody(processes);readCustody.ingest("native",native.source_and_image_custody);readCustody.ingest("reference",reference.input_custody);readCustody.ingest("cold-binding",binding.application_source_custody);
  const appReads=applicationIndex.field("source_custody");eq(appReads,applicationIndex.field("captured_input_reads"),"entire application source custody");readCustody.ingest("application",appReads);
  const appCode=applicationIndex.field("complete_actual_original_code");eq(appCode.helper,reference.complete_actual_code.helper,"entire actual original reference helper code");await save("complete-application-processes.json",processes);
  applicationIndex=null;applicationBytes=null;
  stage="original-source-admission-and-staging";
  const sourceAdmission=await json("source-admission/report.json"),staging=await json("staged-repository/stage-custody.json");
  need(sourceAdmission.schema==="heptatorch.rankn-f32-dag22-saved6-native3445.native-source-check.v1"&&sourceAdmission.status===C.source_check_status&&sourceAdmission.qualification==="HOLD"&&sourceAdmission.runtime_qualified===false&&sourceAdmission.HIA_executed===false&&sourceAdmission.compiler_executed===false&&sourceAdmission.native_executed===false&&sourceAdmission.Torch_executed===false,"entire separate source-only admission");eq(sourceAdmission.source,C.source,"actual source admission core");
  need(sourceAdmission.declared_recipes===22&&sourceAdmission.planned_native_processes===44&&sourceAdmission.plans_are_not_native_execution===true,"original source planning scope");eq(sourceAdmission.complete_static_plans,F.cases.map(i=>i.plan),"complete fixed22 plans");eq(sourceAdmission.per_cold_planned_totals,C.planned_population.per_cold,"complete original per-side counts");
  eq(sourceAdmission.complete_original69_ABI,Binding.expectedABI().complete_functions,"entire source admission69 ABI");eq(sourceAdmission.complete_current_source_binding_input,C.local_inputs["source-binding.json"],"whole actual current bridge input");
  need(staging.schema==="heptatorch.current-f32-small-reduce.stage.v1"&&staging.status==="PASS_EXACT_INDEPENDENT_STAGE"&&staging.baseline_commit===C.baseline_commit&&staging.original_inputs_unchanged===true&&staging.native_executed===false&&staging.Torch_executed===false,"whole separate original source staging");
  const stagePins={...C.original_stage_inputs,[fixed.original_common_path]:fixed.original_common_identity};
  for(const [name,pin]of Object.entries(C.local_inputs))stagePins[C.dedicated_namespace+"/"+name]=pin;
  stagePins[C.dedicated_namespace+"/contract.json"]=fixed.contract_identity;eq(Object.keys(staging.files).sort(),Object.keys(stagePins).sort(),"all exact independent staged source paths");
  for(const [name,pin]of Object.entries(stagePins)){const r=staging.files[name];eq(r.identity,pin,"complete original/staged input pin");need(r.current_path===processes.staged_repository+"/"+name&&Custody.absolute(r.original_path)&&!(same(r.current_physical.st_dev,r.original_physical.st_dev)&&same(r.current_physical.st_ino,r.original_physical.st_ino)),"distinct original/current staging inode");eq(safe(r.current_physical.st_mode,"mode")&0xfff,safe(r.original_physical.st_mode,"mode")&0xfff,"same entire source mode");readCustody.ingest("staging-current:"+name,{[r.current_path]:{identity:pin,physical:r.current_physical}});readCustody.ingest("staging-original:"+name,{[r.original_path]:{identity:pin,physical:r.original_physical}});}
  readCustody.ingest("source-admission",sourceAdmission.complete_source_reads);
  for(const [role,name]of Object.entries({cases:"cases.py",observer:"observer.py",source_binding:"source_binding.py",failure:"failure.py",prefix_policy:"prefix-policy.py"}))eq(native.complete_actual_code[role],sourceAdmission.complete_actual_module_code[name],"entire actual source/native CodeType evidence "+role);
  const originalCodeStaging=[];
  for(const role of["runner","protocol","owner"])originalCodeStaging.push(compareStagedOriginalCode(role,sourceAdmission.complete_actual_original_code[role],native.complete_actual_code[role],staging,sourceAdmission.complete_source_reads,native.captured_input_reads,processes.staged_repository));
  for(const [role,name]of Object.entries({cases:"cases.py",adapter:"torch_case.py",prefix_policy:"prefix-policy.py"}))eq(reference.complete_actual_code[role],sourceAdmission.complete_actual_module_code[name],"entire source/reference CodeType evidence "+role);
  await save("complete-original-source-evidence.json",{source:C.source,Owner:C.required_Owner,original69_ABI:sourceAdmission.complete_original69_ABI,complete_staged_source_pins:stagePins,complete_static_plans:sourceAdmission.complete_static_plans,current_module_CodeType_metadata_equal:true,original_CodeType_metadata_equal_without_staging:originalCodeStaging.every(row=>row.original_whole_proofs_equal_without_staging),complete_original_CodeType_staging_comparisons:originalCodeStaging,all_original_CodeType_fields_compared:true,CodeType_not_compiled_or_executed_by_host:true,original_source_admission_identity:pins.get("source-admission/report.json"),original_stage_identity:pins.get("staged-repository/stage-custody.json")});
  stage="complete-native-pure-trajectories";
  let pureRaw=await read("application/pure/report.json"),pure=Index.index(pureRaw,pins.get("application/pure/report.json").bytes);pureRaw=null;
  eq(pure.field("schema"),"heptatorch.rankn-f32-dag22-saved6-native3445.native-pure.v1","pure schema");eq(pure.field("status"),"PASS_ALL_ORIGINAL_NATIVE_BYTES_AND_EOF","pure status");
  for(const [name,v]of Object.entries({public_frames:4270,complete_owner_observations:5418,original_refusals:574,complete_atomic_refusals:570,saved6_prefix_commits:4,native_executed_by_reader:false,Torch_executed_by_reader:false}))eq(pure.field(name),v,"entire original pure field "+name);
  need(!pure.has("failure"),"no hidden pure failure");const pureInputs=pure.field("complete_input_reads");eq(pureInputs,pure.field("captured_input_reads"),"all original pure read receipts");readCustody.ingest("pure",pureInputs);
  const pindex=pure.array("trajectories",(r,c)=>{need(c.index<44&&r.variant===(c.index<22?"a":"b")&&r.index===c.index%22,"complete44 original array order");eq(r.trajectory.recipe,F.cases[c.index%22].recipe,"whole recipe in original pure report");});need(pindex.spans.length===44,"complete original44 trajectories");
  const compared=[],states=[];let tensors=0,frames=0,refusals=0,prefixes=0,errors=0,observations=0;
  for(let index=0;index<22;index++){
   stage="case-"+String(index).padStart(2,"0");const item=F.cases[index],leftRow=pure.element(pindex.spans[index]),rightRow=pure.element(pindex.spans[22+index]),left=leftRow.trajectory,right=rightRow.trajectory,target=reference.trajectories[index];eq(left,right,"entire actual paired native trajectory");const reports=[];
   let aReview=null;
   for(const side of["a","b"]){
    const n=index+(side==="b"?22:0),record=native.cases[n],base="application/native/"+side+"/"+String(index).padStart(2,"0")+"/",trajectory=side==="a"?left:right,expectedRow=side==="a"?leftRow:rightRow;
    eq(await json(base+"report.json"),record,"whole aggregate/per-process native record");const traw=await read(base+"trajectory.json");eq(identity(traw),record.trajectory_identity,"whole actual trajectory identity");eq(parse(traw),trajectory,"whole standalone/pure trajectory object");eq(expectedRow.complete_owner_storage,record.complete_owner_storage,"entire original CAS statistics");
    const pairOwner=side==="b"?async(ordinal,w,bytes)=>{
     const old=aReview.report.complete_paired_Owner_candidates[ordinal];need(old&&old.ordinal===ordinal&&old.label===w.label&&old.frame===w.frame&&old.identity.bytes===w.length&&old.identity.sha256===w.sha256,"all original paired Owner roles/identities");const before=await aReview.getOriginalOwnerBytes(w.sha256,w.length);bytesEqual(before,bytes,"every complete paired actual Owner byte");states.push({case:index,ordinal,label:w.label,frame:w.frame,identity:identity(before),entire_raw_bytes_compared:true});
    }:null;
    const result=await Cases.caseReview(item,side,record,trajectory,read,rows,processes.outer_native_pid,binding.images[side],pairOwner);if(side==="a")aReview=result;reports.push(result.report);await save("cases/"+side+"-"+String(index).padStart(2,"0")+".json",result.report);
   }
   const a=Reference.compareTrajectory(left,target,item),b=Reference.compareTrajectory(right,target,item);eq(a,b,"complete paired actual reference comparison");need(a.compared_complete_tensors===item.plan.tensors,"all original14-field observations");
   const wire={};for(const name of["requests.frames.bin","responses.frames.bin"]){const pa="application/native/a/"+String(index).padStart(2,"0")+"/transport/"+name,pb="application/native/b/"+String(index).padStart(2,"0")+"/transport/"+name;const ba=await read(pa),bb=await read(pb);bytesEqual(ba,bb,"entire paired wire "+name);wire[name]=identity(ba);}
   tensors+=2*a.compared_complete_tensors;frames+=2*left.public_frames;refusals+=2*left.rollback_frames;prefixes+=2*left.saved6_prefix_commits;errors+=2*left.status_error_frames;observations+=reports[0].owner_observations+reports[1].owner_observations;
   const row={index,name:item.recipe.name,comparison:a,complete_paired_wire_bytes:wire,complete_Owner_pairs:item.plan.owner_observations};compared.push(row);completed.push(index);await save("cases/paired-"+String(index).padStart(2,"0")+".json",{...row,complete_actual_Torch_negative_events:target.negative_events,complete_native_prefix_events:left.complete_saved6_negative_events});await signal({stage,complete_case:index,complete_cases:completed.length,actual_frames:frames,actual_Owner_reads:observations});
  }
  eq({cases:completed.length,native_processes:2*completed.length,frames,owner_reads:observations,tensors,errors,atomic_refusals:refusals,prefix_commits:prefixes,paired_owners:states.length},EXPECTED,"whole actual22 population recomputed");
  need(reference.trajectories.reduce((n,r)=>n+r.negative_events.filter(e=>Object.hasOwn(e,"actual_exception")).length,0)===29&&reference.trajectories.every(r=>r.negative_events.every(e=>!e.wire_protocol_refusal_not_translated_to_Torch)),"all29 actual reference semantic exceptions");
  const comparison={declared_case_count:22,actual_native_processes:44,actual_Torch_trajectories:22,complete_original_tensor_comparisons:tensors,original14_fields_preserved:D.FIELDS,actual_public_frames:frames,actual_protocol_refusals:errors,actual_atomic_refusals:refusals,actual_Saved6_prefix_commits:prefixes,paired_complete_Owner_bytes_comparisons:states.length,actual_complete_Owner_observations:observations,complete_cases:compared,complete_paired_Owner_identities:states,cross_process_pointer_addresses_not_compared:true,unselected_error_transaction_pointer_length_live_and_bytes_preserved:true,selected_Saved6_actual_before_after_complete_bindings_compared:true,historical_original17_third_layer_failure_preserved_separately:true,arbitrary_depth_autograd_qualified:false,full_PyTorch_rewrite_qualified:false};
  const pureIndexProof=pure.metadata();pure=null;await save("complete-original-comparison.json",comparison);
  stage="whole-original-qualification-and-custody";
  let qualificationRaw=await read(qpath),qualification=Index.index(qualificationRaw,pins.get(qpath).bytes);
  eq(qualification.field("schema"),"heptatorch.rankn-f32-dag22-saved6-native3445.qualification.v1","whole qualification schema");
  for(const [name,v]of Object.entries({status:C.actual_success_status,qualification:C.bounded_qualification_status,runtime_qualified:false,full_pytorch_rewrite_complete:false,native_executed_by_reader:false,Torch_executed_by_reader:false,bounded_declared22_finite_matmul_qualified:true,actual_native_executed:true,actual_Torch_executed:true}))eq(qualification.field(name),v,"entire original qualification "+name);
  need(!qualification.has("failure"),"no qualification failure omitted");eq(qualification.field("complete_comparison"),comparison,"every complete original qualification comparison field");
  eq(qualification.field("binding_identity"),identity(bindingRaw),"qualification binds whole actual source/cold result");eq(qualification.field("actual_images"),binding.images,"qualification binds exact two actual images");
  const qualificationReads=qualification.field("complete_input_reads");eq(qualificationReads,qualification.field("captured_inputs"),"all original qualification final reads");readCustody.ingest("qualification",qualificationReads);
  const privateReview=await Custody.privateMetadata(read,qualification.field("complete_private_environment"));await save("complete-private-metadata-and-explicit-raw-gap.json",privateReview);
  const referenceReview=await Custody.referenceMetadata(read,reference,qualification.field("complete_reference_custody"),processes);await save("complete-reference-metadata-and-explicit-raw-gap.json",referenceReview);
  const qualificationIndexProof=qualification.metadata();qualification=null;
  stage="entire-embedded-qualification";applicationBytes=await read(apath);const embedded=Index.embeddedQualificationEquals(applicationBytes,qualificationRaw);applicationBytes=null;qualificationRaw=null;await save("complete-original-report-equality.json",{complete_pure_index:pureIndexProof,complete_qualification_index:qualificationIndexProof,complete_application_embedding:embedded});
  stage="all-original-selected-bytes";for(const r of rows)if(!verified.has(r.path))await read(r.path);
  need(verified.size===4861&&originalBytes===fixed.selection.chosen_total_bytes,"every one of the full4861 original selected files rehashed without omission");
  const custody=readCustody.finish();await save("complete-original-read-custody-metadata.json",custody);
  const result={schema:"heptatorch.saved622.actual-semantic-reception.v1",status:"PASS_COMPLETE_SELECTED_ORIGINAL_BYTES_AND_BOUNDED22_NUMERIC_OWNER_SEMANTICS",qualification:"PASS_SELECTED_NUMERIC_OWNER_PROTOCOL_SCOPE_ONLY",...boundaries,source:C.source,Owner:C.required_Owner,actual_image:binding.images.a.native,original_application_status:appHead,original_qualification_status:C.actual_success_status,original_bounded_qualification:C.bounded_qualification_status,original_qualification_unchanged:true,all_original_report_comparison_fields_recomputed:true,actual_semantic_population:EXPECTED,complete_actual_original_selection_count:verified.size,complete_actual_original_selection_bytes:originalBytes,complete_verified_original_files:[...verified].map(([path,identity])=>({path,identity})),whole_original_qualification_embedded_value_equal:true,all_original29_reference_negative_events_retained:true,only_cases13_and21_commit_prefixes:true,all_original14_tensor_fields_preserved:true,original_fixed_native_publication:fixed.native_publication,raw_private_snapshot_and_wheel_members_not_selected:true,raw_HIA_and_ELF_not_reopened_by_this_checker:true,independent_CPythons_CodeType_compilation_not_performed:true,received_provenance:options.transportProvenance===undefined?null:JSON.parse(JSON.stringify(options.transportProvenance)),completed_case_indexes:completed};
  await save("complete-semantic-result.json",result);return{...result,complete_durable_results:durable};
 }catch(error){
  const result={schema:"heptatorch.saved622.actual-semantic-reception.v1",status:"FAIL_COMPLETE_ORIGINAL_SEMANTIC_RECEPTION",qualification:"HOLD",...boundaries,first_failure:{stage,name:error?.name||"Error",message:String(error?.message||error)},completed_case_indexes:completed.slice(),complete_original_files_read_before_failure:[...verified].map(([path,identity])=>({path,identity})),original_bytes_read_before_failure:originalBytes,actual_semantic_population:null};
  try{await save("first-semantic-failure.json",result);}catch(saveError){result.failure_persistence_error={name:saveError?.name||"Error",message:String(saveError?.message||saveError)};}
  return{...result,complete_durable_results:durable};
 }
}
return Object.freeze({requirements,receive});
}return createSaved6ApplicationSemanticReader;
