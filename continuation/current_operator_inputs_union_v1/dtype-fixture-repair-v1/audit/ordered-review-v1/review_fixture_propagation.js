return async function(H,IO){
const PIN={"core_derivation":{"path":"continuation/current_operator_inputs_union_v1/dtype-fixture-repair-v1/complete-fixture-derivation.json","blob_sha":"cb6ecc8f4fc8045d34cea6675327e973aa7d81f4","bytes":502223,"sha256":"d0d4a9e1416e0fc8d381111e868660b3ff2acf55f1b272d8a6212896d237481a"},"caller_derivation":{"path":"continuation/current_operator_inputs_union_v1/dtype-fixture-repair-v1/source-workflow-v1/complete-fixture-workflow-derivation.json","blob_sha":"afeba366a9e3bad7e066a06d502a6496c1fef2bc","bytes":488599,"sha256":"b13ebffb6214f1217fe179e2ea70f65c70af6165a417024869a0a4cec3b47136"},"core_input":{"path":"continuation/current_operator_inputs_union_v1/dtype-fixture-repair-v1/input.json","blob_sha":"d2925703e37fc230ce068758d0195cc4fd26f6b7","bytes":87868,"sha256":"f32c15c2b6f300ef188741a0e2a8f7c83a94b9c4df1f938fc2e5694902a6d7ad"},"workflow_input":{"path":"continuation/current_operator_inputs_union_v1/dtype-fixture-repair-v1/source-workflow-v1/workflow-input.json","blob_sha":"5b5c60f3cb9bf208018a99738bac7951220d2eaf","bytes":120390,"sha256":"db147e24b442a113b55c74734da380b2c6e96c283a0fe193ba233c0ce0dba970"},"workflow":{"path":".github/workflows/hia-current-operator-inputs-union-fixture-source.yml","blob_sha":"360102153915cb4088a4ed3c45a894414491dfd4","bytes":39784,"sha256":"2bae839412ea6652e3b09e218d14425c5dff3da376222d4f2b27ebc3e457f1d0"}};

const checks=[], cache=new Map(), facts=[];
const canon=x=>Array.isArray(x)?x.map(canon):(x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x);
const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
async function read(pin){
 const key=pin.path+"@"+pin.blob_sha;
 if(cache.has(key))return cache.get(key);
 need(pin&&Object.keys(pin).sort().join(",")==="blob_sha,bytes,path,sha256"&&Number.isInteger(pin.bytes)&&pin.bytes>=0,"complete typed pin "+key);
 const raw=await IO.read(pin);
 need(same(H.identity(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),"whole immutable body "+key);
 cache.set(key,raw);facts.push(pin);return raw;
}
async function obj(pin){return JSON.parse(await read(pin));}
async function batch(pins){
 for(let start=0;start<pins.length;start+=4){
  const pending=pins.slice(start,start+4).map(pin=>{
   const key=pin.path+"@"+pin.blob_sha;
   if(cache.has(key))return {pin,key,cached:true,promise:Promise.resolve(cache.get(key))};
   need(pin&&Object.keys(pin).sort().join(",")==="blob_sha,bytes,path,sha256"&&Number.isInteger(pin.bytes)&&pin.bytes>=0,"complete typed pin "+key);
   return {pin,key,cached:false,promise:IO.read(pin)};
  });
  const rows=await Promise.allSettled(pending.map(item=>item.promise));
  for(let index=0;index<pending.length;index++){
   const item=pending[index],row=rows[index];
   if(row.status!=="fulfilled")throw row.reason;
   if(item.cached)continue;
   const pin=item.pin,key=item.key,raw=row.value;
   need(same(H.identity(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),"whole immutable body "+key);
   cache.set(key,raw);facts.push(pin);
  }
 }
}
function wholeRoute(before,after,edits,label){
 let f=before;
 for(const e of edits){need(Number.isInteger(e.count)&&e.count>0&&e.old&&e.new&&e.old!==e.new,"nonempty exact literal "+label);need(f.split(e.old).length-1===e.count,"forward occurrence "+label);f=f.split(e.old).join(e.new);}
 need(f===after,"whole forward "+label);
 let r=after;
 for(const e of [...edits].reverse()){need(r.split(e.new).length-1===e.count,"inverse occurrence "+label);r=r.split(e.new).join(e.old);}
 need(r===before,"whole inverse "+label);
}
const D=await obj(PIN.core_derivation),C=await obj(PIN.caller_derivation),I=await obj(PIN.core_input),W=await obj(PIN.workflow_input);
const wf=await read(PIN.workflow);
need(D.program_routes.length===5&&D.input_routes.length===3,"five complete core program routes and three complete JSON routes");
for(const r of D.program_routes)wholeRoute(await read(r.before),await read(r.after),r.edits,r.after.path);
for(const r of C.program_routes)wholeRoute(await read(r.before),await read(r.after),r.edits,r.after.path);
wholeRoute(await read(C.workflow_route.before),wf,C.workflow_route.edits,"entire final workflow");
const inputs=[];
for(const r of [...D.input_routes,C.input_route]){
 const before=await obj(r.before),after=await obj(r.after);
 need(same(before,r.complete_before)&&same(after,r.complete_after),"complete before/after JSON objects "+r.after.path);
 const changed=Object.keys(before).filter(k=>!same(before[k],after[k]));
 const added=Object.keys(after).filter(k=>!(k in before)),removed=Object.keys(before).filter(k=>!(k in after));
 need(same(changed.sort(),r.changed_fields.slice().sort())&&same(added.sort(),r.added_fields.slice().sort())&&same(removed.sort(),r.removed_fields.slice().sort()),"only explicit complete JSON fields "+r.after.path);
 const inverse=JSON.parse(JSON.stringify(after));
 for(const k of added)delete inverse[k];for(const k of [...changed,...removed])inverse[k]=before[k];
 need(same(inverse,before),"entire JSON inverse "+r.after.path);
 inputs.push({before,after,route:r});
}
const B=inputs[0].after,O=inputs[1].after,oldI=inputs[2].before,oldW=inputs[3].before;
need(same(inputs[2].after,I)&&same(inputs[3].after,W),"final exact core/workflow inputs");
need(same(Object.keys(B).sort(),Object.keys(inputs[0].before).sort()),"base input keeps exact schema keys");
need(same(Object.keys(O).sort(),[...Object.keys(B),"predecessor_controls","predecessor_tensor"].sort()),"ordered input exact original key extension");
const changes=new Set(["programs","client_delta","final_tensor","expected_client14","fixed_dependencies","file_count","python_count","complete_file_bytes"]);
for(const k of Object.keys(B))need(changes.has(k)||same(B[k],O[k]),"unchanged strict base/ordered field "+k);
need(same(O.predecessor_controls,B.programs.controls)&&same(O.predecessor_tensor,B.final_tensor),"ordered binds exact fixed base fixture and frozen e810");
need(same(I.parents.inputs,{program:B.programs.apply,input:D.input_routes[0].after})&&same(I.parents.ordered_client,{program:O.programs.apply,input:D.input_routes[1].after}),"both explicit parent producers and full inputs");
const UI=await obj(I.parents.operator.input);
need(same(UI.program,I.parents.operator.program)&&same(I.parents.operator,oldI.parents.operator),"complete original Union producer/input preserved");
const expected={};
const direct=[...Object.values(I.programs),I.manifest,I.derivation,I.composition_predecessor,...Object.values(I.parents).flatMap(x=>Object.values(x))];
for(const p of [...UI.files,...B.fixed_dependencies,...O.fixed_dependencies,...direct]){need(!expected[p.path]||same(expected[p.path],p),"no core source collision "+p.path);expected[p.path]=p;}
need(same(I.files,Object.keys(expected).sort().map(k=>expected[k])),"exact full core closure recomputed");
need(I.file_count===266&&I.python_count===130&&I.full_file_bytes===16551796,"exact unchanged266/130 and complete new bytes");
need(same(I.final_runtime,oldI.final_runtime)&&same(I.runtime_counts,oldI.runtime_counts)&&I.external_source_call_sites===22398&&same(I.final_client14,oldI.final_client14)&&same(I.final_client14,O.expected_client14),"whole070/4230/43417/199422/22398 and ordered client14 unchanged");
for(const k of Object.keys(oldI))if(!["parents","programs","files","file_count","python_count","full_file_bytes"].includes(k))need(same(oldI[k],I[k]),"complete unchanged core field "+k);
need(same(I.programs.controls,oldI.programs.controls),"complete final controls unchanged");
const beforeMap=Object.fromEntries(oldI.files.map(p=>[p.path,p])),afterMap=Object.fromEntries(I.files.map(p=>[p.path,p]));
const removed=oldI.files.filter(p=>!afterMap[p.path]),added=I.files.filter(p=>!beforeMap[p.path]),changed=I.files.filter(p=>beforeMap[p.path]&&!same(beforeMap[p.path],p));
need(removed.length===7&&added.length===7&&changed.length===0&&same(removed,D.core_dependency_mapping.removed)&&same(added,D.core_dependency_mapping.added),"exact seven explicit core path successors; no same-path overwrite");
const wm=Object.fromEntries(W.files.map(p=>[p.path,p]));
need(W.files.length===W.file_count&&new Set(W.files.map(p=>p.path)).size===W.file_count&&same(W.files.map(p=>p.path),W.files.map(p=>p.path).slice().sort()),"sorted unique complete current runtime");
need(W.file_count===302&&W.python_count===158&&W.full_file_bytes===17753344,"complete302/158/17753344 caller census");
need(W.files.filter(p=>p.path.endsWith(".py")).length===158&&W.files.reduce((s,p)=>s+p.bytes,0)===17753344,"caller census recomputed from every pin");
for(const p of oldW.files)need(same(wm[p.path],p),"whole original289 retained "+p.path);
for(const p of I.files)need(same(wm[p.path],p),"whole repaired core closure included "+p.path);
need(same(wm[PIN.core_input.path],PIN.core_input)&&same(W.core_input,PIN.core_input)&&same(W.core_program,I.programs.apply),"exact new core code/input in final workflow");
need(same(W.fixture_predecessor_workflow_input,C.input_route.before)&&same(wm[C.input_route.before.path],C.input_route.before),"complete frozen workflow original also retained");
for(const key of ["budgets","deadlines_seconds","stage_deadlines_seconds","stage_supervision","standalone_read_contract","console"])need(same(oldW[key],W[key]),"entire acceptance contract preserved "+key);
for(const key of ["outer","phase_reader","supervisor","original_emitter"])need(same(oldW.programs[key],W.programs[key]),"whole original supervision helper "+key);
need(same({...oldW.source_gate,core_registry_bytes:I.full_file_bytes},W.source_gate),"all source gates and fixed populations retained");
need(W.source_gate.complete_output_files===506&&W.console.roles.length===44&&W.console.one_shared_budget_bytes===2097152,"complete506 outputs and single44-role2MiB");
need(same(W.deadlines_seconds,{recovery:2040,apply:2040,read:2040})&&same(W.stage_deadlines_seconds,{"operator-baseline":600,"inputs-baseline":600,"final-composition":600}),"unchanged2040 external and three600 internal acceptance bounds");
await batch(W.files);
await batch([C.original_ready,D.original_core_ready,D.fixed_parent_derivations.inputs,D.fixed_parent_derivations.ordered]);
const stage=await read(W.programs.stage),runner=await read(W.programs.runner),syntax=await read(W.programs.syntax_preflight),emitter=await read(W.programs.emit);
function constant(raw,name){const m=raw.match(new RegExp("^"+name+" = (.*)$","m"));need(!!m,"whole literal constant "+name);return JSON.parse(m[1]);}
need(same(constant(stage,"CORE_INPUT"),W.core_input)&&same(constant(stage,"CORE_PROGRAM"),W.core_program),"staged driver binds exact complete current core");
need(constant(stage,"PREFIX")==="continuation/current_operator_inputs_union_v1/dtype-fixture-repair-v1/source-workflow-v1/","exact new child self path");
const derivedProgram=await read(I.programs.apply),originalProgram=await read(oldI.programs.apply);
const ownRoute=D.program_routes.find(x=>x.after.path===I.programs.apply.path);
need(ownRoute.edits.length===1&&ownRoute.edits[0].old.startsWith("PREFIX = ")&&ownRoute.edits[0].new.startsWith("PREFIX = "),"only whole global PREFIX changes core program");
need(derivedProgram.replace(ownRoute.edits[0].new,ownRoute.edits[0].old)===originalProgram,"all complete original core functions retained");
const dtypeRows=D.program_routes.filter(x=>x.edits.some(e=>e.new.includes('getattr(package, spec["dtype"]).value')));
need(dtypeRows.length===2&&dtypeRows.every(x=>x.edits.length===1&&x.edits[0].count===1&&x.edits[0].old==='code = int(getattr(package, spec["dtype"]))'&&x.edits[0].new==='code = getattr(package, spec["dtype"]).value'),"only two exact fixture Enum.value corrections");
const tensor=await read(B.final_tensor),enumText=D.complete_original_enum.complete_body;
need(tensor.slice(D.complete_original_enum.offset,D.complete_original_enum.offset+enumText.length)===enumText&&same(H.identity(enumText),{blob_sha:D.complete_original_enum.blob_sha,bytes:D.complete_original_enum.bytes,sha256:D.complete_original_enum.sha256}),"whole original Enum and exact source location");
need(enumText.startsWith("class DType(Enum):\n")&&!enumText.includes("def __int__(")&&!enumText.includes("def __index__("),"source-derived original ordinary Enum conversion diagnosis");
need(same([...enumText.matchAll(/^    (\w+) = (\d+)$/gm)].map(m=>[m[1],+m[2]]),[["float32",0],["bool",1],["int64",2],["float64",4],["complex64",7],["complex128",8]]),"all six fixed wire dtype codes");
const checkout=[...new Set([...W.files.map(p=>p.path),PIN.workflow_input.path,PIN.workflow.path])].sort();
const blocks=[...wf.matchAll(/          sparse-checkout: \|\n((?:            \/[^\n]+\n)+)/g)].map(m=>m[1].trimEnd().split("\n").map(line=>line.trim().slice(1)));
need(blocks.length===2&&same(blocks[0],checkout)&&checkout.length===304,"exact304 complete current checkout");
const originalWorkflow=await read(C.workflow_route.before);
const originalBlocks=[...originalWorkflow.matchAll(/          sparse-checkout: \|\n((?:            \/[^\n]+\n)+)/g)].map(m=>m[1].trimEnd().split("\n").map(line=>line.trim().slice(1)));
need(blocks[1].length===68&&new Set(blocks[1]).size===68&&same(blocks[1].slice().sort(),W.retained_files.map(p=>p.path).sort())&&same(blocks[1],originalBlocks[1]),"unchanged complete68 retained carrier and original checkout order");
need(wf.includes("  "+W.execution.job+":\n")&&W.execution.job==="operator-inputs-union-fixture-source"&&W.execution.runner==="ubuntu-24.04-arm"&&W.execution.architecture==="aarch64","new explicit ARM job and original architecture");
need(wf.includes("timeout-minutes: 135")&&wf.includes("timeout-minutes: 120")&&(wf.match(/timeout-minutes: 5/g)||[]).length===2,"unchanged original caller envelopes and finite preflight/emitter");
need(wf.split(PIN.workflow_input.sha256).length-1===3&&wf.split(W.programs.syntax_preflight.sha256).length-1===1,"three exact workflow input hashes and complete preflight hash");
need(wf.includes("contents: read")&&!wf.includes("contents: write")&&!wf.includes("schedule:"),"one-shot read-only workflow with no periodic task");
need(wf.includes("persist-credentials: false")&&wf.includes("include-hidden-files: true")&&wf.includes("compression-level: 0")&&wf.includes("retention-days: 30"),"unchanged checkout and complete failure artifact contracts");
const callable=(raw,name)=>{const lines=raw.split("\n"),start=lines.findIndex(l=>l.startsWith("def "+name+"(")||l.startsWith("class "+name+":"));need(start>=0,"whole callable exists "+name);let end=start+1;for(;end<lines.length;end++){const l=lines[end];if(l&&!l.startsWith(" ")&&!l.startsWith("\t")&&!l.startsWith("#")&&(l.startsWith("def ")||l.startsWith("class ")||l.startsWith("if __name__")||/^[A-Z][A-Z0-9_]*\s*=/.test(l)))break;}return lines.slice(start,end).join("\n");};
const sr=C.program_routes.find(x=>x.name==="stage"),oldStage=await read(sr.before);
for(const name of ["StageClock","guarded_source","run_controls","main"])need(callable(stage,name)===callable(oldStage,name),"whole stage/deadline SOURCE body preserved "+name);
const rr=C.program_routes.find(x=>x.name==="runner"),oldRunner=await read(rr.before);
for(const name of ["run_phase","read_stage","read_source","read_operator_source","recovered_source","main"])need(callable(runner,name)===callable(oldRunner,name),"whole parent read/supervision path preserved "+name);
const er=C.program_routes.find(x=>x.name==="emitter"),oldEmitter=await read(er.before);
for(const name of ["emit_priority","priority_source_controls"])need(callable(emitter,name)===callable(oldEmitter,name),"whole original bounded emission/6controls preserved "+name);
need(runner.includes('fixture_previous["file_count"] == 289')&&runner.includes('"standalone_read_contract", "console"'),"new parent explicitly admits all frozen originals and complete budget contracts");
need(C.qualification.actual_CPython===false&&D.qualification.actual_CPython===false&&C.qualification.native_numeric_qualification===false&&D.qualification.native_numeric_qualification===false,"no pending actual execution converted into qualification");
return {schema:"heptatorch.current-operator-inputs-union.dtype-fixture.hosted-review.v1",status:"PASS_COMPLETE_EXPLICIT_FIXTURE_PROPAGATION_STATIC_ONLY",execution_kind:"hosted JavaScript exact immutable source review; no CPython/HIA/Torch run",pins:PIN,checks:checks.length,complete_checks:checks,whole_files:facts.length,whole_bytes:facts.reduce((s,p)=>s+p.bytes,0),complete_whole_inputs:facts,core_dependency_mapping:D.core_dependency_mapping,caller_new_only:W.files.filter(p=>!oldW.files.some(o=>o.path===p.path)),final_production:I.final_runtime,complete_final14:I.final_client14,population:{core266:266,core_python130:130,caller302:302,caller_python158:158,checkout304:304,retained68:68,complete_outputs506:506,console44:44},actual_CPython:false,actual_HIA:false,actual_Torch:false,native_numeric_qualification:false,full_PyTorch_qualification:false,original_failure_not_erased:true};
};