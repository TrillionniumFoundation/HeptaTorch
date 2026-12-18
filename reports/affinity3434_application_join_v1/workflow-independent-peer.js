function reviewFinalThreeProfileWorkflow(input, identity) {
  const checks=[];
  const need=(ok,name,detail=null)=>{if(!ok)throw Error(name);checks.push({name,pass:true,detail});};
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),clone=a=>JSON.parse(JSON.stringify(a));
  const expectedBefore={bytes:74509,sha256:"9df11382a151eb5fd868cb446ef5a6b51a441c5b7b5e42d7f10da248c807f736"};
  const expectedAfter={bytes:77633,sha256:"5d46a3fcdb184d44f9beab35d11089074d6f33dc51effaa3e045065f21c795bd"};
  need(eq(identity(input.complete_three_profile_workflow),expectedBefore),"whole previously reviewed35 workflow");
  need(eq(identity(input.complete_final_workflow),expectedAfter),"whole exact final36 workflow");
  const before=JSON.parse(input.complete_three_profile_workflow),after=JSON.parse(input.complete_final_workflow);
  const old=before.jobs.native.steps,steps=after.jobs.native.steps;
  need(old.length===35&&steps.length===36,"only one added step");
  const mapping=[];
  for(let i=1;i<old.length;i++){
    const j=i<22?i:i+1;need(eq(old[i],steps[j]),"complete unchanged original step "+i+" -> "+j);
    mapping.push({original_index:i,current_index:j,whole_step:identity(JSON.stringify(steps[j]))});
  }
  const ns="tools/current_runtime/affinity3434_application_join_v1";
  const unjoined=clone(after);unjoined.jobs.native.steps.splice(22,1);
  const sparse=unjoined.jobs.native.steps[0].with["sparse-checkout"].split("\n");
  need(sparse.filter(x=>x===ns).length===1,"exact join namespace added once to checkout");
  unjoined.jobs.native.steps[0].with["sparse-checkout"]=sparse.filter(x=>x!==ns).join("\n");
  need(unjoined.on.push.paths.filter(x=>x===ns+"/**").length===1,"exact join namespace trigger once");
  unjoined.on.push.paths=unjoined.on.push.paths.filter(x=>x!==ns+"/**");
  need(eq(unjoined,before),"all other complete workflow fields unchanged after removing exact step and two paths");
  const join=steps[22];
  need(join.id==="shared_application_join" && join.if==="always()","readonly join always attempts after applications");
  need(!Object.hasOwn(join,"continue-on-error") && steps.every(s=>!Object.hasOwn(s,"continue-on-error")),
       "all original and new failures remain workflow failures");
  need(steps[21].id==="normal99_application" && steps[23].run.includes("--phase custody "),
       "join exactly between last application and original custody");
  const expectedEnv={LEGACY3434_AFFINITY_ROOT:steps[19].env.LEGACY3434_AFFINITY_ROOT,
    AFFINITY3434_NATIVE22_ROOT:steps[19].env.AFFINITY3434_NATIVE22_ROOT,
    AFFINITY3434_RETAIN_ROOT:steps[20].env.AFFINITY3434_RETAIN_ROOT,
    AFFINITY3434_NORMAL99_ROOT:steps[21].env.AFFINITY3434_NORMAL99_ROOT};
  need(eq(join.env,expectedEnv),"all actual outer evidence roots reuse the application and cold paths exactly");
  need(new Set(Object.values(expectedEnv)).size===4,"three application roots and shared gate remain distinct");
  const expectedPins=JSON.parse(/^expected = (.+)$/m.exec(join.run)[1]);
  need(Object.keys(expectedPins).length===3,"exact three complete join source pins");
  for(const [name,raw]of Object.entries(input.complete_join_files)){
    const path=ns+"/"+name;need(eq(expectedPins[path],identity(raw)),"workflow complete source pin "+name);
  }
  need(eq(Object.keys(input.complete_join_files),["join.py","README.md","manifest.json"]),"complete join input set");
  const manifest=JSON.parse(input.complete_join_files["manifest.json"]);
  for(const name of["join.py","README.md"])need(eq(manifest.files[name],identity(input.complete_join_files[name])),
    "whole manifest noncircular source pin "+name);
  const expectedCLI='python3.12 -I -S -B '+ns+'/join.py --producer-root "$GITHUB_WORKSPACE" --gate-root "$LEGACY3434_AFFINITY_ROOT" --native22-root "$AFFINITY3434_NATIVE22_ROOT" --retained-root "$AFFINITY3434_RETAIN_ROOT" --normal99-root "$AFFINITY3434_NORMAL99_ROOT" --output "$LEGACY3434_AFFINITY_ROOT/application-join"';
  need(join.run.endsWith(expectedCLI+"\n"),"complete exact six-argument readonly CLI");
  need(join.run.split("\n").filter(s=>s.startsWith("python3.12 ")).length===2,"one source preflight and one reader invocation");
  need(join.run.startsWith("set -euo pipefail\nulimit -s 8192\n"),"original strict shell and unchanged stack limit");
  const sourcePredicates=[
    'sys.version_info[:2] == (3, 12)','sys.flags.isolated','sys.flags.no_site',
    'sys.flags.dont_write_bytecode','not sys.flags.optimize','stat.S_ISREG(before.st_mode)',
    'path.resolve(strict=True) != path','opened = os.fstat(stream.fileno())',
    'closed = os.fstat(stream.fileno())','(before, opened, closed, path.lstat())',
    'len(raw) != before.st_size','hashlib.sha256(raw).hexdigest()',
    'compile(raw, str(path), "exec", dont_inherit=True, optimize=0)'];
  for(const text of sourcePredicates)need(join.run.includes(text),"complete source preflight predicate "+text);
  need(!join.run.includes("|| true")&&!join.run.includes("continue-on-error"),"no bypass after preflight or join failure");
  const code=input.complete_join_files["join.py"];
  for(const text of [
    'gate_root.is_dir() and output == gate_root / "application-join"',
    'and not output.exists() and not output.is_symlink()',
    'for root in (producer, *roots.values()))',
    'output.mkdir(parents=False, exist_ok=False)',
    'write_new(output / "report.json", raw)',
    'write_new(output / "summary.json", small)',
    'print(small.decode("ascii"), end="", flush=True)',
    'return 0 if result["all_three_bounded_qualified"] else 1'])
    need(code.includes(text),"full reader output contract "+text);
  need(eq(identity(input.complete_gate_archive),{bytes:8722,sha256:"56987dfdd33abf224291d6a43d6376ced00cdfdfceae7066022e01adc8771580"}),
       "fixed whole original gate archive");
  for(const text of["os.walk(root, followlinks=False)","names = files_below(root)",
    'archive.addfile(member, io.BytesIO(raw))','need(files_below(root) == names,',
    '"complete independent archive readback and unchanged original payload"'])
    need(input.complete_gate_archive.includes(text),"original recursive complete archive: "+text);
  need(!input.complete_gate_archive.includes("application-join"),"original fixed proof emit selection unmodified");
  need(steps[24].run===old[23].run&&steps[25].uses===old[24].uses,
       "original archive and upload run after join and custody unchanged");
  const conditions=[];
  for(const [index,role]of [[19,"native22"],[20,"retained"],[21,"normal99"]]){
    const exact="always() && steps.affinity_cold.outcome == 'success' && steps."+role+"_source.outcome == 'success'";
    need(steps[index].if===exact,"original "+role+" independent application outcome condition");
    for(const cold of [false,true])for(const source of [false,true])for(const earlierFailure of[false,true])
      conditions.push({profile:role,cold_success:cold,own_source_success:source,
        earlier_application_failure:earlierFailure,will_attempt:cold&&source,
        basis:"exact condition has always(), cold and own source only"});
  }
  for(const i of[24,25,26,27,28,29,30,31,32,33,34,35])need(steps[i].if==="always()","all original post-join evidence steps always "+i);
  const phaseCounts={};
  for(const phase of["source","toolchain","linker32","linker16","cold","custody"]){
    const count=steps.filter(s=>typeof s.run==="string"&&s.run.includes("legacy_f32_leaf202_affinity_native3434_v1/run.py --phase "+phase+" ")).length;
    need(count===1,"one unchanged shared native gate phase "+phase);phaseCounts[phase]=count;
  }
  need(after.jobs.native["timeout-minutes"]===360,"original complete job budget");
  need(eq(after.permissions,{contents:"read"})&&after.concurrency["cancel-in-progress"]===false,
       "original readonly repository permission and no cancelling in-flight evidence");
  return {schema:"heptatorch.affinity3434.three-profile-workflow-independent-peer.v1",
    status:"PASS_FINAL_WORKFLOW_SOURCE_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,
    complete_step_mapping:mapping,complete_application_attempt_condition_table:conditions,
    whole_original35:expectedBefore,whole_final36:expectedAfter,complete_join_step:join,
    one_shared_original_phase_set:phaseCounts,
    sole_old_step_change:"step0 adds exact checkout namespace; root trigger adds exact namespace pattern",
    full_archive_includes_join_child_by_source:true,old_emit_names_and_budgets_unchanged:true,
    no_source_pins_or_math_or_application_files_changed:true,
    earlier35_author_result:input.complete_three_profile_author_result,
    Python_executed:false,native_executed:false,Torch_executed:false,
    actual_three_profile_qualification:false,qualification:"HOLD"};
}