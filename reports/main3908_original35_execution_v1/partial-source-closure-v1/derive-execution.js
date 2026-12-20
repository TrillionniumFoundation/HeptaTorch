function deriveOriginal35PartialExecutionClosure(input,metadata,verifier,U,gitBlob) {
 "use strict";
 const checks=[],need=(v,label)=>{if(!v)throw Error("partial execution closure: "+label);checks.push(label);};
 const id=raw=>({blob_sha:gitBlob(raw),...U.identity(raw)}),clean=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const same=(a,b)=>{if(a===b)return true;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>same(v,b[i]));if(!a||!b||typeof a!=="object"||typeof b!=="object")return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return same(x,y)&&x.every(k=>same(a[k],b[k]));};
 const read=(row,label)=>{need(row&&typeof row.raw==="string"&&same(id(row.raw),row.pin),label+" complete bytes/SHA/Git");return row.raw;};
 const clone=v=>JSON.parse(JSON.stringify(v)),render=v=>JSON.stringify(v,null,2)+"\n";
 const NS="tools/current_runtime/main3908_original35_execution_v1",TEST="tests/main3908_original35_candidate_v1";
 const CP=TEST+"/coordinator-contract.json",FP=TEST+"/f64_view.py",GP="tools/current_runtime/main3908_generator131_v1/contract.json";
 const PARTIAL="tools/current_runtime/main3908_original35_qualification_v1";
 const LP=PARTIAL+"/source-ledger.json",SP=PARTIAL+"/source-contract.json",PW=".github/workflows/hia-main3908-original35-source-preflight.yml";
 const CW=".github/workflows/hia-main3908-original35-complete-source-preflight.yml",NW=".github/workflows/hia-main3908-original35-native.yml";
 const PROOF=NS+"/basis/partial-source-alignment.json",EP=NS+"/contract.json",VP=NS+"/activation.py";
 const MP="reports/main3908_original35_execution_v1/activation-v1/complete-fixed-execution-inputs.json";
 need(input.schema==="heptatorch.main3908.original35.partial-execution-closure-input.v1","fixed complete source closure input");
 need(metadata.status==="PASS_COMPLETE_PARTIAL_METADATA_SOURCE_ALIGNMENT_ONLY"&&metadata.check_count===647&&verifier.status==="SOURCE_ONLY_EXPLICIT_METADATA_ALIGNMENT"&&verifier.check_count===39,"complete preceding pure source stages");
 const oldContractRaw=read(input.parent_execution_contract,"parent execution contract"),oldWorkflow=read(input.parent_workflow,"parent18-step workflow"),oldManifestRaw=read(input.parent_manifest,"parent508 input manifest");
 const oldContract=JSON.parse(oldContractRaw),oldManifest=JSON.parse(oldManifestRaw);
 need(render(oldContract)===oldContractRaw&&render(oldManifest)===oldManifestRaw,"original exact JSON formatting preserved");
 const contractGenerator=read(input.contract_generator,"unchanged contract generator"),workflowGenerator=read(input.workflow_generator,"unchanged workflow generator");
 need(input.contract_generator.pin.blob_sha==="f2c371a09dff496b6d1df009cd3d695b1827a4c9"&&input.workflow_generator.pin.blob_sha==="c45815d98231a68e4354adbf985d12f44f5649c1","both original source generators remain unchanged");
 const makeContract=new Function(contractGenerator+"\nreturn deriveOriginal35ExecutionContract;")(),makeWorkflow=new Function(workflowGenerator+"\nreturn deriveOriginal35ExecutionWorkflow;")();
 const baseInput=clone(input.base_contract_input);
 for(const [name,row]of Object.entries(baseInput.sources))read(row,"complete original execution source "+name);
 need(same(baseInput.sources["activation.py"].pin,verifier.before)&&same(id(verifier.complete_before),verifier.before)&&same(id(verifier.complete_after),verifier.after),"one exact execution Python verifier successor");
 baseInput.sources["activation.py"]={raw:verifier.complete_after,pin:verifier.after};
 const intermediate=makeContract(baseInput,U,gitBlob),intermediateSpec=intermediate.complete_contract;
 const expectedIntermediate=clone(oldContract);expectedIntermediate.execution_sources["activation.py"]=verifier.after;
 need(same(intermediateSpec,expectedIntermediate)&&intermediate.complete_files[EP]===render(expectedIntermediate),"original contract generator reproduces every old field with only the new verifier pin");
 const basePins=Object.fromEntries(Object.entries(intermediate.complete_workflow_input_pins).map(([p,r])=>[p,clean(r)]));
 const oldPins=clone(basePins);oldPins[VP]=input.base_contract_input.sources["activation.py"].pin;oldPins[EP]=input.parent_execution_contract.pin;
 need(same(oldPins,oldManifest.complete_fixed_inputs)&&Object.keys(oldPins).length===508,"all original508 execution inputs exactly reconstructed");
 const oldGenerated=makeWorkflow({complete_contract:oldContract,complete_identities:{[EP]:input.parent_execution_contract.pin},complete_workflow_input_pins:oldPins},U,gitBlob);
 need(oldGenerated.complete_source===oldWorkflow&&same(oldGenerated.identity,input.parent_workflow.pin),"original unchanged workflow generator recreates the entire active17 workflow beforeimage");
 const proofRaw=metadata.complete_runtime_proof_raw,proofPin=id(proofRaw);
 need(same(JSON.parse(proofRaw),metadata.complete_runtime_proof),"whole complete source alignment proof serialization");
 const aligned=JSON.parse(metadata.complete_files[CP]),expected=clone(intermediateSpec);
 expected.active402_package_inputs=clone(aligned.package_files);
 expected.support_files["basis/partial-source-alignment.json"]=proofPin;
 expected.source_compatibility_layer={path:PROOF,...proofPin};
 const property=(key,value,indent)=>{
  const lines=JSON.stringify(value,null,2).split("\n"),pad=" ".repeat(indent);
  return pad+JSON.stringify(key)+": "+lines[0]+lines.slice(1).map(line=>"\n"+pad+line).join("");
 };
 const derivations=[];
 function start(path,before){return{path,before,raw:before,edits:[]};}
 function replace(w,label,left,right){
  const at=w.raw.indexOf(left);need(left&&left!==right&&at>=0&&w.raw.indexOf(left,at+left.length)<0,"unique whole edit "+label);
  const before=U.identity(w.raw),next=w.raw.slice(0,at)+right+w.raw.slice(at+left.length);
  w.edits.push({label,byte_offset:at,character_offset:at,before:left,after:right,complete_input:before,complete_output:U.identity(next)});w.raw=next;
 }
 function finish(w){
  let reverse=w.raw;
  for(const e of [...w.edits].reverse()){
   need(same(U.identity(reverse),e.complete_output)&&reverse.slice(e.byte_offset,e.byte_offset+e.after.length)===e.after,"full reverse location "+w.path+" "+e.label);
   reverse=reverse.slice(0,e.byte_offset)+e.before+reverse.slice(e.byte_offset+e.after.length);
   need(same(U.identity(reverse),e.complete_input),"full reverse identity "+w.path+" "+e.label);
  }
  need(reverse===w.before,"whole inverse restores "+w.path);
  let again=reverse;for(const e of w.edits)again=again.slice(0,e.byte_offset)+e.after+again.slice(e.byte_offset+e.before.length);
  need(again===w.raw,"whole second forward "+w.path);
  const row={path:w.path,before:id(w.before),after:id(w.raw),complete_before:w.before,complete_after:w.raw,complete_edits:w.edits,whole_forward:true,whole_reverse:true,whole_second_forward:true};derivations.push(row);return row;
 }
 const work=start(EP,oldContractRaw);
 replace(work,"bind the strict metadata successor verifier",property("activation.py",oldContract.execution_sources["activation.py"],4),property("activation.py",verifier.after,4));
 replace(work,"retain all old support pins and add the whole explicit compatibility proof",property("support_files",oldContract.support_files,2),property("support_files",expected.support_files,2));
 replace(work,"bind every final active402 source identity",property("active402_package_inputs",oldContract.active402_package_inputs,2),property("active402_package_inputs",expected.active402_package_inputs,2));
 replace(work,"require the complete source compatibility layer","\n}\n",",\n"+property("source_compatibility_layer",expected.source_compatibility_layer,2)+"\n}\n");
 const er=finish(work),spec=JSON.parse(er.complete_after);
 need(same(spec,expected),"only the four explicit execution-contract changes");
 need(same(spec.actual_source_activation,oldContract.actual_source_activation)&&same(spec.fixed402_original_inputs,oldContract.fixed402_original_inputs)&&same(spec.fixed402_parent_package_inputs,oldContract.fixed402_parent_package_inputs),"original3 activation, original402 parents and actual receipt pointers remain unchanged");
 const pins=clone(basePins);
 for(const p of [LP,SP,PW,CP])pins[p]=metadata.complete_identities[p];
 pins[PROOF]=proofPin;pins[EP]=er.after;
 need(Object.keys(pins).length===509&&Object.keys(pins).filter(p=>!Object.prototype.hasOwnProperty.call(oldPins,p)).join("")===PROOF,"exactly one new proof input; final509 total is measured");
 const expectedPinChanges=[VP,EP,LP,SP,PW,CP,PROOF].sort(),actualPinChanges=Object.keys(pins).filter(p=>!same(pins[p],oldPins[p])).sort();
 need(same(expectedPinChanges,actualPinChanges),"all final input changes have an explicit seven-path whitelist");
 for(const [path,pin]of Object.entries(oldPins))if(!expectedPinChanges.includes(path))need(same(pins[path],pin),"all other original execution input identities remain exact "+path);
 const finalWorkflow=makeWorkflow({complete_contract:spec,complete_identities:{[EP]:er.after},complete_workflow_input_pins:pins},U,gitBlob);
 need(finalWorkflow.source_pin_count===509&&finalWorkflow.exact_step_count===18&&finalWorkflow.execution_enabled===true,"same enabled18-step gate with509 fully fixed inputs");
 const steps=raw=>{const m=[...raw.matchAll(/^      - name: (.+)$/gm)];return m.map((v,i)=>({name:JSON.parse(v[1]),raw:raw.slice(v.index,i+1<m.length?m[i+1].index:raw.length)}));};
 const oldSteps=steps(oldWorkflow),newSteps=steps(finalWorkflow.complete_source);
 need(oldSteps.length===18&&same(oldSteps.map(s=>s.name),newSteps.map(s=>s.name)),"all18 original workflow names and ordering");
 const wfWork=start(NW,oldWorkflow),changedSteps=[];
 for(let i=0;i<18;i++){
  const a=oldSteps[i],b=newSteps[i];if(a.raw===b.raw){need(true,"complete unchanged native workflow step "+i+" "+a.name);continue;}
  if(i===0)need(b.raw.replace("            /"+PROOF+"\n","")===a.raw,"only one new full-proof sparse path in the current checkout");
  else if(i===4)need(same(finalWorkflow.complete_source_pins,Object.fromEntries(Object.entries(pins).map(([p,row])=>[p,{bytes:row.bytes,sha256:row.sha256}]))),"the input binding step checks every final509 full byte identity");
  else need(b.raw.split(er.after.sha256).join(input.parent_execution_contract.pin.sha256)===a.raw,"every executable step differs only in the exact execution-contract SHA "+i);
  replace(wfWork,"complete workflow step "+i+" "+a.name,a.raw,b.raw);changedSteps.push({index:i,name:a.name});
 }
 const wr=finish(wfWork);need(wr.complete_after===finalWorkflow.complete_source&&same(wr.after,finalWorkflow.identity),"entire final workflow and original-generator output agree");
 need(finalWorkflow.complete_source.includes('    timeout-minutes: 360')&&finalWorkflow.complete_source.includes('    if: true'),"original native budget and explicit activation guard unchanged");
 const completeWF=start(CW,metadata.complete_workflow_before),oldCompleteHash="4f1443b0b1c9a9d3c2fe8431f5f1d17d2cbc637e25e8380acf7e9ed87e060c16",finalCoordinator=metadata.complete_identities[CP];
 replace(completeWF,"bind final coordinator for complete source shell verification",'"'+oldCompleteHash+'" "current35/'+CP+'"','"'+finalCoordinator.sha256+'" "current35/'+CP+'"');
 replace(completeWF,"bind final coordinator for complete source checker CLI",'--contract-sha256 "'+oldCompleteHash+'"','--contract-sha256 "'+finalCoordinator.sha256+'"');
 const cwr=finish(completeWF);need(cwr.complete_after===metadata.complete_files[CW]&&cwr.after.bytes===31587,"complete source gate has the final coordinator SHA at both original sites");
 const manifest=clone(oldManifest);
 manifest.complete_fixed_inputs=pins;
 manifest.complete_input_roles[PROOF]=["explicit partial-source metadata compatibility proof"];
 manifest.complete_input_roles[CP]=["three-file activation beforeimage","explicit partial-source metadata successor"];
 manifest.input_count=Object.keys(pins).length;
 manifest.whole_input_bytes=Object.values(pins).reduce((n,p)=>n+p.bytes,0);
 manifest.active402_unchanged_source_inputs=397;
 manifest.workflow={path:NW,...wr.after};
 manifest.explicit_partial_source_metadata_alignment=3;
 manifest.complete_followup_alignment={path:PROOF,...proofPin};
 manifest.final_coordinator={path:CP,...finalCoordinator};
 const mw=start(MP,oldManifestRaw);
 for(const key of ["complete_fixed_inputs","complete_input_roles","input_count","whole_input_bytes","active402_unchanged_source_inputs","workflow"])replace(mw,"rebind complete publication evidence "+key,property(key,oldManifest[key],2),property(key,manifest[key],2));
 replace(mw,"record exact added metadata source scope","\n}\n",",\n"+property("explicit_partial_source_metadata_alignment",3,2)+",\n"+property("complete_followup_alignment",manifest.complete_followup_alignment,2)+",\n"+property("final_coordinator",manifest.final_coordinator,2)+"\n}\n");
 const mr=finish(mw);need(same(JSON.parse(mr.complete_after),manifest),"complete final509 publication evidence");
 const finalIdentities=clone(input.parent17_identities);
 for(const [p,pin]of Object.entries(metadata.complete_identities))finalIdentities[p]=pin;
 finalIdentities[VP]=verifier.after;finalIdentities[PROOF]=proofPin;finalIdentities[EP]=er.after;finalIdentities[NW]=wr.after;finalIdentities[MP]=mr.after;
 need(Object.keys(finalIdentities).length===22,"complete22 output union with original17, both live source gates and one additional proof");
 const newFiles={...metadata.complete_files,[VP]:verifier.complete_after,[PROOF]:proofRaw,[EP]:er.complete_after,[NW]:wr.complete_after,[MP]:mr.complete_after};
 for(const [p,raw]of Object.entries(newFiles))need(same(id(raw),finalIdentities[p]),"every final produced whole file identity "+p);
 const oldSource=JSON.parse(input.base_contract_input.parent_coordinator.raw),finalSource={...aligned.original_files,...aligned.package_files},originalSource={...oldSource.original_files,...oldSource.package_files};
 const changedFromOriginal=Object.keys(finalSource).filter(p=>!same(finalSource[p],originalSource[p])).sort();
 need(same(changedFromOriginal,[FP,GP,LP,SP,PW].sort()),"exact final397 unchanged original402 inputs and five explicit changes");
 return {
  schema:"heptatorch.main3908.original35.partial-execution-closure-generation.v1",
  status:"PASS_EXPLICIT_PARTIAL_SOURCE_AND_ACTIVE_EXECUTION_CLOSURE_SOURCE_ONLY",
  complete_new_files:newFiles,complete_final22_identities:finalIdentities,
  complete_derivations:derivations,complete_final_execution_contract:spec,
  complete_final_fixed_input_manifest:manifest,
  unchanged_contract_generator:input.contract_generator.pin,unchanged_workflow_generator:input.workflow_generator.pin,
  original_three_file_activation:input.base_contract_input.activation.pin,
  complete_runtime_alignment_proof:{path:PROOF,...proofPin},
  measured_final_runtime_inputs:509,measured_whole_fixed_input_bytes:manifest.whole_input_bytes,
  final_active402_bytes:aligned.complete_source_bytes,final_active402_inputs:402,
  original402_inputs_unchanged:397,active17_source_inputs_unchanged:399,
  workflow_steps:18,workflow_changed_steps:changedSteps,complete_source_steps:4,partial_source_steps:4,
  original_partial_checker_unchanged:true,original_complete_checker_unchanged:true,
  original_35_groups:35,original_35_comparisons:16365,F64_cases:1124,F64_sessions:1175,
  Generator_preparation9_retained:true,Generator_original11_and71_retained:true,
  complete_checks:checks,check_count:checks.length,
  Python_executed:false,native_executed:false,Torch_executed:false,logs_read:false,archive_decoded:false,refs_changed:false,workflow_dispatched:false,
  fresh_active402_qualified:false,native_qualified:false,numeric_qualified:false,whole_project_status:"HOLD"
 };
}