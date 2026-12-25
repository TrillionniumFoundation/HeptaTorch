const deriveClosedRoundObjectDomain=(function deriveClosedRoundObjectDomain(contract,source82,manifest,need,same){
  const SR="tools/current_runtime/source",UP=SR+"/units/",RT=SR+"/runtime.hepta";
  function id2(x){return {bytes:x.bytes,sha256:x.sha256};}
  function keys(x){return Object.keys(x).sort();}
  function eqKeys(a,b,label){same(keys(a),keys(b),label);}
  function path(x){need(typeof x==="string"&&x.length>0&&!x.startsWith("/")&&!x.includes("\\")&&x.split("/").every(p=>p&&p!=="."&&p!==".."),"canonical relative "+x);}
  function pin2(x){same(keys(x),["bytes","sha256"],"original two keys");need(Number.isSafeInteger(x.bytes)&&x.bytes>=0&&/^[a-f0-9]{64}$/.test(x.sha256),"complete original two IDs");}
  function pin3(x){same(keys(x),["blob_sha","bytes","sha256"],"current three keys");need(Number.isSafeInteger(x.bytes)&&x.bytes>=0&&/^[a-f0-9]{64}$/.test(x.sha256)&&/^[a-f0-9]{40}$/.test(x.blob_sha),"complete current three IDs");}
  same(contract.build_counts,{complete_core_bodies_matched:4211,functions:4211,units_planned:52},"complete original build counts");
  need(keys(contract.after_source70).length===70&&keys(contract.products).length===56,"original70 sources56 products");
  for(const table of [contract.after_source70,contract.products])for(const [p,pin]of Object.entries(table)){path(p);pin2(pin);}
  const original={};
  for(const [p,pin]of Object.entries(contract.after_source70))if(p.startsWith(UP)){const name=p.slice(UP.length,-6);need(p.endsWith(".hepta")&&/^[A-Za-z_]\w*$/.test(name)&&!Object.hasOwn(original,name),"original unit naming");need(Object.hasOwn(contract.products,name+".o"),"original object present");original[name]={source_path:p,source:pin,object:contract.products[name+".o"]};}
  need(keys(original).length===52,"exact original52");
  same(keys(contract.products),keys(Object.fromEntries(keys(original).map(n=>[n+".o",1]).concat(["heptatorch","link.request.bin","manifest.json","runtime.hepta"].map(n=>[n,1])))),"complete original product bijection");
  need(keys(contract.limits).length===14&&contract.limits.objects===64,"original14 limits64 objects");
  for(const r of ["compiler","linker"])pin2(contract[r]);
  need(keys(source82).length===82,"current exact82");
  for(const [p,pin]of Object.entries(source82)){path(p);pin3(pin);}
  same(keys(manifest),["name","runtime","schema","units"],"manifest exact keys");
  need(manifest.schema==="heptatorch.complete-runtime-source.v1"&&typeof manifest.name==="string"&&manifest.name.length>0&&Array.isArray(manifest.units)&&manifest.units.length===64,"complete manifest64");
  same(keys(manifest.runtime),["blocks","functions","instructions","path","sha256"],"manifest runtime exact keys");
  need(manifest.runtime.path==="runtime.hepta"&&manifest.runtime.sha256===source82[RT].sha256,"aggregate descriptor authority");
  for(const k of ["functions","blocks","instructions"])need(Number.isSafeInteger(manifest.runtime[k])&&manifest.runtime[k]>0,"positive declared "+k);
  const rows=[],names=new Set(),paths=new Set();
  for(const unit of manifest.units){same(keys(unit),["name","path","sha256"],"complete manifest unit");const n=unit.name,p=SR+"/"+unit.path;need(/^[A-Za-z_]\w*$/.test(n)&&!names.has(n)&&unit.path==="units/"+n+".hepta","unique current unit");need(Object.hasOwn(source82,p)&&!paths.has(p)&&source82[p].sha256===unit.sha256,"current unit full source map");names.add(n);paths.add(p);rows.push({name:n,source_path:p,source:source82[p]});}
  same([...paths].sort(),keys(source82).filter(p=>p.startsWith(UP)),"all and only64 current unit files");
  need(keys(original).every(n=>names.has(n)),"all52 original retained");
  same(keys(source82).filter(p=>!p.startsWith(UP)),keys(contract.after_source70).filter(p=>!p.startsWith(UP)),"exact original18 non-unit paths");
  const unchanged={},changed={},added={};
  for(const row of rows){const {name,source_path:p,source:current}=row;if(!Object.hasOwn(original,name)){added[name]={source_path:p,source:current,original_object_expectation:null};continue;}const prior=original[name];same(p,prior.source_path,"original source path retained");if(current.bytes===prior.source.bytes&&current.sha256===prior.source.sha256)unchanged[name]={source_path:p,source:current,object:prior.object};else changed[name]={source_path:p,source:current,original_source:prior.source,historical_original_object:prior.object,original_object_expectation:null};}
  same(keys({...unchanged,...changed}),keys(original),"exhaustive disjoint original partition");
  need(keys(unchanged).every(n=>!Object.hasOwn(changed,n))&&keys(added).every(n=>!Object.hasOwn(original,n)),"original/new disjoint");
  same(keys({...unchanged,...changed,...added}),[...names].sort(),"all64 partition");
  const changedUnits=rows.filter(r=>!Object.hasOwn(unchanged,r.name)).map(r=>r.name);
  need(keys(unchanged).length+changedUnits.length===64&&keys(changed).length+keys(added).length===changedUnits.length&&keys(unchanged).length+keys(changed).length===52,"complete domain cardinalities");
  return {
    manifest_unit_order:rows.map(r=>r.name),all_original_source52:original,
    unchanged_original_objects:unchanged,changed_original_units:changed,new_units:added,
    original_object_names:rows.filter(r=>Object.hasOwn(unchanged,r.name)).map(r=>r.name),
    changed_units:changedUnits,
    counts:{original_units:52,current_units:64,unchanged_original_objects:keys(unchanged).length,changed_original_units:keys(changed).length,new_units:keys(added).length,without_original_object_equality:changedUnits.length,omitted_original_units:0},
    all_eligible_original_object_gates_retained:true,
    original_compiler:contract.compiler,original_linker:contract.linker,original14_limits:contract.limits,
    new_object_sizes_inferred:false,native_image_size_inferred:false,compiled_objects_observed:false,qualification_transferred:false
  };
});
return async function reviewClosedRoundObjectInput(IO,H,config){
  const checks=[],whole=[],raws={};
  function need(v,msg){if(!v)throw Error("closed-round object input: "+msg);checks.push(msg);}
  function canonical(v){if(Array.isArray(v))return v.map(canonical);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]));return v;}
  function same(a,b,msg){need(JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),msg);}
  function identity(raw,pin,label){const got=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])same(got[k],pin[k],label+" "+k);}
  const dr=await IO.read(config.derivation);identity(dr,config.derivation,"derivation");
  const D=JSON.parse(dr);
  whole.push({role:"binding_derivation",...config.derivation});
  const pins={
    helper:D.program_unchanged,old_input:D.before_input,input:D.after_input,
    source_program:D.source_authorities.program,source_input:D.source_authorities.input,
    source_derivation:D.source_authorities.derivation,source_ready:D.source_authorities.ready,
    contract:D.original_contract,manifest:D.final_manifest
  };
  const rows=Object.entries(pins);
  const results=await Promise.allSettled(rows.map(async([role,pin])=>({role,pin,raw:await IO.read(pin)})));
  for(let i=0;i<results.length;i++){need(results[i].status==="fulfilled","whole selected "+rows[i][0]);const {role,pin,raw}=results[i].value;identity(raw,pin,role);raws[role]=raw;whole.push({role,...pin});}
  const old=JSON.parse(raws.old_input),input=JSON.parse(raws.input),
    SI=JSON.parse(raws.source_input),SD=JSON.parse(raws.source_derivation),
    SR=JSON.parse(raws.source_ready),C=JSON.parse(raws.contract),MF=JSON.parse(raws.manifest);
  same(Object.keys(input).sort(),["schema","program","original_contract","source_input","source_derivation","source_ready","source82","manifest_runtime","original14_limits","qualification_transferred"].sort(),"exact unchanged helper input schema");
  same(input.schema,"heptatorch.original-object-domain.input.v1","original schema string");
  same(input.program,pins.helper,"helper program original exact pin");
  same(input.program,old.program,"helper unchanged from historical predecessor");
  same(input.original_contract,pins.contract,"original C contract exact");
  same(input.original_contract,old.original_contract,"original contract unchanged");
  same(input.source_input,pins.source_input,"actual closed-round input authority");
  same(input.source_derivation,pins.source_derivation,"actual closed-round derivation authority");
  same(input.source_ready,pins.source_ready,"actual closed-round READY authority");
  need(input.source_input.path.startsWith("continuation/main_f32_current86_closed_round_v1/"),"actual final source namespace");
  need(!JSON.stringify([input.source_input,input.source_derivation,input.source_ready]).includes("observing-source"),"no observing alias substituted");
  for(const role of ["program","original_contract","source_input","source_derivation","source_ready"])same(Object.keys(input[role]).sort(),["path","blob_sha","bytes","sha256"].sort(),"four-pin authority "+role);
  same(input.qualification_transferred,false,"no transferred qualification");
  same(input.source82,SI.source82,"entire82 map equals final input");
  same(input.source82,SD.source82_after,"entire82 map equals final derivation");
  same(input.source82,SR.source_outputs.source82,"entire82 map equals final READY");
  same(input.manifest_runtime,MF.runtime,"complete actual manifest runtime record");
  same(SI.derivation,pins.source_derivation,"source I names actual D");
  same(SI.program,pins.source_program,"source I names actual P");
  same(SD.program,pins.source_program,"source D names actual P");
  same(SR.program,pins.source_program,"source READY names actual P");
  same(SR.input,pins.source_input,"source READY names actual I");
  same(SR.derivation,pins.source_derivation,"source READY names actual D");
  same(SI.source_runtime,input.source82["tools/current_runtime/source/runtime.hepta"],"actual aggregate map identity");
  same(SI.source_runtime,SD.after_runtime,"source D aggregate identity");
  same(SI.source_runtime,SR.after_runtime,"source READY aggregate identity");
  same(SI.original14_limits,input.original14_limits,"input limits exact");
  same(SD.original14_limits,input.original14_limits,"derivation limits exact");
  same(SR.original14_limits,input.original14_limits,"READY limits exact");
  same(C.limits,input.original14_limits,"all14 original limits exact");
  same(old.original14_limits,input.original14_limits,"no limits inherited incorrectly");
  same(SI.qualification_transferred,false,"original source prohibits qualification transfer");
  same(SI.source_counts,SD.after_counts,"actual source counts");
  same(SD.after_counts,SR.after_counts,"complete READY count mapping");
  same(SD.after_counts,D.final_census,"binding retains all five actual count fields");
  same(SI.client14,SD.client14,"complete final14 descriptor equality I/D");
  same(SI.client14,SR.source_outputs.client14,"complete final14 descriptor equality READY");
  same(Object.keys(SI.client14).length,14,"all14 client descriptors");
  const manifestPin=SD.after_files.find(row=>row.source_path==="tools/current_runtime/source/manifest.json");
  need(!!manifestPin,"explicit manifest after-file alias exists");
  same(manifestPin.pin,pins.manifest,"read manifest path is actual sealed alias");
  same(H.identity(raws.manifest),input.source82["tools/current_runtime/source/manifest.json"],"complete manifest three IDs match source82");
  for(const k of ["functions","blocks","instructions"])same(MF.runtime[k],SD.after_counts[k],"manifest actual "+k);
  same(MF.units.length,SD.after_counts.units,"manifest actual unit count");
  same(MF.runtime.sha256,SD.after_runtime.sha256,"manifest aggregate SHA");
  const requiredSourceFragments=[
    'INPUT_SCHEMA = "heptatorch.original-object-domain.input.v1"',
    'def admit_original_object_domain(custody, repository, candidate, input_path, input_sha256):',
    'authority["source_input"]["source82"] == spec["source82"]',
    'authority["source_derivation"]["source82_after"] == spec["source82"]',
    'authority["source_ready"]["input"] == spec["source_input"]',
    'authority["source_ready"]["derivation"] == spec["source_derivation"]',
    'regular_tree(candidate) == set(spec["source82"])',
    'raw = custody.read(candidate / relative_path, pin3(expected))',
    'custody.stable()',
    '"physical_source82_whole_read": True',
    '"admission_must_be_saved_before_first_cold": True',
    '"cold_processes_required_per_build": 65',
    '"whole_products_required_per_build": 68',
    '"two_independent_cold_builds_required": True'
  ];
  for(const text of requiredSourceFragments)need(raws.helper.includes(text),"original helper gate present "+text);
  const keysChanged=Object.keys(old).filter(k=>JSON.stringify(canonical(old[k]))!==JSON.stringify(canonical(input[k])));
  same(keysChanged,D.changed_top_fields,"exact whole top-field delta set");
  same(keysChanged,["source_input","source_derivation","source_ready","source82","manifest_runtime"],"only five fields change");
  same(D.json_operations.length,5,"five complete JSON operations");
  function apply(value,reverse){const x=JSON.parse(JSON.stringify(value));for(const op of reverse?[...D.json_operations].reverse():D.json_operations){need(Array.isArray(op.path)&&op.path.length===1,"single complete top-level field operation");const k=op.path[0];same(x[k],reverse?op.after:op.before,"complete preimage "+k);x[k]=reverse?op.before:op.after;}return x;}
  same(JSON.stringify(old,null,2)+"\n",raws.old_input,"complete original canonical input bytes");
  same(JSON.stringify(input,null,2)+"\n",raws.input,"complete new canonical input bytes");
  same(JSON.stringify(apply(old,false),null,2)+"\n",raws.input,"entire forward raw bytes exact");
  same(JSON.stringify(apply(input,true),null,2)+"\n",raws.old_input,"entire inverse raw bytes exact");
  for(const key of D.unchanged_top_fields)same(old[key],input[key],"whole unchanged field "+key);
  const domain=deriveClosedRoundObjectDomain(C,input.source82,MF,need,same);
  same(domain,D.descriptor_only_domain,"complete descriptor-derived domain equal");
  same(domain.counts,D.descriptor_counts_recomputed,"actual descriptor partition counts");
  same(domain.counts,{original_units:52,current_units:64,unchanged_original_objects:23,changed_original_units:29,new_units:12,without_original_object_equality:41,omitted_original_units:0},"recorded final descriptor partition");
  same(Object.keys(domain.unchanged_original_objects).length+Object.keys(domain.changed_original_units).length,52,"all original object rules represented");
  same(Object.keys(domain.new_units).length,12,"all new units represented without fake old object equality");
  same(D.preserved_gates.future_M_admission_first_write_effective_bytes,32<<20,"M original effective32MiB stays unchanged");
  same(D.helper_program_modified,false,"no helper source modification");
  same(D.boundary.physical_SOURCE_admission_performed,false,"no physical admission claimed");
  same(D.boundary.large_SOURCE_closure_replayed,false,"no big closure claimed");
  same(D.boundary.new_M_bound,false,"M remains unbound");
  for(const val of [input.source_input,input.source_derivation,input.source_ready]){
    need(val.path.startsWith("continuation/main_f32_current86_closed_round_v1/"),"fixed final authority outside new M binding");
    need(val.blob_sha!==D.after_input.blob_sha&&val.blob_sha!==config.derivation.blob_sha,"no self-referential input/derivation hash edge");
  }
  return {
    schema:"heptatorch.final-closed-round-original-object-input.review.v1",
    status:"PASS_STATIC_CLOSED_ROUND_OBJECT_INPUT_BINDING",
    input:D.after_input,derivation:config.derivation,
    checks:checks.length,whole_count:whole.length,whole_bytes:whole.reduce((n,p)=>n+p.bytes,0),whole,
    complete_forward_inverse:true,helper_program_unchanged:true,
    changed_fields:keysChanged,domain_counts:domain.counts,
    full_descriptor_domain:domain,
    final_census:SD.after_counts,
    exact_final_census_paths:D.future_M_final_census_paths,
    physical_SOURCE_admission:false,actual_object_bytes_read:false,
    Python_executed:false,native_executed:false,large_SOURCE_closure_replayed:false,
    actual_runtime_report_generated:false,M_bound:false,
    author_scope:"Author of new object input binding and descriptor-only JS review; this does not execute original Python O or claim independently reading all82 physical SOURCE files.",
    preserved_original_limits:input.original14_limits,
    conclusion:"Original O17652 is unchanged; new input binds actual closed-round P/I/D/READY and complete source82. Full original52/current64 descriptor partition is23/29/12. Actual full SOURCE read and physical O admission remain mandatory; no observing alias, cycle, new object size or qualification is introduced."
  };
};
