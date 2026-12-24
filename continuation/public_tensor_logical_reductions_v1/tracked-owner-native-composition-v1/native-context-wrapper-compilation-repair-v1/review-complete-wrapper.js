async function reviewWrapperCompilationRepair(H,IO,G,input){
const checks=[],sources=[],cache=new Map(),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),clone=x=>JSON.parse(JSON.stringify(x));
function need(ok,id){if(!ok)throw Error("wrapper repair: "+id);checks.push({id,ok:true});}
async function read(pin){const key=pin.path+":"+pin.blob_sha;if(!cache.has(key)){const raw=await IO.read(pin),v=H.identity(raw);need(v.blob_sha===pin.blob_sha&&v.bytes===pin.bytes&&v.sha256===pin.sha256,"whole."+sources.length);cache.set(key,raw);sources.push(pin);}return cache.get(key);}
function regions(raw){const o={},m=[...raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)\b/gm)];for(let i=0;i<m.length;i++)o[m[i][1]]=raw.slice(m[i].index,i+1<m.length?m[i+1].index:raw.length);return o;}
function constant(raw,n){const m=raw.match(new RegExp("^"+n+" = json\\.loads\\(r'''(.*)'''\\)$","m"));need(!!m,"constant."+n);return JSON.parse(m[1]);}
const names=["SourceGate","FiniteGate","WrapperInput","NativeExecution","Input","Workflow"],before={},after={};
for(const n of names){before[n]=await read(input.before[n]);after[n]=await read(input.after[n]);}
const D=JSON.parse(await read(input.derivation)),C=JSON.parse(await read(input.causal)),L=JSON.parse(await read(input.closure));
need(D.code_routes.length===3&&D.json_routes.length===3,"six.routes");
let groups=0,occurrences=0,operations=0;
for(const r of D.code_routes){need(eq(r.before,input.before[r.name])&&eq(r.after,input.after[r.name]),"code.pins."+r.name);let raw=before[r.name];for(let i=0;i<r.edits.length;i++){const e=r.edits[i];need(typeof e.old==="string"&&e.old.length>0&&typeof e.new==="string"&&e.new.length>0&&e.old!==e.new&&Number.isSafeInteger(e.count)&&e.count>0,"code.types."+r.name+"."+i);need(raw.split(e.old).length-1===e.count,"code.forward.count."+r.name+"."+i);raw=raw.split(e.old).join(e.new);groups++;occurrences+=e.count;}need(raw===after[r.name],"code.forward.whole."+r.name);for(let i=r.edits.length-1;i>=0;i--){const e=r.edits[i];need(raw.split(e.new).length-1===e.count,"code.inverse.count."+r.name+"."+i);raw=raw.split(e.new).join(e.old);}need(raw===before[r.name],"code.inverse.whole."+r.name);}
function apply(value,op,reverse){let p=value;for(const k of op.path.slice(0,-1))p=p[k];const k=op.path.at(-1);if(op.before_absent===true){if(reverse){need(Object.hasOwn(p,k)&&eq(p[k],op.after),"JSON.inverse.add");delete p[k];}else{need(!Object.hasOwn(p,k),"JSON.forward.absent");p[k]=clone(op.after);}}else{need(Object.hasOwn(p,k)&&eq(p[k],reverse?op.after:op.before),"JSON.exact.before");p[k]=clone(reverse?op.before:op.after);}}
for(const r of D.json_routes){need(eq(r.before,input.before[r.name])&&eq(r.after,input.after[r.name]),"JSON.pins."+r.name);const o=JSON.parse(before[r.name]);for(const op of r.operations){apply(o,op,false);operations++;}need(JSON.stringify(o,null,2)+"\n"===after[r.name],"JSON.forward.whole."+r.name);for(const op of [...r.operations].reverse())apply(o,op,true);need(JSON.stringify(o,null,2)+"\n"===before[r.name],"JSON.inverse.whole."+r.name);}
need(groups===9&&occurrences===20&&operations===14,"complete.route.totals");
const deps={};for(const [n,p]of Object.entries(input.unchanged))deps[n]=await read(p);
const B=JSON.parse(before.WrapperInput),W=JSON.parse(after.WrapperInput),EB=JSON.parse(before.NativeExecution),E=JSON.parse(after.NativeExecution),RB=JSON.parse(before.Input),R=JSON.parse(after.Input),F=JSON.parse(deps.Canonical),I=JSON.parse(deps.FiniteInput);
const P="continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/";
const paths=[P+"native-admission-v1/finite/driver.py",P+"native-admission-v1/finite/source_controls.py",P+"native-context-v1/finite/driver.py",P+"native-context-v1/finite/source_controls.py",P+"native-context-v1/finite/original_source_boundary.py",P+"native-context-v1/finite/context_flow.py",P+"native-context-v1/source-workflow-v1/source_gate.py",P+"native-context-v1/source-workflow-v1/emit_source_outputs.py",P+"native-context-v1/source-workflow-v1/finite_source_gate.py"];
const bsuffix=B.files.slice(998).filter(p=>p.path.endsWith(".py")),asuffix=W.files.slice(998).filter(p=>p.path.endsWith(".py")),registry=new Map(W.files.map(p=>[p.path,p]));

need(B.files.length===1064&&W.files.length===1064&&registry.size===1064,"all1064.unique.registry");
need(eq(B.files.map(p=>p.path),W.files.map(p=>p.path)),"all1064.path.order");
need(B.core_input_count===998&&W.core_input_count===998&&F.files.length===998,"core998.count");
need(B.core_Python_count===384&&W.core_Python_count===384&&F.complete_fixed_Python_file_count===384,"core384.Python");
for(let i=0;i<998;i++)need(eq(B.files[i],W.files[i])&&eq(W.files[i],F.files[i]),"core.prefix."+i);
need(W.files.filter(p=>p.path.endsWith(".py")).length===393&&B.files.filter(p=>p.path.endsWith(".py")).length===393&&W.complete_wrapper_Python_count===393,"all393.Python");
need(W.wrapper_added_inputs===66&&W.files.length-W.core_input_count===66,"suffix66.rows");
need(bsuffix.length===9&&asuffix.length===9&&eq(bsuffix.map(p=>p.path),paths)&&eq(asuffix.map(p=>p.path),paths),"exact.nine.ordered.paths");
need(!Object.hasOwn(B,"complete_additional_wrapper_Python_programs")&&eq(W.complete_additional_wrapper_Python_programs,asuffix),"complete.new.nine.declaration");
need(W.complete_wrapper_declared_bytes===W.files.reduce((n,p)=>n+p.bytes,0)&&B.complete_wrapper_declared_bytes===B.files.reduce((n,p)=>n+p.bytes,0),"complete.wrapper.bytes");
need(W.core_declared_bytes===B.core_declared_bytes&&W.core_declared_bytes===F.files.reduce((n,p)=>n+p.bytes,0),"complete.core.bytes");
for(let i=998;i<W.files.length;i++)need([input.after.SourceGate.path,input.after.FiniteGate.path].includes(W.files[i].path)||eq(W.files[i],B.files[i]),"suffix.unchanged."+i);
for(const [role,p]of Object.entries(W.programs))need(eq(registry.get(p.path),p),"wrapper.program."+role);
need(eq(W.programs.source_gate,input.after.SourceGate)&&eq(W.programs.finite_source_gate,input.after.FiniteGate),"current.two.full.gate.pins");
for(const pin of asuffix)await read(pin);
need(eq(E.canonical_wrapper_input,input.after.WrapperInput)&&eq(EB.canonical_wrapper_input,input.before.WrapperInput),"native.execution.whole.wrapper");
const projectedE=clone(E);projectedE.canonical_wrapper_input=EB.canonical_wrapper_input;need(eq(projectedE,EB),"native.execution.only.wrapper.changed");
need(eq(R.canonical_wrapper_input,input.after.WrapperInput)&&eq(R.native_execution_input,input.after.NativeExecution),"runner.whole.inputs");
need(R.files.length===1492&&R.file_count===1492&&RB.files.length===1492&&new Set(R.files.map(p=>p.path)).size===1492,"all1492.unique.inputs");
need(eq(R.files.map(p=>p.path),RB.files.map(p=>p.path)),"all1492.path.order");
need(R.files.filter(p=>p.path.endsWith(".py")).length===515&&R.full_python_programs===515,"all515.Python");
const changed=new Map(["SourceGate","FiniteGate","WrapperInput","NativeExecution"].map(n=>[input.after[n].path,input.after[n]]));
for(let i=0;i<R.files.length;i++)need(eq(R.files[i],changed.get(R.files[i].path)||RB.files[i]),"run.exact.pin."+i);
need(R.complete_declared_bytes===R.files.reduce((n,p)=>n+p.bytes,0),"run.complete.bytes");
const runRegistry=new Map(R.files.map(p=>[p.path,p]));
for(let i=0;i<W.files.length;i++)need(eq(runRegistry.get(W.files[i].path),W.files[i]),"wrapper.in.run."+i);
for(const p of [input.after.WrapperInput,input.after.NativeExecution])need(eq(runRegistry.get(p.path),p),"run.binding."+p.bytes);
need(!registry.has(input.after.WrapperInput.path)&&!registry.has(input.after.NativeExecution.path)&&!runRegistry.has(input.after.Input.path)&&!runRegistry.has(input.after.Workflow.path),"no.self.hash.cycles");
need(eq(W.finite_source_input,input.unchanged.FiniteInput)&&W.finite_source_control_count===91&&W.finite_postprocess_rejections===8&&W.expected_postprocess_gate_controls===13,"preserved13.91.8");
need(I.control_count===91&&I.complete_file_count===1059&&I.complete_python_count===390&&I.files.length===1059,"unchanged.finite.preflight");
need(eq(R.canonical_source_before_HIA,RB.canonical_source_before_HIA)&&R.canonical_source_before_HIA.source_postgate_refusals===13&&R.canonical_source_before_HIA.finite_controls===91&&R.canonical_source_before_HIA.finite_postgate_refusals===8,"unchanged.actual.control.contract");
need(W.source_child_seconds===600&&W.kill_after_seconds===30&&W.gate_child_seconds===120&&W.gate_kill_after_seconds===30&&W.console_limit_bytes===2097152&&R.family_SOURCE_seconds===600&&R.collector_outer_seconds===2040&&R.console_limit_bytes===2097152,"unchanged.supervision.and.console.bounds");
for(const n of Object.keys(deps))for(const changedName of names)need(!deps[n].includes(input.before[changedName].blob_sha)&&!deps[n].includes(input.before[changedName].sha256),"unchanged.consumer.no.stale.pin."+n+"."+changedName);

const bg=regions(before.SourceGate),ag=regions(after.SourceGate),bf=regions(before.FiniteGate),af=regions(after.FiniteGate);
need(eq(Object.keys(bg),Object.keys(ag))&&eq(Object.keys(bf),Object.keys(af)),"complete.declaration.rosters");
for(const n of Object.keys(bg))if(n!=="run")need(bg[n]===ag[n],"canonical.unchanged."+n);
for(const n of Object.keys(bf))need(bf[n]===af[n],"finite.unchanged."+n);
need(D.complete_unchanged_top_level_regions.length===23,"twentythree.full.regions");
for(const row of D.complete_unchanged_top_level_regions)need(eq(H.identity((row.program==="SourceGate"?bg:bf)[row.name]),row.identity),"region.identity."+row.program+"."+row.name);
const pm=after.SourceGate.match(/^EXPECTED_ADDITIONAL_WRAPPER_PYTHON_PATHS = tuple\(json\.loads\(r'''(.*)'''\)\)$/m);
need(pm&&eq(JSON.parse(pm[1]),paths),"hardcoded.exact.nine.paths");
need(bg.run.includes('need(len(compiled_wrapper) == 5, "all five complete additional wrapper Python bodies compile")'),"old.unreachable.five.assertion");
function loop(raw){const start=raw.indexOf("    facts, compiled_wrapper = {}, []\n"),end=raw.indexOf("    need(",raw.indexOf("            compiled_wrapper.append(pin)\n",start));need(start>=0&&end>start,"full.loop.present");return raw.slice(start,end);}
need(loop(bg.run)===loop(ag.run),"all1064.original.loop.unchanged");
for(const s of ['declared_wrapper_programs = W["complete_additional_wrapper_Python_programs"]','type(declared_wrapper_programs) is list and len(declared_wrapper_programs) == 9','S.checked_pin(pin)','expected_wrapper_programs = [pin for pin in W["files"][998:] if pin["path"].endswith(".py")]','and declared_wrapper_programs == expected_wrapper_programs','and all(registry.get(pin["path"]) == pin for pin in declared_wrapper_programs)','need(compiled_wrapper == declared_wrapper_programs','additional_wrapper_Python_bodies=compiled_wrapper','identity(whole(root / SELF_PATH)) == wanted(own)','whole(args.input) == wrapper_raw','need(identity(wrapper_raw)["sha256"] == args.input_sha256'])need(ag.run.includes(s),"runtime.binding."+checks.length);
need(regions(deps.CanonicalControls).checked_pin===C.original_complete_strict_pin_validator&&C.original_complete_strict_pin_validator.includes('type(pin["bytes"]) is int'),"strict.original.pin.types");
for(const n of ["FIXED_SOURCE","FIXED_FIXTURE","FIXED_EXECUTION","EXPECTED_ACCESSORS"])need(eq(constant(before.SourceGate,n),constant(after.SourceGate,n)),"fixed.canonical.constant."+n);
const of=constant(before.FiniteGate,"FIXED"),nf=constant(after.FiniteGate,"FIXED"),projected=clone(nf);
need(eq(of.canonical_gate,input.before.SourceGate)&&eq(nf.canonical_gate,input.after.SourceGate),"finite.whole.current.gate");
projected.canonical_gate=of.canonical_gate;need(eq(projected,of),"finite.only.constant.field.changed");
need(C.original_complete_gate_run===bg.run&&C.repaired_complete_gate_run===ag.run&&eq(C.complete_ordered_suffix_before,bsuffix)&&eq(C.complete_ordered_suffix_after,asuffix),"complete.causal.evidence");
need(C.deterministic_cause.old_required_compiled_count===5&&C.deterministic_cause.suffix_python===9&&C.original_production_run.actual_first_failure_not_observed===true,"static.failure.scope");
const guard=regions(deps.Guard).canonical_source;
need(guard.includes('W = decode(inputs.read(config["canonical_wrapper_input"]))')&&guard.includes('post["current_source_gate"] == W["programs"]["source_gate"]')&&guard.includes('post["gate_rejection_control_count"] == len(post["complete_gate_rejection_controls"]) == 13'),"full.samejob.canonical.consumer.retained");
const physicalNine=new Map(asuffix.map(p=>[p.path,p]));
function strictPin(p){if(!p||Array.isArray(p)||typeof p!=="object"||!eq(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"])||typeof p.path!=="string"||!Number.isSafeInteger(p.bytes)||p.bytes<=0||typeof p.blob_sha!=="string"||!/^[0-9a-f]{40}$/.test(p.blob_sha)||typeof p.sha256!=="string"||!/^[0-9a-f]{64}$/.test(p.sha256))throw Error("pin");}
function model(w,compiled){if(!Array.isArray(w.files)||w.files.length!==1064||w.core_input_count!==998||w.core_Python_count!==384||w.complete_wrapper_Python_count!==393)throw Error("registry");const list=w.complete_additional_wrapper_Python_programs,suffix=w.files.slice(998).filter(p=>p.path.endsWith(".py"));if(!Array.isArray(list)||list.length!==9)throw Error("list");list.forEach(strictPin);if(!eq(list.map(p=>p.path),paths)||!eq(list,suffix)||!eq(list,compiled))throw Error("ordered table");for(const p of list)if(!eq(p,physicalNine.get(p.path)))throw Error("whole physical program");}
model(W,asuffix);need(true,"hosted.relation.positive.nine");
const refusals=[];function refuses(name,mutation,compiledMutation){const w=clone(W),a=clone(asuffix);mutation(w);if(compiledMutation)compiledMutation(a);let refused=false;try{model(w,a);}catch(error){refused=true;}need(refused,"hosted.relation.refusal."+name);refusals.push(name);}
refuses("missing-list",w=>{delete w.complete_additional_wrapper_Python_programs;});
refuses("old-five",w=>{w.complete_additional_wrapper_Python_programs=w.complete_additional_wrapper_Python_programs.slice(0,5);});
refuses("list-is-object",w=>{w.complete_additional_wrapper_Python_programs={};});
refuses("empty-list",w=>{w.complete_additional_wrapper_Python_programs=[];});
refuses("swapped-order",w=>{const a=w.complete_additional_wrapper_Python_programs;[a[0],a[1]]=[a[1],a[0]];});
refuses("duplicate-role",w=>{w.complete_additional_wrapper_Python_programs[1]=clone(w.complete_additional_wrapper_Python_programs[0]);});
refuses("wrong-core-count",w=>{w.core_input_count=997;});
refuses("wrong-Python-total",w=>{w.complete_wrapper_Python_count=392;});
for(let i=0;i<9;i++){refuses("missing-program-"+i,w=>{w.complete_additional_wrapper_Python_programs.splice(i,1);});refuses("wrong-bytes-"+i,w=>{w.complete_additional_wrapper_Python_programs[i].bytes++;});refuses("wrong-blob-"+i,w=>{w.complete_additional_wrapper_Python_programs[i].blob_sha="0".repeat(40);});refuses("wrong-SHA256-"+i,w=>{w.complete_additional_wrapper_Python_programs[i].sha256="0".repeat(64);});refuses("extra-field-"+i,w=>{w.complete_additional_wrapper_Python_programs[i].ignored=true;});refuses("noninteger-bytes-"+i,w=>{w.complete_additional_wrapper_Python_programs[i].bytes+=0.5;});refuses("missing-actual-compile-"+i,()=>{},a=>{a.splice(i,1);});}
need(refusals.length===71,"hosted.refusal.total");

const concurrency=raw=>{const a=raw.indexOf("\nconcurrency:"),b=raw.indexOf("\njobs:");need(a>=0&&b>a,"global.concurrency.present");return raw.slice(a,b);};
need(concurrency(before.Workflow)===concurrency(after.Workflow)&&after.Workflow.includes("HIA_REPLAY_QUEUE_0f733c6"),"root.queue.rule.unchanged");
for(const n of names)need(!after.Workflow.includes(input.before[n].blob_sha)&&!after.Workflow.includes(input.before[n].sha256),"workflow.no.stale."+n);
for(const n of ["SourceGate","FiniteGate","WrapperInput","Input"])need(after.Workflow.includes(input.after[n].sha256),"workflow.current."+n);
need(after.Workflow.includes(JSON.stringify(input.after.Input)),"whole.inline.run.pin");
function steps(raw){const m=[...raw.matchAll(/^      - (?:name|uses):.*$/gm)];return m.map((x,i)=>({header:x[0],raw:raw.slice(x.index,i+1<m.length?m[i+1].index:raw.length)}));}
const bsteps=steps(before.Workflow),asteps=steps(after.Workflow),stepChanges=[];
need(eq(bsteps.map(s=>s.header),asteps.map(s=>s.header)),"all.workflow.step.order");
for(let i=0;i<bsteps.length;i++){if(bsteps[i].raw!==asteps[i].raw)stepChanges.push({index:i,header:bsteps[i].header,before:H.identity(bsteps[i].raw),after:H.identity(asteps[i].raw)});else need(true,"workflow.unchanged.step."+i);}
need(stepChanges.length===7,"seven.workflow.binding.steps");
need(L.records.length===1494&&L.replaced_paths===6&&L.unchanged_paths===1488,"complete1494.closure");
need(eq(L.base,input.base)&&eq(C.base,input.base),"one.base.commit.tree");
const oldAll=RB.files.concat(input.before.Input,input.before.Workflow),newAll=R.files.concat(input.after.Input,input.after.Workflow);
for(let i=0;i<L.records.length;i++){const row=L.records[i],prior=oldAll[i],next=newAll[i];need(eq(row.pin,next)&&row.base_blob_sha===prior.blob_sha&&["100644","100755"].includes(row.base_mode)&&row.change===(prior.blob_sha===next.blob_sha?"unchanged":"replace"),"closure.row."+i);const entry=await G.readPath(input.base.tree,prior.path);need(entry&&entry.type==="blob"&&entry.sha===prior.blob_sha&&entry.mode===row.base_mode,"base.tree.path."+i);}
need((await G.readPath(input.base.tree,input.audit_prefix.slice(0,-1)))===null,"audit.sibling.absent");
return {schema:"heptatorch.canonical-wrapper-complete-compilation-hosted-review.v1",status:"PASS_COMPLETE_ORDERED_NINE_PROGRAM_BINDING_AND_ALL_SIX_FORWARD_INVERSE_ROUTES",scope:"hosted complete source relations and immutable tree; actual CPython and native execution remain pending",checks:checks.length,complete_checks:checks,complete_sources:sources,complete_source_count:sources.length,complete_source_bytes:sources.reduce((n,p)=>n+p.bytes,0),before:input.before,after:input.after,original_complete_compilation_count:9,original_required_count:5,complete_ordered_nine_programs:asuffix,unchanged_core_prefix:998,complete_wrapper_inputs:1064,complete_wrapper_Python:393,complete_execution_inputs:1492,complete_execution_Python:515,complete_checkout_paths:1494,code_groups:groups,code_occurrences:occurrences,json_operations:operations,complete_unchanged_top_level_regions:D.complete_unchanged_top_level_regions,hosted_semantic_model_positive:1,hosted_semantic_model_refusals:refusals,hosted_semantic_model_does_not_claim_CPython_execution:true,workflow_step_count:bsteps.length,complete_changed_workflow_steps:stepChanges,retained_actual_SOURCE_controls:{canonical_postgate:13,finite:91,finite_postgate:8},no_own_hash_cycle:true,no_ref_operations:true,no_logs_artifacts_or_storage_read:true,actual_CPython:false,actual_native:false,native_qualification_granted:false};
}
