(async function reviewGCNativeAdmission(readWholePinnedBlob, identityUTF8) {
"use strict";
const checks=[],facts=[],cache=new Map();
const need=(x,s)=>{if(!x)throw Error(s);checks.push(s);};
const canonical=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canonical).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";
const same=(a,b)=>canonical(a)===canonical(b), key=p=>p.path+"@"+p.blob_sha, count=(a,b)=>a.split(b).length-1;
const sec=(raw,name)=>{const m=new RegExp("^def "+name+"\\(","m").exec(raw);if(!m)throw Error(name);const rest=raw.slice(m.index+m[0].length),end=/\n(?=def |class |if __name__)/.exec(rest);return raw.slice(m.index,end?m.index+m[0].length+end.index+1:raw.length);};
const chunks=function funcs(raw){const all=[...raw.matchAll(/^(?:(def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]|if __name__|[A-Z][A-Z0-9_]* = )/gm)];const out={};for(let i=0;i<all.length;i++){const m=all[i];if(!m[1])continue;out[m[2]]=raw.slice(m.index,i+1<all.length?all[i+1].index:raw.length);}return out;};
function register(p,raw) {
 need(typeof raw==="string","whole UTF8 "+p.path);
 const id=identityUTF8(raw);
 for(const n of ["blob_sha","bytes","sha256"])need(id[n]===p[n],"exact "+n+" "+p.path);
 cache.set(key(p),raw);facts.push({path:p.path,...id});return raw;
}
async function whole(p) {if(cache.has(key(p)))return cache.get(key(p));return register(p,await readWholePinnedBlob(p));}
const json=async p=>JSON.parse(await whole(p));
const Dpin={"path":"continuation/current_operator_inputs_union_v1/empty-page-saved-native-admission-v1/complete-derivation.json","blob_sha":"e3ff4acf99ee245e3b8fa0a4052a1ddb3372f616","bytes":445539,"sha256":"c08db03d6a1035db7e6943a79d1308beda338c092a5f77a5421b05e241cd5677"},D=await json(Dpin),raws={},inputs={},originalInputs={};
need(D.schema==="heptatorch.operator-inputs-empty-page-native.complete-derivation.v1","complete exact derivation schema");
need(D.program_routes.length===3&&D.json_routes.length===3,"exact three programs and three inputs");
need(Object.entries(D.qualification).filter(([k])=>k!=="GC_candidate_not_native_qualified").every(([,v])=>v===false),"no runtime or numerical qualification from hosted replay");
const expected={admission:[18,7],inputs:[8,17],dtype:[6,18]};
for(const r of D.program_routes) {
 const before=await whole(r.before),after=await whole(r.after);raws[r.role]={before,after};
 need(r.edits.length===expected[r.role][0],"all literal groups "+r.role);
 let v=before;
 for(const [i,e] of r.edits.entries()) {need(e.count===1&&e.old&&e.new!==e.old&&count(v,e.old)===1,"unique forward "+r.role+"/"+i);v=v.replace(e.old,e.new);}
 need(v===after,"whole forward "+r.role);
 for(const [i,e] of [...r.edits].reverse().entries()) {need(count(v,e.new)===1,"unique inverse "+r.role+"/"+i);v=v.replace(e.new,e.old);}
 need(v===before,"whole inverse "+r.role);
 const b=chunks(before),a=chunks(after),unchanged=Object.keys(b).filter(n=>a[n]===b[n]);
 need(unchanged.length===expected[r.role][1]&&same(unchanged,r.unchanged_complete_functions.map(x=>x.name)),"protected whole function census "+r.role);
 for(const row of r.unchanged_complete_functions)need(a[row.name]===b[row.name]&&same(identityUTF8(a[row.name]),{blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256}),"whole unchanged "+r.role+"/"+row.name);
 need(same(Object.keys(b).filter(n=>a[n]!==b[n]),r.changed_complete_functions),"only declared changed functions "+r.role);
 need(same(Object.keys(a).filter(n=>b[n]===undefined),r.added_complete_functions.map(x=>x.name)),"only declared added functions "+r.role);
}
for(const r of D.json_routes) {
 const b=await json(r.before),a=await json(r.after);originalInputs[r.role]=b;inputs[r.role]=a;
 need(same(Object.keys(b).sort(),Object.keys(a).sort()),"same complete top-level input keys "+r.role);
 const f=JSON.parse(JSON.stringify(b)),v=JSON.parse(JSON.stringify(a));
 for(const row of r.changes) {need(same(b[row.key],row.before)&&same(a[row.key],row.after),"complete JSON field "+r.role+"/"+row.key);f[row.key]=row.after;v[row.key]=row.before;}
 need(same(f,a)&&same(v,b),"whole JSON forward/inverse "+r.role);
}
const oldClosure=await json(D.original_shared_runtime),closure=await json(D.current_runtime);
const W=await json(D.fixed_production.workflow_input),J=await json(D.fixed_production.cold_input),PI=await json(D.fixed_production.input);
const Q=await whole(D.fixed_production.cold),P=await whole(D.fixed_production.program),F=await whole(D.fixed_production.parent);
const A=raws.admission.after;
for(const name of ["production_parent_context","source_state"]) {
 const r=D.child_context_source_routes[name],raw=await whole(r.pin);
 need(sec(raw,name==="production_parent_context"?"parent_public_context":"source_state")===r.before,"complete original child context function "+name);
 need(sec(A,r.after_function)===r.after,"complete successor child context function "+name);
}
const parent=sec(P,"parent_public_context").replace("def parent_public_context(repository, parent_scope, I, W, custody):","def production_parent_context_bound(repository, parent_scope, I, W, custody, parent_environment):").replace("value = os.environ.get(name)","value = parent_environment.get(name)");
need(parent===D.child_context_source_routes.production_parent_context.after,"P exact full function with explicit bound argument only");
const state=sec(Q,"source_state").replace("def source_state(A, custody, repository, I, repair, J):","def source_state_bound(A, custody, repository, I, repair, J, parent_environment):").replace("observed = S.source_parent_environment()","observed = dict(parent_environment)").replace('"actual same x86 job and unchanged original parent layout; no context substitution"','"whole recorded actual x86 parent context and unchanged original layout; child BASE3 remains separate"')+"\n\n";
need(state===D.child_context_source_routes.source_state.after,"Q exact full source state with explicit bound environment only");
for(const row of D.complete_delegated_functions)need(same(identityUTF8(sec(await whole(row.source),row.name)),{blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256}),"whole delegated original function "+row.name+"@"+row.source.blob_sha);

const has=(raw,items,label)=>{for(const x of items)need(raw.includes(x),label+" :: "+x);};
has(sec(A,"read_cold_bound"),["dict(os.environ) == BASE3","cold_module.read_complete.__code__",'dict(cold_module.read_complete.__globals__)','reader_globals["source_state"]','source_globals["production_modules"]'],"complete cold child adapter");
has(sec(A,"production_modules_bound"),["cold_module.production_modules(A, custody, root, J)","P.parent_public_context = lambda","production_parent_context_bound.__code__, P.__dict__"],"exact full producer then child context view");
need(!A.includes("os.environ.update(")&&!A.includes("os.environ.clear(")&&!A.includes("os.putenv("),"no environment modification");
has(sec(A,"read_original_parent"),["A.same(S.source_parent_environment(), environment)","cold = Q.read_complete(A, custody, root, J, I, scope / \"cold\", R, S)","source = F.read_source(A, custody, R, root, scope, W, I)",'parent_evidence["complete_reader_return_identity"], A.identity(A.encode(source))',"physical_relocations_each=22463, all45_original_objects_exact_each=True","complete86_source_outputs_whole_read=True, complete506_parent_outputs_whole_read=True"],"complete actual parent plus independent506 and86");
need(!sec(A,"read_production_retention").includes("A.put")&&sec(A,"read_production_retention").includes("copied_raw == production_raw"),"pure retained originals read");
for(const n of ["consume","consume_parent"])need(sec(A,n)===sec(raws.admission.before,n),"original explicit entry API "+n);
need(same(W.core_input,J.source_input)&&same(W.core_program,J.programs.apply)&&same(W.production_input,D.fixed_production.input)&&same(W.programs.production,D.fixed_production.program)&&same(W.cold_input,D.fixed_production.cold_input)&&same(W.programs.cold,D.fixed_production.cold)&&same(W.programs.runner,D.fixed_production.parent),"all exact new producer and parent pins");
need(J.units_each===53&&J.processes_each===54&&J.products_each===57&&J.cold_count===2&&J.external_source_call_sites===22463&&J.unchanged_object_count===45,"full53/108/114/45/22463 cold contract");
need(same(J.runtime_counts,{functions:4230,blocks:43453,instructions:199759})&&same(J.candidate_runtime,PI.after_runtime)&&same(J.runtime_counts,PI.after_counts)&&PI.after_runtime.blob_sha==="775ed658a4e089c07c87319302018fee264f2f42","exact775 runtime all counts");
need(J.builder_seconds===330&&J.tool_seconds===120&&J.cold_outer_seconds===2040&&J.production_run_seconds===600&&J.production_read_seconds===600&&J.complete_report_bytes===67108864&&J.output_tree_bytes===1073741824,"original deadlines and full output limits");
need(W.execution.job==="operator-inputs-union-cold"&&W.execution.current_checkout===".operator-inputs-union-cold-current"&&W.execution.retained_checkout===".operator-inputs-union-cold-retained"&&W.execution.scope_basename==="heptatorch-operator-inputs-union-cold","unchanged exact parent public job and layout");
const km=new Map(W.files.map(p=>[p.path,p]));
for(const p of [D.fixed_production.workflow_input,inputs.admission.programs.admission]){need(!km.has(p.path)||same(km.get(p.path),p),"one admission identity "+p.path);km.set(p.path,p);}
const kfiles=[...km.keys()].sort().map(k=>km.get(k));
need(same(inputs.admission.files,kfiles)&&inputs.admission.file_count===353&&inputs.admission.python_count===182&&inputs.admission.full_file_bytes===21933764,"whole353/182/21933764 admission closure");
const registry=new Map();
const current=D.program_routes.map(r=>r.after).concat(D.json_routes.map(r=>r.after));
for(const p of [...oldClosure.files,...kfiles,...current,D.None_provider.program,D.None_provider.input]){need(!registry.has(p.path)||same(registry.get(p.path),p),"one complete runtime identity "+p.path);registry.set(p.path,p);}
need(same(closure.files,[...registry.keys()].sort().map(k=>registry.get(k)))&&closure.file_count===554&&closure.python_count===278&&closure.bytes===46570364,"exact554 complete runtime union");
need(oldClosure.file_count===529&&oldClosure.files.every(p=>same(registry.get(p.path),p)),"all529 original runtime paths retained");
for(const [role,I] of Object.entries(inputs)) {
 const fixed=role==="dtype"?I.fixed:I.dependencies;
 for(const [name,p] of Object.entries(fixed))need(registry.has(p.path)&&same(registry.get(p.path),p),"complete dependency "+role+"/"+name);
 need(same(I.programs[role==="admission"?"admission":role==="inputs"?"native":"worker"],D.program_routes.find(r=>r.role===role).after),"complete program self pin "+role);
}
need(inputs.inputs.inputs_cases===35&&inputs.inputs.inputs_backward_attempts===48&&inputs.inputs.inputs_all_steps===57&&inputs.inputs.original_None_cases===28&&inputs.inputs.original_None_backward_attempts===46&&inputs.inputs.original_None_refusals===2,"unchanged35/57/48 and28/46 plus2");
for(const k of ["limits","flags","independent_phase_policy","actual_transport_census"])need(same(inputs.inputs[k],originalInputs.inputs[k]),"complete original native contract field "+k);
need(inputs.inputs.public_scope.all_source_outputs===506&&inputs.inputs.public_scope.experimental_source_outputs===86&&inputs.inputs.public_scope.source_call_sites===22463&&inputs.inputs.public_scope.original_source_call_sites===22398&&inputs.inputs.public_scope.future_unchanged_original_objects===45,"inputs exact dual domain counts");
for(const k of ["selected_ids","routes","counts"])need(same(inputs.dtype[k],originalInputs.dtype[k]),"whole original dtype "+k);
need(same(D.workloads.dtype,inputs.dtype.counts),"dtype workload description equals the entire unchanged original counts");
const NB=await json(D.None_provider.complete_source_binding),NI=await json(D.None_provider.input),newN=await whole(D.None_provider.program),oldN=await whole(NB.fixed_python_sources.old_worker);
function method(raw,name) {
 const m=new RegExp("^    def "+name+"\\(","m").exec(raw);if(!m)throw Error("method "+name);
 const rest=raw.slice(m.index+m[0].length),n=/\n(?=    def |    class |def |class |if __name__)/.exec(rest);
 return raw.slice(m.index,n?m.index+m[0].length+n.index+1:raw.length);
}
const bm=method(oldN,"validate_expected_error"),am=method(newN,"validate_expected_error"),bp=/^PREFIX = .+$/m.exec(oldN)[0],ap=/^PREFIX = .+$/m.exec(newN)[0];
need(count(oldN,bm)===1&&oldN.replace(bp,ap).replace(bm,am)===newN,"whole None provider only namespace and Saved validator delta");
need(newN.replace(ap,bp).replace(am,bm)===oldN,"whole Saved inverse exact original");
need(NI.case_count===28&&NI.backward_attempts===46&&NI.before_None_refusals===2&&same(NI.programs.native,inputs.inputs.dependencies.original_worker)&&same(NI.dependencies,Object.fromEntries(Object.keys(NI.dependencies).map(k=>[k,inputs.inputs.dependencies[k]])))&&same(NI.reference_program,inputs.inputs.dependencies.none_reference)&&same(NI.reference_input,inputs.inputs.dependencies.none_reference_input),"exact None provider and all references");
need(same(NB.exact_error_bindings,D.None_provider.error_channels)&&NB.exact_error_bindings.length===4,"four precise Saved semantic and atomic channels");
has(am,["57 if dtype == 0 else 58","(10 if dtype == 0 else 5)","len(raw) == 32",'row["status"] == 0','row["rows"] == []'],"new finite Saved validator");
need(sec(raws.inputs.before,"native_api_class")===sec(raws.inputs.after,"native_api_class"),"entire original mode1 classifier unchanged");
const kernel=await json(D.cast_units_unchanged.contract),members=new Set();
need(kernel.functions.length===20,"all20 original cast functions");
for(const row of kernel.functions) {
 const m="tools/current_runtime/source/units/"+row.unit.path.split("/").pop();members.add(m);
 need(PI.parent_source71[m]!==undefined&&PI.candidate_source71[m]!==undefined&&same(PI.parent_source71[m],PI.candidate_source71[m]),"whole cast unit unchanged "+row.name);
 need(row.name!=="ua2019_entry"&&same(identityUTF8(row.body),{blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256}),"whole cast body "+row.name);
}
need(same([...members].sort(),D.cast_units_unchanged.complete_unit_members),"all six complete original cast units");
for(const n of ["Live","Replay","exercise","owner_reader","verify_transport","read_union_client"])need(chunks(raws.dtype.before)[n]===chunks(raws.dtype.after)[n],"whole public dtype body "+n);

const wp=await json(D.whole_wheel_carrier),parts=[];
for(const pin of wp.parts)parts.push(await whole(pin));
const wheel=parts.join("");
need(same(identityUTF8(wheel),{blob_sha:wp.logical_original.blob_sha,bytes:wp.logical_original.bytes,sha256:wp.logical_original.sha256}),"complete original2227036-byte wheel manifest from4 verified parts");
const runtime=[];
for(let start=0;start<closure.files.length;start+=4) {
 const batch=closure.files.slice(start,start+4);
 const results=await Promise.allSettled(batch.map(async p=>{
  if(cache.has(key(p)))return cache.get(key(p));
  if(p.blob_sha===wp.logical_original.blob_sha)return wheel;
  return readWholePinnedBlob(p);
 }));
 for(let i=0;i<batch.length;i++) {
  const pin=batch[i];need(results[i].status==="fulfilled","complete runtime read "+pin.path);
  const raw=results[i].value;
  if(!cache.has(key(pin)))register(pin,raw);
  else need(same(identityUTF8(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),"rechecked complete cached runtime "+pin.path);
  runtime.push(pin);
 }
}
need(runtime.length===554&&runtime.filter(p=>p.path.endsWith(".py")).length===278&&runtime.reduce((n,p)=>n+p.bytes,0)===46570364,"all554 whole runtime declarations verified in declared order");
need(D.domains.original506.retargeted===false&&D.workloads.Owner_zero_gates_unchanged===true&&D.workloads.original_reference_pins_unchanged===true&&D.domains.actual_context.parent_repeat_required_after_every_native_child===true,"strict original results and future mandatory parent repetition boundaries");
return {schema:"heptatorch.operator-inputs-empty-page-native.hosted-review.v1",
 status:"PASS_COMPLETE_HOSTED_SOURCE_AND_INTERFACE_REPLAY_ONLY",complete_derivation:Dpin,
 checks:checks.length,complete_checks:checks,whole_reads:facts.length,
 whole_bytes:facts.reduce((n,p)=>n+p.bytes,0),complete_whole_reads:facts,
 complete_runtime:closure.files,runtime_files:554,runtime_python:278,runtime_bytes:46570364,
 original_runtime_files_preserved:529,program_literal_groups:[18,8,6],
 unchanged_complete_functions:[7,17,18],original506_and_experimental86_kept_distinct:true,
 actual_CPython:false,actual_HIA:false,actual_Torch:false,actual_native_qualification:false,
 compatibility_qualification:false,full_PyTorch_qualification:false,
 new_outer_caller_not_part_of_this_package:true};
})