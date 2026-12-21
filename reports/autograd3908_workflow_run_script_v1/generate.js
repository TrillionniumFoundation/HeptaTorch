async function buildAutograd3908WorkflowSuccessor(input,readRaw,U,G){
 "use strict";
 const checks=[],identity=s=>({blob_sha:G(s,U),...U.identity(s)}),brief=p=>({bytes:p.bytes,sha256:p.sha256});
 const need=(v,label)=>{if(!v)throw new Error(label);checks.push({label,status:"PASS"});};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 async function read(p){const raw=await readRaw(p);const got=identity(raw);need(["blob_sha","bytes","sha256"].every(k=>p[k]===got[k]),"whole SOURCE "+p.path);return raw;}
 need(input.schema==="heptatorch.autograd3908.workflow-run-source-successor.input.v1","fixed SOURCE-only input");
 need(input.execution.native===false&&input.execution.CPython===false&&input.execution.refs===false,"no runtime or ref capability");
 const library=await read(input.extraction_library),A=new Function(library+";return createWorkflowRunScriptExtraction;")()(U,G);
 const before=await read(input.workflow),contractRaw=await read(input.contract),contract=JSON.parse(contractRaw);
 need(JSON.stringify(contract,null,2)+"\n"===contractRaw,"complete predecessor contract formatting unchanged");
 const parsed=A.scan(before),selected=parsed.runs.filter(r=>r.job==="tensor"&&r.name==="Bind the complete new Exp launcher and fixed original build inputs");
 need(selected.length===1,"one exact native-input binder");
 const run=selected[0],scriptBefore=run.value;
 need(run.header==="|"&&run.characters===121448&&run.bytes===121448&&run.working_directory===".tensor-native","complete original121448-byte same-directory literal");
 need(!scriptBefore.includes("$"+"{{")&&!/\$0|\$\{0\}|BASH_SOURCE|BASH_LINENO|BASH_ARGC|BASH_ARGV|FUNCNAME|BASH_COMMAND|\bLINENO\b|^[ \t]*trap\b|^[ \t]*return\b/gm.test(scriptBefore),"no expression or shell source-context dependency");
 need(scriptBefore.startsWith("python3.12 -I -S -B - <<'PY'\n")&&scriptBefore.endsWith("\nPY\n"),"same single isolated Python stdin command");
 const mapStart=scriptBefore.indexOf("pins = ")+7,mapEnd=scriptBefore.indexOf("\nfor name,pin in pins.items():",mapStart);
 need(mapStart>=7&&mapEnd>mapStart,"exact original complete pin-map boundaries");
 const mapText=scriptBefore.slice(mapStart,mapEnd),oldMap=JSON.parse(mapText);
 need(JSON.stringify(oldMap,null,2)===mapText&&Object.keys(oldMap).length===636,"all original636 inputs");
 const replacements=[],newMap={...oldMap},external=[];
 function uniqueEdit(raw,beforeText,afterText,kind){
  const at=raw.indexOf(beforeText);need(at>=0&&raw.indexOf(beforeText,at+1)<0,"unique complete edit "+kind);
  return{kind,before_offset:at,before:beforeText,after:afterText};
 }
 function property(key,value){return"  "+JSON.stringify(key)+": "+JSON.stringify(value,null,2).replace(/\n/g,"\n  ");}
 need(input.external_changes.length===8&&new Set(input.external_changes.map(r=>r.after.path)).size===8,"exact eight external producer bindings");
 for(const row of input.external_changes){
  const path=row.after.path,raw=await read(row.after);
  need(eq(oldMap[path],row.before),"complete old producer identity "+path);
  need(!eq(row.before,brief(row.after)),"actual producer identity differs "+path);
  newMap[path]=brief(row.after);
  const oldText=property(path,row.before),newText=property(path,newMap[path]);
  const local=uniqueEdit(mapText,oldText,newText,"external_input_"+path);
  replacements.push({...local,before_offset:mapStart+local.before_offset});
  external.push({path,before:row.before,after:row.after});
  if(path==="tools/current_runtime/main3908_exp_native_v1/contract.json"){
   const v=JSON.parse(raw);
   need(v.native_execution_enabled===true&&v.actual_native_identity===null,"current external native SOURCE contract remains without actual image");
  }
  if(path===input.exp_workflow.path){
   const s=A.scan(raw);
   need(s.steps.length===36&&s.runs.length===24&&s.runs.every(r=>r.kind==="literal"&&r.characters<=21000),"exact repaired external Exp workflow bound");
  }
 }
 const scriptChange=A.apply(scriptBefore,replacements),scriptRaw=scriptChange.after;
 const newMapText=scriptRaw.slice(mapStart,scriptRaw.indexOf("\nfor name,pin in pins.items():",mapStart));
 need(eq(JSON.parse(newMapText),newMap),"complete636 after-map, no missing or reordered input");
 for(const path of Object.keys(oldMap))need(eq(newMap[path],input.external_changes.some(r=>r.after.path===path)?brief(input.external_changes.find(r=>r.after.path===path).after):oldMap[path]),"precise original input retained or rebound "+path);
 need(scriptBefore.slice(0,mapStart)===scriptRaw.slice(0,mapStart)&&scriptBefore.slice(mapEnd)===scriptRaw.slice(scriptRaw.indexOf("\nfor name,pin in pins.items():",mapStart)),"whole original Python validation predicates unchanged");
 const scriptPin={path:input.script_path,...identity(scriptRaw)};
 need(input.script_path==="tools/public_tensor_autograd_main3908_frontend_v1/workflow-native-inputs.sh","new script lives in existing consumer checkout and trigger namespace");
 const currentNative=external.find(r=>r.path==="tools/current_runtime/main3908_exp_native_v1/contract.json").after;
 const currentTransport=external.find(r=>r.path==="tools/current_runtime/main3908_exp_application_gate_v1/contract.json").after;
 const currentWorkflow=external.find(r=>r.path===input.exp_workflow.path).after;
 const historicalFields={};
 for(const k of ["current_native_code_publication","current_native_contract","current_transport_profile","current_native_workflow"])historicalFields[k]=contract[k];
 const updates={
  production_files:{...contract.production_files,[scriptPin.path]:brief(scriptPin)},
  current_native_code_publication:input.external_activation_publication,
  current_native_contract:{path:currentNative.path,...brief(currentNative)},
  current_transport_profile:{path:currentTransport.path,...brief(currentTransport),publication:input.external_activation_publication,actual_archive_or_report_receipt:false},
  current_native_workflow:{path:currentWorkflow.path,...brief(currentWorkflow),source_publication:null,source_checkout:"$"+"{{ github.sha }}",source_generation_ready:input.exp_generation_ready,source_binding_only:true,native_execution_enabled:true,consumer_native_execution_enabled:false,actual_native_qualification_transferred:false}
 };
 const rebinding={
  schema:"heptatorch.public.autograd3908.workflow-build-input-rebinding.v1",
  status:"SOURCE_ONLY_CONSUMER_NATIVE_HOLD",
  complete_predecessor_frontend_contract:input.contract,
  complete_predecessor_current_binding_fields:historicalFields,
  complete_external_pin_changes:external,
  workflow_script:scriptPin,
  original_workflow_run_literal:identity(scriptBefore),
  original_input_count:636,current_input_count:636,unchanged_input_count:628,
  complete_original_validation_code_unchanged:true,
  current_checkout:"$"+"{{ github.sha }}",
  external_native_activation_publication:input.external_activation_publication,
  external_workflow_publication:null,
  external_workflow_publication_note:"Exact candidate workflow identity is mandatory in this same checkout; this field does not claim a future publication or an executed gate.",
  bundled_native_contract_preserved:contract.production_files["tools/public_tensor_autograd_main3908_frontend_v1/package/heptatorch/_tensor_sources/tools/current_runtime/main3908_exp_native_v1/contract.json"],
  bundled_profile_preserved:contract.production_files["tools/public_tensor_autograd_main3908_frontend_v1/package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"],
  installed_package_unchanged:true,public_API_unchanged:true,source_lineage_unchanged:true,
  original_source_job_steps:4,original_tensor_job_steps:52,
  consumer_native_job_if:"false",consumer_native_execution_enabled:false,
  old_SOURCE_or_native_results_requalified:false,actual_CPython_executed:false,actual_native_executed:false,actual_Torch_executed:false
 };
 const contractEdits=[];
 for(const [key,value]of Object.entries(updates))contractEdits.push(uniqueEdit(contractRaw,property(key,contract[key]),property(key,value),"contract_"+key));
 need(contractRaw.endsWith("\n}\n")&&!Object.prototype.hasOwnProperty.call(contract,"workflow_build_input_rebinding"),"new explicit consumer binding field");
 contractEdits.push({kind:"append_current_checkout_and_historical_scope",before_offset:contractRaw.length-3,before:"\n}\n",after:",\n"+property("workflow_build_input_rebinding",rebinding)+"\n}\n"});
 const contractChange=A.apply(contractRaw,contractEdits),afterContract=JSON.parse(contractChange.after),contractPin={path:input.contract.path,...identity(contractChange.after)};
 need(eq(afterContract.exp_extension,contract.exp_extension)&&eq(afterContract.source_derivations,contract.source_derivations),"entire historical Exp extension and source lineage retained");
 for(const key of Object.keys(contract))if(!Object.prototype.hasOwnProperty.call(updates,key))need(eq(afterContract[key],contract[key]),"unchanged complete contract field "+key);
 for(const path of Object.keys(contract.production_files))need(eq(afterContract.production_files[path],contract.production_files[path]),"unchanged original consumer production identity "+path);
 need(afterContract.native===null&&afterContract.native_execution_enabled===false&&afterContract.workflow.native_execution_enabled===false&&afterContract.actual_native_autograd_executed===false&&afterContract.actual_Torch_reference_executed===false,"consumer actual native/Torch boundary remains false");
 const workflowEdits=[],literalCommands=[
  "printf '%s  %s\\n' '"+scriptPin.sha256+"' '"+scriptPin.path+"' | sha256sum --check --strict",
  '. "./'+scriptPin.path+'"'
 ];
 workflowEdits.push({kind:"same_shell_exact_script_after_eight_pin_rebinding",before_offset:run.body_start,before:before.slice(run.body_start,run.body_end),after:literalCommands.map(line=>" ".repeat(run.indent)+line+"\n").join("")});
 const contractItem=JSON.stringify(input.contract.path)+":"+JSON.stringify(brief(input.contract));
 const replacementItem=JSON.stringify(scriptPin.path)+":"+JSON.stringify(brief(scriptPin))+","+JSON.stringify(input.contract.path)+":"+JSON.stringify(brief(contractPin));
 const occurrences=[...before.matchAll(new RegExp(contractItem.replace(/[.*+?^${}()|[\]\\]/g,"\\$&"),"g"))];
 need(occurrences.length===2,"two complete consumer source pin maps bind the old contract");
 for(const m of occurrences)workflowEdits.push({kind:"bind_script_and_successor_contract_"+m.index,before_offset:m.index,before:contractItem,after:replacementItem});
 const checkout=parsed.steps.filter(s=>s.raw.includes('          path: ".tensor-native"\n')&&s.raw.includes('          ref: "'+"$"+"{{ github.sha }}"+'"\n'));
 need(checkout.length===1,"one actual current external-source checkout");
 const sparse="          sparse-checkout: |\n",si=checkout[0].raw.indexOf(sparse);need(si>=0,"original complete external sparse map");
 workflowEdits.push({kind:"script_in_external_working_directory",before_offset:checkout[0].start+si+sparse.length,before:"",after:"            /"+scriptPin.path+"\n"});
 const wfChange=A.apply(before,workflowEdits),after=A.scan(wfChange.after),workflowPin={path:input.workflow.path,...identity(wfChange.after)};
 need(before.includes('    if: "false"\n')&&wfChange.after.includes('    if: "false"\n'),"literal disabled tensor job unchanged");
 need(parsed.steps.length===56&&after.steps.length===56&&after.steps.filter(s=>s.job==="source").length===4&&after.steps.filter(s=>s.job==="tensor").length===52,"complete4 SOURCE and52 original tensor steps");
 need(after.runs.length===43&&after.runs.every(r=>r.kind==="literal"&&r.characters<=21000),"all43 actual run values fit21000");
 const changedSteps=new Set();
 for(let n=0;n<parsed.steps.length;n++){
  const old=parsed.steps[n],fresh=after.steps[n];
  need(old.job===fresh.job&&old.name===fresh.name&&old.id===fresh.id&&old.working_directory===fresh.working_directory,"whole step identity/order/directory "+n);
  const changed=workflowEdits.some(e=>e.before_offset>=old.start&&e.before_offset<old.end);
  if(changed)changedSteps.add(n);else need(old.raw===fresh.raw,"complete untouched step "+n);
 }
 for(const s of after.steps.filter(s=>s.job==="source"||s.raw.includes("path: .tensor-source")))if(s.raw.includes("actions/checkout"))need(s.raw.includes("/tools/public_tensor_autograd_main3908_frontend_v1/"),"existing consumer directory includes new script "+s.name);
 need(wfChange.after.includes("      - tools/public_tensor_autograd_main3908_frontend_v1/**\n"),"existing directory trigger includes new script");
 const consumers=[];
 for(const p of input.consumer_sources){
  const raw=await read(p);
  if(p.path.endsWith(".py"))need(!/\bcurrent_native_contract\b|\bcurrent_native_workflow\b|\bcurrent_native_code_publication\b|\bcurrent_transport_profile\b/.test(raw),"current-binding metadata is separate from bundled runtime guard "+p.path);
  consumers.push(p);
 }
 const get=path=>input.consumer_sources.find(p=>p.path===path);
 need(get("tests/public_tensor_autograd_main3908_frontend_v1/common.py")&&get("tests/public_tensor_autograd_main3908_frontend_v1/check.py")&&get("tests/public_tensor_autograd_main3908_frontend_v1/exp_source.py")&&get("tools/public_tensor_autograd_main3908_frontend_v1/package/heptatorch/tensors.py"),"real source and Runtime consumer chain supplied");
 return{schema:"heptatorch.autograd3908.workflow-run-source-successor.complete-result.v1",status:"PASS_SOURCE_ONLY_NATIVE_HOLD",input,production:[{pin:workflowPin,complete_raw:wfChange.after},{pin:scriptPin,complete_raw:scriptRaw},{pin:contractPin,complete_raw:contractChange.after}],complete_original_script:{pin:identity(scriptBefore),complete_raw:scriptBefore},whole_derivations:[
 {path:input.workflow.path,before:input.workflow,after:workflowPin,edits:wfChange.edits,whole_forward_and_reverse_exact:true},
 {path:input.script_path,before:identity(scriptBefore),after:scriptPin,edits:scriptChange.edits,whole_forward_and_reverse_exact:true},
 {path:input.contract.path,before:input.contract,after:contractPin,edits:contractChange.edits,whole_forward_and_reverse_exact:true}
 ],complete_external_inputs:external,complete_consumer_sources:consumers,checks:checks.length,complete_checks:checks,summary:{production_files:3,external_pin_changes:8,original_build_inputs:636,unchanged_build_inputs:628,original_consumer_production_files:Object.keys(contract.production_files).length,current_consumer_production_files:Object.keys(afterContract.production_files).length,source_steps:4,tensor_steps:52,runs:43,max_run_characters:Math.max(...after.runs.map(r=>r.characters)),changed_workflow_steps:[...changedSteps],original_API_fixture_reference_and_lineage_unchanged:true,bundled_private_contract_and_profile_unchanged:true,native_job_if:"false",consumer_native_enabled:false,source_execution_qualifies_native:false},scope:{CPython:false,shell:false,native:false,Torch:false,logs:false,dispatch:false,refs:false}};
}