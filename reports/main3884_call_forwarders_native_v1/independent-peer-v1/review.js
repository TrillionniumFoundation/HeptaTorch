function review3908NativeELFStackInterfaces(subject,U) {
  const NS="tools/current_runtime/main3884_call_forwarders_native_v1/";
  const wfPath=".github/workflows/hia-main3884-call-forwarders-native.yml";
  const checks=[], bodies=[], inverse=[];
  const canonical=v=>Array.isArray(v)?"["+v.map(canonical).join(",")+"]":v&&typeof v==="object"?"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}":JSON.stringify(v);
  const eq=(a,b)=>canonical(a)===canonical(b);
  function check(ok,label,details){if(!ok)throw Error("3908 independent source peer: "+label);checks.push({ordinal:checks.length,label,...(details===undefined?{}:{details})});}
  const has=(raw,label,...text)=>check(text.every(s=>raw.includes(s)),label);
  function def(raw,name) {const re=new RegExp("^def "+name+"\\(","m"),m=re.exec(raw);check(!!m,"complete function begins: "+name);const at=m.index,end=raw.indexOf("\ndef ",at+1);return raw.slice(at,end<0?raw.length:end+1);}
  function apply(raw,ledger,label) {
    const original=raw;check(eq(U.identity(raw),ledger.original),label+" whole before");
    for(let i=0;i<ledger.edits.length;i++){
      const e=ledger.edits[i];check((Object.prototype.hasOwnProperty.call(e,"ordinal")?e.ordinal===i:(typeof e.label==="string"&&e.label.length>0&&ledger.edits.filter(r=>r.label===e.label).length===1))&&e.before&&e.after&&raw.indexOf(e.before)===e.at&&raw.lastIndexOf(e.before)===e.at&&eq(U.identity(raw),e.before_source),label+" exact forward context "+i);
      raw=raw.slice(0,e.at)+e.after+raw.slice(e.at+e.before.length);check(eq(U.identity(raw),e.after_source),label+" entire intermediate "+i);
    }
    check(eq(U.identity(raw),ledger.current),label+" whole after");
    let global=raw,coordinates=raw;
    for(const e of [...ledger.edits].reverse()){
      check(global.indexOf(e.after)>=0&&global.indexOf(e.after)===global.lastIndexOf(e.after)&&coordinates.slice(e.at,e.at+e.after.length)===e.after,label+" both inverse contexts");
      global=global.replace(e.after,e.before);coordinates=coordinates.slice(0,e.at)+e.before+coordinates.slice(e.at+e.after.length);
    }
    check(global===original&&coordinates===original,label+" whole global and coordinate inverse");
    inverse.push({name:label,edits:ledger.edits.length,original:U.identity(original),current:U.identity(raw),both_complete_inverses:true});return raw;
  }
  const A=subject.author, P=subject.production, R=subject.roster, parent=A.complete_parent_controller.complete_files;
  check(Object.keys(P).length===20,"all twenty independent production files read whole");
  for(const [path,raw] of Object.entries(P)){
    const row=R.find(r=>r.path===path);check(row&&typeof raw==="string"&&eq(U.identity(raw),{bytes:row.bytes,sha256:row.sha256}),"complete production bytes: "+path);
    bodies.push({path,blob_sha:row.blob,identity:U.identity(raw)});
    if(path.startsWith(NS)){const name=path.slice(NS.length),item=A.complete_candidate_files[name];check(item&&item.complete_source===raw&&eq(item.identity,U.identity(raw)),"author packet equals independent whole file: "+name);}
  }
  const file=n=>P[NS+n], C=JSON.parse(file("contract.json")), Q=JSON.parse(file("source-qualification.json")), plan=JSON.parse(A.complete_source_plan), WF=P[wfPath];
  const expectedLimits={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:33554432,image_bytes:16777216,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096};
  check(eq(C.limits,expectedLimits)&&eq(C.limits,A.complete_parent_controller.complete_native_limits),"all original native resource limits unchanged");
  check(eq(C.source_partition_limits,A.complete_parent_controller.complete_source_limits)&&eq(C.source_packing_limits,{functions:65,instructions:3600,blocks:1000}),"distinct original source and packing limits unchanged");
  check(C.functions===3908&&C.units===64&&C.cold_builds===2&&C.total_native_defined_functions===3936,"actual candidate census bound in contract");
  check(C.expected_application_compiler_linker_children===2*(C.units+1)&&C.expected_application_compiler_linker_children===130&&C.current_fresh_linker_native_children===8,"130 runtime native children and eight fresh linker children are separate");
  check(C.native_tool_timeout_seconds===120&&C.current_runtime_image===null&&C.actual_native_identity===null&&C.current_runtime_stack===null&&C.runtime_qualified===false,"no anticipated current native image or stack; original timeout");
  check(C.native_execution_enabled===false&&C.source_preflight_qualification_required===true&&C.behavior_qualification_pending===true&&C.performance_qualification_pending===true,"draft disabled and numeric/performance qualification pending");
  check(eq(C.source_preflight_actual_receipt,Q)&&Q.actual_CPython_source_report_qualification===false&&Q.complete_reports_independently_received===false&&Q.qualification==="HOLD"&&Q.current_native_image===null&&Q.complete_original_reports.length===0,"source qualification pending, not replaced by official success");
  check(Q.source_publication==="3d0a00ea6dab5a34c67dcb9399724001f7681098"&&eq(Q.source,C.candidate)&&eq(Q.Owner_source,C.Owner_source)&&eq(Q.RNG_source,C.RNG_source),"current source and unchanged support identities");
  check(C.Owner_source.bytes===26483&&C.Owner_source.sha256==="09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"&&C.RNG_source.bytes===23515,"original current Owner and RNG retained");
  check(eq(C.original_global_source_prediction,{threshold:32768,predicate:"external_calls < 32768",external_calls:32732,accepted:true})&&eq(C.parent_original_global_source_prediction,{threshold:32768,predicate:"external_calls < 32768",external_calls:40265,accepted:false}),"strict source threshold retained and old refusal not reclassified");
  for(const [name,chains] of Object.entries(A.complete_derivation_chains)){
    let raw=name==="source_preflight.py"?A.complete_original_forwarder_source_verifier:parent[name].complete_source;
    for(let i=0;i<chains.length;i++)raw=apply(raw,chains[i],name+" stage "+i);
    check(raw===file(name),"entire derived file equals independent production "+name);
  }
  for(const name of ["linker.py","native_build.py","custody.py"]){
    const ledgers=A.complete_derivation_chains[name];check(ledgers.length===1&&ledgers[0].edits.length===1&&ledgers[0].edits[0].before.length===64&&ledgers[0].edits[0].after.length===64,name+" only common-source SHA changed; complete existing predicates preserved");
  }
  check(file("native-build-edits.json")===parent["native-build-edits.json"].complete_source&&file("qualified-linker.json")===parent["qualified-linker.json"].complete_source,"original recorded-builder ledger and actual streamed-linker qualification byte-identical");
  const append=A.complete_ELF_readback_append,elf=file("relocations.py");
  check(eq(U.identity(elf),append.current)&&eq(U.identity(elf.slice(0,append.at)),append.original)&&elf.slice(append.at)===append.complete_append,"ELF readback is exact append to independently read core");
  check(elf.slice(0,append.at)+append.complete_append===elf,"entire readback append inverse");
  check(plan.units_planned===64&&plan.unit_roster.length===64&&plan.total_native_defined_functions===3936&&plan.global_exports===3919&&plan.total_call_sites===43583&&plan.predicted_external_call_sites===32732,"full frozen plan census, no original mapping reused");
  check(plan.complete_unit_call_metrics.length===64&&plan.complete_unit_call_metrics.reduce((n,r)=>n+r.all_call_sites,0)===43583&&plan.complete_unit_call_metrics.reduce((n,r)=>n+r.predicted_external_call_sites,0)===32732,"all actual source call multiplicities, not distinct dependency edges");
  check(eq(U.identity(plan.manifest_raw),plan.manifest_identity)&&eq(JSON.parse(plan.manifest_raw),plan.manifest),"whole manifest identity and decoded value independently agree");
  for(const row of plan.unit_roster){
    check(row.source.bytes<=C.limits.source_bytes&&row.signatures<=256&&row.blocks<=2560&&row.instructions<=8192,"native unit resource envelope: "+row.name);
  }
  const common=file("common.py"),cold=file("cold.py"),run=file("run.py"),source=file("source.py"),receipt=file("source_receipt.py"),builder=file("native_build.py"),linker=file("linker.py"),archive=file("archive.py");
  has(common,"runtime admission requires native enable and actual source qualification","contract[\"native_execution_enabled\"] is True","contract[\"source_preflight_qualification_required\"] is True","current == original and fact == self.facts[path]");
  has(builder,"entire original builder limits, tools, support and exact inverse ledger remain","original.module()","common.apply_edits(","recorded_builder","Owner_support_source","LIMITS");
  has(cold,"unchanged native/receipt acceptance functions are actually called","check_receipt, check_partition, check_native = old.check_receipt, SOURCE_MODULE.check_partition, old.check_native","check_native(native, contract)","check_receipt(");
  has(cold,"actual65-child argv/tool/timeout predicates","len(report[\"processes\"]) == 65","row[\"environment\"] == {\"PATH\": \"\"}","row[\"timeout_seconds\"] == 120","row[\"argv\"] == [str(tool)]");
  has(cold,"new audit after whole native reports and exact A/B actual comparison","audits[side] = ELF_MODULE.audit(","audits[\"a\"][\"complete_forwarder_frame_records\"] == audits[\"b\"][\"complete_forwarder_frame_records\"]","audits[\"a\"][\"original_machine_stack\"] == audits[\"b\"][\"original_machine_stack\"]","actual_ELF_relocation_rows_per_cold=32732","actual_numeric_or_performance_qualification_pending=True");
  has(linker,"same-workspace fresh original receipts, eight children and distinct cold products","module.build_receipt(stream_root, label, cfg)","fresh_candidate_native_children=8","(lp[\"st_dev\"], lp[\"st_ino\"]) != (rp[\"st_dev\"], rp[\"st_ino\"])","reports[\"cold-a\"][\"native\"] == reports[\"cold-b\"][\"native\"] == qualification[\"native\"]");
  has(linker,"historical53-child behavior remains historical and actual fresh evidence separate","(18, 24, 11, 22, 53)","historical_native_processes_received=65","current_native_executed=False","current_application_executed=False","per_object32768_native_extreme_executed");
  has(source,"source admission preserves original118 physical inputs and207 current inputs","len(prepared[\"original_parent_inputs\"]) == 118","len(before[\"complete_inputs\"]) == 207","prepared[\"original_parent_inputs\"] == expected_parent_rows","complete_original_parent_report","sys_argv_restored=True");
  has(source,"source admission full raw/canonical facts and actual zero-child source checks","identity(facts_raw) == contract[\"current_facts_raw\"]","identity(facts_canonical) == contract[\"current_facts_canonical\"]","independent[\"processes\"] == [] and independent[\"units\"] == []","actual_ELF_relocations_received=False");
  has(receipt,"actual-source gate binds entire original reports and official tuple","PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_SOURCE_REPORTS_ONLY","complete_reports_independently_received","complete_original_reports","official/run","original_global_prediction_accepted");
  has(elf,"all canonical original sections and complete EOF","table + 9 * 64 == len(raw)","sections[0] == (0,) * 10","names_bytes == 86","metadata_at == rela_at + rela_bytes and stack_at == metadata_at + metadata_bytes","complete_sections=[list(row) for row in sections]");
  has(elf,"all exact PLT32/-4 imported rows and original call operands","kind == 4 and addend == -4","offset > previous","raw[text_at + offset - 1] == 0xe8","b\"\\0\\0\\0\\0\"","complete_relocation_rows=rows","dict(sorted(actual.items())) == dict(sorted(expected.items()))");
  has(elf,"complete ordinary source occurrence count and unchanged parser","builder.parse_source(source, unit=True)","for name_bytes in builder.CALL.findall(body):","count += 1","expected[target] += 1","sum(expected.values()) == metrics[name][\"predicted_external_call_sites\"]");
  has(elf,"no source estimate accepted in place of actual ELF population","len(original_report[\"units\"]) == 64","external_calls += detail[\"actual_relocation_count\"]","external_calls == EXPECTED_EXTERNAL_CALLS","external_calls < GLOBAL_LIMIT","EXPECTED_EXTERNAL_CALLS = 32732");
  has(elf,"original machine inspector and longest computation are used without replacement","stack.inspect(source, raw)","complete_stack = stack.longest(inspected)","complete_stack[\"maximum_path_bytes\"] <= contract[\"limits\"][\"stack_path_bytes\"]","complete_stack[\"required_stack_bytes\"] <= contract[\"limits\"][\"stack_bytes\"]","complete_stack[\"reserved_helper_and_startup_bytes\"] == contract[\"limits\"][\"stack_reserve_bytes\"]");
  has(elf,"24 real added frames and complete path map retained","len(names) == 24 and len(set(names)) == 24","complete_actual_record=frame","complete_original_stack=complete_stack","actual_numeric_or_performance_claimed=False");
  has(elf,"entire actual audit and bound raw objects re-read","read(directory / \"relocation-audit.json\", expected[\"report\"])","read(directory / (unit[\"name\"] + \".o\"), row[\"object\"])","source_fact == row[\"source_physical\"] and object_fact == row[\"object_physical\"]","summary == expected");
  const inspector=A.complete_original_stack_inspector;
  check(eq(U.identity(inspector),C.base_inputs["tools/stack_budget/inspect_stack.py"])&&inspector===parent["inspect-stack.py"].complete_source,"whole unmodified original stack inspector pinned");
  has(inspector,"original decoded frame/callpath semantics include real per-call frame overhead","frame==declared_frame==(slots+2)*16+576","weights[key]=0 if record['imported'] else record['decoded_frame']+16","assert len(results)==len(edges),'source call graph cycle'","'reserved_helper_and_startup_bytes':4096","'required_stack_bytes':maximum+4096","'per_function_path_bytes'");
  const writer=A.complete_original_module_writer,adapt=A.complete_original_stack_adapter;
  has(writer,"original compiler actual external relocations are PLT32 with signed -4","if get(w, record + 8) == 3:","(get(w, target + 288) << 32) | 4","emit8(o, w, 18446744073709551612)","get(w, record) - 64");
  has(adapt,"original stack adaptation establishes exact nine-section names/layout","assert len(names) == 86 and names.index(b'.hia.stack') == 75","'write4(o, 60, 262152)', 'write4(o, 60, 262153)'","4294967371, 0, stack, headers - stack, 0, 8, 0");
  has(archive,"whole evidence archive survives any later inline-size refusal","complete-evidence.tar.gz","independent_every_payload_readback=True","export_reports(root, output)","MAX_FILE = 16 << 20","MAX_SELECTED = 64 << 20","MAX_ENCODED = 4 << 20","RAW_PART = 900000","MAX_STREAM = 1 << 20","CHUNK = 16384");
  check(archive.indexOf('save(output / "complete-archive.json", result)')<archive.indexOf("    export_reports(root, output)"),"archive and whole-manifest persisted before inline export");
  has(archive,"full actual relocation reports and all failure selectors included","\"relocation-audit.json\"","root.rglob(\"*-failure.json\")","root.rglob(\"failure.txt\")","total_encoded += len(encoded_plan)","C.need(total_encoded <= MAX_ENCODED","for member, role, raw, compressed, encoded in streams:");
  const W=A.complete_workflow_result;
  check(W.complete_workflow===WF&&W.disabled===true&&W.native_steps===15&&W.original_seven_phases_preserved===true,"entire disabled15-step workflow equals separate frozen production");
  check(W.complete_candidate_header+W.complete_step_derivations.map(r=>r.complete_after).join("")===WF,"workflow reconstructed from complete header and every complete step");
  check(W.complete_step_derivations.length===15&&WF.includes('    if: "false"')&&!/^    env:/m.test(WF),"job disabled and no job-level runner context environment");
  check(Object.keys(W.complete_pins).length===270,"complete original270 workflow input identities");
  for(const [path,raw] of Object.entries(P)){if(path===wfPath)continue;check(eq(W.complete_pins[path],U.identity(raw)),"workflow binds full production input "+path);}
  const phases=["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold"];
  check(eq([...WF.matchAll(/run\.py --phase ([a-z-]+)/g)].map(m=>m[1]),[...phases,"custody"]),"seven ordered normal phases plus separate always custody");
  check(WF.includes('--contract-sha256 '+U.identity(file("contract.json")).sha256)&&WF.includes('assert contract[\'native_execution_enabled\'] is True')&&WF.includes('assert contract[\'source_preflight_actual_receipt\'][\'complete_reports_independently_received\'] is True'),"activation requires updated full contract, actual source receipt and its exact CLI SHA");
  for(const name of ["custody","archive","upload","retry"]){const step=W.complete_step_derivations.find(r=>r.complete_after.includes('id: "'+name+'"'));check(step&&step.complete_after.includes('if: "always()'),"always-attempted failure preservation step "+name);}
  has(WF,"isolated CPython, original job budget, read-only workflow","python3.12 -I -S -B","timeout-minutes: 360","contents: \"read\"");
  const normalRaw=run.match(/^NORMAL = [^\n]+/m)?.[0];check(normalRaw&&phases.every(n=>normalRaw.includes('"'+n+'"')),"original run registry normal phase order source");
  has(run,"actual root registry records phase failure without promotion","controller-failure.txt","old.check_receipt(prior[\"process_receipt\"], root / \"processes\" / required)","old.check_receipt(receipt, directory)","status=\"FAIL\"");
  return {schema:"heptatorch.main3908.independent-native-ELF-stack-source-peer.v1",status:"PASS_FINITE_SOURCE_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,complete_production_inputs:bodies,complete_small_derivation_replays:inverse,
    conclusions:{confirmed_production_interface_defects:[],source_gate_strict_external_calls:32732,strict_threshold:32768,remaining_accepted_calls:35,objects:64,actual_runtime_children_required:130,fresh_linker_children_required:8,current_native_execution_enabled:false,
      whole_ELF_rows_required_on_each_side:true,original_native_and_machine_stack_predicates_preserved:true,source_receipt_activation_required:true,full_failure_archive_preserved_before_inline_export:true},
    scope:{Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,actual_ELF_objects_read:false,current_source_reports_received:false,large_source_emission_replayed:false,author_691_controls_reexecuted:false,new_behavior_or_performance_qualification:false,source_only:true},
    remaining_actual_obligations:["Receive and bind complete3908 actual CPython source reports and official metadata before enabling the job.","Actually run both64-object cold builds and all130 runtime children plus8 fresh linker-build children.","Receive and independently verify every complete32732-row ELF report, every original machine frame and full stack path.","Receive complete failure/archive custody if original inline caps refuse.","Run unchanged behavioral cases and comparable performance separately; this native build gate grants neither."]};
}