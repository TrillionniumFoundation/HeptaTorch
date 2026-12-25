async function reviewBatchNormSource(IO,H,reviewInputPin){
"use strict";
const originalH=H,identityCache=new Map();H={...originalH,identity(raw){if(!identityCache.has(raw))identityCache.set(raw,originalH.identity(raw));return identityCache.get(raw);}};
let checks=0,stage="initial";const stages={},seen=new Map(),bodies=new Map();
const need=(v,m)=>{checks++;stages[stage]=(stages[stage]||0)+1;if(!v)throw Error("BatchNorm complete SOURCE "+stage+": "+m);};
const sort=v=>Array.isArray(v)?v.map(sort):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sort(v[k])])):v;
const enc=v=>JSON.stringify(sort(v),null,2)+"\n",eq=(a,b)=>enc(a)===enc(b),idKeys=["blob_sha","bytes","sha256"];
function checkIdentity(raw,p,label){const q=H.identity(raw);for(const k of idKeys)need(q[k]===p[k],"complete "+k+" "+label);return q;}
async function read(p){
 need(p&&typeof p.path==="string"&&p.bytes<=1048576&&p.bytes>=0&&p.path.split("/").every(x=>x&&x!=="."&&x!==".."),"bounded exact input descriptor");
 const prior=seen.get(p.path);if(prior){need(idKeys.every(k=>prior[k]===p[k]),"same path same full identity");return bodies.get(p.path);}
 const raw=await IO.read(p),id=checkIdentity(raw,p,p.path);seen.set(p.path,{path:p.path,...id});bodies.set(p.path,raw);return raw;
}
const contractRaw=await read(reviewInputPin),C=JSON.parse(contractRaw);
need(C.schema==="heptatorch.main-f32-current86.batchnorm-cfg.complete-review.input.v1","fixed review schema");
const inputRaw=await read(C.input),I=JSON.parse(inputRaw);
need(I.schema==="heptatorch.main-f32-current86.batchnorm-cfg.input.v1"&&eq(I.program,C.program)&&eq(I.derivation,C.derivation),"producer/input exact authority");
stage="whole_runtime";
need(I.file_count===758&&I.python_files===96&&I.full_file_bytes===89192302,"exact final complete runtime census");
need(I.files.length===I.file_count&&new Set(I.files.map(p=>p.path)).size===I.file_count,"unique full runtime paths");
need(I.files.reduce((n,p)=>n+p.bytes,0)===I.full_file_bytes&&I.files.filter(p=>p.path.endsWith(".py")).length===I.python_files,"whole runtime bytes and all Python descriptors");
for(let i=0;i<I.files.length;i++){await read(I.files[i]);if(IO.progress&&i%40===39)IO.progress({stage:"whole_runtime",complete:i+1,total:I.files.length});}
const runtimeByPath=Object.fromEntries(I.files.map(p=>[p.path,p]));
const rawProgram=await read(C.program),D=JSON.parse(await read(C.derivation));
const parentProgram=await read(C.parent_program),parentInputRaw=await read(C.parent_input),PI=JSON.parse(parentInputRaw),PD=JSON.parse(await read(C.parent_derivation));
for(const p of PI.files)need(eq(runtimeByPath[p.path],p),"all710 original runtime inputs retain complete identities");
need(PI.file_count===710&&I.files.length-PI.files.length===48,"exact preserved710 plus48 explicit additions");
need(eq(I.parent_program,C.parent_program)&&eq(D.parent_program,C.parent_program)&&eq(D.parent_input,C.parent_input)&&eq(D.parent_derivation,C.parent_derivation),"complete fixed direct parent");
need(eq(I.parent_ready,D.parent_ready)&&eq(I.scope_component,D.scope_component),"parent and scope ready descriptors");
need(eq(I.source_runtime,D.after_runtime)&&eq(I.source_counts,D.after_counts)&&eq(I.source82,D.source82_after)&&eq(I.client14,D.client14)&&eq(I.original14_limits,D.original14_limits),"all independently declared source/client/count/limit maps");
need(eq(PD.source82_after,D.source82_before)&&eq(PD.client14,D.client14)&&eq(PD.after_runtime,D.before_runtime)&&eq(PD.after_counts,D.before_counts),"whole unchanged parent endpoints");
const parentReady=JSON.parse(await read(D.parent_ready));need(parentReady!==null,"complete parent ready read");
const scopeProgram=await read(D.scope_component.program),scopeInput=JSON.parse(await read(D.scope_component.input));await read(D.scope_component.ready);
need(D.scope_component.ready.path.endsWith("/READY-source-component.json"),"actual published scope READY path");
need(eq(scopeInput.program,D.scope_component.program)&&Object.keys(scopeInput.files).length===38,"fixed original38-file scope contract");
const scopeBodies={};for(const[path,p]of Object.entries(scopeInput.files)){const pin={path,...p};need(eq(runtimeByPath[path],pin),"every exact scope input in runtime");scopeBodies[path]=await read(pin);}
stage="helpers";
const foundationRaw=await read(C.helpers.foundation),codecRaw=await read(C.helpers.integer_codec),sixRaw=await read(C.helpers.complete_six_stage),branchRaw=await read(C.helpers.branch_alias),scopeAuditRaw=await read(C.helpers.physical_scope);
const F=Function(foundationRaw+";return {parseCompleteHIA,completePythonDefinitions,reviewWholeUnits,auditSelectedCalls}")();
const codec=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder")()(H);
function revive(v){if(Array.isArray(v))return v.map(revive);if(v&&typeof v==="object"){if(Object.keys(v).length===1&&typeof v.__exact_decimal_integer__==="string")return BigInt(v.__exact_decimal_integer__);return Object.fromEntries(Object.entries(v).map(([k,x])=>[k,revive(x)]));}return v;}
const G=Function(sixRaw+";return createCompleteDropoutProjectionReview")()(r=>revive(codec.parseBody(r).value),need);
const A=Function(branchRaw+";return createLocalBranchAndAliasReview")()(H,need,G.encode);
const same=(a,b)=>G.encode(a)===G.encode(b);
const scopeAudit=Function(scopeAuditRaw+";return auditBatchNormPhysicalScope")();
stage="original_capsule";
const originalBodies={},capsule=D.original_capsule;
need(capsule.files.length===38&&capsule.lock_file_count===37,"whole original38-file capsule");
for(const p of capsule.files){need(eq(runtimeByPath[p.path],p)&&p.path.startsWith(capsule.prefix),"every original capsule runtime descriptor");originalBodies[p.path]=await read(p);}
const lock=JSON.parse(await read(capsule.lock));need(Object.keys(lock.files).length===37,"original full37-file lock");
need(eq(Object.keys(originalBodies).sort(),[...Object.keys(lock.files).map(p=>capsule.prefix+p),capsule.lock.path].sort()),"complete original capsule path set");
for(const[p,q]of Object.entries(lock.files)){const raw=originalBodies[capsule.prefix+p],id=H.identity(raw);need(id.bytes===q.bytes&&id.sha256===q.sha256&&q.mode===420,"whole original inventory identity/mode descriptor:"+p);}
const BI=JSON.parse(originalBodies[capsule.prefix+"SOURCE_INDEX.json"]),BV=BI.variants["batchnorm-branch"];
need(BV.proof_kind==="batchnorm"&&BV.history_records===5&&BV.behavior_qualified===false,"original variant and finite history boundary");
need(Object.keys(BI.limits).length===14&&eq(BI.limits,D.original14_limits),"all original fourteen limits");
const history=JSON.parse(originalBodies[capsule.prefix+"HISTORY.json"]);
need(history.records.length===5&&history.records.filter(r=>r.exit_code!==0).length===1&&history.no_original_failure_erased&&!history.behavior_qualified,"five original histories and original failure retained");
for(const row of history.records){need(row.complete&&row.durable&&row.terminal,"original history terminal provenance");if(row.public_stderr){const p=row.public_stderr,raw=originalBodies[capsule.prefix+p.path],id=H.identity(raw);need(id.bytes===p.bytes&&id.sha256===p.sha256,"complete original failure stderr body");}}
need(D.history_records===5&&eq(D.typed_helpers, Object.entries(scopeInput.files).filter(([p])=>p.endsWith("TRANSFORM.py")||p.endsWith("rebuild.py")).map(([path,p])=>({path,...p}))),"actual original callable identities");
stage="complete_source_reconstruction";
async function parts(pin,expected){
 const m=JSON.parse(await read(pin));need(m.part_count===m.parts.length&&m.whole_bytes===expected.bytes&&eq(m.original,expected),"complete physical carrier descriptor");
 let raw="",offset=0;for(let j=0;j<m.parts.length;j++){const p=m.parts[j];need(p.ordinal===j&&p.byte_offset===offset,"ordered complete part offset");const r=await read(p.pin);raw+=r;offset+=p.pin.bytes;}
 checkIdentity(raw,expected,"whole source aggregate");need(offset===m.whole_bytes,"complete aggregate coverage");return{raw,manifest:m};
}
const bp=await parts(C.parent_runtime_carrier,D.before_runtime),ap=await parts(C.after_runtime_carrier,D.after_runtime);
const before={"tools/current_runtime/source/runtime.hepta":bp.raw};
need(C.parent_source81.length===81&&new Set(C.parent_source81.map(r=>r.logical)).size===81,"exact original81 nonaggregate source paths");
for(const row of C.parent_source81){
 let raw;if(row.kind==="whole")raw=await read(row.pin);else{need(row.kind==="parts"&&eq(row.original,D.source82_before[row.logical]),"complete split source descriptor");raw="";let offset=0;for(const p of row.parts){need(p.offset===offset,"complete split source offset");raw+=await read(p.pin);offset+=p.pin.bytes;}need(offset===row.original.bytes,"complete split source coverage");}
 checkIdentity(raw,D.source82_before[row.logical],row.logical);before[row.logical]=raw;
}
need(eq(Object.keys(before).sort(),Object.keys(D.source82_before).sort())&&Object.keys(before).length===82,"entire actual fixed source82 domain");
const clients={};need(C.complete_client14.length===14,"exact current fourteen client carriers");
for(const row of C.complete_client14){const raw=await read(row.pin);checkIdentity(raw,D.client14[row.logical],row.logical);clients[row.logical]=raw;}
need(eq(Object.keys(clients).sort(),Object.keys(D.client14).sort()),"complete actual current14 client domain");
const old=F.parseCompleteHIA(bp.raw),wb=F.reviewWholeUnits(before,old,H,need,same);
need(old.stats.functions===D.before_counts.functions&&old.stats.blocks===D.before_counts.blocks&&old.stats.instructions===D.before_counts.instructions&&wb.external===D.before_counts.external_calls,"complete actual parent source census");
need(eq(D.before_counts,{functions:4396,blocks:44757,instructions:208887,units:64,external_calls:24220}),"exact final pure/Shrink census");
const row=D.changed_functions[0];need(D.changed_functions.length===1&&row.name==="batchnorm_eval"&&row.owner==="scan3920v1_19"&&row.source_path==="tools/current_runtime/source/units/scan3920v1_19.hepta","only original BN target and exact owner");
need(old.definitions.batchnorm_eval===row.complete_before&&wb.owners.batchnorm_eval===row.owner,"actual parent full BN preimage");
checkIdentity(row.complete_before,row.before,"full function before");checkIdentity(row.complete_after,row.after,"full function after");
need(row.complete_before===await read(row.original_before)&&row.complete_after===await read(row.original_after),"entire original immutable BN endpoints");
const [projected,effect]=A.batchnorm(row.complete_before);
need(projected===row.complete_after&&G.encode(effect,true)+"\n"===await read(row.original_effect),"complete original algorithm and33333-byte effect");
const after={...before},rp="tools/current_runtime/source/runtime.hepta",up=row.source_path,mp="tools/current_runtime/source/manifest.json";
for(const path of[rp,up]){need(before[path].split(row.complete_before).length===2&&row.complete_before!==row.complete_after,"one complete function occurrence");after[path]=before[path].replace(row.complete_before,row.complete_after);need(after[path].split(row.complete_after).length===2&&after[path].replace(row.complete_after,row.complete_before)===before[path],"whole aggregate/unit forward and inverse");}
need(after[rp]===ap.raw,"reconstructed whole aggregate equals complete sealed parts");
const m=JSON.parse(before[mp]);need(enc(m)===before[mp],"original complete manifest encoding");
m.name+=D.manifest_name_suffix;for(const k of["functions","blocks","instructions"])m.runtime[k]=D.after_counts[k];m.runtime.sha256=D.after_runtime.sha256;
for(const u of m.units)u.sha256=H.identity(after["tools/current_runtime/source/"+u.path]).sha256;after[mp]=enc(m);
need(D.after_files.length===2&&eq(D.after_files.map(r=>r.source_path).sort(),[up,mp].sort()),"only two fixed after files");
for(const r of D.after_files)need(after[r.source_path]===await read(r.pin),"entire fixed after file exact:"+r.source_path);
const changed=Object.keys(before).filter(p=>before[p]!==after[p]).sort();need(eq(changed,D.changed_source_paths)&&eq(changed,[rp,mp,up].sort())&&D.unchanged_source_count===79,"only runtime/manifest/unit19 changed");
const sourceRows=[];for(const p of Object.keys(before).sort()){const b=checkIdentity(before[p],D.source82_before[p],p+"before"),a=checkIdentity(after[p],D.source82_after[p],p+"after");sourceRows.push({path:p,before:b,after:a,whole_unchanged:before[p]===after[p]});}
const inverse={...after};for(const p of[rp,up])inverse[p]=after[p].replace(row.complete_after,row.complete_before);
const im=JSON.parse(after[mp]);need(im.name.endsWith(D.manifest_name_suffix),"whole manifest suffix");im.name=im.name.slice(0,-D.manifest_name_suffix.length);
for(const k of["functions","blocks","instructions"])im.runtime[k]=D.before_counts[k];im.runtime.sha256=D.before_runtime.sha256;
for(const u of im.units)u.sha256=H.identity(inverse["tools/current_runtime/source/"+u.path]).sha256;inverse[mp]=enc(im);
for(const p of Object.keys(before))need(inverse[p]===before[p],"all82 complete bytes inverse:"+p);
stage="whole_module_and_scope";
const current=F.parseCompleteHIA(after[rp]),wa=F.reviewWholeUnits(after,current,H,need,same);
need(eq(D.after_counts,{functions:4396,blocks:44753,instructions:208887,units:64,external_calls:24220})&&current.stats.functions===4396&&current.stats.blocks===44753&&current.stats.instructions===208887&&wa.external===24220,"whole current source census");
need(after[rp].length-before[rp].length===-786&&old.stats.blocks-current.stats.blocks===4&&old.stats.instructions===current.stats.instructions&&wb.external===wa.external,"exact one-function source deltas only");
need(eq(wa.owners,wb.owners)&&eq(current.signatures,old.signatures)&&eq(current.order,old.order),"every core ownership signature and declaration order");
const changedFunctions=[];for(const n of old.order){
 need(old.definitions[n].split("\n")[0]===current.definitions[n].split("\n")[0],"original complete function header:"+n);
 if(old.definitions[n]!==current.definitions[n])changedFunctions.push(n);
}
need(eq(changedFunctions,["batchnorm_eval"]),"all4395 other whole functions retained");
const changedUnits=[];for(const[n,p]of Object.entries(wb.units)){
 const q=wa.units[n];need(eq(p.imports,q.imports)&&eq(p.exports,q.exports)&&eq(p.signatures,q.signatures)&&eq(p.order,q.order),"all complete module imports/exports/ABI/order:"+n);
 if(before["tools/current_runtime/source/"+wb.records.find(r=>r.name===n).path]!==after["tools/current_runtime/source/"+wa.records.find(r=>r.name===n).path])changedUnits.push(n);
}
need(eq(changedUnits,["scan3920v1_19"])&&eq(D.module_plan.changed_units,changedUnits),"only unit19; other63 whole units unchanged");
need(eq(wa.records,D.module_plan.complete_units)&&eq(wa.dependencies,D.module_plan.dependencies)&&eq(wa.layers,D.module_plan.topological_layers)&&eq(wb.dependencies,wa.dependencies),"complete exact physical module graph");
const builderBefore=before["tools/current_runtime/build.py"],builderAfter=after["tools/current_runtime/build.py"];
need(builderBefore===builderAfter,"entire original physical builder unchanged");
const limitMatch=/^LIMITS = (\{[\s\S]*?\})\n/m.exec(builderBefore);need(limitMatch,"complete literal builder limits");
const actualLimits=JSON.parse(limitMatch[1]);need(Object.keys(actualLimits).length===14&&eq(actualLimits,D.original14_limits)&&eq(actualLimits,PI.original14_limits),"every original exact builder limit");
const scope=scopeAudit(old,current,wb,wa,scopeBodies,originalBodies,H,F,A,G,need,same);
need(eq(scope.scope_functions,D.complete_scope_functions)&&eq(scope.actual_complete_before_callers,D.actual_complete_before_callers)&&eq(scope.actual_complete_after_callers,D.actual_complete_after_callers),"actual whole15helper/target/caller descriptors");
need(eq(scope.complete_caller_edge_changes,D.complete_caller_edge_changes)&&eq(scope.current_vector_callers,D.current_vector_dependency.actual_current_vector_callers),"complete current vector and BN caller domains");
need(eq(scope.complete_vector_effect_identity,D.current_vector_dependency.complete_effect)&&eq(scope.complete_arbitrary_prefix_identity,D.current_vector_dependency.complete_arbitrary_prefix),"all original vector premise bytes");
const parentFields=["parent_program","parent_input","parent_ready","function_component","original_capsules","history_records","history_files","typed_helpers","retained_parent_bindings"];
need(eq(Object.keys(D.retained_parent_bindings).sort(),parentFields.slice().sort()),"entire retained predecessor provenance field domain");
for(const k of parentFields)need(eq(D.retained_parent_bindings[k],PD[k]),"entire preceding history/source binding:"+k);
need(PD.changed_functions.length===5,"fixed five pure/Shrink functions");
for(const r of PD.changed_functions){need(old.definitions[r.name]===current.definitions[r.name]&&eq(H.identity(current.definitions[r.name]),r.after),"whole inherited pure/Shrink function:"+r.name);}
const clientRows=[];for(const[n,raw]of Object.entries(clients)){const id=H.identity(raw);need(eq(id,PD.client14[n])&&eq(id,D.client14[n])&&eq(id,I.client14[n]),"complete unchanged current client:"+n);clientRows.push({path:n,...id});}
stage="complete_program_derivation";
const CD=JSON.parse(await read(C.complete_program_derivation));
need(eq(CD.before,C.parent_program)&&eq(CD.after,C.program)&&CD.complete_before===parentProgram&&CD.complete_after===rawProgram,"entire original/successor Python bytes");
checkIdentity(CD.complete_before,CD.before,"complete program before");checkIdentity(CD.complete_after,CD.after,"complete program after");
need(CD.whole_program_forward_and_inverse===true&&CD.complete_after.replace(CD.complete_after,CD.complete_before)===parentProgram&&CD.complete_before.replace(CD.complete_before,CD.complete_after)===rawProgram,"whole program two-way replacement exact endpoints");
const defs=r=>Object.fromEntries(F.completePythonDefinitions(r).filter(x=>x.indent===0).map(x=>[x.name,x.body]));
const oldPy=defs(parentProgram),newPy=defs(rawProgram);
for(const r of CD.preserved_functions)need(oldPy[r.name]===newPy[r.name]&&eq(H.identity(oldPy[r.name]),r.identity),"entire preserved original helper:"+r.name);
need(CD.preserved_functions.length===5,"exact five byte-preserved helpers");
let typed=oldPy.verify_typed;for(const r of CD.typed_function.literal_deltas){need(typed.split(r.before).length===2,"unique original typed body literal");typed=typed.replace(r.before,r.after);}
need(typed===newPy.verify_typed,"complete original typed function exact two-literal successor");
let restored=newPy.verify_typed;for(const r of [...CD.typed_function.literal_deltas].reverse()){need(restored.split(r.after).length===2,"unique new typed body literal");restored=restored.replace(r.after,r.before);}need(restored===oldPy.verify_typed,"complete typed body inverse");
for(const r of CD.all_top_level_functions)need(eq(r.before,oldPy[r.name]?H.identity(oldPy[r.name]):null)&&eq(r.after,newPy[r.name]?H.identity(newPy[r.name]):null)&&r.whole_unchanged===(oldPy[r.name]===newPy[r.name]),"complete declared function-level diff:"+r.name);
function args(body,name){const m=new RegExp("^def "+name+"\\(([\\s\\S]*?)\\):").exec(body);need(m,"whole function argument list:"+name);return m[1].replace(/\s+/g,"").split(",");}
const expected=["root","P","R","pure_binding","I","input_fact","recovery_output","source_output","client_output","adamw_output","fourteen_output","conv_output","remaining_output","parameters_output","pool_output","dropout_output","gather_output","pure_shrink_output","output"];
for(const n of["calculate","run_source","read_source"])need(eq(args(newPy[n],n),expected),"whole19-position interface:"+n);
need(eq(args(newPy.bind,"bind"),["repository","input_path","input_sha256"]),"three-position binding");
need(/return root, P, R, pure_binding, I, input_fact/.test(newPy.bind),"six-slot exact binding return");
need(/parent = P\.read_source\(\*pure_binding,[\s\S]*?gather_output,\s*pure_shrink_output\)/.test(newPy.construct),"first full18-position parent read call");
need(newPy.construct.indexOf("parent = P.read_source")<newPy.construct.indexOf("A.whole_tree"),"full parent read precedes any child derivation");
need(newPy.construct.includes('parent["status"] == "PASS_COMPLETE_STOPPED_PURE_SHRINK_PUBLIC_SOURCE_READBACK"'),"exact original parent read status");
need(newPy.services.includes("gather_binding = pure_binding[3]")&&newPy.services.includes("dropout_binding = gather_binding[3]")&&newPy.services.includes("pool_binding = dropout_binding[3]")&&newPy.services.includes("parameters_binding = pool_binding[3]")&&newPy.services.includes("A = parameters_binding[3][3][3][1]")&&newPy.services.includes("C = parameters_binding[3][3][3][3][1]"),"explicit fixed6slot ancestor service chain");
need(newPy.read_component.includes('binding = S.bind_inputs(')&&newPy.read_component.includes('J.inventory(ns, "LOCK.json")')&&newPy.read_component.includes("J.verify_history(ns, V)")&&newPy.read_component.includes("S.recheck_inputs(binding)"),"actual original inventory,history and scoped input calls");
need(newPy.project_batchnorm.includes("after, effect = G.apply(before)")&&newPy.project_batchnorm.includes('J.enc(effect) == J.get(ns, row["effect"])'),"actual original whole BatchNorm projection/effect gate");
need(newPy.calculate.includes('prior = A.check_sources(B, R, pure_shrink_output / "source82", before)')&&newPy.calculate.includes('candidate = A.check_sources(B, R, output / "source82", after)'),"both physical complete check_sources gates");
need(/S\.verify_current_scope\(ns, V, G, old, new, old_units,\s*old_owners, B, effects, binding=binding\)/.test(newPy.verify_hia),"unchanged strict scope with true full old/new maps");
need(newPy.verify_hia.includes("scope_bytes = J.enc(scope_native)")&&newPy.verify_hia.includes("scope = R.decode(scope_bytes)")&&newPy.verify_hia.includes("require(J.enc(scope) == scope_bytes"),"complete original tuple-containing scope bytes preserved before JSON readback freeze");
need(newPy.calculate.includes('imports = C.import_complete_client(R, output, D["client14"])')&&newPy.calculate.includes('parent["report"]["value"]["actual_python_source_import"]'),"original full current14 private import and exact parent facts");
need(newPy.read_source.includes("raw == R.encode(value) and R.same(R.decode(raw), value)")&&newPy.read_source.includes("value = calculate("),"independent whole readback bytes and strict value gate");
need(newPy.run_source.includes("return read_source(")&&newPy.run_source.includes('R.write_new(output / "REPORT.json", R.encode(value))'),"exclusive complete output and independent read");
need(newPy.bind.includes("sys.version_info[:2] == (3, 12)")&&newPy.bind.includes("sys.flags.no_site == 1")&&newPy.bind.includes("sys.flags.isolated == 1")&&newPy.bind.includes("sys.flags.dont_write_bytecode == 1"),"real unchanged strict CPython isolation gate");
need(!rawProgram.includes("except ")&&!rawProgram.includes("os.environ[")&&!rawProgram.includes("prepare_variant(")&&!rawProgram.includes("subprocess."),"no fallback/forged environment/historical rebuild or native process");
const consumed=[...rawProgram.matchAll(/\bD\["([^"]+)"\]/g)].map(m=>m[1]);for(const k of new Set(consumed))need(Object.hasOwn(D,k),"every literal top-level derivation field exists:"+k);
const consumedI=[...rawProgram.matchAll(/\bI\["([^"]+)"\]/g)].map(m=>m[1]);for(const k of new Set(consumedI))need(Object.hasOwn(I,k),"every literal top-level runtime input field exists:"+k);
stage="complete_input_inverse";
const ID=JSON.parse(await read(C.complete_input_derivation));
need(eq(ID.before,C.parent_input)&&eq(ID.after,C.input),"complete input derivation endpoints");
need(ID.field_deltas.length===16&&ID.new_explicit_descriptors.length===48,"all16 exact input field changes and48 additions");
const forward={...PI};for(const r of ID.field_deltas){need(r.before_present===Object.hasOwn(PI,r.key)&&(!r.before_present||eq(r.before,PI[r.key])),"whole original input field:"+r.key);if(r.after_present)forward[r.key]=r.after;else delete forward[r.key];}
const inverseI={...I};for(const r of ID.field_deltas){need(r.after_present===Object.hasOwn(I,r.key)&&(!r.after_present||eq(r.after,I[r.key])),"whole successor input field:"+r.key);if(r.before_present)inverseI[r.key]=r.before;else delete inverseI[r.key];}
const fw=Object.fromEntries(ID.after_key_order.map(k=>[k,forward[k]])),iv=Object.fromEntries(ID.before_key_order.map(k=>[k,inverseI[k]]));
need(JSON.stringify(fw,null,2)+"\n"===inputRaw&&JSON.stringify(iv,null,2)+"\n"===parentInputRaw,"entire original input and successor byte-forward/inverse");
for(const k of ID.unchanged_fields)need(eq(PI[k],I[k]),"entire retained input field:"+k);
const parentPaths=new Set(PI.files.map(p=>p.path));need(eq(ID.new_explicit_descriptors,I.files.filter(p=>!parentPaths.has(p.path))),"exact complete48 new runtime descriptor set");
stage="qualification_boundaries";
need(!I.actual_CPython_executed&&!I.actual_compile_executed&&!I.actual_native_executed&&!I.qualification_transferred,"all runtime qualification flags remain false");
need(!D.boundaries.actual_CPython_executed&&!D.boundaries.actual_compile_executed&&!D.boundaries.actual_native_executed&&!D.boundaries.numerical_qualification&&!D.boundaries.qualification_transferred&&!D.boundaries.seven_function_stage_executed&&D.boundaries.new_test_population===0,"complete explicit source-only boundary");
need(C.qualification.whole_parent_entries_replayed===false&&C.qualification.actual_builder_check_sources_executed===false,"no ancestral complete entry or Python execution claim");
const wholeFacts=[...seen.values()];
return{
 schema:"heptatorch.main-f32-current86.batchnorm-cfg.complete-hosted-source-review.v1",
 status:"PASS_COMPLETE_HOSTED_BATCHNORM_SOURCE_AND_INTERFACE_REVIEW",
 review_input:reviewInputPin,input:C.input,program:C.program,derivation:C.derivation,
 checks,stage_counts:stages,whole_files:wholeFacts.length,whole_bytes:wholeFacts.reduce((n,p)=>n+p.bytes,0),complete_whole_inputs:wholeFacts,
 runtime:{files:I.file_count,python_files:I.python_files,bytes:I.full_file_bytes,preserved_parent_files:PI.file_count,new_files:48},
 complete_before_runtime:D.before_runtime,complete_after_runtime:D.after_runtime,counts_before:D.before_counts,counts_after:D.after_counts,
 source82_complete_forward_inverse:true,complete_source_rows:sourceRows,changed_functions:changedFunctions,changed_units:changedUnits,
 all4395_other_functions_whole_unchanged:true,all63_other_units_whole_unchanged:true,complete_module_rows:wa.records,module_dependencies:wa.dependencies,topological_layers:wa.layers,
 all_original14_limits:actualLimits,complete_current_client14:clientRows,current14_all_whole_unchanged:true,
 complete_scope_review:scope,complete_original_capsule:{files:capsule.files.length,locked_files:Object.keys(lock.files).length,history_records:history.records.length,original_failure_records:1,full_original_inventory_descriptors_verified:true,physical_modes_checked_by_future_Python:true},
 producer_interface:{bind_arguments:3,bind_slots:6,parent_read_arguments:18,successor_run_read_arguments:19,complete_original_scope_program_retained:true,complete_scope_native_bytes_frozen_without_omission:true,actual_before_after_physical_gates_present:true,independent_read_recomputes_entire_parent_and_current:true},
 whole_program_forward_inverse:true,complete16_input_fields_forward_inverse:true,
 qualification:{hosted_complete_source_review_only:true,CPython_executed:false,actual_original_python_SCOPE_executed:false,actual_B_check_sources_executed:false,cold_compiler_or_linker_executed:false,HIA_image_executed:false,numeric_or_Owner_population_executed:false,existing_public_numerical_qualification_transferred:false,seven_function_stage_applied:false,default_main_changed:false,refs_written:false,new_tests:0}
};
}
