async function constructFrozenHeldRelease113(){
 const C=eval("("+load("blob:raw:94f32791a74adb00cb97d7813afa43220571087c")+")")(),H=eval("("+load("source:sha256fn")+")"),S=eval("("+load("source:sha1fn")+")"),need=C.need;
 const p=raw=>{let b=typeof raw==="string"?C.bytes(raw):raw,h=C.bytes("blob "+b.length+"\0"),all=new Uint8Array(h.length+b.length);all.set(h);all.set(b,h.length);let g=S(all);return{bytes:b.length,sha256:H(b).sha256,git_blob_sha:typeof g==="string"?g:g.sha1};};
 const pin=raw=>{const x=p(raw);return{bytes:x.bytes,sha256:x.sha256};};
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 const pyjson=value=>{function ordered(v){if(Array.isArray(v))return v.map(ordered);if(v&&typeof v==="object"){let o={};for(const k of Object.keys(v).sort())o[k]=ordered(v[k]);return o;}return v;}return JSON.stringify(ordered(value),null,2).replace(/[\u007f-\uffff]/g,c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"))+"\n";};
 const N="source:rmsprop-release-v1:",PARENT_PROFILE={bytes:140349,sha256:"d53dc65879f5fa74d082d18713328515264522bf0f235f42487f869e41b89334"},PARENT_RUNTIME={bytes:15889856,sha256:"de372dbbb3ab0b1cb195887f28742aab4cc7d2abb6d928b070be6505c4090edd"};
 const RUNTIME="source82/tools/current_runtime/source/runtime.hepta",UNIT="source82/tools/current_runtime/source/units/scan3920v1_04.hepta",PROVIDER_UNIT="source82/tools/current_runtime/source/units/numeric_capacity_partition_r40_v1.hepta",MANIFEST="source82/tools/current_runtime/source/manifest.json",NAME="scanad3845_previous_tensor_row_release",PROVIDER="owned_rankn_adam_plain";
 const profileRaw=load("blob:raw:99a3fdffea8ead31a1b7b01143398b8f5e9b0e87");need(same(pin(profileRaw),PARENT_PROFILE),"fixed full numeric parent PROFILE");
 const profile=JSON.parse(profileRaw);need(pyjson(profile)===profileRaw,"whole original PROFILE reproduces Python canonical encoding without numeric precision loss");
 const wanted={...profile.files,[profile.builder.path]:profile.builder,[profile.stack_inspector.path]:profile.stack_inspector,"PROFILE.json":PARENT_PROFILE};
 need(Object.keys(wanted).length===113,"complete113 exact envelope");
 const recovered=await eval("("+load(N+"raw:RECOVER_SELECTED_NUMERIC_SOURCE_MEMBERS.v2.js")+")")(load(N+"numericParentLedger"),Object.keys(wanted).sort().map(n=>"source-candidate-v1/package/"+n));
 const data=new Map(),sourceBindings=[];
 for(const x of recovered.selected){const prefix="source-candidate-v1/package/";need(x.entry.name.startsWith(prefix),"exact package root");const n=x.entry.name.slice(prefix.length);need(Object.prototype.hasOwnProperty.call(wanted,n)&&same(x.pin,wanted[n])&&!data.has(n),"each full fixed source member");data.set(n,x.raw);sourceBindings.push({path:n,pin:x.pin,original_ZIP_entry:x.entry});}
 need(data.size===113&&data.get("PROFILE.json")===profileRaw&&same(pin(data.get(RUNTIME)),PARENT_RUNTIME),"complete actual parent input recovery");
 const before=load(N+"raw:release-body-v1/BEFORE.hepta"),after=load(N+"raw:release-body-v1/AFTER.hepta"),relationRaw=load(N+"raw:release-body-v1/COMPLETE_BODY_RELATION.json"),relation=JSON.parse(relationRaw);
 need(relation.whole_before_utf8===before&&relation.whole_after_utf8===after&&data.get(RUNTIME).split(before).length===2,"exact full function identity");
 const runtime=data.get(RUNTIME).replace(before,after);need(runtime.split(after).length===2&&runtime.replace(after,before)===data.get(RUNTIME),"complete aggregate forward/inverse");
 const unit=load(N+"raw:prepared-unit/scan3920v1_04.hepta");const providerBody=relation.fixed_complete_validation_bodies[PROVIDER].whole_utf8,external=providerBody.split("\n")[0].split(" entry(")[0]+" external()\n",insertion=external+"\n";
 need(unit.split(insertion).length===2&&unit.replace(insertion,"").replace(after,before)===data.get(UNIT),"complete exact target-unit forward/inverse");
 need(data.get(PROVIDER_UNIT).includes(providerBody)&&same(pin(data.get(PROVIDER_UNIT)),relation.provider_unit),"complete unchanged provider");
 const count=(t,r)=>{let n=0;for(const _ of t.matchAll(r))n++;return n;};
 const counts={functions:count(runtime,/^fn /gm),blocks:count(runtime,/^block /gm),instructions:count(runtime,/ = /g),units_planned:64};
 need(counts.functions===4543&&counts.blocks===44545&&counts.instructions===210608&&runtime.length===15891387,"full aggregate original formula census");
 const oldHeaders=data.get(RUNTIME).match(/^fn [^\n]+/gm),newHeaders=runtime.match(/^fn [^\n]+/gm);need(JSON.stringify(oldHeaders)===JSON.stringify(newHeaders)&&oldHeaders.length===4543,"all4543 complete ABI headers unchanged");
 const oldManifest=data.get(MANIFEST),manifest=JSON.parse(oldManifest);manifest.name="current4543-rmsprop-f32-held-release-v1";
 for(const k of["functions","blocks","instructions"])manifest.runtime[k]=counts[k];manifest.runtime.sha256=pin(runtime).sha256;
 const selected=manifest.units.filter(x=>x.path==="units/scan3920v1_04.hepta");need(selected.length===1,"single manifest unit");selected[0].sha256=pin(unit).sha256;
 const oldDerivation=profile.source_derivation;
 profile.name=manifest.name;profile.source_counts=counts;profile.source_derivation={
  schema:"heptatorch.rmsprop-lawful-held-plain-release-source.v1",parent_profile:PARENT_PROFILE,parent_runtime:PARENT_RUNTIME,parent_source_derivation:oldDerivation,
  complete_function_relation:pin(relationRaw),generator:pin(load(N+"raw:PREPARE_HELD_RELEASE_COMPLETE113.v1.py")),
  changed_original_functions:[NAME],new_functions:[],added_external:{unit:UNIT,provider_unit:PROVIDER_UNIT,whole_declaration_utf8:external,complete_provider:pin(providerBody)},
  original14_limits_unchanged:true,all_other4542_functions_unchanged:true,full_model_validation:"PENDING_SEPARATE_ORIGINAL_SESSION36796_TERMINAL",
  new_native_executed:false,whole_Owner_qualification:false,native_qualification_inherited:false,original_success_paths_preserved:true,new_scope:relation.new_scope
 };
 const replacements={[RUNTIME]:runtime,[UNIT]:unit,[MANIFEST]:pyjson(manifest)};
 for(const[n,raw]of Object.entries(replacements))profile.files[n]=pin(raw);
 replacements["PROFILE.json"]=pyjson(profile);
 const entry=load("blob:raw:fe706cd6104a3a1940aeb3348fce51d54d1edc3c"),oldLine="EXPECTED_PROFILE = "+JSON.stringify(PARENT_PROFILE)+"\n",newLine="EXPECTED_PROFILE = "+JSON.stringify(pin(replacements["PROFILE.json"]))+"\n";
 need(entry.split(oldLine).length===2,"unique original entry identity");const newEntry=entry.replace(oldLine,newLine);need(newEntry.replace(newLine,oldLine)===entry,"full entry inverse");
 const inventory=sourceBindings.map(x=>({path:x.path,parent:x.pin,candidate:p(replacements[x.path]??data.get(x.path)),changed:Object.prototype.hasOwnProperty.call(replacements,x.path),source:x.original_ZIP_entry}));
 need(inventory.length===113&&inventory.filter(x=>x.changed).length===4,"all113 with exact four changed files");
 need(JSON.stringify(profile.original14_limits)===JSON.stringify(JSON.parse(profileRaw).original14_limits)&&profile.runtime_qualified===false&&profile.full_pytorch_rewrite_complete===false,"caps and scope unchanged");
 const result={schema:"heptatorch.rmsprop.held-release-complete113-cloud-byte-construction.v1",status:"PASS_COMPLETE113_WHOLE_BYTES_AND_SOURCE_INVERSES_ONLY",
  parent_PROFILE:p(profileRaw),new_PROFILE:p(replacements["PROFILE.json"]),parent_runtime:p(data.get(RUNTIME)),candidate_runtime:p(runtime),unit:p(unit),ENTRY:p(newEntry),
  complete113:inventory,counts,all4543_original_ABIs_equal:true,other4542_aggregate_bodies_unchanged:true,other109_complete_package_files_unchanged:true,
  full_runtime_inverse_equal:true,whole_unit_inverse_equal:true,all14_limits:profile.original14_limits,original_Python_source_gate_executed:false,
  new_model_terminal:"UNKNOWN_SESSION36796",native_executed:false,full_SOURCE_admission:null,whole_runtime_qualification:false,
  fixed_part_reads:recovered.observed_fixed_parts,complete_central_census:recovered.central_census,
  full_aggregate_and_113_members_CRC_SHA_Git_SHA_and_DEFLATE_EOF:true,whole_ZIP_SHA_recomputed:false};
 for(const[n,raw]of Object.entries(replacements))if(n!==RUNTIME)store(N+"raw:cloud-package/"+n,raw);
 store(N+"raw:cloud-package/ENTRY.py",newEntry);
 store(N+"raw:CLOUD_COMPLETE113_SOURCE_REPORT.json",JSON.stringify(result,null,2)+"\n");
 const complete={schema:"heptatorch.rmsprop.held-release-cloud-complete-source-and-profile-inverse.v1",functions:relation,
  runtime_before:p(data.get(RUNTIME)),runtime_after:p(runtime),runtime_inverse:{whole_before_recovered_from_exact_original_capsule:true,replace_exact_after_with_before:NAME,whole_inverse_bytes_equal:true},
  unit_before:data.get(UNIT),unit_after:unit,added_declaration:insertion,manifest_before:oldManifest,manifest_after:replacements[MANIFEST],
  profile_before:profileRaw,profile_after:replacements["PROFILE.json"],entry_before:entry,entry_after:newEntry,
  complete113:inventory,source_gate_executed:false,model_terminal:"UNKNOWN_SESSION36796",native_executed:false};
 store(N+"raw:COMPLETE_CLOUD_SOURCE_PROFILE_ENTRY_INVERSES.json",JSON.stringify(complete,null,2)+"\n");
 store(N+"cloudRuntimePin",p(runtime));
 return {status:result.status,all113:inventory.length,counts,new_PROFILE:result.new_PROFILE,candidate_runtime:result.candidate_runtime,unit:result.unit,entry:result.ENTRY,whole_parts:recovered.observed_fixed_parts.length};
}
