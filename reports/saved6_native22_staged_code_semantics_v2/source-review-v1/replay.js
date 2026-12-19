async function replaySaved6ExactStagedCodeReady(ready,readBlobRawString,U){
"use strict";
const checks=[],need=(v,label)=>{checks.push({check:label,passed:!!v});if(!v)throw Error("Saved6 staged-code ready: "+label);};
function canonical(v){if(v===null)return"null";if(typeof v==="bigint")return v.toString();if(typeof v==="number"){if(!Number.isFinite(v))throw Error("finite canonical number");return JSON.stringify(v);}if(typeof v==="string"||typeof v==="boolean")return JSON.stringify(v);if(Array.isArray(v))return"["+v.map(canonical).join(",")+"]";if(!v||typeof v!=="object")throw Error("defined canonical value");return"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";}
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),cache=new Map(),received=new Map();
async function get(pin,label){
 need(pin&&/^[0-9a-f]{40}$/.test(pin.blob)&&Number.isSafeInteger(pin.bytes)&&/^[0-9a-f]{64}$/.test(pin.sha256),"whole fixed input "+label);
 if(cache.has(pin.blob)){const raw=cache.get(pin.blob);need(equal(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"consistent whole repeated pin "+label);return raw;}
 const raw=await readBlobRawString(pin.blob);
 need(typeof raw==="string"&&equal(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"complete remote readback "+label);
 cache.set(pin.blob,raw);received.set(pin.blob,{blob:pin.blob,bytes:pin.bytes,sha256:pin.sha256});return raw;
}
need(ready.schema==="heptatorch.saved622.exact-staged-code.ready.v1"&&ready.namespace==="tools/host_receivers/saved6_native22_staged_code_semantics_v2","exact isolated preparation schema");
need(ready.full_semantic_receiver_invoked===false&&ready.qualification==="HOLD_PENDING_SEPARATELY_AUTHORIZED_COMPLETE_ORIGINAL_RECEPTION","narrow source-only scope");
const inputMap=JSON.parse(await get(ready.fixed_review_inputs,"complete fixed input map"));
need(inputMap.schema==="heptatorch.saved622.exact-staged-code.fixed-review-inputs.v1","exact fixed source input schema");
const input={complete_sources:{}};
for(const [name,p]of Object.entries(inputMap.complete_sources))input.complete_sources[name]=await get(p,name);
const m=JSON.parse(await get(inputMap.complete_original_diagnostic.manifest,"entire diagnostic manifest"));
need(m.schema==="heptatorch.complete-UTF8-result-parts.v1"&&m.part_count===2&&m.parts.length===2&&equal(m.whole,inputMap.complete_original_diagnostic.whole)&&m.concatenation==="ordered exact UTF-8 bytes, no inserted separators"&&m.original_report_content_changed===false,"complete immutable original diagnostic parts");
let raw="",offset=0;
for(let i=0;i<m.parts.length;i++){const p=m.parts[i];need(p.index===i&&p.byte_offset===offset&&p.bytes<=900000&&p.encoding==="UTF-8","contiguous complete original diagnostic part");raw+=await get(p,"diagnostic part "+i);offset+=p.bytes;}
need(offset===m.whole.bytes&&equal(U.identity(raw),m.whole),"whole original diagnostic exact reassembly");
input.complete_diagnostic_raw=raw;
input.complete_first_failure_raw=await get(inputMap.original_first_failure,"complete original first failure");
const originalReady=JSON.parse(await get(inputMap.original_preparation_ready,"entire original v1 preparation ready"));
need(originalReady.namespace===inputMap.original_namespace&&originalReady.expected_original_inputs===4861,"unchanged original v1 scope");
const oldDiagnosis=JSON.parse(await get(inputMap.original_root_replayed_diagnosis_ready,"entire original diagnosis ready"));
need(equal(oldDiagnosis.complete_diagnostic.whole,m.whole)&&oldDiagnosis.original_semantic_checker_modified===false&&oldDiagnosis.original_semantic_checker_rerun===false,"original diagnosis and failed attempt remain immutable");
const program=await get(inputMap.reviewer,"complete current reviewer");
const result=new Function(program)()(input,U),resultRaw=canonical(result)+"\n";
need(result.status==="PASS_SOURCE_AND_NARROW_ACTUAL_CODE_METADATA_COMPARISON"&&result.check_count===354&&result.complete_negative_controls.length===30,"exact354 narrow checks and30 refusals");
const expected=await get(ready.complete_review_result,"entire author review result");
need(resultRaw===expected,"whole narrow result byte-identical");
const roles={"semantic-reader.js":"current_semantic","prepare.js":"current_prepare","fixed-inputs.json":"current_manifest"};
need(ready.production_files.length===4&&new Set(ready.production_files.map(x=>x.path)).size===4,"exact four isolated production paths");
for(const row of ready.production_files){
 need(row.path.startsWith(ready.namespace+"/"),"isolated production path");
 const leaf=row.path.slice(ready.namespace.length+1),body=await get(row,"complete output "+leaf);
 if(Object.hasOwn(roles,leaf))need(body===input.complete_sources[roles[leaf]],"entire reconstructed source output "+leaf);
 else need(leaf==="README.md","only independent documentation output");
}
return{
 schema:"heptatorch.saved622.exact-staged-code.fresh-replay.v1",
 status:"PASS_COMPLETE_SOURCE_AND_NARROW_METADATA_REPLAY",
 source_checks:result.check_count,metadata_controls:result.complete_negative_controls.length,
 replay_checks:checks.length,checks,
 complete_review_identity:U.identity(resultRaw),
 complete_input_readbacks:[...received.values()].sort((a,b)=>a.blob.localeCompare(b.blob)),
 complete_production_files:ready.production_files,
 actual_code_metadata_population:result.complete_actual_metadata_population,
 first_actual_semantic_failure_preserved:true,
 full_semantic_receiver_invoked:false,prepare_invoked:false,ZIP_decoded:false,Owner_bytes_decoded:false,
 archived_code_executed:false,Python_executed:false,VM_executed:false,native_executed:false,Torch_executed:false,refs_written:false,
 qualification:"HOLD_PENDING_SEPARATELY_AUTHORIZED_COMPLETE_ORIGINAL_RECEPTION"
};
}
return replaySaved6ExactStagedCodeReady;
