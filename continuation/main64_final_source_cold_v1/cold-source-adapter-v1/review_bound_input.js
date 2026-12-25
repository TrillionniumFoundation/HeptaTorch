async function reviewBoundFinalQ(IO,H) {
"use strict";
const INPUTS={
  "draft_program": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/draft-interface-v1/qualify_two_cold.py",
    "blob_sha": "221c094dc0c0295e34ce6161b0dde14ae8c9ff24",
    "bytes": 48829,
    "sha256": "3e897a4d92f9758411decf64903257751d87b184fae67abf93ad73ac602f6988"
  },
  "old_input": {
    "path": "continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/input.json",
    "blob_sha": "dce6602216b975b0682dc978911f8f1207512ecc",
    "bytes": 162504,
    "sha256": "938fd1337f1505a321f373ba831f8fa63cfe3c415786c3d04757333eda7b634c"
  },
  "program": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/qualify_two_cold.py",
    "blob_sha": "d68333cca75dca1a33dc67edc41a172697230fef",
    "bytes": 50659,
    "sha256": "ad9312836763abbda631807406b0edd661a52806337995dff68c07b8aa2dd8bf"
  },
  "input": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/input.json",
    "blob_sha": "ca4aa5f59735740f7641d2c3afa24505ca75b824",
    "bytes": 289043,
    "sha256": "9da04a18fcae5b9fd68eff36e0c15b94b74ff214c591fe4b311a5fff73f81bc2"
  },
  "derivation": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/complete-binding-derivation.json",
    "blob_sha": "452c1575c818d9187e6700fa4e1a79b89d8c8b15",
    "bytes": 747217,
    "sha256": "7e9a6e1c1f610463669f2f13cddf3a3b9b031266ca424842ad87477672e618fc"
  },
  "M": {
    "path": "continuation/main64_final_source_cold_v1/observing-source-v1/materialize_source.py",
    "blob_sha": "c11d9f97579ee53789717ac360c0e7461986672c",
    "bytes": 37193,
    "sha256": "a8e4c4b1579ccb608d33aa490aec8748a47b60a243b0124f2ab2e1247c381e29"
  },
  "MI": {
    "path": "continuation/main64_final_source_cold_v1/observing-source-v1/input.json",
    "blob_sha": "3c600bd7ec91c3ee021a8f04b451f88cdd3d5f6b",
    "bytes": 312426,
    "sha256": "a591807abab361daa1bdd022a6f16ae31991daec48eef9dbe8d19d8ebc27e608"
  },
  "MR": {
    "path": "continuation/main64_final_source_cold_v1/observing-source-v1/READY-bound-interface.json",
    "blob_sha": "235cf76862e46af967b3bb3c0bc40361e291643a",
    "bytes": 74499,
    "sha256": "64fac4e5b8c2a9aed703b1587173d631d9cc98caa9bcba9ebeeb648f7f15bc1f"
  },
  "Batch": {
    "path": "continuation/main64_final_source_cold_v1/source-cascade-v1/batch_source.py",
    "blob_sha": "9b9442a2cf6abc11699e56af0a0a5b2dc1c14e36",
    "bytes": 26346,
    "sha256": "3b8611e4d9d0444b8b260d36f1a91cf353ce8071effe4fb9e5e94327bbb926aa"
  },
  "BI": {
    "path": "continuation/main64_final_source_cold_v1/source-cascade-v1/input.json",
    "blob_sha": "fd69170cb6c7f1fe0836f079904e04a2698e4972",
    "bytes": 249076,
    "sha256": "7fc501574426f347ea87e49401aa727f9401edb5b548ac9e54f8d1ce4a4da7c4"
  },
  "F": {
    "path": "continuation/main_f32_current86_closed_round_v1/apply_source.py",
    "blob_sha": "2025a0a878120c2ff452cd54b8714924f64aac78",
    "bytes": 49576,
    "sha256": "5eb6fe312cbbe4c7acded9cf5e47323b81565b6952ffd66af767c29dcf1e773c"
  },
  "FI": {
    "path": "continuation/main_f32_current86_closed_round_v1/input.json",
    "blob_sha": "9c4bfeb5ad9f79663e0a5ae1593a5a800f829451",
    "bytes": 263428,
    "sha256": "c693a8d5b98a6511db6bb2002fba427d45651a1520f4f0886afab2fd8b07199d"
  },
  "FD": {
    "path": "continuation/main_f32_current86_closed_round_v1/complete-source-derivation.json",
    "blob_sha": "95b03b4f02a44e0391c9aee8c27d1da25717dd33",
    "bytes": 775959,
    "sha256": "b43304f2916ecabffc6f38ebb182771159347846f0f8e4fa895996700602c2ba"
  },
  "FR": {
    "path": "continuation/main_f32_current86_closed_round_v1/READY-source.json",
    "blob_sha": "46a36ed19fce903fdd2eebb590e70d1448e9ae67",
    "bytes": 594943,
    "sha256": "ddc83207a6c773e0ba98c6a26a57ede90dadb3d0e36ad286313bfc630852500e"
  },
  "O": {
    "path": "continuation/main64_object_layout_observation_v1/original-object-domain-v1/original_object_domain.py",
    "blob_sha": "c2b739923def92411b07c0c3d008218b975405e5",
    "bytes": 17652,
    "sha256": "99ddf72d4122b0333095b09b214e3bfc154d9856cfc17b117212ac2c2ca32e30"
  },
  "OI": {
    "path": "continuation/main64_final_source_cold_v1/original-object-domain-v1/input-closed-round-source82.json",
    "blob_sha": "c9d6889ec7ebda5e29a8d43835228f0470577171",
    "bytes": 21802,
    "sha256": "51b9a51a98a1b706f781f4ace6f26cec14fa8b2686d8ee0ad72af6baf5f4727b"
  },
  "C": {
    "blob_sha": "8adae94bd83449453d4b1a5d626de087443f9568",
    "bytes": 70548,
    "path": "continuation/f64_normalization_saved24_output_alias_v1/original/CONTRACT.current4211.json",
    "sha256": "fcae320c187f46bb260243b25645386998a0bd5f6fe144924f8033b075898c30"
  },
  "manifest": {
    "path": "continuation/main_f32_current86_closed_round_v1/after/manifest.json",
    "blob_sha": "8afb27a19fb0d44095ca6fb4426c6e98133516e7",
    "bytes": 12636,
    "sha256": "624b1fc61da1009e6a698be8b5778fa55878deb50cf81c85c8018d7d52e84ea9"
  },
  "parser": {
    "blob_sha": "89b4c0281376a77a4e8b98659b19db34934304fe",
    "bytes": 34127,
    "path": "continuation/main_f32_current86_pool_rank4_v1/review_source.js",
    "sha256": "4c539251f3aff11a06e3d015cfa78d268d16473e8b37e1c756b0cf83a9253ec2"
  }
};

const checks=[],facts=[],raws={};
function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
function same(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object")return false;
 if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>same(v,b[i]));
 const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return same(ak,bk)&&ak.every(k=>same(a[k],b[k]));}
function id3(pin){return{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};}
function has(raw,s,label){need(raw.includes(s),label);}
function change(raw,a,b,label){need(raw.split(a).length===2,label+" unique");return raw.replace(a,b);}
const roles=Object.keys(INPUTS),reads=await Promise.allSettled(roles.map(role=>IO.read(INPUTS[role])));
for(let i=0;i<roles.length;i++){const role=roles[i],r=reads[i];need(r.status==="fulfilled","complete read "+role);
 need(typeof r.value==="string"&&same(H.identity(r.value),id3(INPUTS[role])),"all three complete identities "+role);
 raws[role]=r.value;facts.push({role,...INPUTS[role]});}
const V={};for(const role of ["old_input","input","derivation","MI","MR","BI","FI","FD","FR","OI","C","manifest"])V[role]=JSON.parse(raws[role]);
const {old_input:old,input:I,derivation:D,MI,MR,BI,FI,FD,FR,OI,C,manifest}=V;
const parse=Function(raws.parser+";return completePythonDefinitions")();
const definitions=raw=>Object.fromEntries(parse(raw).filter(r=>r.indent===0).map(r=>[r.name,r.body]));
const Q0=definitions(raws.draft_program),Q=definitions(raws.program),M=definitions(raws.M),B=definitions(raws.Batch),F=definitions(raws.F),O=definitions(raws.O);
need(same(D.program,INPUTS.program)&&same(D.input,INPUTS.input)
 &&same(D.before.program,INPUTS.draft_program)&&same(D.before.input,INPUTS.old_input),"complete Q/input before and after fixed pins");
need(D.program_derivation.complete_before===raws.draft_program&&D.program_derivation.complete_after===raws.program,"both complete program bodies");
let forward=raws.draft_program;for(const [i,e]of D.program_derivation.ordered_literal_replacements.entries())forward=change(forward,e.before,e.after,"program forward"+i);
need(forward===raws.program,"entire program forward exact");
let inverse=raws.program;for(const [i,e]of D.program_derivation.ordered_literal_replacements.slice().reverse().entries())inverse=change(inverse,e.after,e.before,"program inverse"+i);
need(inverse===raws.draft_program,"entire program inverse exact");
const constantPins={PROFILE:FI.profile,MATERIALIZER:INPUTS.M,MATERIALIZER_INPUT:INPUTS.MI,SOURCE_BATCH:INPUTS.Batch,SOURCE_BATCH_INPUT:INPUTS.BI,FINAL_SOURCE_PROGRAM:INPUTS.F,FINAL_SOURCE_INPUT:INPUTS.FI,FINAL_SOURCE_DERIVATION:INPUTS.FD,FINAL_SOURCE_READY:INPUTS.FR};
need(D.program_derivation.ordered_literal_replacements.length===10&&D.program_derivation.ordered_literal_replacements[0].role==="module_documentation","only documentation plus nine fixed roles");
need(same(D.program_derivation.ordered_literal_replacements.slice(1).map(e=>e.role),Object.keys(constantPins)),"nine exact prior None role names");
need(same(D.program_derivation.final_constant_roles,constantPins),"complete role binding values");
for(const [name,value]of Object.entries(constantPins)){
 const match=raws.program.match(new RegExp("^"+name+" = (.+)$","m"));
 need(!!match&&same(JSON.parse(match[1]),value),"actual final module constant "+name);
 has(raws.draft_program,name+" = None\n","actual unbound preimage "+name);
}
need(same(Object.keys(Q),Object.keys(Q0))&&Object.keys(Q).length===17,"all17 definitions same names and order");
for(const [i,name]of Object.keys(Q).entries()){
 need(Q[name]===Q0[name],"entire original definition retained "+name);
 const row=D.program_derivation.functions[i];
 need(row.name===name&&row.whole_unchanged===true
  &&same(row.before,H.identity(Q0[name]))&&same(row.after,H.identity(Q[name])),"all definition identities "+name);
}

need(D.input_derivation.complete_before===raws.old_input&&D.input_derivation.complete_after===raws.input,"both complete input bodies");
const changed=["schema","profile","program","files","file_count","python_count","full_file_bytes","budget","build_scope","unchanged_original_objects","materializer","materializer_input"];
const extra={previous_observing_program:old.program,previous_observing_input:INPUTS.old_input,
 source_batch_program:INPUTS.Batch,source_batch_input:INPUTS.BI,final_source_program:INPUTS.F,final_source_input:INPUTS.FI,final_source_derivation:INPUTS.FD,final_source_ready:INPUTS.FR};
need(same(D.input_derivation.changed_existing_fields,changed)&&same(D.input_derivation.added_fields,Object.keys(extra)),"exact twelve field changes and eight additions");
need(same(Object.keys(I).sort(),Object.keys(old).concat(Object.keys(extra)).sort()),"no other input fields added or lost");
let fullForward=JSON.parse(raws.old_input);for(const key of changed)fullForward[key]=I[key];for(const key of Object.keys(extra))fullForward[key]=I[key];
need(JSON.stringify(fullForward,null,2)+"\n"===raws.input,"entire input serialized forward exact");
let fullInverse=JSON.parse(raws.input);for(const key of Object.keys(extra))delete fullInverse[key];for(const key of changed)fullInverse[key]=old[key];
need(JSON.stringify(fullInverse,null,2)+"\n"===raws.old_input,"entire input serialized inverse exact");
const retainedFields=Object.keys(old).filter(k=>!changed.includes(k));
need(retainedFields.length===29&&same(retainedFields,D.input_derivation.preserved_existing_fields),"all29 unchanged original fields listed");
for(const [index,key]of Object.keys(old).entries()){
 const row=D.input_derivation.complete_existing_field_facts[index];
 need(row.key===key&&row.changed===!same(old[key],I[key])
  &&same(row.before,H.identity(JSON.stringify(old[key],null,2)+"\n"))
  &&same(row.after,H.identity(JSON.stringify(I[key],null,2)+"\n")),"whole input field identities "+key);
 if(!changed.includes(key))need(same(old[key],I[key]),"entire old field unchanged "+key);
}
for(const [key,pin]of Object.entries(extra))need(same(I[key],pin),"actual added fixed input role "+key);
need(same(I.program,INPUTS.program)&&same(I.materializer,INPUTS.M)&&same(I.materializer_input,INPUTS.MI),"actual self and M roles");
need(I.schema==="heptatorch.main64-final-observing-two-cold.input.v1"&&I.profile===FI.profile,"final Q schema and actual SOURCE profile");
const finalPins={program:INPUTS.F,input:INPUTS.FI,derivation:INPUTS.FD,ready:INPUTS.FR};
need(same(MI.program,INPUTS.M)&&same(MI.batch,{program:INPUTS.Batch,input:INPUTS.BI})&&same(MI.final_source,finalPins)
 &&same(MI.original_object_input,INPUTS.OI),"all actual M bindings");
need(same(MR.program,INPUTS.M)&&same(MR.input,INPUTS.MI)&&same(MR.final_source,finalPins)
 &&same(MR.batch,MI.batch)&&same(MR.original_object_input,INPUTS.OI),"complete final M READY same runtime roles");
need(same(FI.program,INPUTS.F)&&same(FI.derivation,INPUTS.FD)&&same(FD.program,INPUTS.F)
 &&same(FR.program,INPUTS.F)&&same(FR.input,INPUTS.FI)&&same(FR.derivation,INPUTS.FD),"entire final SOURCE program/input/D/READY roles");
need(I.profile===MI.source_profile&&I.profile===FI.profile&&I.profile===FD.profile&&I.profile===FR.profile,"one exact current source profile");
need(same(OI.program,INPUTS.O)&&same(OI.original_contract,INPUTS.C)
 &&same(OI.source_input,INPUTS.FI)&&same(OI.source_derivation,INPUTS.FD)&&same(OI.source_ready,INPUTS.FR),"O only bound to complete closed-round final authority");

need(same(OI.source82,FI.source82)&&same(FI.source82,FD.source82_after)&&same(FI.source82,MI.source82_before),"entire pre-observing82 maps");
need(same(FI.client14,MI.client14)&&same(FD.client14,FI.client14)&&Object.keys(FI.client14).length===14,"all14 final client identities preserved");
need(same(FI.source_runtime,FD.after_runtime)&&same(FI.source_runtime,FR.after_runtime)&&same(FI.source_runtime,MI.source_runtime),"all complete actual aggregate identities");
need(same(FI.original14_limits,I.limits)&&same(FD.original14_limits,I.limits)&&same(FR.original14_limits,I.limits)
 &&same(OI.original14_limits,I.limits)&&same(MI.original14_limits,I.limits)&&same(C.limits,I.limits)&&Object.keys(I.limits).length===14,"all14 limits across every actual authority");
need(same(I.compiler,C.compiler)&&same(I.linker,C.linker)&&same(MI.compiler,I.compiler)&&same(MI.linker,I.linker),"whole original compiler and linker unchanged");
need(same(I.retained_files,old.retained_files)&&same(I.retained_files,MI.retained_files)&&I.retained_files.length===68
 &&I.retained_commit===old.retained_commit&&I.retained_tree===old.retained_tree,"whole retained68 commit/tree unchanged");
const union={};let descriptorOccurrences=0;
function addPin(pin,label){
 const labelId=label+" #"+descriptorOccurrences++;
 need(pin&&same(Object.keys(pin).sort(),["blob_sha","bytes","path","sha256"])&&typeof pin.path==="string"
  &&pin.path&&!pin.path.startsWith("/")&&!pin.path.includes("\\")&&pin.path.split("/").every(p=>p&&p!=="."&&p!=="..")
  &&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&/^[0-9a-f]{64}$/.test(pin.sha256),
  "complete runtime pin "+labelId);
 need(!(pin.path in union)||same(union[pin.path],pin),"single full runtime identity "+labelId);
 union[pin.path]=pin;
}
for(const [label,spec]of [["old",old],["M",MI],["batch",BI],["final",FI]]){
 need(spec.file_count===spec.files.length&&new Set(spec.files.map(p=>p.path)).size===spec.files.length,
  "complete source list count "+label);
 need(spec.files.reduce((n,p)=>n+p.bytes,0)===spec.full_file_bytes,"complete source byte census "+label);
 const py=spec.files.filter(p=>p.path.endsWith(".py")).length;
 need(py===(label==="final"?spec.python_files:spec.python_count),"complete source Python census "+label);
 for(const pin of spec.files)addPin(pin,label);
}
for(const [label,pin]of Object.entries({...extra,materializer:INPUTS.M,materializer_input:INPUTS.MI,program:INPUTS.program}))addPin(pin,label);
const files=Object.keys(union).sort().map(path=>union[path]);
need(same(files,I.files),"exact complete original/M/batch/final union and whole fixed roles");
need(I.file_count===files.length&&I.file_count===849&&I.python_count===120
 &&I.python_count===files.filter(p=>p.path.endsWith(".py")).length&&I.full_file_bytes===98736882
 &&I.full_file_bytes===files.reduce((n,p)=>n+p.bytes,0),"actual849/120/98736882 descriptor census");
need(!files.some(p=>p.path===INPUTS.input.path),"no Q input self hash cycle");
need(same(D.runtime_union.source_counts,{original:422,materializer:845,batch:818,final_source:813}),"full predecessor union list counts");
need(D.runtime_union.bodies_read_in_this_small_binding===false&&D.runtime_union.current_branch_whole_path_lease_performed===false,
 "descriptor union is not claimed as physical runtime/lease read");
const DESCRIPTOR_PROJECTOR="function deriveBoundQDescriptorDomain(C,source82,manifest,need) {\n const eq=(a,b)=>{if(a===b)return true;if(!a||!b||typeof a!==\"object\"||typeof b!==\"object\")return false;\n if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>eq(v,b[i]));\n const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return eq(ak,bk)&&ak.every(k=>eq(a[k],b[k]));};\n const exact=(v,names)=>v&&typeof v===\"object\"&&!Array.isArray(v)&&eq(Object.keys(v).sort(),names.slice().sort());\n const rel=p=>typeof p===\"string\"&&p&&!p.startsWith(\"/\")&&!p.includes(\"\\\\\")&&p.split(\"/\").every(s=>s&&s!==\".\"&&s!==\"..\");\n const id2=p=>{need(p&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),\"typed descriptor2\");\n return{bytes:p.bytes,sha256:p.sha256};};\n const sp=\"tools/current_runtime/source/\",up=sp+\"units/\";\n need(eq(C.build_counts,{complete_core_bodies_matched:4211,functions:4211,units_planned:52}),\"original4211/52\");\n need(Object.keys(C.after_source70).length===70&&Object.keys(C.products).length===56,\"original70/56 tables\");\n for(const table of [C.after_source70,C.products])for(const [path,pin]of Object.entries(table)){\n  need(rel(path)&&exact(pin,[\"bytes\",\"sha256\"])&&eq(pin,id2(pin)),\"complete original descriptor \"+path);\n }\n const original={};\n for(const [path,pin]of Object.entries(C.after_source70)){\n  if(!path.startsWith(up))continue;\n  const suffix=path.slice(up.length);need(suffix.endsWith(\".hepta\")&&!suffix.includes(\"/\"),\"original physical unit path\");\n  const name=suffix.slice(0,-6);need(/^[A-Za-z_][A-Za-z0-9_]*$/.test(name)&&!(name in original),\"unique original unit\");\n  need(C.products[name+\".o\"]!==undefined,\"original corresponding object\");\n  original[name]={source_path:path,source:pin,object:C.products[name+\".o\"]};\n }\n need(Object.keys(original).length===52&&eq(Object.keys(C.products).sort(),Object.keys(original).map(n=>n+\".o\").concat([\"heptatorch\",\"link.request.bin\",\"manifest.json\",\"runtime.hepta\"]).sort()),\"original52 object bijection\");\n need(Object.keys(C.limits).length===14&&C.limits.objects===64,\"original14/64 limits\");\n for(const role of [\"compiler\",\"linker\"])need(exact(C[role],[\"bytes\",\"sha256\"])&&eq(C[role],id2(C[role])),\"original whole \"+role);\n need(Object.keys(source82).length===82,\"complete82 source descriptors\");\n for(const [path,pin]of Object.entries(source82)){\n  need(rel(path)&&exact(pin,[\"blob_sha\",\"bytes\",\"sha256\"])&&/^[0-9a-f]{40}$/.test(pin.blob_sha),\"three-field source descriptor \"+path);id2(pin);\n }\n need(exact(manifest,[\"name\",\"schema\",\"runtime\",\"units\"])&&manifest.schema===\"heptatorch.complete-runtime-source.v1\"&&typeof manifest.name===\"string\"&&manifest.name&&manifest.units.length===64,\"complete64 manifest\");\n const mr=manifest.runtime;\n need(exact(mr,[\"blocks\",\"functions\",\"instructions\",\"path\",\"sha256\"])&&mr.path===\"runtime.hepta\"&&mr.sha256===source82[sp+\"runtime.hepta\"].sha256&&[\"functions\",\"blocks\",\"instructions\"].every(k=>Number.isSafeInteger(mr[k])&&mr[k]>0),\"exact manifest runtime\");\n const rows=[],names=new Set(),paths=new Set();\n for(const unit of manifest.units){\n  need(exact(unit,[\"name\",\"path\",\"sha256\"])&&/^[A-Za-z_][A-Za-z0-9_]*$/.test(unit.name)&&!names.has(unit.name)&&unit.path===\"units/\"+unit.name+\".hepta\",\"exact unique manifest unit\");\n  const path=sp+unit.path;need(source82[path]&&!paths.has(path)&&source82[path].sha256===unit.sha256,\"manifest whole source descriptor\");\n  rows.push({name:unit.name,source_path:path,source:source82[path]});names.add(unit.name);paths.add(path);\n }\n need(eq([...paths].sort(),Object.keys(source82).filter(p=>p.startsWith(up)).sort()),\"all and only64 physical unit descriptors\");\n need(Object.keys(original).every(n=>names.has(n)),\"no original unit omitted\");\n need(eq(Object.keys(source82).filter(p=>!p.startsWith(up)).sort(),Object.keys(C.after_source70).filter(p=>!p.startsWith(up)).sort()),\"same original18 non-unit paths\");\n const unchanged={},changed={},added={};\n for(const row of rows){const {name,source_path:path,source:current}=row;\n  if(!(name in original)){added[name]={source_path:path,source:current,original_object_expectation:null};continue;}\n  const prior=original[name];need(path===prior.source_path,\"original unit exact source path\");\n  if(eq(id2(current),prior.source))unchanged[name]={source_path:path,source:current,object:prior.object};\n  else changed[name]={source_path:path,source:current,original_source:prior.source,historical_original_object:prior.object,original_object_expectation:null};\n }\n need(eq(Object.keys(unchanged).concat(Object.keys(changed)).sort(),Object.keys(original).sort())&&eq(Object.keys(unchanged).concat(Object.keys(changed),Object.keys(added)).sort(),[...names].sort()),\"disjoint exhaustive original/current domain\");\n const changedUnits=rows.filter(r=>!(r.name in unchanged)).map(r=>r.name);\n need(Object.keys(unchanged).length+changedUnits.length===64&&Object.keys(changed).length+Object.keys(added).length===changedUnits.length&&Object.keys(unchanged).length+Object.keys(changed).length===52,\"current64 original52 partition\");\n return{manifest_unit_order:rows.map(r=>r.name),all_original_source52:original,unchanged_original_objects:unchanged,changed_original_units:changed,new_units:added,\n original_object_names:rows.filter(r=>r.name in unchanged).map(r=>r.name),changed_units:changedUnits,\n counts:{original_units:52,current_units:64,unchanged_original_objects:Object.keys(unchanged).length,changed_original_units:Object.keys(changed).length,new_units:Object.keys(added).length,without_original_object_equality:changedUnits.length,omitted_original_units:0},\n all_eligible_original_object_gates_retained:true,original_compiler:C.compiler,original_linker:C.linker,original14_limits:C.limits,\n new_object_sizes_inferred:false,native_image_size_inferred:false,compiled_objects_observed:false,qualification_transferred:false};\n}";

const manifestPath="tools/current_runtime/source/manifest.json",builderPath="tools/current_runtime/build.py";
need(same(H.identity(raws.manifest),FI.source82[manifestPath])&&same(manifest.runtime,OI.manifest_runtime)
 &&same(manifest.runtime,MI.manifest_runtime),"whole actual final manifest and declared runtime");
need(same(Object.keys(MI.source82_after).sort(),Object.keys(FI.source82).sort())
 &&same(Object.keys(MI.source82_after).filter(p=>!same(MI.source82_after[p],FI.source82[p])),[builderPath]),"exact only builder observing descriptor change");
need(same(MI.source82_after[manifestPath],FI.source82[manifestPath])
 &&manifest.units.every(u=>same(MI.source82_after["tools/current_runtime/source/"+u.path],FI.source82["tools/current_runtime/source/"+u.path])),"all64 unit and manifest descriptors unchanged in observing root");
for(const name of ["source_roster","original_roster","derive_domain"])
 need(D.original_object_descriptor_domain.original_functions[name]===O[name],"whole original O source definition "+name);
need(D.original_object_descriptor_domain.independent_descriptor_projection_JS===DESCRIPTOR_PROJECTOR,"complete independent descriptor algorithm retained");
const domain=Function(DESCRIPTOR_PROJECTOR+";return deriveBoundQDescriptorDomain")()(C,FI.source82,manifest,need);
need(same(domain,D.original_object_descriptor_domain.complete_derived_domain)
 &&same(domain.unchanged_original_objects,I.unchanged_original_objects),"complete original-object descriptor domain independently recomputed");
need(same(domain.counts,{original_units:52,current_units:64,unchanged_original_objects:23,changed_original_units:29,new_units:12,without_original_object_equality:41,omitted_original_units:0}),
 "actual manifest/C descriptor23/29/12/41 partition");
need(domain.qualification_transferred===false&&domain.compiled_objects_observed===false
 &&D.original_object_descriptor_domain.actual_physical_admission_performed===false
 &&D.original_object_descriptor_domain.all64_source_bodies_read_in_this_package===false,
 "descriptor partition never advertised as actual physical admission");
const counts={};
need(same(Object.keys(MI.final_census_paths).sort(),["functions","blocks","instructions","units","external_calls"].sort()),"all five census paths explicit");
for(const [key,route]of Object.entries(MI.final_census_paths)){
 need(same(route,["after_counts",key]),"whole final derivation census location "+key);
 let value=FD;for(const segment of route){need(value&&typeof value==="object"&&segment in value,"entire census path "+key+"/"+segment);value=value[segment];}
 need(Number.isSafeInteger(value)&&value>0,"typed final census "+key);counts[key]=value;
}
need(same(counts,FI.source_counts)&&same(counts,FR.after_counts)&&same(counts,MI.final_census)
 &&same(counts,D.census.from_entire_final_derivation),"all whole final census authorities equal");
need(same(counts,{functions:4396,blocks:44739,instructions:208818,units:64,external_calls:24218}),
 "actual fixed final counts4396/44739/208818/64/24218");
need(same(Object.keys(I.build_scope).sort(),Object.keys(old.build_scope).sort()),"whole original build-scope field set");
const expectedScope=JSON.parse(JSON.stringify(old.build_scope));
Object.assign(expectedScope,counts,{runtime:FI.source_runtime,original_whole_unit_objects:Object.keys(domain.unchanged_original_objects).length,
 merged_client14_bytes:Object.values(FI.client14).reduce((n,p)=>n+p.bytes,0),source_chain_order:old.build_scope.source_chain_order.concat(BI.stage_rows.map(r=>r.name))});
need(same(expectedScope,I.build_scope),"entire build scope exact derived successor");
need(same(BI.stage_rows.map(r=>r.name),["remaining","parameters","pool","dropout","gather","pure-shrink","batchnorm","closed-round"])
 &&same(BI.stage_rows[7].program,INPUTS.F)&&same(BI.stage_rows[7].input,INPUTS.FI)&&same(BI.stage_rows[7].ready,INPUTS.FR)
 &&BI.stage_rows[7].profile===I.profile,"complete actual eight-stage order and terminal authority");
has(raws.F,BI.stage_rows[7].read_status,"actual final source reader status");

const expectedBudget=JSON.parse(JSON.stringify(old.budget));
Object.assign(expectedBudget,{phase_count:16,run_phase_cap_sum_seconds:10500,new_run_process_envelope_seconds:11524,
 independent_complete_reader_seconds:600,new_combined_parent_envelope_seconds:12424,
 inner_run_and_read_caps_sum_seconds:12124,controller_margin_seconds:300,builder_seconds_each:330,tool_seconds_each:120,
 explicit_supervisor_wait_seconds_per_phase_conservative:31,explicit_supervisor_wait_seconds_all_phases_conservative:496,
 remaining_run_validation_io_margin_after_explicit_waits_seconds:528,run_envelope_margin_seconds:1024,
 additional_final_SOURCE_batch_run_seconds:600,additional_final_SOURCE_batch_read_seconds:600,
 job_minutes:249,outer_shell_timeout_seconds:12514,execution_step_margin_seconds:236,
 step_minutes:[10,10,1,5,211,5,5],total_step_minutes:247});
need(same(expectedBudget,I.budget)&&same(D.input_derivation.budget_before,old.budget)
 &&same(D.input_derivation.budget_after,I.budget),"entire precise original budget successor211/249");
need(10500+16*31+528===11524&&11524+600+300===12424&&12424+90===12514
 &&211*60-12424===236&&I.budget.step_minutes.reduce((n,x)=>n+x,0)===247
 &&249-247===2&&236>=old.budget.execution_step_margin_seconds,"complete cap and original cleanup margin arithmetic");
need(I.budget.actual_runtime_pending===true&&I.budget.actual_duration_pending===true,"timing remains actual-pending");
need(same(I.limits,old.limits)&&I.limits.objects===64&&I.limits.image_bytes===16777216&&I.limits.link_bytes===33554432,"original image/link/object caps unchanged");
for(const [token,label]of [
 ['binding = M.bind(repository, repository / MATERIALIZER_INPUT["path"],',"actual M4-argument bind entry"],
 ['len(binding) == 8',"actual M eight-slot return"],
 ['old = binding[2][2]',"original15-slot cold bootstrap retained"],
 ['batch_binding[2]["stage_rows"][-1]["program"]',"actual batch terminal authority check"]])
 has(Q.bootstrap,token,label);
has(Q.final_source_authority,'M.source_contract(*binding[:7])',"actual M complete source contract interface");
has(Q.final_source_authority,'M.lookup_census(FD, MI["final_census_paths"])',"actual final census API");
has(Q.commands,'("source-batch", batch + ["--mode", "run"], 600)',"actual batch600 run");
has(Q.commands,'("source-batch-read", batch + ["--mode", "read"], 600)',"actual batch600 independent read");
has(Q.commands,'compiler, linker, output / label), 330)',"each original cold330");
has(Q.run,'M.run_source(*binding, output, output / "observing-source")',"M ten-argument materialization before cold");
has(Q.run,'M.read_source(*binding, output, output / "observing-source")',"M ten-argument independent full read before cold");
has(Q.source_state,'O.derive_domain(C, source82, manifest)',"actual domain recomputed from observing physical source");
has(Q.source_state,'object_admission["candidate_root"] == str(output / "closed-round/source82")',"true closed-round O authority required");
has(Q.source_state,'physical_unit64_whole_read',"all64 physical units still required");
has(Q.compare_builds,'custody.read(Path(a["path"]), a) == custody.read(Path(b["path"]), b)',"all68 entire products still read and equal");
has(Q.compare_builds,'== expected_external_calls',"physical RELA gate uses complete admitted final count");
has(Q.run,'P.put_report(output / "REPORT.json", value)',"full Q64MiB report path unchanged");
has(raws.M,'P.put(output / REPORT, P.encode(value))',"original M plain put32MiB writeback remains");
need(MR.initial_admission_writeback_effective_bytes===33554432
 &&D.capacity.materializer_plain_put_effective_writeback_bytes===33554432
 &&D.capacity.Q_put_report_bytes===67108864&&D.capacity.actual_encoded_report_bytes===null
 &&D.capacity.capacity_fit_demonstrated===false&&D.capacity.margin_sufficiency_demonstrated===false,
 "precise32/64 capacity distinction and unknown fit retained");
need(same(I.qualification,old.qualification)&&Object.values(D.qualification).every(v=>v===false),"old qualification fields retained and no actual qualification claimed");

const unique=Object.values(Object.fromEntries(facts.map(p=>[p.blob_sha,p])));
return{
 schema:"heptatorch.main64-final-observing-two-cold.bound-static-review.v1",
 status:"PASS_COMPLETE_SMALL_Q_PROGRAM_INPUT_BINDING_ONLY",
 assertions:checks.length,whole_logical_files:facts.length,whole_unique_files:unique.length,
 whole_logical_bytes:facts.reduce((n,p)=>n+p.bytes,0),whole_unique_bytes:unique.reduce((n,p)=>n+p.bytes,0),
 fixed_inputs:facts,checks,
 complete_program:{literal_replacements:10,original_function_count:17,all_function_bodies_byte_identical:true,entire_forward_and_inverse:true},
 complete_input:{changed_existing_fields:changed,added_fields:Object.keys(extra),preserved_fields:retainedFields,entire_serialized_forward_and_inverse:true},
 runtime_descriptor_union:{file_count:I.file_count,python_count:I.python_count,bytes:I.full_file_bytes,
 descriptor_occurrences_checked:descriptorOccurrences,old422_all_retained:true,source_list_counts:{old:422,M:845,batch:818,final:813},
 complete_runtime_bodies_read:false,current_branch_path_lease_performed:false},
 whole_original_object_descriptor_domain:domain,
 final_source_counts:counts,all14_limits:I.limits,retained68_count:I.retained_files.length,
 compiler:I.compiler,linker:I.linker,budget:I.budget,
 separate_effective_capacity_bytes:{M_plain_put_writeback:33554432,Q_put_report:67108864},
 actual_report_lengths:null,actual_capacity_fit:false,actual_duration_fit:false,
 all_original_17_function_gates_preserved:true,actual_original_object_admission:false,
 qualification:D.qualification,
 scope:"Author static binding review of19 whole small inputs and exact descriptors only. The original O descriptor algorithm is independently reproduced in JS; no physical82/64 admission,98MB runtime read, parent SOURCE entry, CPython/native/compiler/linker, new case, Actions, log/artifact or ref action occurred."
};
}
