(async function reviewIntegratedOperatorProfile(readWholePinnedBlob, identityUTF8) {
  const SPEC = {"input":{"path":"continuation/integrated_operator_profile_v1/input.json","blob_sha":"5e1beee71763ffb3bd3aa7e3986cdbc238b54464","bytes":136247,"sha256":"23c9d122130c6f9453c64c5c043c4963b2146b54fc13849cc7b6fc912280aca6"},"program_derivation":{"path":"continuation/integrated_operator_profile_v1/complete-program-derivation.json","blob_sha":"5cab94a70d0c0551e496e4bf263cddacf1a513de","bytes":218638,"sha256":"14d7cdb69a2dc129cd4dab8c2b3402ea5d2d4c80443522898e76e07fa6828db2"},"readme":{"path":"continuation/integrated_operator_profile_v1/README.md","blob_sha":"46ebb4531f68497ff73ebfb0fb43d6bedcea3d60","bytes":7848,"sha256":"295f16944990f23754e75a59db5747d2b6c354598b171317ec4a346c80a9414d"}};
  const checks = [], whole = [], raw = {}, pins = {};
  function need(ok, label) { if (!ok) throw Error(label); checks.push(label); }
  function canon(value) {
    if (Array.isArray(value)) return value.map(canon);
    if (value && typeof value === "object")
      return Object.fromEntries(Object.keys(value).sort().map(key => [key, canon(value[key])]));
    return value;
  }
  function same(a,b) { return JSON.stringify(canon(a)) === JSON.stringify(canon(b)); }
  function pure(pin) { return {blob_sha:pin.blob_sha, bytes:pin.bytes, sha256:pin.sha256}; }
  function json(value) { return JSON.stringify(canon(value),null,2)+"\n"; }
  async function read(pin) {
    if (Object.hasOwn(raw,pin.path)) {
      need(same(pins[pin.path],pin),"same full descriptor for "+pin.path);
      return raw[pin.path];
    }
    const body=await readWholePinnedBlob(pin);
    need(typeof body==="string" && same(identityUTF8(body),pure(pin)),"complete UTF8 identity "+pin.path);
    raw[pin.path]=body; pins[pin.path]=pin; whole.push(pin); return body;
  }
  function replace(body,before,after,label,count=1) {
    need(typeof before==="string" && before.length>0 && before!==after,"nonempty distinct literal "+label);
    need(body.split(before).length-1===count,"exact before count "+label);
    const result=body.split(before).join(after);
    need(result.split(after).length-1===count && result.split(after).join(before)===body,"complete inverse "+label);
    return result;
  }
  function defs(raw){const starts=[...raw.matchAll(/^(?:(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)\b|if __name__\s*==|[A-Za-z_]\w*\s*(?::[^=\n]+)?=(?!=))/gm)];const out={};for(let i=0;i<starts.length;i++){if(starts[i][1])out[starts[i][1]]=raw.slice(starts[i].index,i+1<starts.length?starts[i+1].index:raw.length).trimEnd()+"\n";}return out;}
  function functions(body) {
    const matches=[...body.matchAll(/^fn ([A-Za-z0-9_]+)\(/gm)], result={};
    for(let i=0;i<matches.length;i++) {
      const name=matches[i][1];
      need(!Object.hasOwn(result,name),"unique fn "+name);
      result[name]=body.slice(matches[i].index,i+1<matches.length?matches[i+1].index:body.length);
    }
    return result;
  }
  function count(body) {
    return {functions:(body.match(/^fn /gm)||[]).length,
            blocks:(body.match(/^block /gm)||[]).length,
            instructions:(body.match(/^  .* = /gm)||[]).length};
  }
  function calls(body) { return [...body.matchAll(/ = call\([^\n]*\) \{"function":"([^"]+)"\}/g)].map(m=>m[1]); }
  function abi(body) {
    const m=/^fn (\w+)\(([^()]*)\) -> \(([^()]*)\) effects\(([^()]*)\)/.exec(body);
    if(!m)throw Error("complete typed function header required");
    return {name:m[1],args:m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],
            results:m[3],effects:m[4].split(",").sort()};
  }
  const I=JSON.parse(await read(SPEC.input));
  need(I.schema==="heptatorch.integrated-operator-profile.input.v1"
       && I.profile==="operator-inputs-gc-f64-leaf-heaviside-power-v1","explicit independent profile");
  need(I.file_count===111 && I.python_count===46 && I.full_file_bytes===23144485,"complete111/46/23144485 contract");
  need(same(I.files.map(p=>p.path),[...new Set(I.files.map(p=>p.path))].sort()),"complete unique declared input order");
  for(let start=0;start<I.files.length;start+=6) {
    const batch=I.files.slice(start,start+6);
    const result=await Promise.allSettled(batch.map(p=>readWholePinnedBlob(p)));
    for(let j=0;j<batch.length;j++) {
      const pin=batch[j], answer=result[j];
      need(answer.status==="fulfilled","whole input read completed "+pin.path);
      const body=answer.value;
      need(typeof body==="string" && same(identityUTF8(body),pure(pin)),"whole input identity "+pin.path);
      need(!Object.hasOwn(raw,pin.path),"no duplicate whole input registration "+pin.path);
      raw[pin.path]=body; pins[pin.path]=pin; whole.push(pin);
    }
  }
  need(I.files.length===I.file_count && I.files.reduce((n,p)=>n+p.bytes,0)===I.full_file_bytes
       && I.files.filter(p=>p.path.endsWith(".py")).length===I.python_count,"complete exact runtime input census");
  const CD=JSON.parse(await read(SPEC.program_derivation));
  const readme=await read(SPEC.readme);
  const fixed=I.integrated_fixed, S=JSON.parse(raw[fixed.source_composition.path]);
  const PI=JSON.parse(raw[fixed.power_input.path]), OI=JSON.parse(raw[fixed.original_power_input.path]);
  const PD=JSON.parse(raw[PI.power_fixed.derivation.path]), L=JSON.parse(raw[fixed.f64_source_binding.path]);
  const LI=JSON.parse(raw[fixed.f64_profile_input.path]), HD=JSON.parse(raw[fixed.heaviside_delta.path]);
  const G=JSON.parse(raw[I.fixed.original_gc_input.path]), C=JSON.parse(raw[I.fixed.original_contract.path]);
  const chain=JSON.parse(raw[I.fixed.composition_derivation.path]), F=JSON.parse(raw[I.fixed.function_packet.path]);
  need(CD.schema==="heptatorch.integrated-operator-profile.complete-program-derivation.v1"
       && same(CD.complete_source_composition,fixed.source_composition),"complete fixed program and source derivations");
  need(same(I.source71,S.after_source71) && same(I.client14,S.after_client14)
       && same(I.after_runtime,S.after_runtime) && same(I.after_counts,S.after_counts),"full final source and client identities");
  need(same(I.parent_source71,PI.parent_source71) && same(I.parent_client14,PI.parent_client14)
       && same(L.source71_before,PI.parent_source71) && same(LI.source71,L.source71_after)
       && same(LI.client14,PI.parent_client14) && same(HD.before_client14,PI.parent_client14),"independent complete source/client baseline domains");
  for(const p of [...PI.files,...OI.files])
    need(I.files.some(q=>same(p,q)),"retained complete parent dependency "+p.path);
  need(same(I.limits,PI.limits) && Object.keys(I.limits).length===14
       && same(I.budgets,PI.budgets) && same(I.retained_files,PI.retained_files),"original14 limits, all phase caps and retained68");
  need(I.budgets.source_seconds===600 && I.budgets.cold_seconds===330 && I.budgets.tool_seconds===120
       && I.budgets.recovery_parent_seconds===2040 && I.budgets.output_tree_bytes===(1<<30),"all original compile/read resource bounds");
  for(const route of CD.program_routes) {
    const before=raw[route.before.path], after=raw[route.after.path];
    let actual=before;
    for(const edit of route.edits)actual=replace(actual,edit.before,edit.after,edit.label,edit.count);
    need(actual===after,"complete program forward "+route.after.path);
    for(const edit of [...route.edits].reverse())actual=replace(actual,edit.after,edit.before,"reverse "+edit.label,edit.count);
    need(actual===before,"complete program inverse "+route.before.path);
    const oldDefs=defs(before), newDefs=defs(after);
    for(const item of route.complete_unchanged_definitions)
      need(oldDefs[item.name]===newDefs[item.name] && same(identityUTF8(newDefs[item.name]),item.identity),
           "complete unchanged producer definition "+item.name);
    need(route.complete_unchanged_definitions.length===40 && route.edits.length===21,"all40 old definitions and21 exact edit groups");
  }
  for(const route of CD.json_routes) {
    const before=JSON.parse(raw[route.before.path]), after=JSON.parse(raw[route.after.path]);
    const expected=JSON.parse(JSON.stringify(before));
    for(const edit of route.fields) {
      need(Object.hasOwn(expected,edit.key)===edit.before_present
           && (!edit.before_present || same(expected[edit.key],edit.before)),"complete prior JSON field "+edit.key);
      if(edit.after_present)expected[edit.key]=edit.after;else delete expected[edit.key];
    }
    need(same(expected,after),"complete input JSON forward");
    for(const edit of [...route.fields].reverse()) {
      if(edit.before_present)expected[edit.key]=edit.before;else delete expected[edit.key];
    }
    need(same(expected,before) && route.fields.length===16,"complete input JSON inverse and exact16 changed fields");
  }
  need(same(CD.complete_input_files,I.files),"all complete runtime descriptors retained in program derivation");
  const b=raw[I.programs.build.path], bd=defs(b), p=raw[fixed.power_build.path], pdefs=defs(p);
  const c=raw[I.programs.source_controls.path], cd=defs(c);
  const constant=name=>{
    const m=new RegExp("^"+name+" = json\\.loads\\(r'''([^]*?)'''\\)","m").exec(b);
    need(!!m,"complete program constant "+name);return JSON.parse(m[1]);
  };
  need(same(constant("INTEGRATED_FIXED"),fixed)
       && same(constant("INTEGRATED_CONTROLS"),I.programs.source_controls)
       && same(constant("INTEGRATED_SCOPE"),I.integrated_scope),"all literal current producer constants equal input");
  need(b.includes('PREFIX = "continuation/integrated_operator_profile_v1/"')
       && b.includes('PROFILE = "'+I.profile+'"'),"explicit current namespace and profile");
  need(bd.bind_inputs.includes("P.bind_inputs(")
       && bd.bind_inputs.includes('repository, repository / pp["path"], pp["sha256"], custody, PI["profile"]')
       && bd.bind_inputs.includes('need(same(I, expected)'),'strict original producer bind on its own input and exact successor');
  need(bd.apply_integrated.includes("P.apply_power(PI, bodies, parent_source, parent_client)")
       && bd.derive_sources.includes("apply_integrated(repository, I, bodies, source, client)"),
       "real corrected parent application and integrated derivation call");
  need(cd.verify_source.includes("power.verify_source(A, parent_input, bodies, source, client,")
       && cd.verify_source.includes("heaviside.run(A, importer, before_client, client, repository)"),
       "original nine-argument power and five-argument Heaviside controls receive final sources/client");
  need(cd.verify_source.includes("original.apply_power(original_input, bodies, baseline, before_client)")
       && cd.verify_source.includes('len(historical) == 5')
       && cd.verify_source.includes('original.replace_whole(actual, following, prior, "retained client inverse")'),
       "five original failure witnesses remain executable SOURCE controls");
  need(bd.source_value.includes('len(integrated_controls["complete_original_power"]["complete_scalar_power_observations"]) == 437')
       && bd.source_value.includes('["complete_public_client_routes"]) == 9')
       && bd.source_value.includes('["complete_original_heaviside"]["total"] == 19'),
       "complete source populations are explicitly required by actual producer");
  const qshape=map=>{
    const result={};for(const pin of Object.values(map)){const k=Object.keys(pin).sort().join(",");result[k]=(result[k]||0)+1;}return result;
  };
  need(same(qshape(PI.parent_source71),{"bytes,sha256":60,"blob_sha,bytes,sha256":11})
       && same(qshape(PI.source71),qshape(PI.parent_source71)),"exact predecessor mixed source identity field sets");
  for(const name of ["parent_source71","source71"])
    need(pdefs.apply_power.includes('set(source) == set(I["'+name+'"])')
         && pdefs.apply_power.includes('for key in I["'+name+'"][name]'),"corrected power exact path and declared-key projection "+name);
  need(pdefs.apply_power.includes('after.count(following) == 1')
       && pdefs.apply_power.includes('after.replace(following, prior, 1) == before')
       && pdefs.replace_whole===defs(raw[fixed.original_power_build.path]).replace_whole,
       "exact client inverse repair and unchanged whole HIA replacement helper");
  let offset=0, original="";
  for(let i=0;i<I.aggregate_parts.parts.length;i++) {
    const row=I.aggregate_parts.parts[i], body=raw[row.pin.path];
    need(row.ordinal===i && row.byte_offset===offset,"contiguous whole6fa part "+i);
    original+=body;offset+=identityUTF8(body).bytes;
  }
  need(I.aggregate_parts.parts.length===21 && same(identityUTF8(original),chain.shared_runtime)
       && same(chain.shared_runtime,F.before_runtime),"all21 exact parts reconstruct complete original6fa");
  let baseline=original;
  for(const r of F.changed_functions)baseline=replace(baseline,r.before_body,r.body,"original inputs "+r.name);
  const added=F.new_functions.map(r=>r.body).join("");baseline+=added;
  need(same(identityUTF8(baseline),chain.inputs_runtime),"complete reachable71ece intermediate");
  for(const r of chain.operator_three_complete_routes)
    baseline=replace(baseline,r.before.body,r.after.body,"original union "+r.name);
  need(same(identityUTF8(baseline),chain.final_runtime),"complete originalacb9 intermediate");
  baseline=replace(baseline,raw[I.fixed.gc_before.path],raw[I.fixed.gc_after.path],"original GC entry");
  need(same(identityUTF8(baseline),S.parent_runtime) && same(S.parent_runtime,L.base_runtime),"complete fixed775ed source");
  let power=baseline;
  for(const r of S.hia_routes.slice(0,2)) {
    need(raw[r.before.path]===r.before_body && raw[r.after.path]===r.after_body,"full pinned power definition "+r.name);
    power=replace(power,r.before_body,r.after_body,r.name);
  }
  need(same(identityUTF8(power),S.power_runtime),"complete independent36fe source");
  const leaf=S.hia_routes[2];
  need(raw[leaf.before.path]===leaf.before_body && raw[leaf.after.path]===leaf.after_body
       && leaf.name===L.function_change.name && leaf.unit==="scan3920v1_18","whole fixed private-leaf route");
  const f64=replace(baseline,leaf.before_body,leaf.after_body,"independent private leaf");
  need(same(identityUTF8(f64),S.f64_runtime),"complete independent2c1c source");
  const combined=replace(power,leaf.before_body,leaf.after_body,"integrated private leaf");
  let alternate=f64;
  for(const r of S.hia_routes.slice(0,2))alternate=replace(alternate,r.before_body,r.after_body,"alternate "+r.name);
  need(combined===alternate && same(identityUTF8(combined),I.after_runtime),"both full HIA orders equal final aggregate");
  let inverse=combined;
  for(const r of [...S.hia_routes].reverse())inverse=replace(inverse,r.after_body,r.before_body,"full inverse "+r.name);
  need(inverse===baseline,"complete inverse to775ed");
  need(replace(combined,leaf.after_body,leaf.before_body,"inverse to power")===power,"complete inverse to36fe");
  let inverseF64=combined;
  for(const r of [...S.hia_routes.slice(0,2)].reverse())inverseF64=replace(inverseF64,r.after_body,r.before_body,"inverse to F64 "+r.name);
  need(inverseF64===f64,"complete inverse to2c1c");
  const beforeFunctions=functions(baseline), afterFunctions=functions(combined);
  const names=Object.keys(beforeFunctions), changed=[];
  need(names.length===4230 && same(names,Object.keys(afterFunctions)),"same complete4230 definitions in original order");
  for(const name of names) {
    need(same(abi(beforeFunctions[name]),abi(afterFunctions[name])),"same ABI "+name);
    if(beforeFunctions[name]!==afterFunctions[name])changed.push(name);
  }
  need(same(changed,S.hia_routes.map(r=>r.name)) && names.length-changed.length===4227,"only three complete HIA definitions changed");
  need(same(count(combined),I.after_counts) && same(count(baseline),S.parent_counts),"full aggregate counts");
  need(S.disjoint_source_proof.complete_parameter_result_and_effect_ABIs_unchanged === true
       && S.disjoint_source_proof.original_power_local_names_and_entry_change.complete_before_header
          ===S.hia_routes[0].before_body.split("\n")[0]
       && S.disjoint_source_proof.original_power_local_names_and_entry_change.complete_after_header
          ===S.hia_routes[0].after_body.split("\n")[0],
       "original pow local names and entry change retained explicitly alongside unchanged ABI types");
  const oldCalls=calls(baseline), newCalls=calls(combined), differences=[];
  need(oldCalls.length===48711 && newCalls.length===48711,"all48711 ordered runtime call sites retained");
  for(let i=0;i<oldCalls.length;i++)if(oldCalls[i]!==newCalls[i])differences.push({index:i,before:oldCalls[i],after:newCalls[i]});
  need(differences.length===1 && differences[0].before==="f64dag_buffer_sum_v1"
       && differences[0].after==="f64dag_buffer_outofplace_sum_v1"
       && F.complete_function_ownership[differences[0].before]==="scan3920v1_18"
       && F.complete_function_ownership[differences[0].after]==="scan3920v1_18",
       "only the existing same-unit private helper call changes; no external relocation is added");
  const sourceMap=JSON.parse(JSON.stringify(PI.parent_source71)),unitRows=[];
  sourceMap["tools/current_runtime/source/runtime.hepta"]=identityUTF8(combined);
  for(const r of S.unit_routes) {
    const before=raw[r.before.path];let after=before;
    for(const f of S.hia_routes)if(r.name.endsWith("/"+f.unit+".hepta"))
      after=replace(after,f.before_body,f.after_body,"complete physical unit "+f.name);
    need(after===raw[r.after.path],"entire resulting physical unit "+r.name);
    const oldFns=functions(before), newFns=functions(after);
    need(same(Object.keys(oldFns),Object.keys(newFns)),"all physical unit signatures retain order "+r.name);
    let definitions=0;
    for(const name of Object.keys(newFns)) {
      need(same(abi(oldFns[name]),abi(newFns[name])),"physical ABI "+r.name+":"+name);
      if(newFns[name].split("\n")[0].endsWith("external()"))
        need(newFns[name]===oldFns[name],"complete import unchanged "+r.name+":"+name);
      else {definitions++;need(newFns[name]===afterFunctions[name],"whole physical definition equals aggregate "+r.name+":"+name);}
    }
    const statistics=count(after);
    need(statistics.functions<=I.limits.functions && statistics.blocks<=I.limits.blocks
         && statistics.instructions<=I.limits.instructions && identityUTF8(after).bytes<=I.limits.source_bytes,
         "all original physical unit capacities "+r.name);
    sourceMap[r.name]=identityUTF8(after);
    unitRows.push({path:r.name,identity:identityUTF8(after),signatures:statistics.functions,definitions,
                   blocks:statistics.blocks,instructions:statistics.instructions});
  }
  const manifest=JSON.parse(raw[S.manifest.power.path]);
  manifest.name+=S.manifest.name_suffix_after_power;
  Object.assign(manifest.runtime,I.after_counts,{sha256:I.after_runtime.sha256});
  for(const row of manifest.units)if(row.name==="scan3920v1_18")row.sha256=sourceMap["tools/current_runtime/source/units/scan3920v1_18.hepta"].sha256;
  need(json(manifest)===raw[S.manifest.after.path] && same(manifest,S.manifest.complete_after)
       && manifest.units.length===53,"entire ordered53-unit manifest");
  sourceMap["tools/current_runtime/source/manifest.json"]=identityUTF8(json(manifest));
  need(same(sourceMap,I.source71) && Object.keys(sourceMap).length===71,"complete71 final source identity map");
  const sourceChanges=Object.keys(sourceMap).filter(n=>!same(sourceMap[n],PI.parent_source71[n])).sort();
  need(same(sourceChanges,S.changed_source_paths) && sourceChanges.length===5,"exact five changed source paths");
  const client={},clientRows=[];
  for(const [name,pin] of Object.entries(I.client_carriers)) {
    client[name]=raw[pin.path];
    need(same(identityUTF8(client[name]),PI.parent_client14[name]),"complete original client "+name);
  }
  for(const route of S.client_routes) {
    const old=client[route.name];
    need(old===raw[route.before.path],"whole client preimage "+route.name);
    let value=replace(old,route.power_literal.before,route.power_literal.after,"power client "+route.name);
    need(value===raw[route.power.path],"whole original power client "+route.name);
    for(const edit of route.heaviside_literals)value=replace(value,edit.before,edit.after,"Heaviside after power "+route.name,edit.count);
    need(value===raw[route.after.path],"whole canonical final client "+route.name);
    let reverse=value;
    for(const edit of [...route.heaviside_literals].reverse())reverse=replace(reverse,edit.after,edit.before,"client reverse Heaviside "+route.name,edit.count);
    reverse=replace(reverse,route.power_literal.after,route.power_literal.before,"client reverse power "+route.name);
    need(reverse===old,"whole two-step client inverse "+route.name);
    let opposite=old;
    for(const edit of route.heaviside_literals)opposite=replace(opposite,edit.before,edit.after,"client other order Heaviside "+route.name,edit.count);
    if(route.name!=="heptatorch/__init__.py") {
      opposite=replace(opposite,route.power_literal.before,route.power_literal.after,"client other order power "+route.name);
      need(opposite===value,"implementation files commute "+route.name);
    }
    client[route.name]=value;clientRows.push({name:route.name,before:identityUTF8(old),after:identityUTF8(value)});
  }
  need(same(Object.fromEntries(Object.entries(client).map(([n,s])=>[n,identityUTF8(s)])),I.client14)
       && Object.keys(client).length===14 && S.unchanged_client_count===11,"complete canonical14 current client");
  need(client["heptatorch/__init__.py"].indexOf("from ._functional_binary import heaviside\n")
       <client["heptatorch/__init__.py"].indexOf("from ._functional_binary import pow\n"),
       "fixed Heaviside then power import/export ordering");
  const objects=JSON.parse(JSON.stringify(PI.unchanged_objects));
  const removed=objects["scan3920v1_18.o"];delete objects["scan3920v1_18.o"];
  need(same(objects,I.unchanged_objects) && same(objects,L.original_objects.after)
       && same({"scan3920v1_18.o":removed},L.original_objects.removed_expectation)
       && Object.keys(objects).length===44,"only unit18 old object removed; all44 remaining identities retained");
  for(const n of ["run_process","elf_header","verify_cold","read_source","materialize","derive_runtime","recovery_selection",
                   "stopped","commands","recovery_terminals","output_tree","read_output_tree","builder_argv","main"])
    need(bd[n]===pdefs[n],"original full producer/read lifecycle "+n);
  need(bd.read_profile.includes('len(changed_units) == 9')
       && bd.build_profile.includes('len(changed_units) == 9')
       && bd.compare_builds.includes('["unchanged_object_count"] == 44')
       && bd.read_profile.includes('all44_original_objects_exact_each')
       && !bd.read_profile.includes('all45_original_objects_exact_each'),"all build and read44/9 result gates propagated");
  need(bd.source_value.includes('external_calls(builder, units) == 22463')
       && bd.verify_cold.includes("relocations")
       && same(I.limits,CD.limits) && same(I.budgets,CD.budgets),"actual whole-unit and ELF relocation gates retained");
  need(readme.includes(SPEC.input.sha256) && readme.includes("No Actions workflow is added")
       && readme.includes("not a freely movable wheel"),"exact runnable input and limited deployment scope documented");
  return {
    schema:"heptatorch.integrated-operator-profile.hosted-source-review.v1",
    status:"PASS_COMPLETE_HOSTED_SOURCE_AND_INTERFACE_REPLAY_ONLY",
    profile:I.profile,input:SPEC.input,complete_source_composition:fixed.source_composition,
    complete_program_derivation:SPEC.program_derivation,
    complete_checks:checks,check_count:checks.length,
    whole_inputs:whole,whole_input_count:whole.length,whole_input_bytes:whole.reduce((n,p)=>n+p.bytes,0),
    complete_source_runtime:identityUTF8(combined),counts:count(combined),
    changed_complete_functions:changed,unchanged_functions:4227,ordered_runtime_call_sites:48711,
    changed_call_site:differences[0],complete_changed_units:unitRows,
    original_power_header_change:S.disjoint_source_proof.original_power_local_names_and_entry_change,
    complete_client_routes:clientRows,source_file_count:71,module_count:53,original_objects:44,
    actual_builder_external_calls_required:22463,client_files:14,
    retained_control_population:{original_actions1_through7:45927,recipes:50,original_actions:183,
      scalar_power:437,ordinary_command:8,ordinary_fill:8,public_power_routes:9,public_heaviside_routes:19,
      retained_source_counterexamples:5},
    actual_CPython:false,actual_HIA_compilation:false,actual_native_application_executed:false,
    actual_Torch:false,native_numeric_qualification:false,full_PyTorch_qualification:false,
    bounds:"This hosted review reads all declared runtime inputs and reconstructs complete aggregates. All53 physical recovered unit checks and native compilation remain executable production gates, not observations made by this review."
  };
})
