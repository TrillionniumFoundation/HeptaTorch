function reviewMain3908Generator131Sources(input,U){
  const checks=[], id=s=>U.identity(s), eq=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
  function sort(v){if(Array.isArray(v))return v.map(sort);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,sort(v[k])]));return v}
  function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error("Generator131 source review: "+label)}
  function has(s,part,label){need(s.includes(part),label)}
  function defs(raw){const rows=[...raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)[(:]/gm)],out={};for(let i=0;i<rows.length;i++)out[rows[i][1]]=raw.slice(rows[i].index,i+1<rows.length?rows[i+1].index:raw.length);return out}
  function changed(before,after){const a=defs(before),b=defs(after);need(eq(Object.keys(a),Object.keys(b)),"complete top-level definition names/order preserved");return Object.keys(a).filter(k=>a[k]!==b[k])}
  function single(raw,a,b){need(raw.split(a).length===2,"one exact authored correction anchor");return raw.replace(a,b)}
  need(input.schema==="heptatorch.main3908.generator131.full-source-review-input.v1","fixed finite source review schema");
  const p=input.complete_sources,c=JSON.parse(input.complete_contract),T=new Function(input.complete_patch_generator+";return createMain3908Generator131PatchTools;")()(U);
  need(c.native_execution_enabled===false&&c.actual_source_qualification===null&&c.qualification==="HOLD","native execution explicitly disabled");
  need(c.canonical800_unchanged===true&&c.variant.original_cold_objects===64&&c.variant.qualification_objects===64,"independent source-only variant; original64 preserved");
  need(c.separate_preparation_ledger.processes===9&&c.separate_preparation_ledger.original11_compile_events===0&&c.separate_preparation_ledger.original71_tool_probe_events===0,"nine-process preparation is disjoint from original ledger");
  need(eq(Object.keys(p).sort(),Object.keys(c.package_inputs).sort()),"complete package contract population");
  for(const [name,raw] of Object.entries(p)){
    need(typeof raw==="string"&&/^[\x00-\x7f]*$/.test(raw),"complete ASCII source "+name);
    need(eq(id(raw),{bytes:c.package_inputs[name].bytes,sha256:c.package_inputs[name].sha256}),"whole package identity "+name);
  }
  for(const [name,row] of Object.entries(c.repository_inputs)){
    need(/^[0-9a-f]{40}$/.test(row.blob_sha)&&/^[0-9a-f]{64}$/.test(row.sha256)&&Number.isSafeInteger(row.bytes)&&row.bytes>0,"fixed repository input locator metadata "+name);
  }
  for(const [name,row] of Object.entries(input.complete_external_sources)){
    need(typeof row.complete_source==="string"&&eq(id(row.complete_source),row.identity),"whole independently retained interface source "+name);
    if(row.path){const pin=c.repository_inputs[row.path];need(pin&&pin.bytes===row.identity.bytes&&pin.sha256===row.identity.sha256,"retained interface equals contract "+name)}
  }
  const common=p["common.py"],commonSHA=id(common).sha256;
  for(const name of ["preparation.py","preparation_readback.py","bridge.py","source.py","run.py","check_source.py"]){
    need(p[name].split('COMMON_SHA = "'+commonSHA+'"').length===2,"one current common consumer "+name);
  }
  need(eq(c.Python_files,Object.keys(p).filter(n=>n.endsWith(".py")).sort()),"all actual Python source files listed");
  const currentPatch=T.derive(input.complete_patch_input),declared=JSON.parse(p["source-edits.json"]);
  need(eq(currentPatch,declared),"complete source generator reproduces every original/current byte and inverse");
  need(eq(id(p["bridge.py"]),declared.bridge_identity),"source adapters pin complete actual bridge");
  const patchRows=[];
  for(const [name,row] of Object.entries(declared.complete_ledgers)){
    const actual=T.apply(row.complete_before,row.edits);need(eq(actual,row),"full multi-edit and coordinate inverse "+name);
    need(input.complete_patch_input.complete_original_sources[name]===row.complete_before,"complete canonical800 parent "+name);
    const before=input.complete_original740[name],canonical=input.canonical800_ledgers[name];let raw=before;
    need(eq(id(before),canonical.original),"full frozen740 identity "+name);
    for(const edit of canonical.edits){
      let cursor=0,result="";
      for(const at of edit.offsets_before){need(raw.slice(at,at+edit.before.length)===edit.before,"exact740-to800 coordinate "+name);result+=raw.slice(cursor,at)+edit.after;cursor=at+edit.before.length}
      raw=result+raw.slice(cursor);
    }
    need(raw===row.complete_before&&eq(id(raw),canonical.derived),"original canonical successor entire derivation "+name);
    patchRows.push({name,before:row.before,after:row.after,edits:row.edits.length,complete_inverse:true});
  }
  const newRun=declared.complete_files["run.py"],newAdmission=declared.complete_files["admission.py"],newProcesses=declared.complete_files["processes.py"];
  const oldRun=declared.complete_ledgers["run.py"].complete_before,oldAdmission=declared.complete_ledgers["admission.py"].complete_before,oldProcesses=declared.complete_ledgers["processes.py"].complete_before;
  const allowedRun=["package","tensor_owner","entry59","main"];
  need(eq(changed(oldRun,newRun).filter(n=>n!=="main").sort(),allowedRun.filter(n=>n!=="main").sort()),"only declared run definitions excluding terminal main wrapper");
  const oldBodies=defs(oldRun),newBodies=defs(newRun);
  for(const name of ["oracle24","native11","require_children","snapshot_sources"]){
    if(Object.hasOwn(oldBodies,name))need(oldBodies[name]===newBodies[name],"whole original numerical/child body "+name);
  }
  need(eq(changed(oldAdmission,newAdmission),["admit"]),"only original admission definition changed");
  need(eq(changed(oldProcesses,newProcesses),["ToolAudit"]),"only original ToolAudit changed; ReferenceAudit full body equal");
  const reader=JSON.parse(p["reader-edits.json"]),rr=T.apply(reader.complete_ledger.complete_before,reader.complete_ledger.edits);
  need(eq(rr,reader.complete_ledger)&&rr.complete_after===p["reader.py"],"complete original reader and all edits/inverses reproduced");
  need(rr.complete_before===p["basis/original-reader.py"],"full original raw reader retained");
  const allowedReader=["tensor_owner","audit_generator_reports","verify_current_object_links","qualify_generator131"];
  need(eq(changed(rr.complete_before,rr.complete_after),allowedReader),"only four original reader definitions adapted");
  for(const name of Object.keys(defs(rr.complete_before)).filter(n=>!allowedReader.includes(n)))need(defs(rr.complete_before)[name]===defs(rr.complete_after)[name],"complete original raw reader function "+name);
  const source=p["source.py"];
  for(const s of ["fixture.restore_qualifier(repository, parent, inputs)","fixture.verify_qualifier(parent, inputs)",
    'all59 original function bodies and assertions entirely unchanged','members["frozen/test_entry.py"]',
    '"qualify.py", "probe.hia", "client.py", "reference.py", "reference.cpp",',
    '"controls.py", "observe.py", "pytorch_cpu_generator_oracle.py"',
    "before_bodies.keys() == after_bodies.keys()","actual == set(outputs) |","change == declared"])has(source,s,"complete original source path "+s);
  need(c.original_probe.bytes===2659&&c.original_probe.sha256==="d9fe0187c86792d8ddfbbd1c85d5916ce8c88eb46e9698bc8760ea4d4bf66111","fixed original probe, never tensor_rng alternative");
  need(c.original_entry.bytes===10191&&c.original_entry.sha256==="c20269158ddbb011afa86b95c9f186b19e6ee2199930f96f1800827d4cd8ce0b","fixed complete entry source before two tool pins");
  const exporter=input.complete_external_sources.probe64_export.complete_source;
  const names=[...exporter.slice(exporter.indexOf("REPORT_NAMES = ("),exporter.indexOf("\n\n",exporter.indexOf("REPORT_NAMES = ("))).matchAll(/"([^"]+\.json)"/g)].map(m=>m[1]);
  const expectedNames=names.filter(n=>!["syntax-failure.json","failure.json"].includes(n));
  need(expectedNames.length===11,"actual successful exporter eleven JSON reports");
  for(const name of expectedNames)has(common,'"'+name+'"',"actual whole source report consumed "+name);
  has(common,'len(files) == 11',"consumer actual report population");
  has(common,'needed == set(raw_files)',"no missing/additional actual report accepted");
  has(common,'composition["complete_sources"].items()',"complete embedded original HIA consumed");
  need(!common.includes('raw_files["source/owners_probe.hepta"]'),"no nonexistent inline raw HIA prerequisite");
  for(const s of ['qualification["source_run_id"] == 50569940649','qualification["source_job_id"] == 156039285540',
    'run["status"] == "completed" and run["conclusion"] == "success"',
    'selected[0]["head_sha"] == run["head_sha"]','before["complete_inputs"] == after["complete_inputs"]',
    'result["complete_reports"] ==','declared["complete_text"].encode("ascii", "strict")',
    'identity(raw) == declared["identity"]','len(facts["complete_unit_roster"]) == 64',
    'facts["source_call_prediction"]["external_calls"] < 32768','0 < part["bytes"] <= 900000',
    'part["byte_offset"] == cursor','cursor == len(raw)'])has(common,s,"actual source guard "+s);
  need(c.actual_source_receipt_interface.report_count===11&&c.actual_source_receipt_interface.native_qualified===false,"future activation is source-only complete evidence");
  const provider=input.complete_external_sources.provider.complete_source;
  for(const s of ["def from_context(","def admit_build(","self.proof","return built"])has(provider,s,"unchanged actual provider interface "+s);
  for(const s of ["provider.from_context(Path(filename), inputs.bind)","candidate.admit_build(candidate.build)","candidate.repository == Path(repository)"])has(common,s,"actual provider call "+s);
  for(const s of ["provider_proof = C.decode(C.encode(candidate.proof))","Path(args.build_directory) == candidate.build",
    'root / "stack-build"','Path(args.qualifier_package)','"build": built, "build_raw": original','"candidate_admission": provider_proof'])has(p["bridge.py"],s,"whole actual bridge "+s);
  const prep=p["preparation.py"],readback=p["preparation_readback.py"];
  for(const s of ['source_gate = C.actual_source_gate(repository, spec, inputs)','original_build_proof = C.decode(C.encode(candidate.proof))',
    'len(official) == 413','producer.main()','sys.argv = prior','sys.path[:] = prior_path',
    'sys.modules.pop(name, None)','report["processes"]) == 6','native("07-compile-legacy-image16"',
    'native("08-link-legacy-image16"','native("09-compile-owners-probe"',
    'builder.check_sources(manifest, candidate.source_root, inputs.bind)','composer.compose_sources(',
    'composer.check_inverse(joint, ledger, C)','composer.check_global(',
    'inputs.bind(stack / "sources/linker-session/source.hepta", helper.ORIGINAL_SHA) == original',
    'if ordinal == 63:','relocations.audit_object(object_raw, unit, counts)','inspector.inspect(raw, object_raw)',
    'inspector.longest(views)','total_relocations','< 32768',
    'stack_proof["required_stack_bytes"] <= spec["native_limits"]["stack_bytes"]',
    'struct.pack("<3Q", 64, 5, 0) + b"probe"','actual_preparation_processes=9',
    'actual_original11_compiles=0, actual_original71_processes=0'])has(prep,s,"real preparation source "+s);
  for(const s of ['C.canonical(candidate.proof) == C.canonical(report["complete_current_build_admission"])',
    'len(set(births)) == len(births) == 9','complete_current_build_admission',
    'report["original11_compile_count_modified"] is False','report["original71_ledger_modified"] is False',
    'actual_rows','report["complete_variant_objects"]','total == report["actual_external_relocations"]',
    'inputs.bind(root / "probe64.request.bin") == request','current == before',
    'actual == set(custody["complete_files"]) | {"custody.json"}',
    'source_gate["complete_plan"]["complete_variant_source_facts"]'])has(readback,s,"independent complete preparation readback "+s);
  const b=input.complete_external_sources.builder.complete_source,rel=input.complete_external_sources.relocations.complete_source,ins=input.complete_external_sources.inspector.complete_source;
  for(const s of ["def check_sources(manifest, source_root, bind):","return raw, units, summary",'SUPPORT[name]','"core unit must export all its functions"'])has(b,s,"unchanged builder actual API "+s);
  for(const s of ["def audit_object(raw, parsed, expected):","actual_relocation_count=len(rows)"])has(rel,s,"unchanged actual ELF API "+s);
  for(const s of ["def inspect(source, raw):","def longest(units):","'required_stack_bytes':maximum+4096"])has(ins,s,"unchanged actual stack API "+s);
  const g=JSON.parse(input.complete_external_sources.probe64_contract.complete_source);
  need(eq(c.native_limits,g.original_native_limits)&&eq(c.packing_limits,g.packing_limits)&&eq(c.original_source_builder_limits,g.original_builder_limits),"all original source/packing/native resource bounds unchanged");
  need(c.native_limits.objects===64&&c.native_limits.link_bytes===33554432&&c.native_limits.image_bytes===16777216&&c.native_limits.source_bytes===1048576&&c.native_limits.object_bytes===1048576,"bounded source/object/request/image tool profile");
  for(const s of ["source==link_request(b'HIASTKR1',self.objects+[self.probe_object],b'probe')",
    "source==link_request(b'HIACGS01',self.objects[::-1],b'step')",
    "(directory/'original65-request.bin').write_bytes(original_source)",
    "source=self.probe64_request","self.probe_request_replacements+=1",
    "expected==COMPILER and source==self.probe_source","self.probe_request_replacements==1",
    "kwargs['timeout']==30"])has(newProcesses,s,"exact original65/actual64 routing "+s);
  for(const s of ["objects + [probe_object]","objects[:-1] + [joint]","objects[::-1]",
    "inputs.bind(Path(probe_row['directory']) / 'original65-request.bin') == original65",
    "replacements == 1","== 11","len(rows) == 71"])has(p["reader.py"],s,"whole request lineage independent readback "+s);
  const lineage=[];
  for(const [role,sourceKey,original] of [["runtime","basis/runtime_image16",input.complete_original_runtime],["legacy","basis/legacy_image16",input.complete_original_legacy]]){
    const helper=p[sourceKey+"/source.py"],candidate=p[sourceKey+"/linker.hepta"];
    const em=[...helper.matchAll(/\(['"](f\d+)['"], ['"](v\d+)['"], (\d+), (\d+), ['"]([^'"]+)['"]\)/g)];
    need(em.length===9,"exact original nine capacity edits "+role);
    const fn=s=>Object.fromEntries([...s.matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)].map(m=>[m[1],m[0]])),before=fn(original),after={...before};
    need(Object.keys(before).length===44,"complete original44 tool bodies "+role);
    for(const m of em){const a="  "+m[2]+':u64 = const() {"value":'+m[3]+'}\n',z="  "+m[2]+':u64 = const() {"value":'+m[4]+'}\n';after[m[1]]=single(after[m[1]],a,z)}
    let out=original;
    for(const name of Object.keys(before)){need(after[name]===fn(candidate)[name],"whole complete tool body "+role+" "+name);if(before[name]!==after[name])out=single(out,before[name],after[name])}
    need(out===candidate&&before.f6===after.f6,"entire44-body tool source and unchanged application ABI "+role);
    const changedNames=Object.keys(before).filter(n=>before[n]!==after[n]);need(eq(changedNames,["f0","f1","f5"]),"only original three capacity bodies "+role);
    lineage.push({role,original:id(original),candidate:id(candidate),functions:44,unchanged_functions:41,changed:changedNames,edits:9});
  }
  need(c.compiler.sha256==="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"&&c.runtime_tool.sha256==="083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89"&&c.legacy_tool.sha256==="c7f152c0d10368b6ad891c5af34334ab41f2e83726b635fe931236e2d25f66bb","three exact compiler/runtime/legacy identities");
  const prof=JSON.parse(input.complete_external_sources.stack_profile.complete_source);
  need(c.original_stack_inputs["sources/linker-runtime/startup-prefix.bin"]===prof.linkers.runtime.startup_prefix_sha256&&c.original_stack_inputs["sources/linker-linker/startup-prefix.bin"]===prof.linkers.linker.startup_prefix_sha256,"both original whole startup prefix pins");
  const run=p["run.py"],check=p["check_source.py"];
  for(const s of ['"source", "prepare", "run", "qualify", "custody"','--expected-preparation-sha256','--candidate-context','--group", "all"',
    'reader.qualify_generator131(','verified["cases"] == 131','verified["entry_tool_and_probe_processes"] == 71',
    'verified["dispatcher_probe_processes"] == 31','verified["separate_preparation_processes"] == 9',
    'path.relative_to(args.output).as_posix() not in ("custody.json", "phase-custody.json")',
    'report["complete_inputs"] = inputs.rows'])has(run,s,"concrete controller API and complete result "+s);
  for(const s of ['ast.parse(value, filename=str(filename))','compile(value, str(filename), "exec", dont_inherit=True, optimize=0)',
    'controller.source_phase(args, spec, inputs, source)','C.write(args.output / "result.json", report)'])has(check,s,"actual future source checker "+s);
  for(const s of ['sys.addaudithook(no_native)','list(inspect.signature(modules["run"].main).parameters) == ["argv"]',
    'len(modules["run"].PLAN) == len(set(modules["run"].PLAN)) == 24',
    'disabled_native_gate_refused_before_process','all_unmodified_raw_reader_functions_equal','attempts == []'])has(run,s,"meaningful actual CPython source/API control "+s);
  const negatives=[];
  function reject(label,fn){let failed=false;try{fn()}catch(e){failed=true}need(failed,"negative source control "+label);negatives.push({label,refused:true})}
  reject("changed actual source anchor",()=>T.apply("not original bytes",declared.complete_ledgers["processes.py"].edits));
  reject("wrong exact edit multiplicity",()=>T.apply("x",[{before:"x",after:"y",count:2,label:"bad"}]));
  reject("damaged complete canonical input",()=>T.derive({...input.complete_patch_input,complete_original_sources:{...input.complete_patch_input.complete_original_sources,"processes.py":"invalid"}}));
  const pack=JSON.parse(p["source-edits.json"]);need(pack.actual_native_executed===false&&pack.qualification==="HOLD","author source transformations do not claim actual native result");
  return {schema:"heptatorch.main3908.generator131.complete-source-review.v1",status:"PASS_FINITE_COMPLETE_SOURCE_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,complete_source_inverses:patchRows,complete_tool_lineage:lineage,negative_controls:negatives,complete_production_identities:Object.fromEntries(Object.entries(p).map(([k,v])=>[k,id(v)])),contract:id(input.complete_contract),original131_cases_unchanged:true,separate_preparation_processes:9,CPython_executed:false,native_executed:false,Torch_executed:false,actual_source_receipt:null,qualification:"HOLD",scope:"Entire new source files and exact original interface bodies; no aggregate reparse, archive restoration, process execution or actual numerical qualification."};
}
