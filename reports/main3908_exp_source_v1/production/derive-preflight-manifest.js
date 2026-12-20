function deriveExpPreflightManifest(oldManifestRaw,sourceLockRaw,parentInputRaw,modelRaw,U){
 const old=JSON.parse(oldManifestRaw),lock=JSON.parse(sourceLockRaw),parent=JSON.parse(parentInputRaw),model=JSON.parse(modelRaw);
 const inputs={};for(const [name,pin]of Object.entries(parent.files))inputs[name]=pin;
 for(const [name,pin]of Object.entries(lock.files)){const path="tools/current_runtime/main3908_exp_source_v1/"+name;if(Object.hasOwn(inputs,path))throw Error("source path collision");inputs[path]=pin;}
 inputs["tools/current_runtime/main3908_exp_source_v1/source-lock.json"]=U.identity(sourceLockRaw);
 const sorted=Object.fromEntries(Object.keys(inputs).sort().map(k=>[k,inputs[k]]));
 const count=Object.keys(sorted).length,bytes=Object.values(sorted).reduce((n,r)=>n+r.bytes,0),python=Object.keys(sorted).filter(p=>p.endsWith(".py")).length;
 if(count!==307||bytes!==135141144||python!==25)throw Error("exact307 source extent");
 const out={...old};
 out.schema="heptatorch.main3908.exp.source-preflight.inputs.v1";
 out.source_publication=null;out.parent_publication=parent.fixed_ref;
 out.source=lock.source;out.parent=lock.parent;out.source_namespace="tools/current_runtime/main3908_exp_source_v1";
 out.inputs=sorted;out.complete_inputs=count;out.input_bytes=bytes;out.Python_source_count=python;
 out.current_facts_raw=lock.files["facts.json"];out.current_facts_canonical=lock.files["facts.json"];
 out.source_metrics={functions:3908,blocks:42390,instructions:178691,units_planned:64,complete_core_bodies_matched:3908,global_exports:3919,scoped_definitions:3936,all_calls:43561,external_calls:32729};
 out.body_derivation={original_functions:3908,unchanged_original_bodies:3907,changed_original_bodies:1,new_functions:0,changed_units:6,unchanged_units:58,unchanged_body_relocations:19,group_order_corrections:3,original_guard_prefix_bytes:870,existing_exp_call_sites:17,existing_exp_callers:16};
 out.complete_existing_exp_caller_bindings=model.complete_original_exp_callers;
 out.native_image_inherited=false;out.whole_binary32_domain_qualified=false;out.affected_caller_native_regression_qualified=false;
 return JSON.stringify(out,null,2)+"\n";
}