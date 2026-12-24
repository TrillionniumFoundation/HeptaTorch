async function reviewTruthOwner(S) {
  const checks=[],cache=new Map();
  function need(ok,name,detail={}) { checks.push({name,status:ok?"PASS":"FAIL",...detail}); if(!ok)throw Error(name); }
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  async function read(p) {
    const key=p.path+"@"+p.blob_sha;
    if(!cache.has(key)) {
      const raw=await S.read(p);
      need(same(S.identity(raw),id(p)),"whole:"+p.path,{bytes:p.bytes});
      cache.set(key,{pin:p,raw});
    }
    return cache.get(key).raw;
  }
  const E=JSON.parse(await read(S.entry));
  const W=JSON.parse(await read(E.workflow_input)),wf=await read(E.workflow);
  for(const p of W.files)await read(p);
  const registry=new Map(W.files.map(p=>[p.path,p]));
  need(registry.size===W.files.length&&W.files.length===W.complete_input_files,"unique whole current registry");
  need(W.files.filter(p=>p.path.endsWith(".py")).length===W.complete_python_files,"exact compiled current Python population");
  need(W.files.reduce((n,p)=>n+p.bytes,0)===W.full_file_bytes,"whole current source byte total");
  need(W.files.every(p=>p.bytes<=1048576&&Number.isSafeInteger(p.bytes)),"actual common complete-source cap retained");
  for(const [role,p]of Object.entries({...W.programs,...W.inputs}))need(same(p,registry.get(p.path)),"bound-role:"+role);
  for(const role of ["truth","core","recovery","outer_source","original_cold"]) {
    const I=JSON.parse(await read(W.inputs[role]));
    for(const p of I.files||I.fixed_dependencies)need(same(p,registry.get(p.path)),"closure:"+role+":"+p.path);
  }
  const T=JSON.parse(await read(W.inputs.truth)),K=JSON.parse(await read(W.inputs.recovery));
  const core=JSON.parse(await read(W.inputs.core)),oldCold=JSON.parse(await read(W.inputs.original_cold));
  need(Object.keys(T.client).length===14&&T.files.length===29,"original complete truth14 and29 registry unchanged");
  need(core.expected_external_calls===22176&&core.original_counts.external_calls===22154,"whole declared old and new external calls");
  need(same(W.retained_files,K.retained_files)&&W.retained_files.length===68,"exact original68 retained carriers");
  need(same(W.retained_standalone_python,[K.fixed.restore.path]),"only complete retained restore Python compiled");
  need(W.retained_commit===K.retained_commit&&W.retained_tree===K.retained_tree,"fixed retained checkout ancestry");
  const proof=JSON.parse(await read(E.derivation));
  const coldProof=JSON.parse(await read(proof.cold_complete_route));
  const parserProof=JSON.parse(await read(proof.suite_complete_route));
  async function replay(beforePin,afterPin,edits,label) {
    const before=await read(beforePin),after=await read(afterPin);
    let value=before;
    for(const [i,e]of edits.entries()){
      const a=e.before,b=e.after;
      need(typeof a==="string"&&typeof b==="string"&&a!==b&&Number.isSafeInteger(e.count||1)&&(e.count||1)>0,label+":typed:"+i);
      need(value.split(a).length-1===(e.count||1),label+":forward-count:"+i);
      if(e.offset_bytes!==undefined)need(S.identity(value.slice(0,value.indexOf(a))).bytes===e.offset_bytes,label+":exact-offset:"+i);
      value=value.split(a).join(b);
    }
    need(value===after,label+":whole-forward");
    for(const [i,e]of [...edits].reverse().entries()){
      need(value.split(e.after).length-1===(e.count||1),label+":inverse-count:"+i);
      value=value.split(e.after).join(e.before);
    }
    need(value===before,label+":whole-inverse");
  }
  await replay(coldProof.before,coldProof.after,coldProof.ordered_literal_edits,"cold");
  await replay(parserProof.original_suite,parserProof.after,parserProof.edits,"parser");
  await replay(proof.emitter_route.before,proof.emitter_route.after,proof.emitter_route.ordered_literal_edits,"emitter");
  for(const row of proof.complete_preserved_functions) {
    const before=await read(row.before_program),after=await read(row.after_program),n=row.complete_function.bytes;
    const a=before.slice(row.before_offset_bytes,row.before_offset_bytes+n),b=after.slice(row.after_offset_bytes,row.after_offset_bytes+n);
    need(a===b&&same(S.identity(a),row.complete_function),"complete-preserved-function:"+row.function);
  }
  for(const row of proof.original_native_callbacks) {
    const raw=await read(row.program),body=raw.slice(row.offset_bytes,row.offset_bytes+row.complete_function.bytes);
    need(same(S.identity(body),row.complete_function)&&body.startsWith("def "+row.function+"("),"whole-original-native-callback:"+row.function);
  }
  const prefix=proof.whole_original_truth_reader_prefix;
  need((await read(prefix.before_program)).slice(0,prefix.bytes)===(await read(prefix.after_program)).slice(0,prefix.bytes),"whole original stopped truth reader prefix");
  const build=Function((await read(proof.workflow_builder))+";return buildWorkflow")();
  need(build(W)===W.workflow_template,"entire generated workflow template");
  need(wf===W.workflow_template.split("@TRUTH_OWNER_INPUT_SHA256@").join(E.workflow_input.sha256),"entire exact workflow/input substitution");
  const sparse=[...wf.matchAll(/^          sparse-checkout: \|\n((?:            \/[^\n]+\n)+)/gm)].map(m=>m[1].trimEnd().split("\n").map(s=>s.trim().slice(1)));
  const current=[...W.files.map(p=>p.path),W.self_path,W.workflow_path],retained=W.retained_files.map(p=>p.path);
  need(sparse.length===4,"four exact checkout lists");
  for(let i=0;i<4;i++)need(same(sparse[i],i%2===0?current:retained)&&new Set(sparse[i]).size===sparse[i].length,"exact-sparse:"+i);
  need(wf.includes("  source:\n    runs-on: ubuntu-24.04-arm")&&wf.includes("  native:\n    runs-on: ubuntu-24.04"),"ARM SOURCE and native x86 jobs");
  need(!/^    env:/m.test(wf)&&!wf.includes("schedule:")&&!wf.includes("actions: write"),"no job runner env and no unrelated mutations or schedule");
  const runs=[...wf.matchAll(/        run: \|\n((?:          [^\n]*\n)+)/g)].map(m=>m[1]);
  need(runs.length===6&&runs.every(x=>x.length<=21000),"all six bounded shell run bodies");
  const native=await read(W.programs.native),controller=await read(W.programs.controller);
  const reader=await read(W.programs.reader),source=await read(W.programs.source),suite=await read(W.programs.suite),cold=await read(W.programs.cold);
  need(native.includes('N.one_case(C, S, H, OWNER, binary, expected["sha256"], output, case)')&&!native.includes("N.main("),"original complete79 function actual invocation");
  need(native.includes('qualified = E.read_cold(C, F, root, W, repair, cold)')&&native.includes('C.physical(binary, expected)'),"new image from complete current two-cold result");
  need(!native.includes("4f35983")&&native.includes('original_image_identity_used_as_acceptance": False'),"no old native image qualification transfer");
  need(native.includes('C.load_inputs(root, root / Tpin["path"], Tpin["sha256"])')&&native.includes('C.load_package(root, T)'),"original a1bc truth client loaded without materializer substitution");
  need(controller.includes('str(output / "recovery/hardsigmoid-client14")')&&controller.includes('W["inputs"]["truth"]')===false,"core recovery client never fed into truth client");
  need(controller.indexOf('if args.mode == "native":')<controller.indexOf('execute("cold"')&&controller.indexOf('execute("cold"')<controller.indexOf('execute("truth-native"'),"same-job SOURCE before two colds before original79");
  need(controller.includes('native_numeric_qualification=False,\n                      primary=')&&controller.includes('report["native_numeric_qualification"] = False'),"all failure or retention paths withdraw qualification");
  need(source.includes("encoder.encode_packet(commands)")&&source.includes('len(positives) == 13 and len(refused) == 19'),"actual original encoder parser32 SOURCE");
  need(source.includes("old_source.run(C, root, T, actual_input")&&source.includes("new_suite.source_cases(root, T, package)"),"original79 SOURCE and unchanged successor79 executed");
  need(suite.includes('signature == expected and reserved == int(versioned)')&&suite.includes('(not versioned or count == 1)'),"exact original versioned profile predicates");
  need(cold.includes('if name != "owners":')&&cold.includes('source_report["external_calls"] == 22176')&&cold.includes('C["counts"]["external_calls"] == 22154'),"one changed object and exact physical relocation successor");
  need(cold.includes("all51_unchanged_objects_exact=True")&&cold.includes('A.same(B["limits"], C["limits"]) and len(B["limits"]) == 14'),"original51 full objects and all14 limits retained");
  need(reader.includes('current_source_receipts(C, root, W, report["all_fixed_inputs_after"], report["workflow_input"])'),"complete stopped current source receipts");
  need(reader.includes('len({(rows[i]["pointer"], rows[i]["length"], rows[i]["live"])')&&reader.includes('type(row["live"]) is int and row["live"] == 1'),"whole Owner pointer length live exact current gates");
  need(W.scope.original_truth_cases===79&&W.scope.original_truth_operations===395&&W.scope.original_fresh_native_processes===158,"all original cases and replay processes");
  need(W.scope.owner_source_controls===400&&W.scope.parser_controls===32,"complete new SOURCE populations");
  need(W.phase_deadlines.recovery===2040&&W.phase_deadlines.original_restore===600&&W.phase_deadlines.original_builder===330&&W.phase_deadlines.truth_native===2040&&W.phase_deadlines.original_native_request===10,"original nested supervision budgets");
  const roles=W.emitter_roles;
  need(roles.length===126&&new Set(roles.map(x=>x[0])).size===126&&W.console_byte_budget===2097152,"complete126 roles and original2MiB console bound");
  need(roles.filter(x=>x[0].startsWith("native-case-")).length===79,"every original case failure report in bounded emitter roster");
  return {schema:"heptatorch.truth-owner.hosted-construction-review.v1",status:"PASS_COMPLETE_HOSTED_INTERFACE_AND_BYTE_REVIEW_ONLY",checks,check_count:checks.length,
    whole_inputs:[...cache.values()].map(x=>x.pin),whole_input_count:cache.size,whole_input_bytes:[...cache.values()].reduce((n,x)=>n+x.pin.bytes,0),
    current_fixed_inputs:W.complete_input_files,current_python_files:W.complete_python_files,retained_checkout_files:68,current_checkout_files:current.length,
    actual_CPython:false,actual_HIA_compilation:false,actual_truth79:false,actual_Torch:false,native_qualification_granted:false};
}
