(async function reviewOrderedReachability(readWholePinnedBlob,identityUTF8){
"use strict";
const DP={"path":"continuation/public_backward_inputs_v1/reachable-blocks-v1/ordered-targets-v1/complete-derivation.json","blob_sha":"d18dba89898c37eb2d6dfe6a0f802918d009e340","bytes":124008,"sha256":"1e77fb8adc3f5610dfcd7ff4ecb0e0c8a5ff4e93ae28ddab1038b00330aea0e4"},checks=[],facts=[];
function sort(v){if(Array.isArray(v))return v.map(sort);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,sort(v[k])]));return v;}
const same=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
function fact(p,raw){need(typeof raw==="string"&&same(identityUTF8(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole "+p.path);facts.push(p);return raw;}
async function get(p){return fact(p,await readWholePinnedBlob(p));}
const D=JSON.parse(await get(DP));
for(const r of D.program_routes){const b=await get(r.before),a=await get(r.after);let v=b;for(const [i,e] of r.edits.entries()){need(Number.isInteger(e.count)&&e.count>0&&e.old&&e.new&&e.old!==e.new&&v.split(e.old).length-1===e.count,"forward "+r.after.path+" "+i);v=v.split(e.old).join(e.new);}need(v===a,"whole program forward "+r.after.path);for(const [i,e] of [...r.edits].reverse().entries()){need(v.split(e.new).length-1===e.count,"inverse "+r.after.path+" "+i);v=v.split(e.new).join(e.old);}need(v===b,"whole program inverse "+r.after.path);}
const before=JSON.parse(await get(D.input_route.before)),after=JSON.parse(await get(D.input_route.after));
let v=JSON.parse(JSON.stringify(before));
for(const r of D.input_route.fields){need((r.key in v)===r.before_present&&(!r.before_present||same(v[r.key],r.before)),"input before "+r.key);if(r.after_present)v[r.key]=r.after;else delete v[r.key];}need(same(v,after),"entire input forward");
for(const r of [...D.input_route.fields].reverse()){need((r.key in v)===r.after_present&&(!r.after_present||same(v[r.key],r.after)),"input after "+r.key);if(r.before_present)v[r.key]=r.before;else delete v[r.key];}need(same(v,before),"entire input inverse");
const BI=JSON.parse(await get(D.base_source_input)),changes=new Set(["programs","client_delta","final_tensor","expected_client14","fixed_dependencies","file_count","python_count","complete_file_bytes"]);
need(same(Object.keys(after).sort(),[...Object.keys(BI),"predecessor_controls","predecessor_tensor"].sort()),"exact ordered extra keys");
for(const k of Object.keys(BI))if(!changes.has(k))need(same(BI[k],after[k]),"unchanged baseline field "+k);
need(same(after.predecessor_controls,BI.programs.controls)&&same(after.predecessor_tensor,BI.final_tensor),"exact predecessor controls and e810");
need(same(before.expected_client14,after.expected_client14)&&same(after.expected_client14,D.preserved_client14),"entire ordered9bf14 retained");
need(after.file_count===151&&after.python_count===80&&after.complete_file_bytes===8154977,"151 complete inputs 80 Python");
need(after.fixed_dependencies.length===151&&new Set(after.fixed_dependencies.map(p=>p.path)).size===151,"all distinct source paths");
need(same(after.fixed_dependencies.map(p=>p.path),after.fixed_dependencies.map(p=>p.path).sort()),"declared source order");
for(let n=0;n<151;n+=4){const pins=after.fixed_dependencies.slice(n,n+4),r=await Promise.allSettled(pins.map(p=>readWholePinnedBlob(p)));for(let i=0;i<pins.length;i++){need(r[i].status==="fulfilled","completed "+pins[i].path);fact(pins[i],r[i].value);}}
need(after.fixed_dependencies.reduce((s,p)=>s+p.bytes,0)===8154977&&after.fixed_dependencies.filter(p=>p.path.endsWith(".py")).length===80,"whole population and byte sums");
need(same(after.runtime_counts,{functions:4230,blocks:43413,instructions:199405})&&after.external_source_calls===22396,"exact repaired runtime counts and original calls");
return {schema:"heptatorch.public-backward-inputs.ordered-reachability-hosted-review.v1",status:"PASS_COMPLETE_HOSTED_SOURCE_DERIVATION_ONLY",assertions:checks.length,complete_checks:checks,whole_inputs:facts,whole_versions:facts.length,whole_bytes:facts.reduce((s,p)=>s+p.bytes,0),preserved_populations:D.preserved_populations,actual_CPython:false,actual_HIA_compilation:false,actual_HIA_execution:false,actual_Torch:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
})