async function loadReviewPackage(H, IO, G, entry, mode) {
  const mem = {}, eq = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  const load = k => mem[k], store = (k,v) => { mem[k]=v; };
  async function readObject(pin) { const raw=await IO.read(pin); return {pin,raw,object:JSON.parse(raw)}; }
  const core=await readObject(entry.core_READY);store("A:Ready",core);
  const chosen=mode==="core"?core:await readObject(entry.wrapper_READY);
  if(mode!=="core")store("Y:Ready",chosen);
  const needCore=new Set(["qualifier","runtime","stage","source_profile","source_contract","source_controls","component","fixture","execution_contract","source_derivation","fixture_derivation","component_derivation","profile_derivation","hosted_review","closure"]);
  const needWrapper=new Set(["source_gate","post_stop_emitter","input","workflow","workflow_derivation","gate_derivation","emitter_derivation","input_derivation","hosted_review","closure"]);
  const requests=core.object.publication.files.filter(x=>needCore.has(x.role)).map(x=>({tag:"A:Candidate:"+x.role,row:x}));
  if(mode!=="core")requests.push(...chosen.object.publication.files.filter(x=>needWrapper.has(x.role)).map(x=>({tag:"Y:Candidate:"+x.role,row:x})));
  const results=await Promise.allSettled(requests.map(async ({tag,row})=>{
    const pin=row.after,raw=await IO.read(pin);
    return {tag,value:pin.path.endsWith(".json")?{pin,raw,object:JSON.parse(raw)}:{pin,raw}};
  }));
  for(const result of results){if(result.status!=="fulfilled")throw result.reason;store(result.value.tag,result.value.value);}
  const F=load("A:Candidate:fixture").object,C=load("A:Candidate:component").object;
  store("N:Candidate:fixture",await readObject(core.object.provenance.original_canonical_fixture));
  store("N:Candidate:component",await readObject(C.original_HELD_parent_component));
  store("N:LogicalFixture",await readObject(C.original_logical_source_fixture));
  store("N:Candidate:verifier",{pin:core.object.provenance.original_package_verifier,raw:await IO.read(core.object.provenance.original_package_verifier)});
  function jsonConstant(raw,name){const line=raw.split("\n").filter(x=>x.startsWith(name+" = "));if(line.length!==1)throw Error("one constant "+name);let expr=line[0].slice(name.length+3);if(expr.startsWith("json.loads(r'''")&&expr.endsWith("''')"))expr=expr.slice("json.loads(r'''".length,-4);return JSON.parse(expr);}
  const source=load("A:Candidate:source_controls").raw;
  store("A:SourceFixed",jsonConstant(source,"FIXED"));
  store("A:ExpectedProgramNames",jsonConstant(source,"EXPECTED_PROGRAM_NAMES"));
  store("A:NativePublicRoutes",core.object.provenance.complete16_native_public_routes);
  store("A:SourceAncestryRoutes",core.object.provenance.complete18_SOURCE_ancestry_routes);
  for(const [i,role]of ["qualifier","runtime","stage"].entries())store("A:Route:"+role,C.complete_code_routes[i]);
  const sourceDerivation=load("A:Candidate:source_derivation").object;
  function replay(before,after,edits){let value=before;for(const e of edits){if(!e.old||value.split(e.old).length-1!==e.count)throw Error("exact forward anchor");value=value.split(e.old).join(e.new)}if(value!==after)throw Error("whole forward bytes");for(let i=edits.length-1;i>=0;i--){const e=edits[i];if(!e.new||value.split(e.new).length-1!==e.count)throw Error("exact inverse anchor");value=value.split(e.new).join(e.old)}if(value!==before)throw Error("whole inverse bytes");}
  replay(await IO.read(sourceDerivation.before),source,sourceDerivation.edits);
  function regions(raw){const matches=[...raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)/gm)];return Object.fromEntries(matches.map((m,i)=>[m[1],raw.slice(m.index,matches[i+1]?.index||raw.length)]));}
  const oldRegions=regions(await IO.read(sourceDerivation.before)),newRegions=regions(source);
  for(const row of sourceDerivation.custody){if(oldRegions[row.name]!==newRegions[row.name]||!eq(H.identity(oldRegions[row.name]),row.complete_before)||!eq(H.identity(newRegions[row.name]),row.complete_after))throw Error("custody original complete region "+row.name);}
  if(sourceDerivation.custody.length!==12)throw Error("12 complete custody regions");
  store("A:SourcePresealReview",sourceDerivation);
  const tree=mode==="core"?entry.core_baseline.tree:entry.wrapper_baseline.tree;
  const pins=mode==="core"?F.files:[...load("Y:Candidate:input").object.files,load("Y:Candidate:input").pin,load("Y:Candidate:workflow").pin];
  const treeResults=await Promise.allSettled(pins.map(async pin=>({pin,entry:await G.readPath(tree,pin.path)})));
  const rows=[];
  for(const result of treeResults){if(result.status!=="fulfilled")throw result.reason;const row=result.value;if(row.entry===null){if(!row.pin.path.startsWith(core.object.prefix)&&!(mode!=="core"&&row.pin.path===load("Y:Candidate:workflow").pin.path))throw Error("missing inherited path "+row.pin.path);rows.push({...row,state:"ABSENT_NEW_PATH"})}else{if(row.entry.sha!==row.pin.blob_sha||row.entry.type!=="blob"||row.entry.mode!=="100644")throw Error("exact regular tree path "+row.pin.path);rows.push({...row,state:"EXACT_EXISTING_REGULAR_BLOB"})}}
  if(mode==="core"){load("A:Candidate:closure").object.checkout_rows=rows;}
  else{
    load("Y:Candidate:closure").object.complete_checkout_rows=rows;
    store("Y:CheckoutPaths",load("Y:Candidate:closure").object.exact_checkout_paths);
    store("Y:TriggerPaths",load("Y:Candidate:closure").object.exact_push_trigger_paths);
    for(const [name,role]of [["WorkflowDerivation","workflow_derivation"],["GateDerivation","gate_derivation"],["EmitterDerivation","emitter_derivation"],["InputDerivation","input_derivation"]])store("Y:"+name,load("Y:Candidate:"+role).object);
  }
  return {load,store,replay,preflight:{complete_SOURCE_forward_inverse_reexecuted:true,complete_original12_custody_regions_recomputed:true,whole_tree_rows:rows.length,tree,no_author_PASS_rows_used_as_predicates:true}};
}

function canonicalJSONDerivation(beforeRaw,afterRaw){
const clone=x=>JSON.parse(JSON.stringify(x));
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const before=JSON.parse(beforeRaw),after=JSON.parse(afterRaw),ops=[];
if(JSON.stringify(before,null,2)+"\n"!==beforeRaw||JSON.stringify(after,null,2)+"\n"!==afterRaw)throw Error("entire canonical JSON bytes");
function walk(a,b,path){
if(same(a,b))return;
if(Array.isArray(a)&&Array.isArray(b)){
 if(b.length>a.length&&a.every((x,i)=>same(x,b[i]))){ops.push({type:"append",path,before_length:a.length,suffix:clone(b.slice(a.length))});return;}
 if(a.length===b.length){for(let i=0;i<a.length;i++)walk(a[i],b[i],path.concat(i));return;}
}
if(a&&b&&!Array.isArray(a)&&!Array.isArray(b)&&typeof a==="object"&&typeof b==="object"){
 const ak=Object.keys(a),bk=Object.keys(b);
 for(const k of ak)if(!Object.hasOwn(b,k))ops.push({type:"remove",path:path.concat(k),old:clone(a[k])});
 for(const k of bk)if(!Object.hasOwn(a,k))ops.push({type:"add",path:path.concat(k),new:clone(b[k])});
 for(const k of ak)if(Object.hasOwn(b,k))walk(a[k],b[k],path.concat(k));
 const pre=ak.filter(k=>Object.hasOwn(b,k)).concat(bk.filter(k=>!Object.hasOwn(a,k)));
 if(!same(pre,bk))ops.push({type:"order",path,before_keys:pre,after_keys:bk});
 return;
}
ops.push({type:"replace",path,old:clone(a),new:clone(b)});
}
walk(before,after,[]);
function replay(raw,operations,inverse=false){
 let doc=JSON.parse(raw);
 const get=p=>p.reduce((v,k)=>v[k],doc);
 const set=(p,v)=>{if(!p.length)doc=v;else get(p.slice(0,-1))[p.at(-1)]=v};
 const work=inverse?[...operations].reverse():operations;
 for(const e of work){
  if(e.type==="replace"){const expected=inverse?e.new:e.old,next=inverse?e.old:e.new;if(!same(get(e.path),expected))throw Error("replace anchor");set(e.path,clone(next))}
  else if(e.type==="append"){const arr=get(e.path);if(!Array.isArray(arr))throw Error("append type");if(inverse){if(arr.length!==e.before_length+e.suffix.length||!same(arr.slice(e.before_length),e.suffix))throw Error("inverse suffix");arr.splice(e.before_length)}else{if(arr.length!==e.before_length)throw Error("append length");arr.push(...clone(e.suffix))}}
  else if(e.type==="order"){const obj=get(e.path),expected=inverse?e.after_keys:e.before_keys,next=inverse?e.before_keys:e.after_keys;if(!same(Object.keys(obj),expected))throw Error("order anchor");set(e.path,Object.fromEntries(next.map(k=>[k,obj[k]])))}
  else{
   const parent=get(e.path.slice(0,-1)),key=e.path.at(-1),remove=(e.type==="remove")!==inverse,value=e.type==="remove"?e.old:e.new;
   if(remove){if(!Object.hasOwn(parent,key)||!same(parent[key],value))throw Error("remove anchor");delete parent[key]}
   else{if(Object.hasOwn(parent,key))throw Error("add anchor");parent[key]=clone(value)}
  }
 }
 return JSON.stringify(doc,null,2)+"\n";
}
const forward=replay(beforeRaw,ops);if(forward!==afterRaw)throw Error("complete forward JSON bytes");
let reversed=replay(afterRaw,ops,true);
if(reversed!==beforeRaw){
 const originalOrders=[];function orders(x,p){if(x&&typeof x==="object"){if(!Array.isArray(x))originalOrders.push({path:p,keys:Object.keys(x)});for(const k of Object.keys(x))orders(x[k],p.concat(Array.isArray(x)?Number(k):k));}}orders(before,[]);
 const parsed=JSON.parse(reversed);function ordered(x,p){if(Array.isArray(x))return x.map((v,i)=>ordered(v,p.concat(i)));if(x&&typeof x==="object"){const row=originalOrders.find(r=>same(r.path,p));if(!row||row.keys.length!==Object.keys(x).length||row.keys.some(k=>!Object.hasOwn(x,k)))throw Error("original key schema");return Object.fromEntries(row.keys.map(k=>[k,ordered(x[k],p.concat(k))]))}return x}
 reversed=JSON.stringify(ordered(parsed,[]),null,2)+"\n";
 if(reversed!==beforeRaw)throw Error("complete inverse JSON bytes");
 return {operations:ops,original_object_key_orders:originalOrders,full_forward_inverse_verified:true,forward_reconstructs_order_in_ops:true,inverse_restores_original_object_key_orders:true};
}
return {operations:ops,original_object_key_orders:[],full_forward_inverse_verified:true,forward_reconstructs_order_in_ops:true,inverse_restores_original_object_key_orders:false};
}

async function runWrapper(H, IO, G, entry) {
const context=await loadReviewPackage(H,IO,G,entry,"wrapper"),load=context.load;
const inputDerivation=load("Y:InputDerivation"),computed=canonicalJSONDerivation(await IO.read(inputDerivation.before),await IO.read(inputDerivation.after));
if(JSON.stringify(computed.operations)!==JSON.stringify(inputDerivation.operations)||JSON.stringify(computed.original_object_key_orders)!==JSON.stringify(inputDerivation.original_object_key_orders))throw Error("complete input JSON operation and original key order recomputation");
const checks=[];const need=(ok,label,detail)=>{if(!ok)throw Error(label);checks.push({label,status:"PASS",...(detail===undefined?{}:{detail})})};const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const F=load("A:Candidate:fixture"),W=load("Y:Candidate:input"),wf=load("Y:Candidate:workflow"),gate=load("Y:Candidate:source_gate"),emit=load("Y:Candidate:post_stop_emitter"),closed=load("Y:Candidate:closure").object;
need(W.object.files.length===866&&new Set(W.object.files.map(p=>p.path)).size===866,"all866 unique whole wrapper inputs");
need(eq(W.object.files.slice(0,862),F.object.files),"all862 canonical inputs retain exact identities and order");
need(eq(W.object.files.slice(0,854),load("N:Candidate:fixture").object.files),"original854 core prefix still unchanged");
need(W.object.files.filter(p=>p.path.endsWith(".py")).length===328,"all328 declared Python programs");
need(W.object.complete_wrapper_declared_bytes===W.object.files.reduce((n,p)=>n+p.bytes,0),"exact complete wrapper byte census");
need(eq(W.object.fixture,F.pin)&&eq(W.object.programs.source_controls,F.object.programs.source_controls),"one whole current main SOURCE and fixture");
need(eq(W.object.programs.source_gate,gate.pin)&&eq(W.object.programs.post_stop_emitter,emit.pin),"whole postgate and emitter bound");
need(closed.complete_checkout_rows.length===868&&eq(closed.exact_checkout_paths,load("Y:CheckoutPaths")),"all868 explicit checkout paths closed");
for(const row of closed.complete_checkout_rows)need(row.state==="ABSENT_NEW_PATH"?row.entry===null:row.entry.sha===row.pin.blob_sha,"exact final checkout "+row.pin.path);
need(load("Y:TriggerPaths").length===13,"exact13 independent push triggers");
need(!wf.raw.includes("workflow_dispatch")&&!wf.raw.includes("schedule:")&&!wf.raw.includes("pull_request:"),"only exact new root push activation");
need(wf.raw.includes("    branches:\n      - hia/continuation-20261215\n")&&wf.raw.includes("github.repository == 'TrillionniumFoundation/HeptaTorch' && github.ref == 'refs/heads/hia/continuation-20261215'"),"exact repository and branch job predicate");
need(wf.raw.includes("permissions:\n  contents: read\n")&&!/GITHUB_TOKEN|secrets\.|contents: write/.test(wf.raw),"read-only workflow and no token exposed to SOURCE child");
need(wf.raw.includes("          ref: ${{ github.sha }}")&&wf.raw.includes("          persist-credentials: false")&&wf.raw.includes("          sparse-checkout-cone-mode: false"),"exact current commit checkout without persistent credentials");
need((wf.raw.match(/actions\/checkout@d23441a48e516b6c34aea4fa41551a30e30af803/g)||[]).length===1,"whole original fixed checkout action");
need((wf.raw.match(/actions\/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02/g)||[]).length===1,"one unchanged fixed whole artifact action");
for(const text of ["include-hidden-files: true","if-no-files-found: error","compression-level: 0","  cancel-in-progress: false"])need(wf.raw.includes(text),"retained workflow contract "+text);
need((wf.raw.match(/timeout --signal=TERM --kill-after=30s 600s \/usr\/bin\/python3\.12 -I -B -S/g)||[]).length===1,"exact isolated SOURCE600+30 invocation");
need((wf.raw.match(/timeout --signal=TERM --kill-after=30s 120s \/usr\/bin\/python3\.12 -I -B -S/g)||[]).length===1,"exact isolated postgate120+30 invocation");
need(!wf.raw.includes("--fixture ")&&!wf.raw.includes("--fixture-sha256"),"actual --input CLI of canonical successor used");
for(const role of ["source_controls","source_gate","post_stop_emitter","framed_emitter"]){const p=W.object.programs[role];need(wf.raw.includes(p.sha256+"  "+p.path),"whole executable pin precheck "+role)}
for(const p of [F.pin,W.pin,W.object.execution_contract])need(wf.raw.includes(p.sha256+"  "+p.path),"whole fixed execution input precheck "+p.path);
need(wf.raw.includes('--input-sha256 "'+F.pin.sha256+'"')&&wf.raw.includes('--input-sha256 "'+W.pin.sha256+'"'),"main and postgate caller-bound exact input SHA256");
need((wf.raw.match(/cd "\$task_root"/g)||[]).length===3,"exact repository cwd for all3 whole Python calls");
need((wf.raw.match(/task_scope="\$RUNNER_TEMP\/hia-logical-canonical-admission-source-\$GITHUB_RUN_ID-\$GITHUB_RUN_ATTEMPT"/g)||[]).length===3,"identical fresh scope in all3 retained runner steps");
need(wf.raw.includes('mv -- "$task_stdout" "$task_scope/source.stdout"')&&wf.raw.includes('mv -- "$task_stderr" "$task_scope/source.stderr"'),"complete adjacent process streams moved only after main stopped");
need(wf.raw.includes('if test "$post_bytes" -le 2097152; then\n              cat -- "$task_scope/source-post.stdout"'),"only full bounded emitter stdout reaches console");
need(!/\bhead -|\btail -|\.read\([0-9]+\).*\[:/.test(wf.raw),"no report or console truncation command");
need(W.object.complete_stopped_console_roles.length===20&&new Set(W.object.complete_stopped_console_roles.map(r=>r.role)).size===20&&new Set(W.object.complete_stopped_console_roles.map(r=>r.path)).size===20,"all20 exact unique full output roles");
for(const row of W.object.complete_stopped_console_roles)need(emit.raw.includes("("+JSON.stringify(row.role)+", "+JSON.stringify(row.path)+")"),"exact emitter role "+row.role);
need(emit.raw.includes('assert module.LIMIT == 2 * 1024 * 1024 and module.PREFIX == "OWNED_LEAF"')&&emit.raw.includes('index["partial_JSON_payload_emitted"] is False'),"unchanged original single framed budget and no partial JSON");
need(emit.raw.includes('I["complete_stopped_console_roles"] == [dict(role=name, path=path) for name, path in roles]'),"emitter exact role contract readback");
need(gate.raw.includes('len(registry) == len(W["files"]) == 866')&&gate.raw.includes('F["files"] == W["files"][:862]'),"postgate rejects input count or prefix drift");
need(gate.raw.includes('S.whole(root / pin["path"], pin, MAXIMUM_SOURCE_BYTES)')&&gate.raw.includes('report["complete_inputs_after"][str(root / pin["path"])] == dict(pin=pin, fact=fact)'),"postgate reuses exact source reader and compares every complete physical row");
need(gate.raw.includes('S.validate_complete_report(report, F, lambda pin: read(pin)[0], scope)'),"complete original new SOURCE validator reexecutes on retained original report");
need(gate.raw.includes('((0, "SOURCE-only-package-whole-current-parent"), (2, "SOURCE-only-package-candidate"))'),"exact actual original frontend staging paths");
need(gate.raw.includes("complete26 plus4 actual staging")&&gate.raw.includes('len(rows) == 13'),"whole staging plus13 distinct gate rejections");
need(gate.raw.includes('protocol["complete_original_function_source"] == complete.decode("utf-8", "strict")')&&gate.raw.includes('protocol["original_consumer_result"] == expected'),"whole exact original consumer function and result fields");
need(gate.raw.includes('original_gate["complete_report"] == report_fact')&&gate.raw.includes('original_gate["complete_original_consumer_protocol"] == protocol_fact'),"original child success gate binds complete main and protocol");
need(gate.raw.includes('original_finite_ADMITTED_COMPOSITION_unchanged=None')&&gate.raw.includes('current_common_SOURCE_or_native_gate_granted=False'),"SOURCE postgate cannot confer native qualification");
need(W.object.expected_postprocess_gate_controls===13&&W.object.expected_report.method_controls===322&&W.object.expected_report.current_HELD_guard_controls===34,"correct distinct source and postgate control counts");
need(W.object.post_stop_publication_interface.state==="RESERVED_NOT_ENABLED_IN_THIS_WORKFLOW"&&!W.object.post_stop_publication_interface.current_workflow_does_not_publish_parts===false,"publisher interface reserved without new network effect");
for(const key of ["Y:WorkflowDerivation","Y:GateDerivation","Y:EmitterDerivation"]){const d=load(key),b=await IO.read(d.before),a=await IO.read(d.after);let v=b;for(const e of d.edits){need(v.split(e.old).length-1===e.count,key+" forward exact replacement");v=v.split(e.old).join(e.new)}need(v===a,key+" complete forward bytes");for(let i=d.edits.length-1;i>=0;i--){const e=d.edits[i];need(v.split(e.new).length-1===e.count,key+" inverse exact replacement");v=v.split(e.new).join(e.old)}need(v===b,key+" complete inverse bytes")}
need(load("Y:InputDerivation").full_forward_inverse_verified,"complete canonical JSON input positive and inverse replay");
for(const role of ["source_gate","post_stop_emitter","input","workflow"]){const c=load("Y:Candidate:"+role),raw=await IO.read(c.pin);need(eq(H.identity(raw),{blob_sha:c.pin.blob_sha,bytes:c.pin.bytes,sha256:c.pin.sha256}),"whole new immutable executable/input three identities "+role)}
const previous=load("Y:Candidate:hosted_review").object;
if(checks.length!==985||!eq(checks,previous.results))throw Error("985 independently recomputed predicates differ from original full ordered author review");
return {schema:"heptatorch.canonical-source-independent-hosted-replay.v1",status:"PASS_REEXECUTED_ORIGINAL985_PREDICATES",checks:checks.length,results:checks,original_author_review:load("Y:Candidate:hosted_review").pin,preflight:{...context.preflight,complete_JSON_input_forward_inverse_reexecuted:true},author_results_used_only_after_execution_for_exact_equality:true,actual_CPython:false,native_qualification:false};
}
