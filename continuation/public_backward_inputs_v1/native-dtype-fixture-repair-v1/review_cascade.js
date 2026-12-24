async function reviewBackwardInputsFixtureCascade(IO,H,input){
  const checks=[],files=new Map(),raws=new Map();
  function same(a,b){if(typeof a!==typeof b||Array.isArray(a)!==Array.isArray(b))return false;if(a===null||b===null||typeof a!=="object")return a===b;const x=Object.keys(a),y=Object.keys(b);return x.length===y.length&&x.every(k=>Object.hasOwn(b,k)&&same(a[k],b[k]));}
  function need(ok,name){if(!ok)throw Error(name);checks.push(name);}
  function id(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  async function read(p){let s=raws.get(p.blob_sha);if(s===undefined)s=await IO.read(p);need(same(H.identity(s),id(p)),"whole:"+p.path+":"+p.blob_sha);raws.set(p.blob_sha,s);files.set(p.path+"\n"+p.blob_sha,p);return s;}
  const d=JSON.parse(await read(input.derivation));
  need(d.schema==="heptatorch.public-backward-inputs.native-source-fixture-cascade.v1","cascade schema");
  const baseCode=await read(d.baseline_sealed_review.entry);
  const base=await Function(baseCode+";return runBackwardInputsNativeEntry")()(IO,H);
  need(base.checks===1567||base.checks?.length===1567,"complete original1567 checks replayed");
  const baseD=JSON.parse(await read(d.baseline_complete_derivation));
  const wheel=JSON.parse(await read(baseD.whole_runtime.wheel_original_transport));
  let joined="";for(const p of wheel.parts)joined+=await read(p);
  need(same(H.identity(joined),id(wheel.logical_original)),"complete original wheel four-part transport");
  raws.set(wheel.logical_original.blob_sha,joined);
  const sr=JSON.parse(await read(d.source_fixture_ready)),sourceReviewCode=await read(sr.review.program);
  const sourceResult=await Function(sourceReviewCode+";return reviewOrderedDTypeFixture")()(IO,H,sr.derivation);
  need(JSON.stringify(sourceResult,null,2)+"\n"===await read(sr.review.finding),"complete ordered SOURCE370 replay");
  const beforeByName=new Map(),afterByName=new Map();
  for(const route of d.code_routes){
    const before=await read(route.before),after=await read(route.after);let cur=before;
    for(const e of route.edits){need(Number.isSafeInteger(e.count)&&e.count>0&&e.old&&e.new&&e.old!==e.new&&cur.split(e.old).length-1===e.count,"literal forward:"+route.name);cur=cur.split(e.old).join(e.new);}
    need(cur===after,"whole code forward:"+route.name);
    for(const e of [...route.edits].reverse()){need(cur.split(e.new).length-1===e.count,"literal inverse:"+route.name);cur=cur.split(e.new).join(e.old);}
    need(cur===before,"whole code inverse:"+route.name);
    if(route.after.path.endsWith(".py")){
      const ia=before.search(/^(?:def|class) /m),ib=after.search(/^(?:def|class) /m);
      need(ia>=0&&ib>=0&&before.slice(ia)===after.slice(ib),"every full callable and class byte unchanged:"+route.name);
    }
    beforeByName.set(route.name,{pin:route.before,raw:before});
    afterByName.set(route.name,{pin:route.after,raw:after});
  }
  need(d.code_routes.length===8&&d.code_routes.reduce((n,r)=>n+r.edits.length,0)===13,"exact8 code routes13 literal groups");
  function transform(v){
    if(v&&typeof v==="object"&&!Array.isArray(v)&&typeof v.path==="string"&&typeof v.blob_sha==="string"){const m=d.mapping.find(m=>same(v,m.before));if(m)return JSON.parse(JSON.stringify(m.after));}
    if(Array.isArray(v))return v.map(transform);
    if(v&&typeof v==="object")return Object.fromEntries(Object.entries(v).map(([k,v])=>[k,transform(v)]));
    return v;
  }
  function jsonReplay(root,ops,reverse){const value=JSON.parse(JSON.stringify(root));for(const op of reverse?[...ops].reverse():ops){let at=value;for(const k of op.path.slice(0,-1))at=at[k];const key=op.path[op.path.length-1];need(same(at[key],reverse?op.new:op.old),"complete JSON endpoint:"+op.path.join("/"));at[key]=JSON.parse(JSON.stringify(reverse?op.old:op.new));}return value;}
  const jsons={};
  for(const route of d.json_routes){
    const beforeRaw=await read(route.before),afterRaw=await read(route.after),before=JSON.parse(beforeRaw),after=JSON.parse(afterRaw);
    need(JSON.stringify(jsonReplay(before,route.operations,false),null,2)+"\n"===afterRaw,"whole JSON forward:"+route.name);
    need(JSON.stringify(jsonReplay(after,route.operations,true),null,2)+"\n"===beforeRaw,"whole JSON inverse:"+route.name);
    const expected=transform(before);
    if(expected.files){expected.files.sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);expected.full_file_bytes=expected.files.reduce((n,p)=>n+p.bytes,0);}
    if(route.name==="NativeW")expected.source_gate.core_registry_bytes=sourceResult.current_runtime.bytes;
    need(same(expected,after),"only mapped complete pins and exact census changed:"+route.name);
    jsons[route.name]={before,after,pin:route.after};
  }
  need(d.json_routes.length===3&&d.json_routes.reduce((n,r)=>n+r.operations.length,0)===79,"exact3 JSON routes79 operations");
  const W=jsons.NativeW.after,BW=jsons.NativeW.before,J=jsons.NativeColdInput.after,NI=jsons.Native35Input.after,OI=JSON.parse(await read(W.core_input));
  need(same(W.core_program,OI.programs.apply)&&same(NI.dependencies.core,W.core_program)&&same(NI.dependencies.core_input,W.core_input),"one exact source producer/input across native and workflow");
  need(same(W.native_input,jsons.Native35Input.pin)&&same(W.native_program,NI.programs.native)&&same(W.cold_input,jsons.NativeColdInput.pin),"exact complete native/cold input identities");
  need(same(J.source_input,W.core_input)&&same(J.programs.apply,W.core_program)&&same(J.programs.source_phase,W.programs.source_phase)&&same(J.programs.cold,W.programs.cold),"complete cold/source bindings");
  for(const [label,rows,count,python,bytes] of [["source",OI.fixed_dependencies,147,80,OI.complete_file_bytes],["cold",J.files,152,84,J.full_file_bytes],["workflow",W.files,200,118,W.full_file_bytes]]){
    need(rows.length===count&&new Set(rows.map(p=>p.path)).size===count&&same(rows.map(p=>p.path),rows.map(p=>p.path).sort()),"complete sorted unique "+label);
    need(rows.filter(p=>p.path.endsWith(".py")).length===python&&rows.reduce((n,p)=>n+p.bytes,0)===bytes,"complete population bytes "+label);
    for(const p of rows)await read(p);
  }
  const wfFiles=new Map(W.files.map(p=>[p.path,p])),coldFiles=new Map(J.files.map(p=>[p.path,p]));
  for(const p of [...Object.values(NI.dependencies),...Object.values(NI.programs),...Object.values(W.programs),W.core_input,W.core_program,W.native_input,W.native_program,W.cold_input,...J.files])need(same(wfFiles.get(p.path),p),"actual whole runtime visibility:"+p.path);
  for(const p of [...OI.fixed_dependencies,W.core_input,...Object.values(J.programs)])need(same(coldFiles.get(p.path),p),"actual cold complete closure:"+p.path);
  const n=afterByName.get("Native35Candidate").raw,f=n.match(/^FIXED = (\{[\s\S]*?\n\})\nREPORT_LIMIT_BYTES/m);
  need(f&&same(JSON.parse(f[1]),NI.dependencies),"native declared FIXED exact complete input");
  for(const name of ["NativeSourcePhase","NativeCold"]){const raw=afterByName.get(name).raw;for(const [key,pin] of [["CORE_INPUT",W.core_input],["CORE_APPLY",W.core_program]]){const m=raw.match(new RegExp("^"+key+" = ([^\\n]+)\\n","m"));need(m&&same(JSON.parse(m[1]),pin),"actual Python "+name+" "+key);}}
  const q=afterByName.get("NativeCold").raw.match(/^SOURCE_READER = ([^\n]+)\n/m);
  need(q&&same(JSON.parse(q[1]),W.programs.source_phase),"actual cold complete stopped source reader");
  for(const k of ["budgets","deadlines_seconds","execution","phase_order","public_context_fields","retained_commit","retained_tree","retained_files","scope","reference_families","phase_deadlines_seconds","native_images","numeric_population"])need(same(W[k],BW[k]),"unchanged complete gate:"+k);
  need(same(W.console.roles,BW.console.roles)&&W.console.role_count===357&&W.console.one_shared_budget_bytes===2097152,"all357 console roles and one2MiB budget");
  need(same(W.source_gate.complete_final_client14,BW.source_gate.complete_final_client14)&&same(OI.expected_client14,W.source_gate.complete_final_client14),"whole unchanged final14");
  need(same(W.source_gate.runtime,BW.source_gate.runtime)&&same(OI.expected_runtime,W.source_gate.runtime),"whole unchanged d570 HIA");
  need(W.source_gate.complete_core_physical_fact_domain===402&&W.source_gate.complete_output_files===170,"original complete source output/fact domain");
  const builder=await read(d.workflow.builder),wf=await read(d.workflow.after),oldWF=await read(d.workflow.before);
  const rendered=await Function(builder+";return renderBackwardInputsNativeWorkflow")()(IO,d.workflow.template,W,d.workflow.input,d.workflow.original_input,d.workflow.original_preflight);
  need(rendered===wf,"entire workflow generated from unchanged original cold template");
  const marker="          sparse-checkout: |\n";
  const a=wf.indexOf(marker)+marker.length,b=wf.indexOf("      - name: Check out fixed versioned",a);
  const current=wf.slice(a,b).split("\n").filter(x=>x.trim()).map(x=>x.trim().slice(1));
  need(same(current,[...W.files.map(p=>p.path),d.workflow.input.path,d.workflow.after.path].sort())&&current.length===202,"complete202 exact current paths");
  const r1=wf.indexOf(marker,b)+marker.length,r2=wf.indexOf("      - name: Allocate fresh",r1);
  const retained=wf.slice(r1,r2).split("\n").filter(x=>x.trim()).map(x=>x.trim().slice(1));
  need(same(retained,W.retained_files.map(p=>p.path))&&retained.length===68,"all68 retained paths in exact original order");
  const oldR1=oldWF.indexOf("      - name: Check out fixed versioned"),oldR2=oldWF.indexOf("      - name: Allocate fresh",oldR1);
  need(oldWF.slice(oldR1,oldR2)===wf.slice(b,r2),"complete original retained checkout byte unchanged");
  need(wf.split(d.workflow.input.sha256).length-1===3&&wf.split(W.programs.syntax_preflight.sha256).length-1===1,"all3 complete workflow input SHA bindings and actual preflight hash");
  need(!wf.includes(jsons.NativeW.before.core_input.path)&&!wf.includes(jsons.NativeW.before.native_program.path),"new producer and native path everywhere in exact current workflow");
  return {schema:"heptatorch.public-backward-inputs.native-fixture-complete-review.v1",status:"PASS_COMPLETE_HOSTED_SOURCE_FIXTURE_CASCADE",derivation:input.derivation,baseline_original_review:{checks:1567,finding:d.baseline_sealed_review.finding,complete_replay_equal:true},ordered_source_review:{checks:sourceResult.checks,finding:sr.review.finding,complete_replay_equal:true},checks:checks.length,complete_checks:checks,whole_files:[...files.values()],whole_bytes:[...files.values()].reduce((n,p)=>n+p.bytes,0),runtime:{files:200,python:118,bytes:W.full_file_bytes},all_original_function_bodies_unchanged:true,workflow_generated_complete_equal:true,actual_CPython:false,actual_HIA:false,actual_Torch:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
}
