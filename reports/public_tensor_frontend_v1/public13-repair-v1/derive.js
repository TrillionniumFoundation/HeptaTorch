function derivePublicTensorPublic13Repair(input,U){
 "use strict";
 const checks=[],edits=[],before=input.complete_before_sources,files={...before};
 function need(ok,label){if(!ok)throw Error("Public Tensor public13 source derivation: "+label);checks.push(label);}
 function json(v){return JSON.stringify(v,null,2)+"\n";}
 function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 function edit(path,old,after,label){const raw=files[path],at=raw.indexOf(old);need(at>=0&&raw.indexOf(old,at+old.length)<0,"one exact beforeimage "+label);const next=raw.slice(0,at)+after+raw.slice(at+old.length);need(next.slice(0,at)+old+next.slice(at+after.length)===raw,"whole coordinate inverse "+label);files[path]=next;edits.push({path,label,character_offset:at,before:old,after,before_identity:U.identity(raw),after_identity:U.identity(next)});}
 function method(raw,name){const start=raw.indexOf("    def "+name+"("),end=raw.indexOf("\n    def ",start+1);need(start>=0&&end>start,"whole named method "+name);return raw.slice(start,end);}
 function branch(raw,op,next){const start=raw.indexOf("        elif opcode == "+op+":"),end=raw.indexOf("        elif opcode == "+next+":",start+1);need(start>=0&&end>start,"whole native reader branch "+op);return raw.slice(start,end);}
 const prefix="tools/public_tensor_frontend_v1/",runtime=prefix+"package/heptatorch/tensors.py",spec=prefix+"package/heptatorch/profiles/tensor_f32_main3777_v1.json",contractPath=prefix+"contract.json",reader="tests/public_tensor_frontend_v1/readback.py",check="tests/public_tensor_frontend_v1/check.py",readme=prefix+"README.md",abiPath=prefix+"current-ABI.json";
 need(input.schema==="heptatorch.public-tensor-public13-source-input.v1","fixed input");
 need(U.identity(before[contractPath]).sha256==="bdc15381226634219b5f0d1afd8c82c5f70c7cf411c73a2b33dbf393883889c7","whole ab0 contract");
 const contract=JSON.parse(before[contractPath]);
 for(const[path,pin]of Object.entries(contract.production_files))need(eq(U.identity(before[path]),pin),"whole old production "+path);
 for(const[label,pin]of Object.entries(input.complete_reference_pins))need(eq(U.identity(input.complete_reference_sources[label]),pin),"whole reference "+label);
 const ad=input.complete_reference_sources;need(eq(JSON.parse(ad.abi).source,contract.source),"same complete HIA source");
 edit(spec,'"metadata": "public202 version1 action2"','"metadata": "public13 mode0"',"profile route");
 const oldMethod=method(before[runtime],"_metadata_locked"),refMethod=method(ad.runtime,"_metadata_locked");
 need(refMethod.includes('(13, value._handle, 0)')&&refMethod.includes('len(payload) == 128'),"actual existing public13");
 const newMethod=refMethod.replace("words[2] in (0, 1)","words[2] == 0");
 need(newMethod!==refMethod&&newMethod.replace("words[2] == 0","words[2] in (0, 1)")===refMethod,"keep requires_grad false");
 edit(runtime,oldMethod,newMethod,"complete public13 metadata method");
 edit(runtime,"_SPEC = "+JSON.stringify(U.identity(before[spec])),"_SPEC = "+JSON.stringify(U.identity(files[spec])),"source profile pin");
 edit(reader,'opcode in (1, 2, 39, 41, 202)','opcode in (1, 2, 13, 39, 41)',"finite opcode set");
 edit(reader,branch(before[reader],202,39),branch(ad.reader,13,39),"complete public13 response branch");
 edit(reader,'row["words"][14 + len(shape):]','row["words"][7:7 + len(shape)]',"public13 stride positions");
 edit(check,'b"(202, 1, 2, value._handle)"','b"(13, value._handle, 0)"',"actual source gate request");
 edit(readme,"| Shape, dtype, strides and count | Public 202, version 1, action 2 |","| Shape, strides, count, Storage and Version | Public 13, mode 0 |\n| dtype | Original native float32 namespace, fixed by the source-owned F32 operation domain |","public protocol documentation");
 const oldABI=JSON.parse(before[abiPath]),refABI=JSON.parse(ad.abi),newABI=JSON.parse(before[abiPath]);need(json(oldABI)===before[abiPath],"whole ABI JSON representation");
 const added=[];
 for(const name of ["view_previous_inspect_command","dtype_original_inspect_command"]){
  const rows=refABI.complete_selected_functions.filter(x=>x.name===name);need(rows.length===1&&!newABI.complete_selected_functions.some(x=>x.name===name),"one original formatter "+name);
  const f=rows[0];need(eq(U.identity(f.body),{bytes:f.bytes,sha256:f.sha256}),"complete formatter body "+name);newABI.complete_selected_functions.push(f);added.push(f);
  const origin=refABI.complete_module_origins.find(x=>x.path===f.module);need(!!origin,"whole module origin "+name);
  const old=newABI.complete_module_origins.find(x=>x.path===origin.path);if(old)need(eq(old,origin),"existing module unchanged "+name);else newABI.complete_module_origins.push(origin);
 }
 files[abiPath]=json(newABI);const inverseABI=JSON.parse(files[abiPath]);inverseABI.complete_selected_functions=inverseABI.complete_selected_functions.slice(0,oldABI.complete_selected_functions.length);inverseABI.complete_module_origins=oldABI.complete_module_origins;need(json(inverseABI)===before[abiPath],"whole ABI extension inverse");
 const sourcePaths=[spec,runtime,reader,check,readme,abiPath],updatedContract=JSON.parse(before[contractPath]);
 for(const path of sourcePaths)updatedContract.production_files[path]=U.identity(files[path]);
 for(const[path]of Object.entries(updatedContract.installed_package)){const source=prefix+"package/"+path;if(sourcePaths.includes(source))updatedContract.installed_package[path]=U.identity(files[source]);}
 files[contractPath]=json(updatedContract);need(json(contract)===before[contractPath],"original contract representation");
 const inverseContract=JSON.parse(files[contractPath]);inverseContract.production_files=contract.production_files;inverseContract.installed_package=contract.installed_package;need(json(inverseContract)===before[contractPath],"whole contract inverse");
 const changed=[...sourcePaths,contractPath],workflowEdges=[];
 function pinMap(run,path){let matches=0;const next=run.replace(/^([ \t]*pins ?= ?)(\{[^\n]*\})(\r?)$/gm,(whole,prefix,raw,suffix)=>{let pins;try{pins=JSON.parse(raw);}catch{return whole;}if(!Object.hasOwn(pins,runtime))return whole;const updated={...pins};let count=0;for(const source of changed)if(Object.hasOwn(pins,source)){need(eq(pins[source],U.identity(before[source])),"old workflow pin "+path+" "+source);updated[source]=U.identity(files[source]);count++;workflowEdges.push({workflow:path,source,before:pins[source],after:updated[source]});}need(count===changed.length,"all changed pins "+path);matches++;return prefix+JSON.stringify(updated)+suffix;});return{next,matches};}
 for(const path of input.workflow_paths){const raw=before[path];if(raw.startsWith("{")){const wf=JSON.parse(raw);need(json(wf)===raw,"whole JSON workflow "+path);let count=0;for(const job of Object.values(wf.jobs))for(const step of job.steps||[])if(typeof step.run==="string"){const out=pinMap(step.run,path);step.run=out.next;count+=out.matches;}need(count===1,"one source map "+path);files[path]=json(wf);}else{const out=pinMap(raw,path);need(out.matches===1,"one YAML source map "+path);files[path]=out.next;}}
 for(const path of changed)need(files[path]!==before[path],"actual source delta "+path);
 for(const path of Object.keys(before)){let inverse=files[path];for(const e of edits.filter(x=>x.path===path).reverse()){need(inverse.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"exact afterimage "+e.label);inverse=inverse.slice(0,e.character_offset)+e.before+inverse.slice(e.character_offset+e.after.length);}if(edits.some(x=>x.path===path))need(inverse===before[path],"whole textual inverse "+path);}
 const changedFiles=Object.fromEntries(Object.keys(files).filter(p=>files[p]!==before[p]).map(p=>[p,files[p]]));
 return{files:changedFiles,proof:{schema:"heptatorch.public-tensor-public13-source-derivation.v1",status:"PASS_COMPLETE_ROUTING_SOURCE_DERIVATION_ONLY",complete_checks:checks,check_count:checks.length,complete_text_edits:edits,complete_changed_files:Object.fromEntries(Object.keys(changedFiles).map(p=>[p,{before_identity:U.identity(before[p]),after_identity:U.identity(files[p]),complete_before:before[p],complete_after:files[p]}])),complete_added_original_native_functions:added,whole_ABI_extension_inverse:true,whole_contract_inverse:true,whole_workflow_pin_edges:workflowEdges,unchanged_complete_source_paths:Object.keys(before).filter(p=>files[p]===before[p]),all_original_native_images_Owner_and_frame_limits_unchanged:true,all_original_fixtures_and_observer_bodies_unchanged:true,native_executed:false,CPython_executed:false,public_frontend_qualified:false,outer_readback_boundary_repair_included:false}};
}
