function createMsePublicFamilies(U,G){
const ident=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
const pin=(path,raw)=>({path,...ident(raw)});
return {generate(input){
const checks=[],outputs={},ledgers=[];
function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error(label);}
for(const [role,row] of Object.entries(input.whole_sources)){need(typeof row.raw==="string","whole source "+role);need(JSON.stringify(ident(row.raw))===JSON.stringify({blob_sha:row.pin.blob_sha,bytes:row.pin.bytes,sha256:row.pin.sha256}),"fixed input "+role);}
const src=role=>input.whole_sources[role].raw;
const old="public_tensor_training_f64_cumsum_main3908_v1",next="public_tensor_training_f64_mse_main3908_v1",T="tools/"+next+"/",Q="tests/"+next+"/";
const parent=JSON.parse(src("parent_contract")),native=JSON.parse(src("native_contract"));
const source=native.candidate_source,commonSha=U.identity(src("new_common")).sha256,nativeCommonSha=U.identity(src("native_common")).sha256;
need(source.bytes===13219091&&native.source_population.native_defined_functions===4019&&native.strict_external_call_limit===32768,"new source and unchanged strict bounds");
function derive(role,before,path,steps){
 let value=before,edits=[];
 const all=(a,b,label,count)=>{const n=value.split(a).length-1;need(n===count,"exact count "+role+" "+label);let cursor=0;for(let k=0;k<n;k++){const offset=value.indexOf(a,cursor);need(offset>=cursor,"ordered literal occurrence "+role);edits.push({label,offset,before:a,after:b});value=value.slice(0,offset)+b+value.slice(offset+a.length);cursor=offset+b.length;}};
 steps(all,()=>value);
 let reverse=value;for(const e of edits.slice().reverse()){need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"reverse coordinate "+role);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}
 need(reverse===before,"whole inverse "+role);need(!value.includes(old),"no stale current namespace "+role);
 const row={role,path,after_pin:pin(path,value),complete_after:value};
 outputs[role]=row;ledgers.push({role,before_pin:pin(input.whole_sources[role].pin.path,before),after_pin:row.after_pin,complete_before:before,complete_after:value,edits,whole_inverse_equal:true});return row.after_pin;
}
function copied(role,path){const raw=src(role);outputs[role]={role,path,after_pin:pin(path,raw),complete_after:raw};need(outputs[role].after_pin.blob_sha===input.whole_sources[role].pin.blob_sha,"whole unmodified "+role);}
const commonBefore="2c00b7936ff166e493e83cc2b82719b381c1bff2bf6565c88f902a819b3167da";
derive("worker",src("worker"),Q+"training_worker.py",(all)=>{
 all(old,next,"namespace",4);all(commonBefore,commonSha,"whole common pin",1);all("3963","3991","image labels",1);
});
derive("run",src("run"),Q+"training_run.py",(all)=>{
 all(old,next,"namespace",5);all(commonBefore,commonSha,"whole common pin",1);
 all("worker.py","training_worker.py","actual worker role",3);all("readback.py","training_readback.py","unchanged whole reader role",1);all("'run.py'","'training_run.py'","actual supervisor role",2);
 all("3963","3991","image labels",2);
});
for(const name of input.original_test_names){
 const role="test:"+name;
 if(name==="linear_regression.py"){
  const oldsource=JSON.stringify(parent.candidate_source);
  derive(role,src(role),Q+name,(all)=>{
   all(oldsource,JSON.stringify(source),"actual image source",1);all("3963","3991","image labels",2);
  });
 }else if(name==="protocol_controls.py"){
  derive(role,src(role),Q+name,(all,get)=>{
   const ns=get().split(old).length-1;all(old,next,"namespace",ns);
   all("/readback.py","/training_readback.py","unchanged reader role",1);
   all("/run.py","/training_run.py","actual runner role",1);
   all("/worker.py","/training_worker.py","actual worker role",1);
  });
 }else copied(role,Q+(name==="readback.py"?"training_readback.py":name==="reader_controls.py"?"training_reader_controls.py":name));
}
const toolpin=derive("toolchain",src("toolchain"),T+"toolchain.py",(all)=>{
 all("main3908_unified_f64_cumsum_native_v1","main3908_unified_f64_mse_mean_native_v1","new native namespace",1);
 all("9184fa09a739373c8ab06fa8ca6b6896914a6c3a47fe0942aaf6672e2db8db7b",nativeCommonSha,"whole common source",1);
 all("3963","3991","source activation labels",2);
});
for(const name of ["build.py","source.py","native-lock.json"])copied("basis:"+name,T+"basis/runtime_linker_image16_v1/"+name);
const tcBefore=src("toolchain_contract"),tc=JSON.parse(tcBefore);
tc.status="SOURCE_ONLY_ACTUAL_NEW3991_QUALIFICATION_REQUIRED";tc.candidate_source=source;
tc.controller=toolpin;
for(const row of Object.values(tc.runtime_builder_sources))row.path=row.path.replace(old,next);
tc.fixed_source_parents={...tc.fixed_source_parents,new3991_source_parent:"94fbc2c966ff00fdf02325d3485195ddff7d1938",prior_unified3963:tc.fixed_source_parents.continuation};
const tcAfter=JSON.stringify(tc,null,2)+"\n";
derive("toolchain_contract",tcBefore,T+"toolchain-contract.json",(all)=>all(tcBefore,tcAfter,"whole exact JSON successor",1));
const oldtc=JSON.parse(tcBefore);for(const k of ["native_tools","repository_sources","upstream_commit","upstream_support_contract_sha256","runtime_stack_inputs","fresh_phases","upstream_support_sources","fresh_runtime_input_copies","outer_supervisor_seconds","original_bootstrap_phase_seconds","original_tool_process_seconds","no_archived_runtime_inputs","native_image_qualification_transferred","actual_compiler","actual_native","application_image"])
 need(JSON.stringify(oldtc[k])===JSON.stringify(tc[k]),"unchanged toolchain gate "+k);
need(tc.upstream_support_sources===413&&tc.fresh_runtime_input_copies===427,"all original toolchain inputs");
need(src("test:optimizer_cases.py")===outputs["test:optimizer_cases.py"].complete_after&&src("test:training_cases.py")===outputs["test:training_cases.py"].complete_after,"both original optimizer and training cases whole");
need(JSON.stringify(parent.population_order)===JSON.stringify(["optimizer","linear","cumsum","training"])&&parent.populations.optimizer.count===30&&parent.populations.linear.count===70&&parent.populations.cumsum.count===30&&parent.populations.training.count===5,"unchanged four original case populations");
need(outputs.run.complete_after.includes("count==270")&&outputs.run.complete_after.includes('len(report["processes"])==12'),"270 comparisons and twelve independent processes");
need(outputs.worker.complete_after.includes('if backend is not None:')&&outputs.worker.complete_after.includes('helper.finish_capture(state)'),"original cleanup tail preserved");
const familyParent=src("run").slice(src("run").indexOf("def read_reference_custody"),src("run").indexOf("\ndef main"));
let familyAfter=outputs.run.complete_after.slice(outputs.run.complete_after.indexOf("def read_reference_custody"),outputs.run.complete_after.indexOf("\ndef main"));
familyAfter=familyAfter.split(next).join(old).split("training_worker.py").join("worker.py").split("'training_run.py'").join("'run.py'");
need(familyAfter===familyParent,"all complete original custody predicates unchanged after role inverses");
return {schema:"heptatorch.f64-mse.public-families-source-generation.v1",source_only:true,actual_CPython:false,actual_native:false,actual_Torch:false,checks,outputs:Object.values(outputs),complete_derivations:ledgers,complete_input_pins:Object.fromEntries(Object.entries(input.whole_sources).map(([k,v])=>[k,v.pin])),population_order:parent.population_order,populations:parent.populations,actual_comparisons_required:270,original_supervised_processes:12};
}};}
