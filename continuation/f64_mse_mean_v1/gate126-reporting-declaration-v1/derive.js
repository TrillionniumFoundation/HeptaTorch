"use strict";
async function generateCumsum126ReportingDeclarations(input,read,U){
 const checks=[],reads=[];const need=(ok,label)=>{checks.push({label,passed:!!ok});if(!ok)throw Error("126 reporting declarations: "+label);};
 const ordered=v=>Array.isArray(v)?v.map(ordered):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,ordered(v[k])])):v; const same=(a,b)=>JSON.stringify(ordered(a))===JSON.stringify(ordered(b));
 const identity=raw=>U.identity(raw);
 async function take(role,pin){const raw=await read(pin,role);const got=identity(raw);need(["blob_sha","bytes","sha256"].every(k=>got[k]===pin[k]),"whole input "+role);reads.push({role,pin});return raw;}
 need(input.schema==="heptatorch.cumsum126.reporting-declaration-input.v1","exact input schema");
 const beforeRaw=await take("before_contract",input.before_contract),before=JSON.parse(beforeRaw);
 const map=JSON.parse(await take("reporting_map",input.reporting_map));
 const source=JSON.parse(await take("source_contract",map.source_contract));
 const native=JSON.parse(await take("native_contract",map.native_contract));
 const specRaw=await take("source_spec",input.source_spec),spec=JSON.parse(specRaw);
 const imageRaw=await take("unchanged_image_adapter",before.module_roles.image);
 need(JSON.stringify(before,null,2)+"\n"===beforeRaw,"preserve original JSON encoding exactly");
 need(beforeRaw.indexOf('"required_current_image"')>0,"explicit current image declaration exists");
 need(map.schema===input.reporting_map_schema && map.old_report_rewriting===false,"explicit source reporting successor; old reports not rewritten");
 need(map.historical5be_98e_b21_373_paths_unchanged===true && map.all14_native_body_pins_unchanged===true,"all historical checker and native bodies retained");
 const sourcePair={bytes:map.source.bytes,sha256:map.source.sha256};
 need(same(source.complete_source_identity,map.source) && same(sourcePair,before.required_current_image.source) && same(source.source,sourcePair) && same(native.candidate_source,sourcePair) && same(spec.source,sourcePair),"complete logical identity separately bound and unchanged source pairs");
 need(same(map.complete_counts,before.required_current_image.complete_counts) && same(map.qualification_only_counts,before.required_current_image.qualification_only_counts),"main and probe counts unchanged");
 need(same(native.source_contract,map.source_contract) && same(native.source_checker,map.source_checker),"exact native SOURCE checker and contract successor");
 need(same(source.complete_units,JSON.parse(await take("historical_source_contract",before.required_current_image.source_contract)).complete_units),"complete64 HIA unit identities unchanged");
 need(spec.profile===before.required_current_image.runtime_source_profile,"same public runtime source profile");
 need(spec.native_contract_template.identity.bytes===map.native_contract.bytes && spec.native_contract_template.identity.sha256===map.native_contract.sha256,"public Spec binds exact new native template");
 need(spec.complete_lowlevel_interface.blob_sha===input.reporting_map.blob_sha && spec.complete_lowlevel_interface.bytes===input.reporting_map.bytes && spec.complete_lowlevel_interface.sha256===input.reporting_map.sha256,"public Spec binds complete exact reporting map");
 need(imageRaw.includes('expected["source_contract"]') || imageRaw.includes('required["source_contract"]') || imageRaw.includes('required_current_image'),"unchanged actual image reader consumes required current declaration");
 const wanted={source_contract:map.source_contract,native_contract:map.native_contract,source_spec_identity:{blob_sha:input.source_spec.blob_sha,bytes:input.source_spec.bytes,sha256:input.source_spec.sha256}};
 const after=JSON.parse(beforeRaw),edits=[];let raw=beforeRaw;
 for(const key of ["source_contract","native_contract","source_spec_identity"]){
  const old=before.required_current_image[key],value=wanted[key];
  const prefix='    "'+key+'": ';
  const oldText=JSON.stringify(old,null,2).replace(/\n/g,"\n    ");
  const newText=JSON.stringify(value,null,2).replace(/\n/g,"\n    ");
  const token=prefix+oldText;const at=raw.indexOf(token,raw.indexOf('"required_current_image"'));
  need(at>=0&&raw.indexOf(token,at+1)<0,"one complete declaration "+key);
  const offset=at+prefix.length;
  edits.push({ordinal:edits.length,path:["required_current_image",key],offset,before:oldText,after:newText});
  raw=raw.slice(0,offset)+newText+raw.slice(offset+oldText.length);
  after.required_current_image[key]=value;
 }
 need(raw===JSON.stringify(after,null,2)+"\n","exact three literal changes equal complete JSON afterimage");
 let reverse=raw;
 for(const e of edits.slice().reverse()){need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"reverse literal "+e.ordinal);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}
 need(reverse===beforeRaw,"full original contract inverse");
 const restored=JSON.parse(raw);
 for(const key of Object.keys(wanted))restored.required_current_image[key]=before.required_current_image[key];
 need(JSON.stringify(restored,null,2)+"\n"===beforeRaw,"all remaining contract bytes unchanged");
 need(Object.keys(after.production_files).length===15 && same(after.production_files,before.production_files),"all15 other production bodies remain exact");
 need(after.combined_population.cases===126 && after.combined_population.total_comparisons===252 && after.combined_population.fresh_supervised_processes===10,"original126 cases252 comparisons10 processes retained");
 need(after.population.legacy30===30 && after.population.typed92===92 && after.additional_binary_population.cases===4,"original30 plus92 plus4 populations retained");
 need(after.current_image_binding===null && after.future_entry.actual_needs_explicit_new_image_binding===true && after.future_entry.final_binding_supplied_by_public_consumer===true,"binding remains pending; public consumer must supply exact new binding");
 need(after.old_image_qualification_transferred===false && after.full_PyTorch_qualified===false,"no native qualification transferred");
 return {schema:"heptatorch.cumsum126.reporting-declaration-generation.v1",status:"PASS_THREE_METADATA_DECLARATIONS_SOURCE_ONLY",classification:"SOURCE_DERIVATION_NOT_CPYTHON_OR_NUMERICAL_EXECUTION",complete_inputs:reads,before:{...input.before_contract,complete_utf8:beforeRaw},after:{path:input.before_contract.path,...identity(raw),complete_utf8:raw},complete_edits:edits,complete_checks:checks,checks:checks.length,unchanged_complete_production_files:after.production_files,population:after.combined_population,requires_final_public_image_binding:true,actual_CPython:false,actual_native:false,actual_Torch:false,actual_receiver:false,refs_written:false};
}
