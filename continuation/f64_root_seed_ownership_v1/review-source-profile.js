(async function reviewProducer(readWholePinnedBlob,identityUTF8){
"use strict";
const DP={"path":"continuation/f64_root_seed_ownership_v1/complete-production-derivation.json","blob_sha":"c3581d1cd65c6574f26986e1f87c466a52f5a00f","bytes":291586,"sha256":"0fc4ec1183582c571e13b7eda026eb54923dafd34ba32252713170298a3164c7"}; const checks=[],facts=[],cache=new Map(),seen=new Set();
function need(x,m){if(!x)throw Error(m);checks.push(m);}
function same(a,b){if(typeof a!==typeof b||a===null||b===null)return a===b;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>same(v,b[i]));if(typeof a!=="object")return a===b;const k=Object.keys(a).sort();return same(k,Object.keys(b).sort())&&k.every(n=>same(a[n],b[n]));}
const ident=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
async function whole(p){need(p&&typeof p.path==="string"&&p.bytes<=1048576&&Number.isInteger(p.bytes),"bounded full pin "+p.path);let raw=cache.get(p.blob_sha);if(raw===undefined){raw=await readWholePinnedBlob(p);need(typeof raw==="string","full UTF8 "+p.path);cache.set(p.blob_sha,raw);}need(same(identityUTF8(raw),ident(p)),"all three full identities "+p.path);const k=p.path+"@"+p.blob_sha;if(!seen.has(k)){facts.push(p);seen.add(k);}return raw;}
function replay(raw,edits){for(const e of edits){need(Number.isInteger(e.count)&&e.count>0&&e.before!==e.after&&raw.split(e.before).length-1===e.count,"declared literal count");const old=raw;raw=raw.split(e.before).join(e.after);need(raw.split(e.after).length-1===e.count&&raw.split(e.after).join(e.before)===old,"complete literal inverse");}return raw;}
function pydefs(raw){const out={};for(const m of raw.matchAll(/^def (\w+)\(/gm)){const tail=raw.slice(m.index+1),n=/^(?:def |class |if __name__|[A-Z][A-Z0-9_]*\s*(?:=|:))/m.exec(tail);out[m[1]]=raw.slice(m.index,n?m.index+1+n.index:raw.length);}return out;}
const D=JSON.parse(await whole(DP)),p0=await whole(D.program_route.before),p1=await whole(D.program_route.after),oldI=JSON.parse(await whole(D.input_route.before)),I=JSON.parse(await whole(D.input_route.after)),O=JSON.parse(await whole(D.base_profile_input));
need(D.program_route.edits.length===9&&replay(p0,D.program_route.edits)===p1,"nine complete producer edits");
need(replay(p1,D.program_route.edits.slice().reverse().map(e=>({before:e.after,after:e.before,count:e.count})))===p0,"whole producer inverse");
need(same(I,D.input_route.complete_after)&&same(oldI,D.input_route.complete_before),"full input preimage and successor");
const a=pydefs(p0),b=pydefs(p1);need(same(Object.keys(a),Object.keys(b)),"same producer definition set");
for(const name of D.program_route.protected_definitions)need(a[name]===b[name],"unchanged full producer function "+name);
need(D.program_route.protected_definitions.length===43&&same(Object.keys(a).filter(n=>a[n]!==b[n]).sort(),D.program_route.changed_definitions.slice().sort()),"only three producer functions changed");
const bodies={};for(const p of I.files)bodies[p.path]=await whole(p);
need(I.file_count===69&&I.python_count===26&&I.full_file_bytes===19814868&&I.files.length===69&&I.files.filter(p=>p.path.endsWith(".py")).length===26&&I.files.reduce((s,p)=>s+p.bytes,0)===19814868,"exact69files26Python19814868bytes");
need(new Set(I.files.map(p=>p.path)).size===69&&same(I.files.map(p=>p.path),I.files.map(p=>p.path).slice().sort()),"unique sorted complete runtime");
for(const p of [...Object.values(I.fixed),...Object.values(I.client_carriers),...I.source_overlays.map(r=>r.carrier),...I.aggregate_parts.parts.map(r=>r.pin),...Object.values(I.recovery_programs)])need(bodies[p.path]!==undefined&&same(identityUTF8(bodies[p.path]),ident(p)),"complete runtime role "+p.path);

const R=JSON.parse(await whole(D.source_binding)),C=JSON.parse(bodies[I.fixed.original_contract.path]),idx=JSON.parse(await whole(D.complete_source_index)),M=JSON.parse(await whole(R.manifest.after));
need(same(I.limits,O.limits)&&same(I.limits,C.limits)&&Object.keys(I.limits).length===14&&same(I.budgets,O.budgets),"all14 original limits and budgets unchanged");
need(same(I.after_runtime,R.candidate_runtime)&&same(I.after_counts,{functions:4230,blocks:43453,instructions:199761})&&I.external_calls===22463,"exact new source identity and counts");
const expected=JSON.parse(JSON.stringify(R.manifest.complete_before));expected.name+="-f64-root-seed-ownership-v1";Object.assign(expected.runtime,I.after_counts);expected.runtime.sha256=I.after_runtime.sha256;expected.units.find(r=>r.name==="scan3920v1_18").sha256=R.whole_unit.after.sha256;
need(same(M,expected)&&same(M,R.manifest.complete_after)&&M.units.length===53,"whole53 manifest corrected instructions199761");
const f=R.function_change,Q=R.complete_outofplace_preimage,L=Q.restored_leaf;
const u0=await whole(R.whole_unit.before),u1=await whole(R.whole_unit.after),uo=await whole(Q.unit);
for(const row of [f,L])need(await whole(row.before)===row.before_body&&await whole(row.after)===row.after_body,"complete function sources "+row.name);
need(f.name==="f64dag_buffer_unique_v1"&&replay(f.before_body,f.five_complete_source_literals)===f.after_body&&f.five_complete_source_literals.length===5,"exact five unique edits");
need(u0.split(f.before_body).length===2&&u0.replace(f.before_body,f.after_body)===u1&&u1.replace(f.after_body,f.before_body)===u0,"entire unit forward and inverse to775");
need(replay(L.before_body,[L.literal])===L.after_body&&uo.replace(L.before_body,L.after_body)===u0&&u0.replace(L.after_body,L.before_body)===uo,"entire historical2c unit inverse");
const updated=JSON.parse(JSON.stringify(O.source71));
for(const name of ["tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/manifest.json","tools/current_runtime/source/units/scan3920v1_18.hepta"]){const pin=name.endsWith("runtime.hepta")?I.after_runtime:name.endsWith("manifest.json")?ident(R.manifest.after):ident(R.whole_unit.after);updated[name]=Object.fromEntries(Object.keys(I.source71[name]).map(k=>[k,pin[k]]));}
need(same(updated,I.source71)&&same(R.source71_after,I.source71)&&Object.keys(I.source71).length===71,"only exact three complete source71 identities change");
need(same(I.client14,O.client14)&&Object.keys(I.client14).length===14,"unchanged entire final client14");
for(const [name,p]of Object.entries(I.client_carriers))need(same(identityUTF8(bodies[p.path]),I.client14[name]),"whole client "+name);
const objects=JSON.parse(JSON.stringify(O.unchanged_objects));delete objects["scan3920v1_18.o"];
need(same(objects,I.unchanged_objects)&&same(objects,R.original_objects.after)&&Object.keys(objects).length===44,"44 original objects remain exact");
need(same(idx.source71,I.source71)&&same(idx.client14,I.client14)&&same(idx.producer,D.program_route.after)&&same(idx.input,D.input_route.after)&&same(idx.manifest,R.manifest.after),"whole materialization index");
const pm=JSON.parse(await whole(D.physical_after_runtime_parts));let aggregate="",offset=0;
for(let k=0;k<pm.parts.length;k++){const r=pm.parts[k];need(r.ordinal===k&&r.byte_offset===offset&&r.pin.bytes<=700000,"ordered complete physical part "+k);aggregate+=await whole(r.pin);offset+=r.pin.bytes;}
need(pm.parts.length===21&&same(identityUTF8(aggregate),I.after_runtime)&&same(ident(pm.logical_after),I.after_runtime),"full21 physical parts equal273f");
const counts={functions:(aggregate.match(/^fn .+ entry\(/gm)||[]).length,blocks:(aggregate.match(/^block /gm)||[]).length,instructions:(aggregate.match(/^  (?:[A-Za-z_]\w*:\w+|_) = /gm)||[]).length};
need(same(counts,I.after_counts),"complete actual aggregate counts");
need(I.external_calls===22463&&O.external_calls===22463&&same(f.call_sites_before,f.call_sites_after)&&same(f.before_body.match(/\bcall\([^\n]+/g),f.after_body.match(/\bcall\([^\n]+/g)),"unchanged original22463 imported-call contract and complete unique call instructions");
need(aggregate.split(f.after_body).length===2&&aggregate.split(L.after_body).length===2,"both complete final functions occur exactly once");

function fieldDiff(a,b,path="$"){if(same(a,b))return [];if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return [{path,before:a,after:b}];let out=[];for(const k of [...new Set([...Object.keys(a),...Object.keys(b)])].sort()){const p=path+"."+k;if(!Object.prototype.hasOwnProperty.call(a,k))out.push({operation:"add",path:p,after:b[k]});else if(!Object.prototype.hasOwnProperty.call(b,k))out.push({operation:"remove",path:p,before:a[k]});else out.push(...fieldDiff(a[k],b[k],p));}return out;}
need(same(fieldDiff(oldI,I),D.input_route.complete_field_changes)&&D.input_route.complete_field_changes.length===47,"all47 input field changes explicit");
for(const row of R.complete_source_functions){const body=row.name===f.name?f.after_body:row.body;need(aggregate.split(body).length===2&&aggregate.indexOf(body)===row.candidate_offset,"complete semantic source "+row.name);}
for(const row of R.complete_lifetime_functions)need(aggregate.split(row.complete_body).length===2&&aggregate.indexOf(row.complete_body)===row.candidate_offset&&same(identityUTF8(row.complete_body),row.identity),"complete unchanged lifetime source "+row.name);
const typed=await whole(R.complete_typed_source_checks.checker),abis={};
for(const m of u1.matchAll(/^fn (\w+)\([^\n]+ (?:entry\([^\n]+\)|external\(\))$/gm))abis[m[1]]=m[0];
need(same(Function(typed)()([{name:f.name,body:f.after_body},{name:L.name,body:L.after_body}],abis),R.complete_typed_source_checks.rows),"complete two typed function checks");
for(const row of R.upstream_source.files)await whole(row.pin);
for(const pin of R.actual_failure.case14_images){const v=JSON.parse(await whole(pin));const d=fieldDiff(v.actual_comparable,v.expected_comparable).map(r=>({path:r.path,actual:r.before,expected:r.after}));need(same(d,[{path:"$.steps.0.gradients.x.version",actual:0,expected:1}]),"complete historical comparison "+pin.path);}
await whole(R.actual_failure.reference_case14);await whole(R.actual_failure.reference_case27);
need(R.actual_failure.reference_build_equals_frozen_source31a_proven===false&&R.historical_case27_failure.actual_case27_value_retained_before_comparison===false,"known actual provenance and unknown case27 field unchanged");
const peerPin={path:"continuation/f64_root_seed_ownership_v1/peer-complete-source-semantic-review.json",blob_sha:"7f68a75863fd9ea16ff37df5be2ef8da8d6c9f0f",bytes:66864,sha256:"513b0f80553c818710621c9711a2d513ee001afdb6b4e29f7d2eb2f69824fc45"};
await whole(peerPin);
need(Object.values(R.qualification).every(x=>x===false)&&Object.values(D.qualification).every(x=>x===false),"no execution qualification transferred");
need(D.protected_workload.original_cases===28&&D.protected_workload.original_backward_attempts===46&&D.protected_workload.original_before_refusals===2&&D.protected_workload.all_eight_owner_tables_zero_required===true&&D.protected_workload.whole_transport_and_stop_required===true,"unchanged mandatory28/46/before2/Owner/stop workload");
return {schema:"heptatorch.f64-root-seed-ownership.producer-review.v1",status:"PASS_COMPLETE_HOSTED_PRODUCER_AND_SOURCE_IDENTITY_REPLAY_ONLY",checks:checks.length,complete_checks:checks,complete_reads:facts,whole_versions:facts.length,whole_bytes:facts.reduce((s,p)=>s+p.bytes,0),program:D.program_route.after,input:D.input_route.after,source_binding:D.source_binding,source_peer:peerPin,after_runtime:I.after_runtime,counts:I.after_counts,source71:I.source71,client14:I.client14,unchanged_original_objects:44,external_calls:22463,limits:I.limits,budgets:I.budgets,protected_workload:D.protected_workload,scope:"Complete producer derivation, input and runtime closure, entire physical candidate aggregate and unit identity, exact typed/source bodies and retained actual failures. Published source peer and root source proof independently cover both whole historical aggregate inverses. This review does not re-execute the Python producer or native builder.",actual_CPython:false,actual_HIA:false,actual_Torch:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
})
