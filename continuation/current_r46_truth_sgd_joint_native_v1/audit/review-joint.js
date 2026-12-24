async function review(A, read, identity) {
  const checks=[], bodies=new Map(), seen=new Map();
  const need=(value,name,detail=null)=>{if(!value)throw Error(name+" "+JSON.stringify(detail));checks.push({name,detail});};
  const id=(p)=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.entries(x).sort(([a],[b])=>a.localeCompare(b)).map(([k,v])=>[k,canon(v)])):x;
  const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
  async function whole(p){if(bodies.has(p.blob_sha))return bodies.get(p.blob_sha);const raw=await read(p);need(eq(identity(raw),id(p)),"whole immutable original",{path:p.path,identity:id(p)});bodies.set(p.blob_sha,raw);seen.set(p.blob_sha,p);return raw;}
  async function object(p){return JSON.parse(await whole(p));}
  function count(s,x){return s.split(x).length-1;}
  function def(raw,name){
    const lines=raw.split("\n"),at=lines.findIndex(x=>x.startsWith("def "+name+"("));
    need(at>=0,"complete declaration exists",name);
    let end=at+1;while(end<lines.length&&(!lines[end].trim()||/^[ \t]/.test(lines[end])))end++;
    return lines.slice(at,end).join("\n").replace(/\n+$/,"")+"\n";
  }
  async function route(pin) {
    const D=await object(pin),before=await whole(D.before),after=await whole(D.after);
    let s=before;
    for(let k=0;k<D.ordered_literal_edits.length;k++){const e=D.ordered_literal_edits[k];need(eq(Object.keys(e).sort(),["count","new","old"])&&Number.isInteger(e.count)&&e.count===1&&e.old!==e.new,"complete strict literal",k);need(count(s,e.old)===1,"forward exact occurrence",{path:D.after.path,k});s=s.replace(e.old,e.new);}
    need(s===after,"complete forward bytes",D.after);
    for(let k=D.ordered_literal_edits.length-1;k>=0;k--){const e=D.ordered_literal_edits[k];need(count(s,e.new)===1,"inverse exact occurrence",{path:D.after.path,k});s=s.replace(e.new,e.old);}
    need(s===before,"complete inverse bytes",D.before);
    return {before,after,D};
  }
  const I=await object(A.input),W=await whole(A.workflow),closure=await object(A.closure);
  need(I.schema==="heptatorch.r46-joint.current-native-input.v1","exact current joint schema");
  need(W===I.workflow_template.split("@JOINT_INPUT_SHA256@").join(A.input.sha256),"whole workflow input substitution");
  need(count(I.workflow_template,"@JOINT_INPUT_SHA256@")===2,"two exact acyclic input bindings");
  need(I.workflow_path===A.workflow.path&&I.self_path===A.input.path,"actual self paths");
  need(I.files.length===103&&I.retained_files.length===95,"complete two fixed source populations");
  for(const p of [...I.files,...I.retained_files])await whole(p);
  const current=new Map(),retained=new Map();
  for(const [name,rows,map]of [["current",I.files,current],["retained",I.retained_files,retained]]){
    for(const p of rows){need(!map.has(p.path)&&eq(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"]),"complete unique "+name+" pin",p.path);map.set(p.path,p);}
  }
  for(const [role,p]of Object.entries(I.programs))need(eq(current.get(p.path),p),"exact whole program role",role);
  for(const [role,p]of Object.entries(I.inputs))need(eq(current.get(p.path),p),"exact whole input role",role);
  const D={};for(const [role,p]of Object.entries(I.inputs)){D[role]=await object(p);if(role!=="materializer")for(const row of D[role].files)need(eq(current.get(row.path),row),"entire parent input preserved",{role,path:row.path});}
  for(const p of D.recovery.retained_files)need(eq(retained.get(p.path),p),"complete retained source carrier",p.path);
  for(const p of D.materializer.files)need(eq(retained.get(p.path),p),"complete retained original merger",p.path);
  const C=await object(D.cold.contract);
  need(eq(C.after_source70,D.recovery.source70)&&eq(D.cold.source70,D.recovery.source70)&&Object.keys(C.after_source70).length===70,"whole same recovered70 source");
  need(eq(C.after_client14,D.recovery.hardsigmoid_client14)&&eq(C.after_client14,D.cold.hardsigmoid_client14)&&eq(C.after_client14,D.materializer.source_carrier_hardsigmoid_client14),"whole actual Hardsigmoid14 domain");
  need(eq(D.materializer.expected_integrated_client14,D.sgd_native.native.client14_before)&&Object.keys(D.sgd_native.native.client14_before).length===14,"whole distinct integrated14 SGD domain");
  for(const image of [C.image,D.truth.native_image,D.sgd_native.native.image,D.materializer.native_image])need(eq(image,I.native_image),"same complete cold/worker image",image);
  need(I.native_image.bytes===16101376&&I.native_image.sha256==="4f35983dd2950ea45eb3306043797018ad8e3d88cbe8e0092545560129668747","fixed4f image");
  need(Object.keys(C.limits).length===14&&Object.keys(C.products).length===56&&C.counts.external_calls===22154,"all original limits products relocations");
  const cold=await route(A.cold_derivation),outer=await route(A.outer_derivation),emitter=await route(A.emitter_derivation);
  for(const name of cold.D.complete_original_helpers_preserved)need(def(cold.before,name)===def(cold.after,name),"whole original cold helper",name);
  for(const name of ["process_row","process_table","execute","supervise_parent"])need(def(outer.before,name)===def(outer.after,name),"whole original supervision helper",name);
  const cs=s=>s.slice(s.indexOf("class ProcessTree:"),s.indexOf("\nPUBLIC_CONTEXT_FIELDS"));
  need(cs(outer.before)===cs(outer.after),"whole exact original ProcessTree");
  for(const name of emitter.D.whole_original_helpers)need(def(emitter.before,name)===def(emitter.after,name),"whole original complete framed emitter helper",name);
  need(eq(I.public_fields,["GITHUB_ACTIONS","GITHUB_REPOSITORY","GITHUB_REF","GITHUB_WORKFLOW","GITHUB_JOB","GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_WORKSPACE","RUNNER_TEMP"]),"ten actual public fields");
  need(outer.after.includes("PUBLIC_CONTEXT_FIELDS = "+JSON.stringify(I.public_fields)),"exact selected public environment");
  need(I.outer_deadlines_seconds.recovery===2040&&D.recovery.retained_restore_timeout_seconds===600,"recovery outer covers inner600 plus full readback");
  need(I.original_builder_deadline_seconds===330&&D.cold.original_builder_deadline_seconds===330,"original builder330 bound");
  const controller=await whole(I.programs.controller),reader=await whole(I.programs.reader),source=await whole(I.programs.outer_source),actor=await whole(D.outer_source.programs.actor),mat=await whole(I.programs.materializer);
  const retain=(raw,text,label)=>need(count(raw,text)===1,label,text);
  retain(controller,'execute("recovery", documents["recovery"]["programs"]["recover"], "recovery", 2040,',"actual complete recovery parent2040");
  need(count(controller,'for label in ("cold-a", "cold-b"):')===2,"cold construction and separate complete post-run verification loops");
  need(controller.includes('I["programs"]["cold"], "cold", 2040')&&controller.includes('all_fresh_SOURCE_gates_before_HIA'),"SOURCE before all cold/native execution");
  need(controller.indexOf('all_fresh_SOURCE_gates_before_HIA')<controller.indexOf('execute("recovery"')&&controller.indexOf('for label in ("cold-a", "cold-b")')<controller.indexOf('execute("current-client"')&&controller.indexOf('execute("current-client"')<controller.indexOf('native_failures = []'),"actual SOURCE recovery cold merger worker order");
  need(controller.includes('signal.signal(signal.SIGTERM, terminated)')&&controller.includes('raise KeyboardInterrupt("current joint controller received SIGTERM")')&&controller.includes('current joint phase cancellation preserved:'),"SIGTERM enters original process-tree finally");
  need(controller.includes('native_failures.append(label)')&&controller.includes('complete original cold verification repeated after all workers'),"independent workers and post-run cold recheck");
  need(controller.includes('left == right')&&controller.includes('lf["stat"]["st_ino"] != rf["stat"]["st_ino"]'),"complete separate cold product bytes and inodes");
  need(source.includes('with concurrent.futures.ThreadPoolExecutor(max_workers=2)')&&source.includes('S.supervise_parent(command, case / "runner", 600')&&source.includes('S.execute(command, case / "runner", 3'),"real production supervisor and separate SOURCE short deadlines");
  need(actor.includes('subprocess.Popen(command, stdin=subprocess.DEVNULL, env=BASE, start_new_session=True)')&&actor.includes('assert set(os.environ) == set(BASE) | set(PUBLIC)'),"real independent SOURCE leaf sessions and exact selected environment");
  need(source.includes('(True, False, 600.0, 2040.0, 0, 2041)')&&source.includes('not directory.exists()'),"actual typed production deadline refusals");
  need(mat.includes('materializer.materialize(T / prefix, Path(a.parent), O, Path(a.binary))')&&mat.includes('I["standalone_python_modules"]'),"actual original full materializer with fragment-aware compile");
  for(const token of ["suite.expected_operation","suite.parse_requests","owner.descriptor_only_contract","lzma.LZMADecompressor","complete_original_owners","controller.stopped_worker","fresh == p[\"complete_stopped_readback\"]"])need(reader.includes(token),"whole stopped semantic consumer",token);
  need(reader.includes('report["complete_compiled_python"] == [p for p in value["files"]')&&reader.includes('report["complete_source_report"]'),"extended native51 same-process SOURCE scope retained");

  const sparse=[...W.matchAll(/^          sparse-checkout: \|\n((?:            \/[^\n]+\n)+)/gm)].map(m=>m[1].trimEnd().split("\n").map(x=>x.slice(13)));
  need(sparse.length===2,"two exact sparse checkout lists");
  need(eq(sparse[0],[...I.files.map(p=>p.path),I.self_path,I.workflow_path]),"all105 exact current checkout paths");
  need(eq(sparse[1],I.retained_files.map(p=>p.path)),"all95 exact retained checkout paths");
  need(W.includes("ref: "+I.retained_commit)&&W.includes("ref: $"+"{{ github.sha }}"),"both explicit checkout commits");
  need(W.startsWith("name: "+I.workflow_name+"\n")&&W.includes("  native:\n    runs-on: ubuntu-24.04"),"real exact workflow/job/x86 runtime");
  need(!W.includes("runner.temp")&&!/^    env:/m.test(W)&&W.includes('"$RUNNER_TEMP/heptatorch-r46-truth-sgd-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"'),"actual legal step-bound scope");
  need(W.includes('>> "$GITHUB_ENV"')&&W.includes('> "$JOINT_SCOPE/controller.stdout" 2> "$JOINT_SCOPE/controller.stderr"'),"complete controller streams and actual step scope");
  need(W.includes("include-hidden-files: true")&&W.includes("path: $"+"{{ env.JOINT_SCOPE }}"),"whole original hidden and ordinary outputs retained");
  need(W.includes("permissions:\n  contents: read")&&!W.includes("contents: write"),"no external ref mutation authority");
  const blocks=[...W.matchAll(/^        run: \|\n((?:          [^\n]*\n)+)/gm)].map(m=>m[1]);
  need(blocks.length===3,"three bounded shell entries");
  need(I.workflow_job_timeout_minutes===300&&I.outer_phase_deadline_sum_seconds===12600&&W.includes("timeout-minutes: 300"),"job leaves full termination/readback/archive margin beyond summed outer phase deadlines");
  for(const b of blocks)need(b.length<21000,"actual run-block size",b.length);
  const emitterRaw=await whole(I.programs.emitter),rm=/^ROLES = ([^\n]+)$/m.exec(emitterRaw);need(!!rm,"complete emitter roles");
  const roles=JSON.parse(rm[1]);need(roles.length===72&&new Set(roles.map(x=>x[0])).size===72,"all72 original-file roles");
  need(emitterRaw.includes("CONSOLE_LIMIT = 2097152")&&emitterRaw.includes("LIMIT = CONSOLE_LIMIT - 16384")&&emitterRaw.includes('root.rglob("*")'),"single bounded console and complete artifact census");
  for(const label of I.phase_order)for(const leaf of["runner.json","runner.stdout","runner.stderr"])need(roles.some(x=>x[1]==="run/supervision/"+label+"/"+leaf),"complete phase file retention",{label,leaf});
  for(const key of ["truth-native/report.json","truth-native/source/report.json","sgd-native/qualification.json","sgd-native/source-controls/source-report.json","cold-a/native/build.json","cold-b/native/build.json","current-client/SOURCE_PROOF.json"])need(roles.some(x=>x[1]==="run/"+key),"complete actual original result role",key);
  need(eq(closure.base,A.base)&&closure.current_complete_paths.length===105&&closure.retained_complete_paths.length===95,"exact declared current and main tree closure");
  const expectedCurrent=[...I.files,A.input,A.workflow];
  need(eq(closure.current_complete_paths.map(x=>x.expected),expectedCurrent),"ordered current closure includes self/WF");
  for(const row of closure.current_complete_paths){
    if(row.existing)need(row.existing.sha===row.expected.blob_sha&&row.existing.type==="blob"&&row.mode==="existing_exact","exact existing current tree blob",row.expected.path);
    else need(row.mode==="new_absent","precisely new current path",row.expected.path);
  }
  need(eq(closure.retained_complete_paths.map(x=>x.expected),I.retained_files),"ordered retained95 closure");
  for(const row of closure.retained_complete_paths)need(row.entry.sha===row.expected.blob_sha&&row.entry.type==="blob","exact fixed main tree blob",row.expected.path);
  const runtimeUnique=new Map([...I.files,A.input,A.workflow,...I.retained_files].map(p=>[p.blob_sha,p]));
  need(eq(closure.whole_original_source_body_reads,{count:runtimeUnique.size,bytes:[...runtimeUnique.values()].reduce((n,p)=>n+p.bytes,0)}),"all actual current runtime whole-read totals");
  const plan=await object(D.truth.cases);
  need(plan.cases.length===79&&plan.expected_returns===55&&plan.expected_ambiguity_errors===24,"complete original truth79 finite scope");
  const sgdPlan=await object(D.sgd_native.programs.native_cases);
  need(sgdPlan.cases.filter(x=>x.phase==="before").length===2&&sgdPlan.cases.filter(x=>x.phase==="after").length===26,"actual original SGD2 plus26 finite scope");
  need(D.sgd_native.files.length===51&&D.sgd_source.files.length===43,"separate complete SOURCE/native input domains");
  return {schema:"heptatorch.r46-joint.complete-hosted-review.v1",status:"PASS_COMPLETE_SOURCE_AND_INTERFACE_REVIEW_ONLY",
    checks:checks.length,whole_unique_bodies:seen.size,whole_unique_bytes:[...seen.values()].reduce((n,p)=>n+p.bytes,0),
    current_checkout_paths:105,retained_checkout_paths:95,exact_ordered_workflow_phases:I.phase_order,
    complete_derivation_routes:3,literal_groups:cold.D.ordered_literal_edits.length+outer.D.ordered_literal_edits.length+emitter.D.ordered_literal_edits.length,
    complete_unchanged_original_cold_helpers:11,complete_original_ProcessTree_preserved:true,
    console_roles:72,combined_console_bytes:2097152,
    actual_CPython_SOURCE_executed:false,actual_HIA_compile_or_native_executed:false,full_PyTorch_qualification:false,
    all_complete_body_identities:[...seen.values()],complete_checks:checks};
}
