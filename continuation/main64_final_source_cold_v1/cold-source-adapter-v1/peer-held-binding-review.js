return async function reviewActualFinalQBinding(IO,H) {
"use strict";
const READS = [
  {
    "role": "program",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/qualify_two_cold.py",
      "blob_sha": "d68333cca75dca1a33dc67edc41a172697230fef",
      "bytes": 50659,
      "sha256": "ad9312836763abbda631807406b0edd661a52806337995dff68c07b8aa2dd8bf"
    }
  },
  {
    "role": "input",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/input.json",
      "blob_sha": "ca4aa5f59735740f7641d2c3afa24505ca75b824",
      "bytes": 289043,
      "sha256": "9da04a18fcae5b9fd68eff36e0c15b94b74ff214c591fe4b311a5fff73f81bc2"
    }
  },
  {
    "role": "derivation",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/complete-binding-derivation.json",
      "blob_sha": "452c1575c818d9187e6700fa4e1a79b89d8c8b15",
      "bytes": 747217,
      "sha256": "7e9a6e1c1f610463669f2f13cddf3a3b9b031266ca424842ad87477672e618fc"
    }
  },
  {
    "role": "draft",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/draft-interface-v1/qualify_two_cold.py",
      "blob_sha": "221c094dc0c0295e34ce6161b0dde14ae8c9ff24",
      "bytes": 48829,
      "sha256": "3e897a4d92f9758411decf64903257751d87b184fae67abf93ad73ac602f6988"
    }
  },
  {
    "role": "old_input",
    "pin": {
      "path": "continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/input.json",
      "blob_sha": "dce6602216b975b0682dc978911f8f1207512ecc",
      "bytes": 162504,
      "sha256": "938fd1337f1505a321f373ba831f8fa63cfe3c415786c3d04757333eda7b634c"
    }
  },
  {
    "role": "materializer",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/observing-source-v1/materialize_source.py",
      "blob_sha": "c11d9f97579ee53789717ac360c0e7461986672c",
      "bytes": 37193,
      "sha256": "a8e4c4b1579ccb608d33aa490aec8748a47b60a243b0124f2ab2e1247c381e29"
    }
  },
  {
    "role": "materializer_input",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/observing-source-v1/input.json",
      "blob_sha": "3c600bd7ec91c3ee021a8f04b451f88cdd3d5f6b",
      "bytes": 312426,
      "sha256": "a591807abab361daa1bdd022a6f16ae31991daec48eef9dbe8d19d8ebc27e608"
    }
  },
  {
    "role": "object_helper",
    "pin": {
      "path": "continuation/main64_object_layout_observation_v1/original-object-domain-v1/original_object_domain.py",
      "blob_sha": "c2b739923def92411b07c0c3d008218b975405e5",
      "bytes": 17652,
      "sha256": "99ddf72d4122b0333095b09b214e3bfc154d9856cfc17b117212ac2c2ca32e30"
    }
  },
  {
    "role": "contract",
    "pin": {
      "path": "continuation/f64_normalization_saved24_output_alias_v1/original/CONTRACT.current4211.json",
      "blob_sha": "8adae94bd83449453d4b1a5d626de087443f9568",
      "bytes": 70548,
      "sha256": "fcae320c187f46bb260243b25645386998a0bd5f6fe144924f8033b075898c30"
    }
  },
  {
    "role": "manifest",
    "pin": {
      "path": "continuation/main_f32_current86_closed_round_v1/after/manifest.json",
      "blob_sha": "8afb27a19fb0d44095ca6fb4426c6e98133516e7",
      "bytes": 12636,
      "sha256": "624b1fc61da1009e6a698be8b5778fa55878deb50cf81c85c8018d7d52e84ea9"
    }
  },
  {
    "role": "batch",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/source-cascade-v1/batch_source.py",
      "blob_sha": "9b9442a2cf6abc11699e56af0a0a5b2dc1c14e36",
      "bytes": 26346,
      "sha256": "3b8611e4d9d0444b8b260d36f1a91cf353ce8071effe4fb9e5e94327bbb926aa"
    }
  },
  {
    "role": "batch_input",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/source-cascade-v1/input.json",
      "blob_sha": "fd69170cb6c7f1fe0836f079904e04a2698e4972",
      "bytes": 249076,
      "sha256": "7fc501574426f347ea87e49401aa727f9401edb5b548ac9e54f8d1ce4a4da7c4"
    }
  },
  {
    "role": "final_program",
    "pin": {
      "path": "continuation/main_f32_current86_closed_round_v1/apply_source.py",
      "blob_sha": "2025a0a878120c2ff452cd54b8714924f64aac78",
      "bytes": 49576,
      "sha256": "5eb6fe312cbbe4c7acded9cf5e47323b81565b6952ffd66af767c29dcf1e773c"
    }
  },
  {
    "role": "final_input",
    "pin": {
      "path": "continuation/main_f32_current86_closed_round_v1/input.json",
      "blob_sha": "9c4bfeb5ad9f79663e0a5ae1593a5a800f829451",
      "bytes": 263428,
      "sha256": "c693a8d5b98a6511db6bb2002fba427d45651a1520f4f0886afab2fd8b07199d"
    }
  },
  {
    "role": "final_derivation",
    "pin": {
      "path": "continuation/main_f32_current86_closed_round_v1/complete-source-derivation.json",
      "blob_sha": "95b03b4f02a44e0391c9aee8c27d1da25717dd33",
      "bytes": 775959,
      "sha256": "b43304f2916ecabffc6f38ebb182771159347846f0f8e4fa895996700602c2ba"
    }
  },
  {
    "role": "final_ready",
    "pin": {
      "path": "continuation/main_f32_current86_closed_round_v1/READY-source.json",
      "blob_sha": "46a36ed19fce903fdd2eebb590e70d1448e9ae67",
      "bytes": 594943,
      "sha256": "ddc83207a6c773e0ba98c6a26a57ede90dadb3d0e36ad286313bfc630852500e"
    }
  },
  {
    "role": "utility",
    "pin": {
      "blob_sha": "65b261e0e5d5ca121a974bd6c77d16839705ff46",
      "bytes": 82855,
      "path": "continuation/integrated_root_seed_profile_v1/build.py",
      "sha256": "487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"
    }
  },
  {
    "role": "ready",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/READY-bound-interface.json",
      "blob_sha": "edc60169109f0b1bf842caa61174fe35a212c223",
      "bytes": 298610,
      "sha256": "4f0ca007e13f54934d88ccd34c7ae6fbd6abb7f9f9bfd8b7c57166bad8e6af1d"
    }
  },
  {
    "role": "object_input",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/original-object-domain-v1/input-closed-round-source82.json",
      "blob_sha": "c9d6889ec7ebda5e29a8d43835228f0470577171",
      "bytes": 21802,
      "sha256": "51b9a51a98a1b706f781f4ace6f26cec14fa8b2686d8ee0ad72af6baf5f4727b"
    }
  }
];
function deriveClosedRoundObjectDomain(contract,source82,manifest,need,same){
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
}

let checks=0;
const need=(ok,message)=>{checks++;if(!ok)throw new Error("Actual final Q limited peer: "+message);};
const sorted=v=>v&&typeof v==="object"?(Array.isArray(v)?v.map(sorted):Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])]))):v;
const equal=(a,b,message)=>need(JSON.stringify(sorted(a))===JSON.stringify(sorted(b)),message);
const encode=v=>JSON.stringify(v,null,2)+"\n";
const raw={},pins={},identities=[];
for(let at=0;at<READS.length;at+=4){
 const batch=READS.slice(at,at+4);
 const results=await Promise.allSettled(batch.map(x=>IO.read(x.pin)));
 for(let i=0;i<batch.length;i++){
  const row=batch[i],result=results[i];
  need(result.status==="fulfilled","whole read "+row.role);
  const body=result.value;need(typeof body==="string","whole UTF8 "+row.role);
  equal(H.identity(body),{blob_sha:row.pin.blob_sha,bytes:row.pin.bytes,sha256:row.pin.sha256},"whole three identities "+row.role);
  need(!Object.hasOwn(raw,row.role),"unique selected role");raw[row.role]=body;pins[row.role]=row.pin;
  identities.push({role:row.role,...row.pin});
 }
}
function json(role){
 const body=raw[role],stripped=body.replace(/"(?:\\.|[^"\\])*"/g,'""');
 for(const m of stripped.matchAll(/-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/g))
  if(/^-?\d+$/.test(m[0]))need(Number.isSafeInteger(Number(m[0])),"exact JSON integer token "+role);
 return JSON.parse(body);
}
function definitions(body){
 const matches=[...body.matchAll(/^def ([A-Za-z_]\w*)\(/gm)],out={};
 for(let i=0;i<matches.length;i++){
  const end=i+1<matches.length?matches[i+1].index:body.indexOf("\nif __name__",matches[i].index);
  need(!Object.hasOwn(out,matches[i][1]),"unique top-level Python definition");
  out[matches[i][1]]=body.slice(matches[i].index,end<0?body.length:end).trimEnd()+"\n";
 }
 return out;
}
function assigned(body,name){
 const token="\n"+name+" = ",start=body.indexOf(token);
 need(start>=0&&body.indexOf(token,start+1)<0,"single assigned literal "+name);
 let at=start+token.length,quote=false,escape=false,depth=0,end=at;
 for(;end<body.length;end++){
  const c=body[end];
  if(quote){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')quote=false;continue;}
  if(c==='"'){quote=true;continue;}
  if(c==="{"||c==="[")depth++;if(c==="}"||c==="]")depth--;
  if((c==="\n"&&depth===0)||(depth===0&&(c==="}"||c==="]"))){if(c!=="\n")end++;break;}
 }
 return JSON.parse(body.slice(at,end));
}
function contains(body,fragment,message){need(body.includes(fragment),message);}
const I=json("input"),D=json("derivation"),oldI=json("old_input"),MI=json("materializer_input"),
 BI=json("batch_input"),FI=json("final_input"),FD=json("final_derivation"),
 FR=json("final_ready"),QR=json("ready"),OI=json("object_input"),
 C=json("contract"),manifest=json("manifest");
equal(D.program,pins.program,"D whole actual program");equal(D.input,pins.input,"D whole actual input");
equal(QR.program,pins.program,"READY actual program");equal(QR.input,pins.input,"READY actual input");
equal(QR.derivation,pins.derivation,"READY actual D");
equal(D.before.program,pins.draft,"whole unbound predecessor identity");
equal(D.before.input,pins.old_input,"whole predecessor input identity");
equal(D.program_derivation.complete_before,raw.draft,"whole literal predecessor program");
equal(D.program_derivation.complete_after,raw.program,"whole literal successor program");
const edits=D.program_derivation.ordered_literal_replacements;
need(edits.length===10,"one doc and nine complete bound literals");
let forward=raw.draft;
for(const e of edits){need(typeof e.before==="string"&&typeof e.after==="string"&&e.before!==e.after,"nonempty complete replacement "+e.role);need(forward.split(e.before).length===2,"unique forward literal "+e.role);forward=forward.replace(e.before,e.after);}
equal(forward,raw.program,"entire exact program forward");
let inverse=raw.program;
for(const e of [...edits].reverse()){need(inverse.split(e.after).length===2,"unique inverse literal "+e.role);inverse=inverse.replace(e.after,e.before);}
equal(inverse,raw.draft,"entire exact program inverse");
const q=definitions(raw.program),oldQ=definitions(raw.draft),m=definitions(raw.materializer),b=definitions(raw.batch),f=definitions(raw.final_program),p=definitions(raw.utility);
equal(Object.keys(q),Object.keys(oldQ),"all original top-level definitions in order");need(Object.keys(q).length===17,"17 original full Q definitions");
const functions=[];
for(const name of Object.keys(q)){
 equal(q[name],oldQ[name],"complete unchanged Q function "+name);
 const fact=D.program_derivation.functions.find(x=>x.name===name);need(!!fact,"D full function descriptor "+name);
 equal(H.identity(q[name]),fact.after,"actual complete after function "+name);
 equal(H.identity(oldQ[name]),fact.before,"actual complete before function "+name);
 functions.push({name,...H.identity(q[name]),entire_body_unchanged:true});
}
const roles={
 PROFILE:I.profile,
 MATERIALIZER:pins.materializer,MATERIALIZER_INPUT:pins.materializer_input,
 SOURCE_BATCH:pins.batch,SOURCE_BATCH_INPUT:pins.batch_input,
 FINAL_SOURCE_PROGRAM:pins.final_program,FINAL_SOURCE_INPUT:pins.final_input,
 FINAL_SOURCE_DERIVATION:pins.final_derivation,FINAL_SOURCE_READY:pins.final_ready
};
for(const [name,value]of Object.entries(roles)){equal(assigned(raw.program,name),value,"actual program literal "+name);contains(raw.draft,"\n"+name+" = None\n","original explicitly unbound "+name);}
equal(roles,D.program_derivation.final_constant_roles,"complete nine bound roles");
const profile=roles.PROFILE;
equal([I.profile,D.profile,QR.profile,FI.profile,FD.profile,FR.profile,MI.source_profile],
 Array(7).fill(profile),"actual final SOURCE profile across fixed authorities");
equal(MI.program,pins.materializer,"materializer companion input");
equal(MI.batch,{program:pins.batch,input:pins.batch_input},"MI actual batch pair");
equal(MI.final_source,{program:pins.final_program,input:pins.final_input,derivation:pins.final_derivation,ready:pins.final_ready},"MI final authority quartet");
equal(assigned(raw.materializer,"BATCH"),MI.batch,"actual M BATCH");
equal(assigned(raw.materializer,"FINAL_SOURCE"),MI.final_source,"actual M FINAL_SOURCE");
equal(assigned(raw.materializer,"ORIGINAL_OBJECT_INPUT"),pins.object_input,"actual M original-object input");
equal(MI.original_object_input,pins.object_input,"MI object-input identity");
equal(OI.program,pins.object_helper,"whole unchanged original-object helper");
equal(OI.original_contract,pins.contract,"whole original C authority");
equal(OI.source_input,pins.final_input,"O source input true closed-round");
equal(OI.source_derivation,pins.final_derivation,"O source D true closed-round");
equal(OI.source_ready,pins.final_ready,"O source READY true closed-round");
need(![pins.materializer.path,pins.materializer_input.path].includes(OI.source_input.path),"object authority does not create M hash cycle");
equal(BI.program,pins.batch,"batch companion program");
need(BI.stage_rows.length===8,"eight original SOURCE stages");
const last=BI.stage_rows[7];
equal(last.program,pins.final_program,"last actual SOURCE program");equal(last.input,pins.final_input,"last actual SOURCE input");equal(last.ready,pins.final_ready,"last actual SOURCE READY");equal(last.profile,profile,"last actual SOURCE profile");
equal(FI.program,pins.final_program,"final I program");equal(FI.derivation,pins.final_derivation,"final I D");
equal(FD.program,pins.final_program,"final D program");
equal(FR.program,pins.final_program,"final READY program");equal(FR.input,pins.final_input,"final READY input");equal(FR.derivation,pins.final_derivation,"final READY D");
equal(D.input_derivation.complete_before,raw.old_input,"whole original input preimage");
equal(D.input_derivation.complete_after,raw.input,"whole actual input image");
const same=(a,b)=>JSON.stringify(sorted(a))===JSON.stringify(sorted(b));
const changed=Object.keys(oldI).filter(k=>!same(oldI[k],I[k]));
const preserved=Object.keys(oldI).filter(k=>same(oldI[k],I[k]));
const added=Object.keys(I).filter(k=>!Object.hasOwn(oldI,k));
equal(changed.slice().sort(),D.input_derivation.changed_existing_fields.slice().sort(),"actual twelve changed fields");
equal(preserved.slice().sort(),D.input_derivation.preserved_existing_fields.slice().sort(),"actual 29 preserved fields");
equal(added,D.input_derivation.added_fields,"actual eight added fields and order");
need(changed.length===12&&preserved.length===29&&added.length===8,"complete input field partition");
for(const fact of D.input_derivation.complete_existing_field_facts){
 equal(H.identity(encode(oldI[fact.key])),fact.before,"entire old field identity "+fact.key);
 equal(H.identity(encode(I[fact.key])),fact.after,"entire new field identity "+fact.key);
 equal(fact.changed,!same(oldI[fact.key],I[fact.key]),"field classification "+fact.key);
}
let inputForward=JSON.parse(raw.old_input);
for(const key of D.input_derivation.changed_existing_fields)inputForward[key]=I[key];
for(const key of D.input_derivation.added_fields)inputForward[key]=I[key];
equal(encode(inputForward),raw.input,"complete serialized input forward");
let inputInverse=JSON.parse(raw.input);
for(const key of D.input_derivation.added_fields)delete inputInverse[key];
for(const key of D.input_derivation.changed_existing_fields)inputInverse[key]=oldI[key];
equal(encode(inputInverse),raw.old_input,"complete serialized input inverse");
const additions={previous_observing_program:assigned(raw.program,"ORIGINAL_OBSERVING_Q"),
 previous_observing_input:pins.old_input,source_batch_program:pins.batch,source_batch_input:pins.batch_input,
 final_source_program:pins.final_program,final_source_input:pins.final_input,
 final_source_derivation:pins.final_derivation,final_source_ready:pins.final_ready};
for(const [key,value]of Object.entries(additions))equal(I[key],value,"actual input role "+key);
equal(I.materializer,pins.materializer,"Q actual materializer");equal(I.materializer_input,pins.materializer_input,"Q actual materializer input");equal(I.program,pins.program,"Q own program");
const union={};
for(const pin of [...oldI.files,...MI.files,...BI.files,...FI.files,...Object.values(additions),pins.materializer,pins.materializer_input,pins.program]){
 equal(Object.keys(pin).sort(),["blob_sha","bytes","path","sha256"],"full four-field runtime descriptor");
 need(typeof pin.path==="string"&&!pin.path.startsWith("/")&&!pin.path.includes("\\")&&pin.path.split("/").every(x=>x&&x!=="."&&x!==".."),"canonical runtime path");
 need(Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&/^[0-9a-f]{64}$/.test(pin.sha256),"whole runtime three-ID descriptor");
 if(Object.hasOwn(union,pin.path))equal(union[pin.path],pin,"one runtime identity at "+pin.path);
 union[pin.path]=pin;
}
const runtime=Object.keys(union).sort().map(path=>union[path]);
equal(runtime,I.files,"complete exact runtime union descriptor list");
const census={file_count:runtime.length,python_count:runtime.filter(x=>x.path.endsWith(".py")).length,full_file_bytes:runtime.reduce((n,x)=>n+x.bytes,0)};
equal(census,{file_count:849,python_count:120,full_file_bytes:98736882},"actual union totals");
for(const [key,value]of Object.entries(census)){equal(I[key],value,"input exact "+key);equal(QR.runtime[key],value,"READY exact "+key);}
equal(MI.file_count,845,"M union count");equal(BI.file_count,818,"batch union count");equal(FI.file_count,813,"final SOURCE union count");equal(oldI.file_count,422,"old observing union count");
for(const key of ["limits","compiler","linker","retained_files","retained_commit","retained_tree","qualification"])equal(I[key],oldI[key],"unmodified old input field "+key);
need(I.retained_files.length===68,"all original68 retained descriptors");
equal(I.limits,C.limits,"original C14 full values");need(Object.keys(I.limits).length===14,"original14 limits");
equal(I.compiler,C.compiler,"original compiler");equal(I.linker,C.linker,"original linker");
equal(I.limits,FI.original14_limits,"final SOURCE14 limits");equal(I.limits,MI.original14_limits,"M14 limits");equal(I.limits,OI.original14_limits,"O14 limits");
const paths={functions:["after_counts","functions"],blocks:["after_counts","blocks"],instructions:["after_counts","instructions"],units:["after_counts","units"],external_calls:["after_counts","external_calls"]};
equal(MI.final_census_paths,paths,"five real final census dictionary routes");
const counts={};
for(const [key,route]of Object.entries(paths)){
 let value=FD;
 for(const part of route){need(value&&typeof value==="object"&&!Array.isArray(value)&&Object.hasOwn(value,part),"final census field exists "+key);value=value[part];}
 need(Number.isSafeInteger(value)&&value>0,"positive exact final count "+key);counts[key]=value;
}
equal(counts,{functions:4396,blocks:44739,instructions:208818,units:64,external_calls:24218},"actual sealed final counts");
equal(MI.final_census,counts,"M exact final counts");equal(QR.final_source_counts,counts,"READY exact final counts");
for(const key of Object.keys(counts))equal(I.build_scope[key],counts[key],"Q exact final count "+key);
equal(FI.source82,FD.source82_after,"whole final82 maps");equal(FI.source82,MI.source82_before,"M source82 actual before");equal(FI.source82,OI.source82,"O source82 actual authority");
equal(FI.client14,MI.client14,"whole final14 clients");
need(Object.keys(FI.source82).length===82&&Object.keys(FI.client14).length===14,"whole declared82/14 domains");
equal(FI.source_runtime,FD.after_runtime,"final aggregate D");equal(FI.source_runtime,FR.after_runtime,"final aggregate READY");equal(I.build_scope.runtime,FI.source_runtime,"Q actual aggregate");
equal(MI.manifest_runtime,manifest.runtime,"whole final manifest runtime");
equal(OI.manifest_runtime,manifest.runtime,"O full manifest runtime");
equal(Object.keys(MI.source82_after).sort(),Object.keys(FI.source82).sort(),"observing82 same paths");
const changedPaths=Object.keys(FI.source82).filter(x=>!same(FI.source82[x],MI.source82_after[x])).sort();
equal(changedPaths,["tools/current_runtime/build.py"],"only exact observing builder changes");
const domain=deriveClosedRoundObjectDomain(C,FI.source82,manifest,need,equal);
const observingDomain=deriveClosedRoundObjectDomain(C,MI.source82_after,manifest,need,equal);
equal(domain,observingDomain,"complete domain transfers across builder-only descriptor change");
equal(domain,D.original_object_descriptor_domain.complete_derived_domain,"independently reproduced full Q domain");
equal(I.unchanged_original_objects,domain.unchanged_original_objects,"all original-object expectations in Q");
equal(domain.counts,{original_units:52,current_units:64,unchanged_original_objects:23,changed_original_units:29,new_units:12,without_original_object_equality:41,omitted_original_units:0},"actual exhaustive original-object partition");
equal(I.build_scope.original_whole_unit_objects,23,"Q derives23 original equal-object gates");
equal(I.build_scope.merged_client14_bytes,Object.values(FI.client14).reduce((n,x)=>n+x.bytes,0),"complete14 client bytes");
equal(I.build_scope.source_chain_order,oldI.build_scope.source_chain_order.concat(BI.stage_rows.map(x=>x.name)),"original six roots plus actual eight SOURCE roots");
const budget=I.budget;
const phases=[["retained",2040],["main-recovery",600],["source",600],["source-read",600],["client",600],["client-read",600],["adamw",600],["adamw-read",600],["fourteen",600],["fourteen-read",600],["conv",600],["conv-read",600],["source-batch",600],["source-batch-read",600],["cold-a",330],["cold-b",330]];
equal(phases.length,16,"16 actual phase slots");equal(phases.reduce((n,x)=>n+x[1],0),10500,"exact nominal phase cap sum");
for(const [name,value]of Object.entries({RUN_PHASE_SECONDS:10500,PHASE_COUNT:16,RUN_SECONDS:11524,READ_SECONDS:600,CONTROLLER_SECONDS:12424}))equal(assigned(raw.program,name),value,"actual phase constant "+name);
for(const [name,value]of Object.entries({phase_count:16,run_phase_cap_sum_seconds:10500,new_run_process_envelope_seconds:11524,independent_complete_reader_seconds:600,new_combined_parent_envelope_seconds:12424,inner_run_and_read_caps_sum_seconds:12124,controller_margin_seconds:300,builder_seconds_each:330,tool_seconds_each:120,explicit_supervisor_wait_seconds_per_phase_conservative:31,explicit_supervisor_wait_seconds_all_phases_conservative:496,remaining_run_validation_io_margin_after_explicit_waits_seconds:528,run_envelope_margin_seconds:1024,additional_final_SOURCE_batch_run_seconds:600,additional_final_SOURCE_batch_read_seconds:600}))
 equal(budget[name],value,"declared enforced core budget "+name);
equal(10500+16*31+528,11524,"worker cap arithmetic");equal(11524+600+300,12424,"controller arithmetic");
equal(budget.outer_shell_timeout_seconds,12514,"outer shell declared12514");equal(budget.outer_shell_kill_after_seconds,30,"outer kill grace declared30");
equal(budget.step_minutes,[10,10,1,5,211,5,5],"whole declared step allocations");equal(budget.total_step_minutes,247,"step sum247");equal(budget.job_minutes,249,"job249");
equal(budget.execution_step_margin_seconds,236,"step margin measured from controller");
const budgetSummary={phases:16,nominal_phase_caps_seconds:10500,worker_seconds:11524,independent_read_seconds:600,controller_seconds:12424,per_phase_conservative_wait_seconds:31,total_conservative_wait_seconds:496,unmeasured_validation_io_margin_seconds:528,outer_shell_seconds:12514,outer_kill_grace_seconds:30,execution_step_seconds:12660,step_margin_after_controller_seconds:236,step_margin_after_shell_and_grace_seconds:116,declared_step_minutes:[10,10,1,5,211,5,5],declared_sum_minutes:247,declared_job_minutes:249,job_spare_seconds:120,actual_time_or_capacity_fit_demonstrated:false};
equal(budgetSummary.execution_step_seconds-budgetSummary.outer_shell_seconds-budgetSummary.outer_kill_grace_seconds,116,"outer shell+grace fit in211 arithmetic only");
equal((249-247)*60,120,"declared job spare120");
need(budget.actual_runtime_pending===true&&budget.actual_duration_pending===true,"actual resource fit remains pending");
equal(QR.budget,budget,"READY whole budget exact");
const clauses=[
 ["Q.bootstrap","len(binding) == 8 and binding[0] == repository"],
 ["Q.bootstrap","and len(binding[2]) == 5 and len(binding[2][2]) == 15"],
 ["Q.bootstrap","old = binding[2][2]"],
 ["Q.bootstrap","chain = (*original_chain, M, binding)"],
 ["Q.final_source_authority","M.source_contract(*binding[:7])"],
 ["Q.final_source_authority",'M.lookup_census(FD, MI["final_census_paths"])'],
 ["Q.source_state",'M.read_source(*binding, output, output / "observing-source")'],
 ["Q.source_state",'derived = O.derive_domain(C, source82, manifest)'],
 ["Q.source_state",'helper_invoked_on_observing_root=False'],
 ["Q.source_state",'pure_authority_substituted=False'],
 ["Q.calculate",'expected_original_objects=len(original_names)'],
 ["Q.calculate",'expected_external_calls=counts["external_calls"]'],
 ["Q.calculate",'P.observed_terminal('],
 ["Q.run",'M.run_source(*binding, output, output / "observing-source")'],
 ["Q.run",'independently_read = M.read_source(*binding, output, output / "observing-source")'],
 ["Q.run",'require(P.same(admitted, independently_read)'],
 ["Q.run",'P.run_process(P.api(), custody, S, argv'],
 ["Q.run",'P.put_report(output / "FAILURE.json", failure)'],
 ["Q.run",'except BaseException as secondary:'],
 ["Q.read_complete",'raw == P.encode(result) and P.same(P.decode(raw), result)'],
 ["Q.compare_builds",'expected_original_objects'],
 ["Q.compare_builds",'== expected_external_calls'],
 ["Q.verify_cold",'all65 complete successful tool processes'],
 ["Q.verify_cold",'A.need(not err, "all original tool stderr remains empty")'],
 ["Q.verify_cold",'original = C["products"][name + ".o"]'],
 ["Q.verify_cold",'whole observed native image and unchanged image cap'],
 ["Q.verify_cold",'all current source external relocations equal actual physical ELF tables'],
 ["Q.verify_cold",'custody.read(directory / "link.request.bin") == packet'],
 ["Q.output_tree",'total <= 1 << 30'],
 ["Q.output_tree",'custody.read(path, limit=64 << 20)']
];
for(const [label,fragment]of clauses)contains(q[label.slice(2)],fragment,"whole unchanged "+label+" interface gate");
contains(m.bind,'return repository, old_M, old_binding, batch, batch_binding, O, I, custody.files[str(input_path)]',"actual M eight returned slots");
contains(m.bind,'sys.flags.no_site and sys.dont_write_bytecode',"actual M strict isolated flags");
contains(m.run_source,'input_fact, parent_output, output)',"actual M run10 positional API");
contains(m.read_source,'input_fact, parent_output, output)',"actual M read10 positional API");
contains(m.parent_source,'Q.source_state(*old[:13], parent_output, *old[13:])',"original Conv SOURCE read still actual");
contains(m.parent_source,'batch.read_source(batch_binding, parent_output,',"independent batch read in M");
contains(m.parent_source,'batch_read["independent_batch_report_recomputed"] is True',"saved run never substitutes independent batch read");
contains(m.parent_source,'batch.checked_read(batch_binding, parent_output,',"actual final checked reader");
contains(m.parent_source,'parent_output / "source-cascade", 7)',"actual final batch index7");
contains(m.run_source,'old_M.before_cold(Q, parent_output)',"M first-cold absence gate retained");
for(const name of ["read_source","calculate","parent_source"])need(!m[name].includes("before_cold("),"no illegal post-cold absence gate in M."+name);
need(q.run.indexOf("M.run_source(")<q.run.indexOf('(output / label).mkdir()'),"actual full M admission before first cold directory");
contains(m.read_source,'status="PASS_COMPLETE_STOPPED_FINAL_OBSERVING_SOURCE_READBACK"',"actual M status agrees with Q");
contains(m.read_source,'final_candidate=dict(',"M complete final candidate mapping");
contains(m.read_source,'external_call_sites=value["source_checks"]["external_calls"]',"M external count actual return");
contains(m.read_source,'summary=value["source_checks"]["summary"]',"M summary actual return");
contains(b.bind,'R.same(I["stage_rows"], list(STAGE_ROWS))',"strict Python list/tuple projection explicit");
contains(raw.batch,"@contextlib.contextmanager\ndef deadline(","real batch deadline contextmanager");
contains(b.read_source,"independent_batch_report_recomputed=True","actual independent batch reader true");
contains(b.run_source,"independent_batch_report_recomputed=False","actual saved batch run false");
need(assigned(raw.batch,"READ_STATUS")!==assigned(raw.batch,"SAVED_STATUS"),"distinct batch saved/read statuses");
contains(b.checked_read,'result = S.read_source(*stage_arguments(bound, scope, output, index))',"original final full reader call");
contains(b.checked_read,'set(report) == {"fact", "value"}',"complete report fact and value shape");
contains(p.same,"if type(a) is not type(b):","original equality retains exact Python types");
contains(p.same,"if isinstance(a, list):","original list equality stays typed");
contains(m.run_source,"P.put(output / REPORT, P.encode(value))","M first write remains original put");
contains(p.put,"check.read(path, identity(raw))","plain put uses default read limit");
contains(raw.utility,"def read(self, path, expected=None, limit=32 << 20):","original32MiB default read");
contains(p.put_report,"need(len(raw) <= REPORT_LIMIT","report pre-write cap");
contains(raw.utility,"REPORT_LIMIT = 64 << 20","original64MiB report cap");
contains(p.put_report,"check.read(path, identity(raw), REPORT_LIMIT)","report explicit writeback cap");
for(const r of [D.qualification,QR.qualification])need(Object.values(r).every(v=>v===false),"no execution or qualification in sealed metadata");
equal(D.capacity.materializer_plain_put_effective_writeback_bytes,32<<20,"D preserves effective M32MiB");
equal(D.capacity.Q_put_report_bytes,64<<20,"D preserves Q64MiB");
need(D.capacity.actual_encoded_report_bytes===null&&D.capacity.capacity_fit_demonstrated===false&&D.capacity.margin_sufficiency_demonstrated===false,"actual report/time capacity unresolved");
return {
 schema:"heptatorch.main64-final-q.limited-independent-binding-peer.v1",
 status:"PASS_LIMITED_STATIC_Q_BINDING_AND_ADJACENT_INTERFACE",
 verdict:"No definite blocker found within the fixed small-code and descriptor scope.",
 reviewed_program:pins.program,reviewed_input:pins.input,reviewed_derivation:pins.derivation,ready_anchor:pins.ready,
 independence:{actual_Q_binding_author:false,adjacent_M_author:true,final_original_object_input_binding_author:true,prior_Q_unbound_interface_reviewer:true,source_semantics_or_all_ancestor_independence_claimed:false},
 scope:{whole_selected_files:identities.length,whole_selected_bytes:identities.reduce((n,x)=>n+x.bytes,0),whole_selected_identities:identities,all849_runtime_bodies_read:false,ancestor_entries_replayed:false,physical_source_or_object_admission:false,CPython_or_native_executed:false,Actions_or_artifacts_accessed:false,refs_written:false},
 checks,
 program_derivation:{exact_whole_forward:true,exact_whole_inverse:true,complete_literal_edits:10,nine_actual_roles:roles,whole17_functions: functions},
 input_derivation:{exact_serialized_forward:true,exact_serialized_inverse:true,preserved_fields:preserved,changed_fields:changed,added_fields:added,whole_old_retained68_equal:true,whole14_limits_and_both_tools_equal:true},
 runtime_descriptor_union:{...census,source_counts:{old_observing:422,materializer:845,batch:818,final_SOURCE:813},exact_complete_union:true,body_read_qualification:false},
 final_SOURCE:{profile,counts,source82_count:82,client14_count:14,client14_bytes:Object.values(FI.client14).reduce((n,x)=>n+x.bytes,0),runtime:FI.source_runtime,manifest:pins.manifest,source_and_observing_changed_paths:changedPaths,domain_descriptor_counts:domain.counts,unchanged_original_object_names:Object.keys(domain.unchanged_original_objects).sort(),complete_original52_retained:true,physical_domain_admission_not_performed:true},
 interface:{M_binding_slots:8,M_run_read_positional_arguments:10,original_M_slots:5,original_Q_slots:15,Q_chain_slots:8,batch_binding_slots:5,batch_read_arguments:3,final_stage_index:7,independent_batch_read_required:true,saved_batch_run_is_not_read:true,typed_list_stage_rows_explicit:true,M_cold_absence_only_run:true,Q_M_admission_before_first_cold:true,independent_M_read_after_two_colds_legal_by_code:true,dynamic_original_object_count:23,physical_relocation_expectation:24218,all65_tool_stops_and_all68_product_reads_unchanged:true,primary_failure_preserved:true},
 budget:budgetSummary,
 capacity:{M_plain_put_effective_writeback_bytes:32<<20,Q_report_bytes:64<<20,output_tree_per_file_bytes:64<<20,output_tree_total_bytes:1<<30,output_tree_excludes_root_REPORT_and_FAILURE:true,actual_encoded_lengths:null,actual_fit_demonstrated:false,console_emitter_and_final_outer_YAML_not_reaudited:true},
 boundaries:[
  "This peer audits actual Q binding independently; the reviewer authored adjacent M and the final O input, and does not rebrand those components as independently authored here.",
  "All 19 listed small whole files and JSON authorities are verified. The 849-file runtime is a complete descriptor union, not 849 physical-body reads.",
  "The full original 52-object domain is rederived from sealed C/source82/manifest descriptors. Neither compiled object bytes nor physical O admission were read.",
  "The 211/249-minute allocation is the exact declared budget arithmetic. No final outer YAML, actual phase duration, 528-second I/O adequacy, or 32/64MiB report fit is asserted.",
  "No Python, SOURCE ancestor entry, compiler, linker, native image, numerical population, Actions log, artifact, or ref operation is performed."
 ]
};
}
