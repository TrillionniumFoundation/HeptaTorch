function generateAdam16VerifiedOuterContextBridge(input,identity){
"use strict";
let checks=0;const need=(v,m)=>{checks++;if(!v)throw Error("Adam16 verified outer-context bridge: "+m);};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const copy=x=>JSON.parse(JSON.stringify(x));
const paths=input.paths,files={},ledgers=[];
need(input.fixed_head==="65591efeca2b6152b5ea84494e270d3608a8f39a","fixed original failing source head");
for(const [key,row] of Object.entries(input.originals)){
 need(typeof row.raw==="string"&&eq(identity(row.raw),row.identity),"entire original source "+key);
 files[key]=row.raw;
}
function edit(key,before,after,label){
 need(before!==after&&files[key].split(before).length===2,"unique exact before fragment "+label);
 const from=files[key],offset=from.indexOf(before),to=from.slice(0,offset)+after+from.slice(offset+before.length);
 need(to.slice(offset,offset+after.length)===after,"complete forward span "+label);
 need(to.slice(0,offset)+before+to.slice(offset+after.length)===from,"coordinate inverse "+label);
 need(to.split(after).length===2&&to.replace(after,before)===from,"whole literal inverse "+label);
 ledgers.push({file:paths[key],label,offset,before,after,complete_before_identity:identity(from),complete_after_identity:identity(to)});
 files[key]=to;
}
const newRead=[
'    registry_raw=inputs.read(build_root/"run.json")',
'    registry=C.decode(registry_raw)',
'    current_context=run.workflow_context()',
'    if config["native_binding_pending"] is False:',
'        need(config.get("native") is not None',
'             and pin(registry_raw)==config["production"]["resource_report"]',
'             and pin(inputs.read(build_root/"cold/result.json"))==config["production"]["paired_report"],',
'             "complete current run and cold bytes already verified by the outer admission")',
'        outer_context=config["outer_workflow_context"]',
'        need(type(outer_context) is dict and (not current_context or current_context==outer_context),',
'             "all present process context fields equal the complete verified outer context")',
'        current_context=outer_context',
'    need(type(current_context) is dict and set(current_context)=={',
'             "GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_REF","GITHUB_RUN_ID",',
'             "GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_WORKFLOW_REF"}',
'         and all(type(value) is str and value for value in current_context.values())',
'         and current_context["GITHUB_REPOSITORY"]=="TrillionniumFoundation/HeptaTorch",',
'         "complete exact official outer workflow context")'
].join("\n");
edit("binding",'    registry=obj(build_root/"run.json")',newRead,"read the complete original registry and bind transported context to both outer-verified report identities");
edit("binding",'and registry["source"]==SOURCE and registry["context"]==run.workflow_context()',
'and registry["source"]==SOURCE and registry["context"]==current_context',
"compare every original registry context field to the validated complete outer context");
edit("binding",'        native=actual["native"],images=images,side=config["image_side"],',
'        native=actual["native"],images=images,side=config["image_side"],\n        actual_workflow_context=current_context,',
"return the complete context only after the unchanged full two-cold admission");
const oldBinding=input.originals.binding.identity,newBinding=identity(files.binding);
edit("controller","BINDING="+JSON.stringify(oldBinding),"BINDING="+JSON.stringify(newBinding),
"pin the complete corrected admission module");
edit("controller",'                config.update(native=binding["native"],native_binding_pending=False,',
'                config.update(native=binding["native"],native_binding_pending=False,\n                    outer_workflow_context=binding["actual_workflow_context"],',
"stage exact outer-verified context in the original manifest-pinned production binding");
const oldContract=JSON.parse(files.contract);
need(files.contract===JSON.stringify(oldContract,null,2)+"\n","entire original contract serialization");
function contractPin(name,pin){
 const before='    "'+name+'": '+JSON.stringify(oldContract.files[name],null,2).replace(/\n/g,"\n    ");
 const after='    "'+name+'": '+JSON.stringify(pin,null,2).replace(/\n/g,"\n    ");
 edit("contract",before,after,"complete contract pin "+name);
}
contractPin("build_admission.py",newBinding);
contractPin("controller.py",identity(files.controller));
const newContract=JSON.parse(files.contract),copyContract=copy(newContract);
copyContract.files["build_admission.py"]=oldContract.files["build_admission.py"];
copyContract.files["controller.py"]=oldContract.files["controller.py"];
need(eq(copyContract,oldContract),"all other complete application contract fields unchanged");
const newContractPin=identity(files.contract);
function workflowPin(key){
 const path=paths[key],old=input.originals[key].identity,next=identity(files[key]);
 const before='            "'+path+'": {\n              "bytes": '+old.bytes+',\n              "sha256": "'+old.sha256+'"\n            }';
 const after='            "'+path+'": {\n              "bytes": '+next.bytes+',\n              "sha256": "'+next.sha256+'"\n            }';
 edit("workflow",before,after,"complete workflow source pin "+key);
}
for(const key of ["binding","controller","contract"])workflowPin(key);
const oldHash=input.originals.contract.identity.sha256,newHash=newContractPin.sha256;
for(const invocation of ["controller.py","archive.py"]){
 const line=files.workflow.split("\n").find(s=>s.includes("/"+invocation)&&s.includes("--contract-sha256 "+oldHash));
 need(typeof line==="string","one original complete application CLI "+invocation);
 edit("workflow",line,line.replace("--contract-sha256 "+oldHash,"--contract-sha256 "+newHash),
 "same original complete "+invocation+" CLI with corrected whole contract SHA");
}
for(const key of Object.keys(files)){
 let inverse=files[key];for(const e of ledgers.filter(e=>e.file===paths[key]).reverse()){
  need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"full reverse coordinate "+e.label);
  inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);
  need(eq(identity(inverse),e.complete_before_identity),"reverse intermediate identity "+e.label);
 }
 need(inverse===input.originals[key].raw,"entire original source inverse "+key);
}
need(ledgers.length===12,"exact three admission, two controller, two contract and five workflow edits");
const originalConjunct=input.originals.binding.raw.slice(input.originals.binding.raw.indexOf('    need(registry["status"]'),input.originals.binding.raw.indexOf('    workflow,workflow_fact='));
const updatedConjunct=files.binding.slice(files.binding.indexOf('    need(registry["status"]'),files.binding.indexOf('    workflow,workflow_fact='));
need(updatedConjunct===originalConjunct.replace('registry["context"]==run.workflow_context()','registry["context"]==current_context'),"all original seven-phase and build-only conjuncts retained exactly");
for(const key of ["original_resource_limits","current_controller_outer_phase_timeout_seconds","original_observer_outer_timeout_seconds","original_public_command_timeout_seconds","original_public_EOF_timeout_seconds","fixed_reference","fixed_case_source","comparison","planned_per_image","planned_images","planned_native_case_processes","native_producer_files","staged_source_map"])
 need(eq(oldContract[key],newContract[key]),"unchanged original complete contract field "+key);
const production=Object.keys(files).map(key=>({path:paths[key],raw:files[key],identity:identity(files[key])}));
return{schema:"heptatorch.adam16.verified-outer-context.source-derivation.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",
 checks,original_failure:{run:50483267126,job:155769765721,head:input.fixed_head,attempt:1,conclusion:"failure",reported_success_case_count:null,native_case_loop_reached:false},
 production,complete_source_edits:ledgers,complete_original_sources:input.originals,
 source_review_scope:{original_seven_phase_predicate_preserved:true,original_custody_order_preserved:true,
 isolated_child_environment_unchanged:true,original_native_observer_and_cases_unchanged:true,
 original_compiler_linker_HIA_and_Owner_unchanged:true,all_source_edits_forward_and_two_inverses:true,
 CPython_executed_here:false,native_executed_here:false,Torch_executed_here:false,
 corrected_application_qualified:false}
};
}