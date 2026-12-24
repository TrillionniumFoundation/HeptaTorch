/* Whole bounded Enum fixture correction and exact53 cold cascade review. */
async function runBackwardInputsDTypeFixtureReview(IO,H) {
  const DERIVATION = {"path":"continuation/public_backward_inputs_v1/dtype-fixture-repair-v1/complete-derivation.json","blob_sha":"6f0bdd1abead54314b3e7f4e4b35fc6ae5910e23","bytes":73579,"sha256":"3393033ef379df7946977f5a03a2c95c833f3d7e5dc8f923a5e0c58d5c38ce4b"};
  function canonical(x){return Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;}
  const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  const encode=(x,mode="canonical-indent2")=>JSON.stringify(mode==="ordered-indent2"?x:canonical(x),null,2)+"\n";
  const checks=[], files=new Map(), bodies=new Map();
  function need(ok,id,details){if(!ok)throw Error("dtype fixture review: "+id);checks.push({id,passed:true,...(details===undefined?{}:{details})});}
  async function read(pin){const key=pin.path+"\0"+pin.blob_sha;if(bodies.has(key))return bodies.get(key);
    const raw=await IO.read(pin),got=H.identity(raw);
    need(same(got,Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,pin[k]]))),"whole-three-identities:"+pin.path);
    files.set(key,{path:pin.path,...got});bodies.set(key,raw);return raw;}
  function definitions(raw){const ms=[...raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)[(:]/gm)],d={};
    for(let i=0;i<ms.length;i++){let e=i+1<ms.length?ms[i+1].index:raw.indexOf("\nif __name__",ms[i].index);if(e<0)e=raw.length;d[ms[i][1]]={offset:ms[i].index,body:raw.slice(ms[i].index,e)};}return d;}
  const D=JSON.parse(await read(DERIVATION)), CD=JSON.parse(await read(D.core_derivation));
  need(D.schema==="heptatorch.backward-inputs.dtype-fixture.complete-cascade.v1","complete cascade schema");
  need(D.program_routes.length===7&&D.program_routes.reduce((n,r)=>n+r.edits.length,0)===13,"seven complete programs thirteen literals");
  const programs={};
  for(const route of D.program_routes){
    const before=await read(route.before),after=await read(route.after);let v=before;
    for(const e of route.edits){need(typeof e.old==="string"&&e.old&&typeof e.new==="string"&&e.new&&e.old!==e.new&&Number.isInteger(e.count)&&e.count>0,"strict literal:"+route.name);
      need(v.split(e.old).length-1===e.count,"forward count:"+route.name);v=v.split(e.old).join(e.new);}
    need(v===after,"whole forward:"+route.name);
    for(const e of [...route.edits].reverse()){need(v.split(e.new).length-1===e.count,"inverse count:"+route.name);v=v.split(e.new).join(e.old);}
    need(v===before,"whole inverse:"+route.name);
    need(same(Object.keys(definitions(before)),Object.keys(definitions(after))),"complete function-name order:"+route.name);
    programs[route.name]={before,after,old:definitions(before),now:definitions(after)};
  }
  need(D.complete_unchanged_functions.length===79,"all79 unchanged complete functions");
  for(const f of D.complete_unchanged_functions){const p=programs[f.program],a=p.old[f.name],b=p.now[f.name];
    need(a&&b&&a.body===b.body&&a.offset===f.before_offset&&b.offset===f.after_offset
      &&same(H.identity(a.body),Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,f[k]]))),"complete unchanged:"+f.program+"/"+f.name);}
  const one=D.program_routes.find(r=>r.name==="controls");
  need(one.edits.length===1&&one.edits[0].old==='code = int(getattr(package, spec["dtype"]))'
    &&one.edits[0].new==='code = getattr(package, spec["dtype"]).value'&&one.edits[0].count===1,"only mock code extraction changed");
  const tensor=await read(CD.complete_original_tensor);
  for(const key of ["complete_enum","complete_dtype_aliases","complete_metadata_native"]){const s=CD[key];
    need(tensor.slice(s.offset,s.offset+s.bytes)===s.complete_body&&same(H.identity(s.complete_body),
      Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,s[k]]))),"whole original tensor span:"+key);}
  need(tensor.includes("from enum import Enum\n")&&CD.complete_enum.complete_body.startsWith("class DType(Enum):\n")
    &&!/__int__|__index__/.test(CD.complete_enum.complete_body),"ordinary Enum; no member numeric conversion hooks");
  const enumBody=CD.complete_enum.complete_body,declared=[...enumBody.matchAll(/^    (float32|bool|int64|float64|complex64|complex128) = (\d+)$/gm)].map(m=>[m[1],Number(m[2])]);
  need(same(declared,CD.enum_domain.map(x=>[x.name,x.value]))&&same(CD.enum_domain.map(x=>x.width),[4,1,8,8,8,16]),"all six canonical dtype values and widths");
  need(enumBody.includes('return {0: "f", 1: "?", 2: "q", 4: "d", 7: "ff", 8: "dd"}[self.value]')
    &&enumBody.includes('return struct.calcsize("<" + self.format)'),"complete original width mechanism");
  need(programs.controls.before.includes(CD.complete_original_fixture.complete_body)
    &&same(H.identity(CD.complete_original_fixture.complete_body),Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,CD.complete_original_fixture[k]]))),"full original input observation fixture");
  const fixture=programs.controls.now.input_observation.body;
  for(const line of ['words = [0, 1, int(spec["requires"])] + [0] * 8',
    'words += [100 + args[1], 200 + args[1], 0, 0, width]',
    'need(len(words) == 16, "complete original16-word base metadata")',
    'payload=struct.pack("<16Q", *words)',
    'payload=struct.pack("<5Q", code, width, 1, 1, 0)']){
    need(fixture.includes(line),"unchanged mock metadata:"+line);}
  for(const line of ['expected_typed_bytes = 40 if physical else 32',
    'code, width, incarnation, leaf = struct.unpack("<4Q", typed.payload[:32])',
    'dtype = DType(code)','rank, count, requires = words[:3]',
    'incarnation, *words[11:])'])need(CD.complete_metadata_native.complete_body.includes(line),"exact actual metadata consumer:"+line);
  need(same(D.preserved.case_populations,{original_None_SOURCE:108,input_SOURCE:64,total:172,public_mutants:6,typed_HIA:21,typed_mutants:8,new_plan_cases:35,new_plan_backward:48,old_plan_cases:28,old_plan_backward:46}),"all original finite populations");
  const values={};
  function transform(x,pairs){for(const [a,b]of pairs)if(x&&typeof x==="object"&&!Array.isArray(x)&&same(x,a))return Object.fromEntries(Object.keys(x).map(k=>[k,b[k]]));
    if(Array.isArray(x))return x.map(v=>transform(v,pairs));if(x&&typeof x==="object")return Object.fromEntries(Object.entries(x).map(([k,v])=>[k,transform(v,pairs)]));return x;}
  function census(v,key,byteKey){const ps=v[key];ps.sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);v.file_count=ps.length;v.python_count=ps.filter(p=>p.path.endsWith(".py")).length;v[byteKey]=ps.reduce((n,p)=>n+p.bytes,0);}
  for(const route of D.json_routes){const before=await read(route.before),after=await read(route.after),old=JSON.parse(before),next=transform(old,route.descriptor_pairs);
    census(next,route.sort_array,route.name==="core"?"complete_file_bytes":"full_file_bytes");
    for(const edit of route.other_edits){let cur=next;for(const k of edit.path.slice(0,-1))cur=cur[k];const k=edit.path.at(-1);need(same(cur[k],edit.before),"typed JSON before:"+route.name+"/"+edit.path.join("/"));cur[k]=edit.after;}
    need(encode(next,route.encoding)===after,"whole JSON exact forward:"+route.name);
    let restored=transform(next,route.descriptor_pairs.map(([a,b])=>[b,a]));
    census(restored,route.sort_array,route.name==="core"?"complete_file_bytes":"full_file_bytes");
    for(const edit of route.other_edits){let cur=restored;for(const k of edit.path.slice(0,-1))cur=cur[k];const k=edit.path.at(-1);need(same(cur[k],edit.after),"typed JSON reverse:"+route.name);cur[k]=edit.before;}
    need(encode(restored,route.encoding)===before,"whole JSON exact inverse:"+route.name);
    values[route.name]=next;
  }
  const I=values.core,J=values.cold,W=values.workflow;
  need(same(I.expected_runtime,D.preserved.cold_contract.runtime)&&same(I.runtime_counts,D.preserved.cold_contract.counts)
    &&I.external_source_calls===22396,"whole unchanged HIA runtime identity and exact source counts");
  for(const [n,V,key]of [["core",I,"fixed_dependencies"],["cold",J,"files"],["workflow",W,"files"]]){
    const ps=V[key],r=D.runtime[n];need(ps.length===r.files&&new Set(ps.map(p=>p.path)).size===r.files
      &&ps.filter(p=>p.path.endsWith(".py")).length===r.python&&ps.reduce((a,p)=>a+p.bytes,0)===r.bytes
      &&same(ps.map(p=>p.path),ps.map(p=>p.path).sort()),"complete sorted unique population:"+n);
  }
  const wm=Object.fromEntries(W.files.map(p=>[p.path,p])),jm=Object.fromEntries(J.files.map(p=>[p.path,p]));
  for(const p of I.fixed_dependencies)need(same(wm[p.path],p)&&same(jm[p.path],p),"core closure in both consumers:"+p.path);
  for(const p of J.files)need(same(wm[p.path],p),"whole cold closure in workflow:"+p.path);
  need(same(W.core_input,J.source_input)&&same(W.core_program,I.programs.apply)&&same(J.programs.apply,I.programs.apply)
    &&same(W.programs.source_phase,J.programs.source_phase)&&same(W.programs.cold,J.programs.cold),"actual all caller descriptor interfaces");
  need(programs.controller.after.includes('and I["complete_file_bytes"] == '+I.complete_file_bytes)
    &&same(JSON.parse(programs.source_phase.after.match(/^CORE_INPUT = (.+)$/m)[1]),W.core_input)
    &&same(JSON.parse(programs.source_phase.after.match(/^CORE_APPLY = (.+)$/m)[1]),W.core_program),"all hardcoded input and byte literal identities");
  need(programs.preflight.after.includes('and total == value["full_file_bytes"]'),"preflight checks current exact full bytes without stale total");
  need(same(W.budgets,D.preserved.budgets)&&same(W.deadlines_seconds,D.preserved.deadlines)&&same(W.console,D.preserved.console)
    &&W.console.roles.length===45&&W.console.one_shared_budget_bytes===2097152,"all original budgets and whole45 console roles");
  for(let offset=0;offset<W.files.length;offset+=12){const results=await Promise.allSettled(W.files.slice(offset,offset+12).map(read));for(const result of results)if(result.status!=="fulfilled")throw result.reason;}
  const builder=await read(D.workflow.builder),render=Function(builder+";return renderInputsDTypeFixtureWorkflow")();
  const oldW=D.json_routes.find(r=>r.name==="workflow").before;
  const wf=await render({read},D.workflow.before,W,D.json_routes.find(r=>r.name==="workflow").after,W.programs.syntax_preflight,oldW,D.program_routes.find(r=>r.name==="preflight").before);
  need(wf===await read(D.workflow.after),"whole original workflow exact rendering");
  const oldWF=await read(D.workflow.before);
  const marker="          sparse-checkout: |\n";function blocks(s){const out=[];let at=0;while((at=s.indexOf(marker,at))>=0){let p=at+marker.length,tail=s.slice(p),lines=[];for(const line of tail.split("\n")){if(!line.startsWith("            /"))break;lines.push(line.slice(13));}out.push(lines);at=p;}return out;}
  const bs=blocks(wf),oldbs=blocks(oldWF);
  need(bs.length===2&&bs[0].length===168&&bs[1].length===68&&same(bs[1],oldbs[1])
    &&same(bs[0],[...W.files.map(p=>p.path),D.json_routes.find(r=>r.name==="workflow").after.path,D.workflow.after.path].sort()),"complete168 current and68 retained sparse boundaries");
  need(same(wf.match(/timeout-minutes: \d+/g),oldWF.match(/timeout-minutes: \d+/g))
    &&wf.includes("53-module")===oldWF.includes("53-module"),"original workflow timing and scope unchanged");
  const evidence={};for(const e of D.actual.evidence)evidence[e.role]=await read(e.pin);
  const failed=JSON.parse(evidence["source-core-failure"]);
  need(failed.status==="FAIL_PUBLIC_BACKWARD_INPUTS_SOURCE"&&failed.error_type==="ValueError"
    &&failed.error_message==="complete actual public mode1 routing with exact seed/target/count/retain/mode"
    &&failed.actual_CPython===true&&failed.actual_HIA===false&&failed.actual_Torch===false,"whole captured first generic strict routing failure");
  need(failed.traceback.includes("source_controls.py\", line 340")&&failed.traceback.includes("apply_repair.py\", line 478")
    &&!failed.traceback.includes("TypeError:"),"preserved generic trace; Enum TypeError mechanism is source-derived");
  need(D.actual.complete_roles.length===23&&D.actual.index_only_count===0&&D.actual.missing_roles.length===22
    &&D.actual.caught_TypeError_directly_in_terminal===false,"exact completed capture scope, no invented missing outputs");
  checks.sort((a,b)=>a.id<b.id?-1:a.id>b.id?1:0);
  const list=[...files.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha<b.blob_sha?-1:a.blob_sha>b.blob_sha?1:0);
  return {schema:"heptatorch.backward-inputs.dtype-fixture.complete-review.v1",
    status:"PASS_HOSTED_COMPLETE_LITERAL_CLOSURE_REVIEW_ONLY",checks,check_count:checks.length,
    complete_files:list,complete_file_count:list.length,complete_file_bytes:list.reduce((n,p)=>n+p.bytes,0),
    complete_unchanged_function_count:D.complete_unchanged_functions.length,program_routes:7,literal_groups:13,json_routes:3,
    runtime:D.runtime,actual_failure_observed:failed,source_cause:CD.actual_failure.source_derived_mechanism,
    actual_new_CPython:false,actual_HIA:false,actual_Torch:false,native_numeric_qualification:false,
    fixed_source_population:172,fixed_public_mutants:6,full_PyTorch_qualification:false,
    future_same_job_CPython_required:true,frozen_ordered_retention_gap_preserved:true};
}
