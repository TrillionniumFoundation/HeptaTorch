async function reviewConvColdInterface(IO,H) {
  "use strict";
  const CONFIG = {"pins":{"Q":{"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/qualify_two_cold.py","blob_sha":"e21d3993a09a9bbd9452b3072a9cc262a25960fc","bytes":36988,"sha256":"aebaa277db4761ccf980f8d586eed2fed1a80e17eba7d8ecc512876509f0ca8c"},"I":{"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/input.json","blob_sha":"5a43bc179f649a7ba388cf069fe55134113ec546","bytes":159339,"sha256":"5301cf35e6004b813782dda53e3b8d9140bd35966024aa9833ab741bdbbfba2a"},"workflow":{"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/workflow.py","blob_sha":"aec896d8d0917d3fd88a973437f8797d50a51863","bytes":19132,"sha256":"eec78a3b961c7262fda2ef188e7162728e0a76ba9a582cc469a3a16f65498b83"},"preflight":{"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/preflight.py","blob_sha":"e3b45582660a5af72dbbd33238d40c4ebec21f60","bytes":7565,"sha256":"41775a4acaaf2f57ecfcae4ce95152db9b199c11464a946efb7cb42e8ed77f0f"},"W":{"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/workflow-input.json","blob_sha":"0d2676793baf52641b349f267b972f58db6b6d90","bytes":225332,"sha256":"ccde2af41f62610a855e45c9fc90cf038d2606db97913fc8420c38e3e824f36e"},"WF":{"path":".github/workflows/hia-main4396-source-two-cold.yml","blob_sha":"7de4f5e0a0e8775a0f1bad90d59286f9020d6e1c","bytes":107780,"sha256":"229dd06935ea9d0a34937f8928051873748c8db7da6b4c571e67a468fdfa2e36"},"D":{"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/complete-workflow-derivation.json","blob_sha":"b347ce89a5c282e10d3671d530bf8098693d289d","bytes":679623,"sha256":"70923c79e2bca4ff766ba6f20890d6bb849d633c61af25d2e5c9f13471a14ea3"}},"prefix":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/","expectedProfile":"main-f32-current86-adamw-fourteen-conv-pair-public-source-v1","oldManifest":{"blob_sha":"f047260ae1b53e5d7a5f7c686e45026fb4773bdd","bytes":12459,"path":"continuation/main_f32_current86_fourteen_forward_v1/root-seed/tools/current_runtime/source/manifest.json","sha256":"2b97c08f1e7e86d8e0b84edcc50f4b2f1bfeb8b1686d47ef53992a3e70c64f26"}};
  let checks=0;
  const reads=[],cache=new Map(),recorded=new Set();
  const stable=x=>Array.isArray(x)?x.map(stable):(x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])])):x);
  const eq=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
  function need(ok,label){checks++;if(!ok)throw new Error("4396 cold interface: "+label);}
  function same(a,b,label){need(eq(a,b),label);}
  function id(raw){return H.identity(raw);}
  function pin3(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  async function whole(p) {
    need(p&&typeof p.path==="string"&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes<=1048576&&/^[a-f0-9]{64}$/.test(p.sha256),"bounded complete selected source locator");
    let raw=cache.get(p.blob_sha);
    if(raw===undefined){raw=await IO.read(p);cache.set(p.blob_sha,raw);}
    same(id(raw),pin3(p),"whole selected source three identities "+p.path);
    const key=p.path+"\0"+p.blob_sha;
    if(!recorded.has(key)){recorded.add(key);reads.push({...p});}
    return raw;
  }
  const raws={};
  for(const name of ["Q","I","workflow","preflight","W","WF","D"])raws[name]=await whole(CONFIG.pins[name]);
  const D=JSON.parse(raws.D),I=JSON.parse(raws.I),W=JSON.parse(raws.W);
  same(D.execution.cold,CONFIG.pins.Q,"final cold pin");same(D.execution.cold_input,CONFIG.pins.I,"final cold input pin");
  for(const[k,n]of [["workflow","workflow"],["preflight","preflight"],["workflow_input","W"],["yaml","WF"]])same(D.execution[k],CONFIG.pins[n],"final outer "+k);
  const CD=JSON.parse(await whole(D.component_derivation));
  const old={};
  for(const name of ["cold","cold_input","workflow","workflow_input","preflight","yaml","parent_supervisor","emitter"])old[name]=await whole(D.original[name]);
  const parent={};
  for(const[name,p]of Object.entries(D.fixed_sources))parent[name]=await whole(p);
  for(const item of D.unchanged_whole_programs)same(await whole(item.before),await whole(item.after),"unchanged complete "+item.name);
  const oldManifest=JSON.parse(await whole(CONFIG.oldManifest));
  const VI=JSON.parse(parent.conv_input),FI=JSON.parse(parent.forward_input),PI=JSON.parse(parent.retained_parent_input),contract=JSON.parse(parent.original_contract),manifest=JSON.parse(parent.manifest);
  const oldI=JSON.parse(old.cold_input),oldW=JSON.parse(old.workflow_input);
  function count(s,t){need(t.length>0,"nonempty complete literal");return s.split(t).length-1;}
  function literalRoute(before,after,edits,label){
    let value=before;
    for(const[eIndex,e]of edits.entries()){need(count(value,e.before)===e.count,label+" literal forward count "+eIndex);value=value.split(e.before).join(e.after);}
    same(value,after,label+" complete forward bytes");
    for(const[eIndex,e]of edits.slice().reverse().entries()){need(count(value,e.after)===e.count,label+" literal inverse count "+eIndex);value=value.split(e.after).join(e.before);}
    same(value,before,label+" complete inverse bytes");
    return edits.length;
  }
  same(CD.original_program,D.original.cold,"component original Q pin");same(CD.original_input,D.original.cold_input,"component original input pin");
  same(CD.program,CONFIG.pins.Q,"component final Q pin");same(CD.input,CONFIG.pins.I,"component final input pin");
  need(CD.whole_program_literal_edits.length===18,"eighteen full Q replacements");
  literalRoute(old.cold,raws.Q,CD.whole_program_literal_edits,"Q");
  const derivations=[];
  for(const route of D.exact_derivations){
    const a=await whole(route.before),b=await whole(route.after);
    derivations.push({name:route.name,literals:literalRoute(a,b,route.edits,route.name),before:route.before,after:route.after});
  }
  same(derivations.map(x=>[x.name,x.literals]),[["workflow",18],["preflight",3],["yaml",9]],"final exact outer derivation roster");
  function jsonRoute(a,b,edits,label){
    const changed=Object.keys({...a,...b}).filter(k=>!eq(a[k],b[k])||Object.hasOwn(a,k)!==Object.hasOwn(b,k)).sort();
    same(changed,edits.map(e=>e.key).sort(),label+" exact changed field set");
    const projected=JSON.parse(JSON.stringify(a));
    for(const e of edits){
      need(Object.hasOwn(a,e.key)===e.before_present,label+" original field presence "+e.key);
      same(a[e.key],e.before,label+" original complete field "+e.key);same(b[e.key],e.after,label+" final complete field "+e.key);
      projected[e.key]=e.after;
    }
    same(projected,b,label+" entire forward JSON");
    for(const e of edits){if(e.before_present)projected[e.key]=e.before;else delete projected[e.key];}
    same(projected,a,label+" entire inverse JSON");
    return changed;
  }
  const jsonChanges={cold:jsonRoute(oldI,I,CD.whole_input_field_edits,"cold I"),workflow:jsonRoute(oldW,W,D.whole_workflow_input_field_edits,"workflow W")};
  need(jsonChanges.cold.length===14&&jsonChanges.workflow.length===23,"14 and 23 complete field replacements");
  const corrections=[];
  need(D.prepublication_draft_interface_corrections.production_draft_not_executed===true,"draft not claimed executed");
  for(const r of D.prepublication_draft_interface_corrections.whole_before_images_recoverable_by_exact_inverse){
    const final=await whole(r.final),e=r.whole_literal;
    need(count(final,e.after)===e.count,"correction unique after "+r.name);
    const draft=final.split(e.after).join(e.before);
    same(id(draft),pin3(r.draft),"entire original rejected draft restored "+r.name);
    literalRoute(draft,final,[e],"review-found correction "+r.name);
    corrections.push({name:r.name,draft:r.draft,final:r.final,old_literal:e.before,new_literal:e.after,execution_claim:false});
  }
  need(corrections.length===2,"exactly the two previously identified interface blockers corrected");
  function funcs(s){const a=[...s.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/gm)],o={};for(let i=0;i<a.length;i++){let end=i+1<a.length?a[i+1].index:s.length;const z=s.indexOf("\nif __name__",a[i].index);if(z>=0&&z<end)end=z+1;o[a[i][1]]=s.slice(a[i].index,end).trimEnd()+"\n";}return o;}
  const q=funcs(raws.Q),oq=funcs(old.cold),w=funcs(raws.workflow),ow=funcs(old.workflow),pf=funcs(raws.preflight),opf=funcs(old.preflight);
  same(Object.keys(q),Object.keys(oq),"all fifteen Q definitions retained");
  same(Object.keys(w),Object.keys(ow),"all controller definition names retained");
  same(Object.keys(pf),Object.keys(opf),"all preflight definition names retained");
  const unchangedQ=Object.keys(q).filter(k=>q[k]===oq[k]);
  same(unchangedQ,["require","identity","initial_read","module","elf_header","output_tree"],"six complete Q helpers unchanged");
  const functions={Q:{total:Object.keys(q).length,unchanged:unchangedQ},controller:{total:Object.keys(w).length,unchanged:Object.keys(w).filter(k=>w[k]===ow[k])},preflight:{total:Object.keys(pf).length,unchanged:Object.keys(pf).filter(k=>pf[k]===opf[k])}};
  function includes(s,clauses,label){for(const clause of clauses)need(s.includes(clause),label+" "+clause);}
  function excludes(s,clauses,label){for(const clause of clauses)need(!s.includes(clause),label+" excludes "+clause);}
  function files(j,label){
    const paths=j.files.map(x=>x.path);
    need(new Set(paths).size===paths.length,label+" unique declared paths");
    if(label==="I"||label==="W")same(paths,Array.from(new Set(paths)).sort(),label+" sorted actual cold declaration");
    need(paths.length===j.file_count,label+" descriptor count");
    need(j.files.reduce((s,x)=>s+x.bytes,0)===j.full_file_bytes,label+" declared full bytes");
    const py=paths.filter(p=>p.endsWith(".py")).length;
    need(py===(j.python_count===undefined?j.python_files:j.python_count),label+" declared Python count");
    return new Map(j.files.map(x=>[x.path,x]));
  }
  const imap=files(I,"I"),wmap=files(W,"W"),vimap=files(VI,"VI"),fimap=files(FI,"FI");
  function subset(rows,map,label){for(const p of rows)same(map.get(p.path),p,label+" "+p.path);}
  subset(oldI.files,imap,"original366 cold inputs exact");subset(VI.files,imap,"complete397 Conv input closure exact");subset(FI.files,imap,"complete352 fourteen input closure exact");
  subset(I.files,wmap,"complete413 cold inputs in outer");subset(oldW.files,wmap,"original376 outer inputs exact");
  for(const p of Object.values(W.programs).concat(Object.values(W.inputs)))same(wmap.get(p.path),p,"every declared program/input in workflow closure "+p.path);
  same([I.file_count,I.python_count,I.full_file_bytes],[413,58,73743143],"final cold runtime descriptor census");
  same([W.file_count,W.python_count,W.full_file_bytes],[427,70,74174239],"final outer runtime descriptor census");
  same([VI.file_count,VI.python_files,VI.full_file_bytes],[397,48,72671117],"complete Conv descriptor census");
  same([FI.file_count,FI.python_files,FI.full_file_bytes],[352,40,70763846],"complete fourteen descriptor census");
  same(I.retained_files,PI.retained_files,"original retained physical input map");same(W.retained_files,I.retained_files,"outer retained map");
  need(I.retained_files.length===68,"complete retained68 domain");
  for(const k of ["retained_commit","retained_tree","compiler","linker"])same(I[k],PI[k],"original retained "+k);
  for(const k of ["retained_commit","retained_tree"])same(W[k],I[k],"outer retained "+k);
  same(I.limits,PI.limits,"all original14 limits");same(VI.original14_limits,I.limits,"Conv original14 limits");same(FI.original14_limits,I.limits,"fourteen original14 limits");
  need(Object.keys(I.limits).length===14,"exact14 limits");
  same(I.profile,CONFIG.expectedProfile,"new cold profile");same(W.profile,I.profile,"outer profile");same(VI.profile,I.profile,"current Conv profile");
  same(I.conv_program,D.fixed_sources.conv_program,"current producer");same(I.conv_input,D.fixed_sources.conv_input,"current producer input");
  same(I.previous_cold_program,D.original.cold,"old SOURCE implementation frozen");same(I.previous_cold_input,D.original.cold_input,"old SOURCE input frozen");

  same(Object.keys(VI.source82).sort(),Object.keys(FI.source82).sort(),"all82 exact source path names retained");
  same(VI.client14,FI.client14,"all14 complete public clients unchanged");
  const changedPaths=Object.keys(VI.source82).filter(p=>!eq(VI.source82[p],FI.source82[p])).sort();
  same(changedPaths,["tools/current_runtime/source/manifest.json","tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/units/scan3920v1_19.hepta"],"exact three SOURCE changes, no client change");
  same(manifest.units.map(u=>u.name),oldManifest.units.map(u=>u.name),"same64 final and intermediate manifest unit names in order");
  same(manifest.units.map(u=>u.path),oldManifest.units.map(u=>u.path),"same64 final and intermediate manifest physical paths");
  same(manifest.units.filter((u,i)=>u.sha256!==oldManifest.units[i].sha256).map(u=>u.name),["scan3920v1_19"],"only unit19 changes from fourteen");
  need(manifest.units.length===64&&new Set(manifest.units.map(u=>u.name)).size===64,"64 unique current units");
  const originalObjects={},remaining=[];
  for(const u of manifest.units){
    const path="tools/current_runtime/source/"+u.path,after=VI.source82[path],before=PI.original_source70[path];
    need(after&&after.sha256===u.sha256,"current physical descriptor matches manifest "+u.name);
    if(before&&before.bytes===after.bytes&&before.sha256===after.sha256){
      need(!!contract.products[u.name+".o"],"original object exists "+u.name);
      originalObjects[u.name]={source_path:path,source:after,object:contract.products[u.name+".o"]};
    }else remaining.push(u.name);
  }
  need(Object.keys(originalObjects).length===25&&remaining.length===39,"recomputed25 original and39 current unit domains");
  same(originalObjects,I.unchanged_original_objects,"recomputed full source-and-object mapping matches input");
  same(originalObjects,CD.original_objects.whole25,"recomputed full object map matches derivation");
  same(CD.original_objects.original_source70,PI.original_source70,"entire original70 descriptor domain");
  same(CD.original_objects.final_source82,VI.source82,"entire current82 descriptor domain");
  same(VI.source_runtime,I.build_scope.runtime,"current aggregate three identities");
  same(I.build_scope,W.build_scope,"workflow current source/build scope");
  same([I.build_scope.functions,I.build_scope.blocks,I.build_scope.instructions,I.build_scope.units,I.build_scope.tool_processes_per_build,I.build_scope.products_per_build,I.build_scope.external_calls,I.build_scope.original_whole_unit_objects],[4396,44831,208993,64,65,68,24247,25],"precise intended cold census");
  const vf=funcs(parent.conv_program),ff=funcs(parent.forward_program),af=funcs(parent.adamw_program),cf=funcs(parent.client_program),uf=funcs(parent.source),rf=funcs(parent.recovery),utility=funcs(parent.utility);
  function arity(body){const m=body.match(/^def\s+\w+\(([\s\S]*?)\):/);need(!!m,"complete unannotated Python signature");return m[1].split(",").map(x=>x.trim()).filter(Boolean).length;}
  need(arity(vf.bind)===3&&arity(vf.read_source)===12&&arity(vf.run_source)===12,"Conv three-input binding and twelve-position execution/read API");
  need(arity(ff.bind)===3&&arity(ff.read_source)===11&&arity(ff.run_source)===11,"fourteen three-input binding and eleven-position execution/read API");
  need(arity(af.read_source)===10,"AdamW ten-position full reader");
  includes(vf.bind,["F.bind(root, root / PARENT_INPUT[\"path\"], PARENT_INPUT[\"sha256\"])","len(fourteen_binding) == 6","return root, F, R, fourteen_binding, I, input_fact"],"actual Conv six-slot return");
  includes(ff.bind,["A.bind(root, root / PARENT_INPUT[\"path\"], PARENT_INPUT[\"sha256\"])","len(adamw_binding) == 6","return root, A, R, adamw_binding, I, input_fact"],"actual fourteen six-slot return");
  includes(q.bootstrap,["dict(os.environ) == BASE3","sys.flags.no_site == 1","sys.flags.optimize == 0","len(forward_binding) == 6","len(adamw_binding) == 6","len(client_binding) == 7","P.same(client_binding[5], P.decode(bodies[CLIENT_INPUT[\"path\"]]))","BI[\"schema\"] == \"heptatorch.main4395-two-cold.input.v1\"","BI[\"profile\"] == forward_binding[4][\"profile\"]","len(conv_binding) == 6","P.same(conv_binding[3][4], forward_binding[4])","chain = (F, forward_binding, V, conv_binding, B, BI)","compile(body, str(path), \"exec\", dont_inherit=True, optimize=0)"],"real bootstrap interfaces and BASE3");
  includes(q.source_state,["original = B.source_state(repository, retained_root, P, S, U, R, BI, SI, source_fact,","(F, forward_binding))","final = V.read_source(*conv_binding, output / \"main-recovery\", output / \"source\",","output / \"client\", output / \"adamw\", output / \"fourteen\",","output / \"conv\")","P.same(value[\"parent_fourteen_forward_source_readback\"],","original[\"complete_current_SOURCE\"])","source = output / \"conv/source82\"","for name, pin in source82.items():","source82_count\"] == 82","client14_count\"] == 14","source82_changed\"] == 3","source82_unchanged\"] == 79","len(original_objects) == 25","P.same(original_objects, I[\"unchanged_original_objects\"])","external_calls\"] == 24247","complete_original4395_SOURCE_state=original"],"complete original SOURCE and new SOURCE identity domains");
  includes(vf.read_source,["value = calculate(","raw == R.encode(value) and R.same(R.decode(raw), value)","\"PASS_COMPLETE_STOPPED_CONV_PAIR_PUBLIC_SOURCE_READBACK\"","\"report\": {\"fact\": fact, \"value\": value}","\"profile\": PROFILE"],"producer complete read return shape");
  includes(vf.construct,["parent = F.read_source(*fourteen_binding, recovery_output, source_output,","client_output, adamw_output, fourteen_output)"],"actual Conv recursively reads full parent");
  includes(vf.calculate,["= construct(","parent_fourteen_forward_source_readback"],"complete construct result retained in Conv report");
  includes(vf.main,["\"source-output\", \"client-output\", \"adamw-output\", \"fourteen-output\", \"output\"","(run_source if args.mode == \"run\" else read_source)(*bound, *previous, output)"],"actual Conv CLI routes");
  const namedPhases=[...q.commands.matchAll(/\("([a-z-]+)",\s*[^\n]*,\s*(\d+)\),?/g)].map(m=>({name:m[1],seconds:Number(m[2])}));
  same(namedPhases,[{name:"retained",seconds:2040},{name:"main-recovery",seconds:600},{name:"source",seconds:600},{name:"source-read",seconds:600},{name:"client",seconds:600},{name:"client-read",seconds:600},{name:"adamw",seconds:600},{name:"adamw-read",seconds:600},{name:"fourteen",seconds:600},{name:"fourteen-read",seconds:600},{name:"conv",seconds:600},{name:"conv-read",seconds:600}],"all twelve original SOURCE commands and exact limits");
  includes(q.commands,["conv = next_source(CONV_PROGRAM, CONV_INPUT, (\"client\", \"adamw\", \"fourteen\"), \"conv\")","P.builder_argv(interpreter, output / \"conv/source82\",","compiler, linker, output / label), 330)"],"both builders actually consume final Conv tree");
  const stages=raws.Q.match(/^STAGES\s*=\s*\("([^"]+)",\s*"([^"]+)"\)/m);need(!!stages,"exact two cold labels");same(stages.slice(1),["cold-a","cold-b"],"separate cold trees");
  const phases=namedPhases.concat(stages.slice(1).map(name=>({name,seconds:330})));
  need(phases.length===14&&phases.reduce((s,p)=>s+p.seconds,0)===9300,"fourteen actual phase cap sum");
  includes(q.calculate,["P.observed_terminal(","output / \"processes\" / label, argv, seconds","output / \"fourteen/source82\" / MANIFEST","len(changed) == 39","verify_cold(P.api(), custody, C, output / \"conv/source82\",","output / label / \"native\"","all68_products_equal=True"],"all stopped phases and both full current builds");
  includes(q.verify_cold,["B[\"objects_reused\"] is False","B[\"all_inputs_unchanged\"] is True","B[\"link_exit\"] == 0","C[\"build_counts\"] == dict(complete_core_bodies_matched=4211, functions=4211, units_planned=52)","B[\"functions\"] == B[\"complete_core_bodies_matched\"] == 4396","len(B[\"processes\"]) == 65","len(units) == len(B[\"units\"]) == 64","all14 unchanged limits","p[\"stdout_EOF\"] is True and p[\"stderr_EOF\"] is True","not p.get(\"timed_out\")","A.need(not err,","if name not in changed_units:","original = C[\"products\"][name + \".o\"]","h[9] == 24 and h[5] % 24 == 0","relocations += h[5] // 24","0 < relocations == source_report[\"external_call_sites\"] < 32768","struct.pack(\"<3Q\", 64, 4, 0)","custody.read(directory / \"link.request.bin\") == packet","len(products) == 68","stack_path_bytes"],"full tool streams, source/object/ELF/link/image/stack gates");
  includes(q.compare_builds,["68","64","25","24247"],"two full build comparison domain");
  includes(q.read_complete,["calculate(","REPORT.json","P.encode("],"full stopped recomputation and report bytes");
  includes(q.run,["P.run_process(","{0, 1}, False","stderr_bytes","read_complete(","FAILURE.json","traceback.format_exc()"],"failure preservation and success full reader");
  includes(utility.stopped,["value[\"timeout_seconds\"] == seconds","value[\"stdout_EOF\"] is True and value[\"stderr_EOF\"] is True","value[\"running_descendants_after_cleanup\"] == []","exact-PID-starttime-and-pidfd-signals","S.process_table()","now[\"start_ticks\"] != row[\"start_ticks\"]","for name in (\"stdout\", \"stderr\"):","64 << 20"],"unchanged stopped-tree and full stream contract");
  includes(utility.observed_terminal,["stopped(api(), custody, S, directory, argv, seconds, saved, {0}, True)","supervisor-mirror.stdout"],"original independently reread terminal");
  includes(w.run_workflow,["for phase in (\"run\", \"read\"):","P.run_process(","W[\"phase_seconds\"][phase]","repository, {0,1}, False","observed[\"value\"][\"stderr_bytes\"] == 0","P.same(reports[0], reports[1])","traceback=traceback.format_exc()"],"parent actual run/read/full equality and retained error");
  includes(w.supervise_workflow,["O.execute(argv, directory, 11162,","P.stopped(P.api(), custody, O, directory, argv, 11162,","returned, {0,1}, False"],"corrected execute/stop identical11162");
  excludes(w.supervise_workflow,[", 9900,"],"no stale stopped deadline");
  includes(w.setup,["sys.flags.no_site == 1","context = {key: os.environ[key] for key in FIELDS}","context[\"GITHUB_JOB\"] == JOB","Path.cwd() == repository","custody.read(repository / \".git/HEAD\")","scope / \"current-job.json\"","{\"run\":10262, \"read\":600}","W[\"controller_seconds\"] == 11162","W[\"job_minutes\"] == 227","W[\"execution_step_minutes\"] == 189","W[\"console_bytes\"] == 2 << 20"],"true parent context and precise outer budget");
  includes(pf.main,["W[\"profile\"] == \""+CONFIG.expectedProfile+"\"","sys.flags.no_site","context[\"GITHUB_JOB\"] == \"main4396-source-cold\""],"corrected actual preflight profile");

  const inner=funcs(parent.supervisor),outer=funcs(old.parent_supervisor);
  includes(inner.execute,["start_new_session=True","env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'}","receipt[name + '_EOF'] = True","running_descendants_after_cleanup","runner.json"],"frozen inner real BASE3 and full streams");
  includes(old.parent_supervisor,["GITHUB_JOB","RUNNER_OS","RUNNER_TEMP"],"frozen outer declared real fields");
  includes(outer.source_parent_environment,["PUBLIC_CONTEXT_FIELDS","os.environ","PATH=os.defpath, LANG=\"C.UTF-8\", LC_ALL=\"C.UTF-8\", **selected"],"frozen outer real current context");
  includes(outer.execute,["env=source_parent_environment()","start_new_session=True","running_descendants_after_cleanup","runner.json"],"frozen outer whole-tree stop");
  includes(w.retain_failed_tool,["for label in (\"cold-a\", \"cold-b\"):","last_failed_original_process","custody.read(actual, limit=64 << 20)","P.put(target, body)","original_failures_preserved=True"],"whole available failed tool streams retained without reconstruction");
  includes(w.seal_common_report,["custody.read(scope / \"build/REPORT.json\", limit=64 << 20)","gzip.compress(raw, compresslevel=9, mtime=0)","gzip.decompress(actual) == raw","original_file_retained=True","partial_payload_is_not_complete=True"],"full original common report and lossless gzip");
  includes(w.emit_workflow,["saved[\"argv\"], 11162,","E.LIMIT == W[\"console_bytes\"] == 2 << 20","E.emit_complete_or_index(scope, roles, sys.stdout.buffer)","if stop_error is not None:","modes.get(role) == \"complete\" for role in W[\"required_success_whole_roles\"]"],"single console budget and mandatory full evidence success gate");
  const oldRoles=oldW.emission_roles;
  same(W.emission_roles.slice(0,oldRoles.length),oldRoles,"all499 old console roles remain ordered");
  need(oldRoles.length===499&&W.emission_roles.length===508&&W.role_count===508,"499 plus nine explicit Conv roles");
  same(W.emission_roles.slice(oldRoles.length),D.console.added_roles,"nine new whole process/source roles");
  const roleNames=W.emission_roles.map(x=>x.role),roleSet=new Set(roleNames);
  need(roleSet.size===508,"all current role names unique");
  same(W.priority_roles.filter(x=>oldW.priority_roles.includes(x)),oldW.priority_roles,"all old priority relative order retained");
  same(W.priority_roles.filter(x=>!oldW.priority_roles.includes(x)),D.console.added_priorities,"exact four new priority streams");
  need(W.required_success_whole_roles.length===23&&W.required_success_whole_roles.every(x=>roleSet.has(x)),"23 successful evidence bodies must be present whole");
  need(W.priority_roles.every(x=>roleSet.has(x)),"each priority has explicit role path");
  same(W.required_success_whole_roles,D.console.required_whole_roles,"required full roles match derivation");
  same(W.console_bytes,2097152,"single2MiB console");
  const sparse=[...raws.WF.matchAll(/^          sparse-checkout: \|\n((?:            [^\n]+\n)+)/gm)].map(m=>m[1].trimEnd().split("\n").map(line=>line.slice(12)));
  need(sparse.length===2,"exactly current and retained sparse checkouts");
  const expectedCurrent=W.files.map(x=>x.path).concat([CONFIG.pins.W.path,CONFIG.pins.WF.path]).sort();
  same(sparse[0],expectedCurrent,"all429 current checkout paths exact");
  same(sparse[1],W.retained_files.map(x=>x.path),"all68 retained checkout paths exact");
  need(sparse[0].length===429&&sparse[1].length===68,"429 and68 actual checkout counts");
  const push=raws.WF.match(/^    paths:\n((?:      - '[^']+'\n)+)/m);
  need(!!push,"explicit push paths");same([...push[1].matchAll(/      - '([^']+)'/g)].map(m=>m[1]),expectedCurrent,"push only exact declared current paths");
  const marker="<<'MAIN4396_PREFLIGHT'\n",a=raws.WF.indexOf(marker),b=raws.WF.indexOf("          MAIN4396_PREFLIGHT\n",a+marker.length);
  need(a>=0&&b>a,"one inline complete preflight block");
  const inline=raws.WF.slice(a+marker.length,b).split("\n").map(line=>line.startsWith("          ")?line.slice(10):line).join("\n");
  same(inline,raws.preflight,"whole inline preflight exact final program");
  need(raws.WF.split(CONFIG.pins.W.sha256).length-1===3,"same current W SHA at preflight supervise and emit");
  includes(raws.WF,["main4396-source-cold:","timeout-minutes: 227","path: .main4396-source-cold-current","path: .main4396-source-cold-retained","ref: "+W.retained_commit,"persist-credentials: false","--mode supervise","--mode emit","include-hidden-files: true","if-no-files-found: error"],"actual job roots and full failure artifact");
  includes(raws.WF,["always() && steps.current.outcome == 'success' && env.MAIN4396_COLD_SCOPE != ''","always() && env.MAIN4396_COLD_SCOPE != ''"],"emission and full artifact persist after available-stage failures");
  excludes(raws.WF,["\n          cat ","\n          tail ","\n          head "],"no additional console stream outside budget");
  const steps=[...raws.WF.matchAll(/^        timeout-minutes: (\d+)$/gm)].map(m=>Number(m[1]));
  same(steps,[10,10,1,5,189,5,5],"real seven step caps");
  same(I.budget,W.budget,"component/outer full budget object");
  same(D.budget,W.budget,"derivation budget exactly matches actual input");
  const B=I.budget,runSum=phases.reduce((s,p)=>s+p.seconds,0);
  need(runSum===B.run_phase_cap_sum_seconds&&B.phase_count===14,"phase sum matches budget");
  need(B.explicit_supervisor_wait_seconds_per_phase_conservative===31&&B.explicit_supervisor_wait_seconds_all_phases_conservative===434,"all14 original31s stop/read wait allocations");
  need(10262-runSum-434===528&&B.remaining_run_validation_io_margin_after_explicit_waits_seconds===528,"worker remaining validation IO allowance528");
  need(W.phase_seconds.run===10262&&W.phase_seconds.read===600&&W.controller_seconds===11162,"true run/read/controller caps");
  need(B.inner_run_and_read_caps_sum_seconds===10862&&11162-10862===300,"parent remaining300 before own explicit cleanup/IO");
  need(11162-10862-2*31===238,"parent residual238 after two conservative stop allowances");
  need(B.outer_shell_timeout_seconds===11252&&B.outer_shell_kill_after_seconds===30,"explicit outer timeout and kill grace");
  need(11252+30===11282&&189*60-11282===58,"execution step leaves58 after shell and grace");
  need(189*60-11162===178&&B.execution_step_margin_seconds===178,"reported178 compares step to parent, not extra after shell");
  need(steps.reduce((a,b)=>a+b,0)===225&&W.job_minutes===227&&227-225===2,"actual225 step minutes below227 job");
  need(B.preflight_shell_seconds===270&&B.emission_shell_seconds===270&&B.preflight_and_emission_kill_after_seconds===30,"original preflight/emitter shell limits");
  includes(raws.WF,["--kill-after=30s 11252s","--kill-after=30s 270s"],"actual shell timeout limits");
  need(B.actual_runtime_pending===true&&B.actual_duration_pending===true,"unmeasured duration explicit");
  const selectedPhysical=new Map(reads.map(p=>[p.blob_sha,p]));
  return {
    schema:"heptatorch.main4396-two-cold.independent-interface-review.v1",
    status:"PASS_LIMITED_STATIC_INTERFACE_REVIEW",
    checks,
    scope:{
      independent_of_current_cold_component_author:true,
      earlier_work_disclosure:"Reviewer authored the integrated root-seed SOURCE composition and performed earlier limited source/producer semantic and interface reviews. This review independently checks the new cold wrapper, complete derivation and ordinary Python wiring; it does not claim a new independent full-source semantic review.",
      full_selected_programs_inputs_and_derivations_read:true,
      all427_runtime_bodies_reread:false,
      declared_413_and427_closure_maps_compared_completely:true,
      actual_CPython_execution:false,actual_cold_build:false,actual_native_execution:false,actual_Torch_execution:false,
      new_test_population:false,Actions_logs_or_artifacts_fetched:false,refs_written:false
    },
    execution:CONFIG.pins,
    derivations:{component_literals:18,outer:derivations,cold_changed_fields:jsonChanges.cold,workflow_changed_fields:jsonChanges.workflow,functions},
    corrected_prepublication_blockers:corrections,
    interfaces:{
      binding:{conv_bind_arguments:3,conv_return_slots:6,conv_run_read_positional_arguments:12,fourteen_run_read_positional_arguments:11,AdamW_run_read_positional_arguments:10,client_binding_slots:7},
      complete_previous4395_SOURCE_called_under_original_BI:true,
      whole_parent4395_result_retained_and_equal_to_current_producer_parent:true,
      current_source_tree:"build/conv/source82",current_client_tree:"build/conv/client14",
      original_source70_and_CURRENT_source82_separate:true,
      source82_changed_paths:changedPaths,client14_whole_unchanged:true,
      final64_unit_names_and_order_equal_to_intermediate_manifest:true,
      original_object_domain_recomputed_from64:originalObjects,
      remaining39:remaining,
      source_counts:I.build_scope,
      original14_limits:I.limits,
      actual64_unit65_process68_product24247_RELA_checks_present:true,
      complete_two_cold_product_bytes_and_ordered_link_packet_checks_present:true,
      real_outer_GitHub_context:"eleven actual fields including RUNNER_TEMP; exact current/retained checkout and run-attempt scope",
      source_build_reader_children:"actual CPython3.12 -I-S-B with exact BASE3; no producer context fabrication",
      retained68_commit:I.retained_commit
    },
    input_descriptors:{cold:{files:I.file_count,python:I.python_count,bytes:I.full_file_bytes},workflow:{files:W.file_count,python:W.python_count,bytes:W.full_file_bytes},current_checkout:429,retained_checkout:68},
    budget:{
      phases,phase_cap_sum_seconds:9300,worker_cap_seconds:10262,
      conservative_phase_stop_allowance_seconds:434,worker_validation_io_remaining_seconds:528,
      independent_full_reader_cap_seconds:600,controller_cap_seconds:11162,
      inner_run_read_caps_sum_seconds:10862,parent_allowance_seconds:300,parent_after_two31_second_stop_allowances_seconds:238,
      shell_cap_seconds:11252,kill_after_seconds:30,execution_step_seconds:11340,step_after_shell_plus_grace_seconds:58,
      step_minutes:steps,step_total_minutes:225,job_minutes:227,job_unassigned_minutes:2,
      preflight_and_emission_shell_seconds_each:270,preflight_and_emission_kill_seconds_each:30,
      qualification:"These are configured limits and arithmetic allowances, not observed duration or a proof that whole IO/build operations finish. The inherited 5-minute preflight/emission steps equal270+30 and give no separately bounded shell-tail allowance. Runtime and actual duration remain pending."
    },
    retained_evidence:{original499_roles_preserved_in_order:true,new_roles:9,total_roles:508,priority_roles:W.priority_roles.length,required_success_whole_roles:W.required_success_whole_roles,console_bytes:2097152,complete_failed_tool_streams_retained:true,original_common_report_retained_and_gzip_roundtrip_checked:true,no_INDEX_as_full_body:true},
    qualifications:{SOURCE_structure_not_reexecuted:true,cold_build_pending:true,linked_HIA_execution:false,numeric_or_compatibility_qualification:false,isolated_capsule_capacity_savings_not_transferred:true,prior_integrated86_or_CPU31a_qualification_not_transferred:true},
    complete_selected_reads:{logical_files:reads.length,logical_bytes:reads.reduce((s,p)=>s+p.bytes,0),distinct_blobs:selectedPhysical.size,distinct_bytes:Array.from(selectedPhysical.values()).reduce((s,p)=>s+p.bytes,0),files:reads}
  };
}
return reviewConvColdInterface;
