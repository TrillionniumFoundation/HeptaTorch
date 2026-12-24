(async function reviewReachableNative(readWholePinnedBlob, identityUTF8) {
"use strict";
const DP={"path":"continuation/public_backward_inputs_v1/reachable-blocks-v1/native-workflow-v1/complete-derivation.json","blob_sha":"a2505da10c3c12643ec59a040f71a92d2762ae75","bytes":389644,"sha256":"05f70136bc003a6af91b4cac2f14049cf6abd2a96751fb9e8bc08896312f7207"}, checks=[], facts=[], cache=new Map();
function sort(v){if(Array.isArray(v))return v.map(sort);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,sort(v[k])]));return v;}
const same=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
function fact(p,raw){need(typeof raw==="string"&&same(identityUTF8(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole "+p.path);facts.push(p);cache.set(p.blob_sha,raw);return raw;}
async function get(p){return fact(p,cache.has(p.blob_sha)?cache.get(p.blob_sha):await readWholePinnedBlob(p));}
function registry(rows){const m=new Map();for(const p of rows){need(p&&same(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"])&&Number.isInteger(p.bytes)&&p.bytes>=0,"typed dependency "+p.path);if(m.has(p.path))need(same(m.get(p.path),p),"same dependency "+p.path);m.set(p.path,p);}return [...m.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);}
function patch(before,edits,label){let v=before;for(const [i,e] of edits.entries()){need(Number.isInteger(e.count)&&e.count>0&&typeof e.old==="string"&&e.old&&typeof e.new==="string"&&e.new&&e.old!==e.new&&v.split(e.old).length-1===e.count,"literal forward "+label+" "+i);v=v.split(e.old).join(e.new);}return v;}
function inverse(after,edits,label){let v=after;for(const [i,e] of [...edits].reverse().entries()){need(v.split(e.new).length-1===e.count,"literal reverse "+label+" "+i);v=v.split(e.new).join(e.old);}return v;}
function section(raw,name){const re=new RegExp("^def "+name+"\\(","m"),m=re.exec(raw);if(!m)throw Error("missing function "+name);const start=m.index,tail=raw.slice(start+1),n=/^(?:def |class |if __name__)/m.exec(tail);return raw.slice(start,n?start+1+n.index:raw.length);}
const D=JSON.parse(await get(DP)), bodies={}, JSONS={};
for(const r of D.program_routes){const b=await get(r.before),a=await get(r.after);need(patch(b,r.edits,r.role)===a,"complete program forward "+r.role);need(inverse(a,r.edits,r.role)===b,"complete program inverse "+r.role);bodies[r.role]={before:b,after:a,route:r};}
need(D.program_routes.length===7&&same(D.program_routes.map(r=>r.role),["worker","phase","Q","runner","syntax","emit","workflow"]),"seven complete program routes");
for(const r of D.json_routes){const b=JSON.parse(await get(r.before)),a=JSON.parse(await get(r.after)),v=JSON.parse(JSON.stringify(b));need(new Set(r.changes.map(c=>c.key)).size===r.changes.length,"distinct JSON changed keys "+r.role);for(const c of r.changes){need(same(v[c.key],c.before),"JSON original field "+r.role+" "+c.key);v[c.key]=c.after;}need(same(v,a),"complete JSON forward "+r.role);for(const c of [...r.changes].reverse()){need(same(v[c.key],c.after),"JSON final field "+r.role+" "+c.key);v[c.key]=c.before;}need(same(v,b),"complete JSON inverse "+r.role);JSONS[r.role]={before:b,after:a,route:r};}
const I=JSON.parse(await get(D.core_input)),OI=JSON.parse(await get(D.old_core_input)),A=await get(D.core_program),OA=await get(D.old_core_program),C=await get(D.core_controls),NI=JSONS.native_input.after,J=JSONS.cold_input.after,W=JSONS.workflow_input.after,OW=JSONS.workflow_input.before;
need(I.file_count===151&&I.python_count===80&&I.complete_file_bytes===8154977,"exact new151/80/8154977");
need(OI.file_count===147&&OI.python_count===80&&OI.complete_file_bytes===7614123,"exact old147/80/7614123");
need(OI.fixed_dependencies.reduce((n,p)=>n+p.bytes,0)===7614123,"old complete byte sum differs from erroneous7614108");
need(same(I.expected_runtime,D.runtime)&&same(I.runtime_counts,{functions:4230,blocks:43413,instructions:199405})&&I.external_source_calls===22396,"repaired standalone53 identity and complete counts");
need(same(I.expected_client14,OI.expected_client14)&&Object.keys(I.expected_client14).length===14&&I.expected_client14["heptatorch/_tensor.py"].blob_sha==="9bf8c8b49c9621e6855e2de42f6259f15ef261e7","complete unchanged ordered9bf client14");
need(section(A,"bind_input")===section(OA,"bind_input"),"original producer bind_input and absolute third-slot input identity unchanged");
const names=[...bodies.worker.before.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)].map(m=>m[1]);
for(const n of names)need(section(bodies.worker.before,n)===section(bodies.worker.after,n),"entire native worker function unchanged "+n);
for(const n of [...bodies.runner.before.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)].map(m=>m[1]))if(n!=="bootstrap")need(section(bodies.runner.before,n)===section(bodies.runner.after,n),"entire native parent function unchanged "+n);
for(const role of ["syntax","emit"])need(bodies[role].route.edits.length===1,"only namespace changed "+role);
need(bodies.phase.before.includes('len(client["complete_predecessor_order_counterexamples"]) == 12')&&bodies.phase.after.includes('len(client["complete_predecessor_order_counterexamples"]) == 2'),"precise old2 counterexample gate corrected");
need(bodies.phase.after.includes('len(client["complete_ordered_target12"]) == 12'),"independent twelve ordered observations retained");
need(bodies.runner.before.includes('I["complete_file_bytes"] == 7614108')&&bodies.runner.after.includes('I["complete_file_bytes"] == 8154977'),"concrete actual bootstrap bytes corrected for new complete input");

need(same(NI.dependencies.core,D.core_program)&&same(NI.dependencies.core_input,D.core_input)&&same(NI.programs.native,W.native_program),"exact native producer and program pin propagation");
const expectedJ=registry([...I.fixed_dependencies,D.core_input,...Object.values(J.programs)]);
need(same(J.files,expectedJ)&&J.file_count===156&&J.python_count===84&&J.full_file_bytes===8321717,"whole156 cold closure exact source and programs");
need(same(J.source_input,D.core_input)&&same(J.programs.apply,D.core_program)&&same(J.runtime_counts,I.runtime_counts),"cold source producer contract");
need(J.units_each===53&&J.processes_each===54&&J.products_each===57&&J.unchanged_object_count===46&&J.external_source_call_sites===22396,"complete53 units54 processes57 products46 old objects22396 calls");
const expectedW=registry([...OW.files,...J.files,JSONS.cold_input.route.after,...Object.values(W.programs),W.core_input,W.native_program,W.native_input]);
need(same(W.files,expectedW)&&W.file_count===216&&W.python_count===127&&W.full_file_bytes===11976438,"whole216 workflow closure and preserved200 original files");
need(W.files.filter(p=>p.path.endsWith(".py")).length===127&&W.files.reduce((n,p)=>n+p.bytes,0)===11976438,"complete workflow count and byte census");
for(const p of OW.files)need(W.files.some(q=>same(p,q)),"unchanged original dependency "+p.path);
need(same(W.core_input,D.core_input)&&same(W.core_program,D.core_program)&&same(W.cold_input,JSONS.cold_input.route.after)&&same(W.native_input,JSONS.native_input.route.after),"all current caller input pins");
need(W.source_gate.core_registry_files===151&&W.source_gate.core_registry_python===80&&W.source_gate.core_registry_bytes===8154977&&W.source_gate.complete_core_physical_fact_domain===406,"exact151+1+84+170 fact domain");
need(same(W.source_gate.runtime,I.expected_runtime)&&same(W.source_gate.runtime_counts,I.runtime_counts)&&same(W.source_gate.complete_final_client14,I.expected_client14),"entire native source/runtime/client gate");
for(const k of ["reference_families","numeric_population","phase_order","phase_deadlines_seconds","deadlines_seconds","budgets","console","execution","retained_files","retained_commit","retained_tree","recovery_input","recovery_programs","recovery_program_files","public_context_fields","standalone_read_contract","native_images"])need(same(W[k],OW[k]),"unchanged complete workflow field "+k);
need(W.console.role_count===357&&W.console.roles.length===357&&W.console.one_shared_budget_bytes===2097152,"all357 console roles one2MiB budget");
need(W.reference_families.inputs.case_count===35&&W.reference_families.inputs.backward_attempts===48&&W.reference_families.none.case_count===28&&W.reference_families.none.backward_attempts===46,"complete fixed35/48 and28/46 reference plans");
need(J.builder_seconds===330&&J.tool_seconds===120&&J.complete_report_bytes===(64<<20)&&J.process_receipt_bytes===(4<<20)&&J.output_tree_bytes===1073741824,"all original compiler/report limits");
need(same(D.checkout,[...W.files.map(p=>p.path),JSONS.workflow_input.route.after.path,bodies.workflow.route.after.path].sort())&&D.checkout.length===218,"complete218 current checkout");
need(D.retained.length===68&&same(D.retained,W.retained_files),"complete68 retained original files");
const wf=bodies.workflow.after,marker="          sparse-checkout: |\n",start=wf.indexOf(marker)+marker.length,end=wf.indexOf("      - name: Check out fixed versioned",start);
need(wf.slice(start,end)===D.checkout.map(p=>"            /"+p+"\n").join(""),"workflow exact full current checkout body");
need(wf.includes("    runs-on: ubuntu-24.04\n")&&wf.includes("    timeout-minutes: 360\n")&&wf.includes("        timeout-minutes: 350\n")&&wf.includes("permissions:\n  contents: read\n"),"original x86 job and total envelope permissions");
need(wf.split(JSONS.workflow_input.route.after.sha256).length-1===3&&wf.includes(W.programs.syntax_preflight.sha256),"three CLI full input bindings and preflight identity");
const parts=JSON.parse(await get(D.original_wheel_parts)),partRaw=[];
for(const p of parts.parts)partRaw.push(await get(p));
fact(parts.logical_original,partRaw.join(""));
for(let n=0;n<W.files.length;n+=4){const pins=W.files.slice(n,n+4),out=await Promise.allSettled(pins.map(p=>cache.has(p.blob_sha)?cache.get(p.blob_sha):readWholePinnedBlob(p)));for(let i=0;i<pins.length;i++){need(out[i].status==="fulfilled","completed declared dependency "+pins[i].path);fact(pins[i],out[i].value);}}
const actual=await get(D.actual_bootstrap_failure.stderr);
need(actual.includes("entire exact ordered147/80 core closure and whole input")&&actual.includes("line 136"),"original actual failure retained without reclassification");
await get(D.counterexample_contract.peer);await get(D.peer);
need(Object.values(D.qualifications).every(v=>v===false),"no execution or numeric qualification transferred");
return {schema:"heptatorch.backward-inputs.reachable-native.hosted-review.v1",status:"PASS_COMPLETE_HOSTED_DERIVATION_ONLY",assertions:checks.length,complete_checks:checks,whole_inputs:facts,whole_versions:facts.length,whole_bytes:facts.reduce((n,p)=>n+p.bytes,0),runtime:D.runtime,counts:D.counts,closure:D.closure,checkout:D.checkout.length,retained:D.retained.length,original_native_functions_preserved:names.length,actual_CPython:false,actual_Torch:false,actual_HIA_compilation:false,actual_HIA_execution:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
})