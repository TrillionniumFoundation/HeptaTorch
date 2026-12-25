return async function reviewConvParametersDraftInterface(IO,H){
const BASE={"program":{"path":"continuation/main_f32_current86_conv_parameters_v1/apply_source.py","blob_sha":"627df7bc715cf43a6cfef098e65c0136b440b842","bytes":34773,"sha256":"883f6e957b9ecce418ae666a14af530f491b280eaaf613bc2acc22b661424a35"},"derivation":{"path":"continuation/main_f32_current86_conv_parameters_v1/draft-interface-v1/derivation.json","blob_sha":"0656b99fe023651cd6c18b93f8d443a42a6177c8","bytes":120281,"sha256":"e9d531339b25689e2fb00d6129af68e2df0b00746c7d8f82c57bca72ae260011"},"plan":{"path":"continuation/main_f32_current86_conv_parameters_v1/draft-interface-v1/input-plan.json","blob_sha":"062f2f7d66b00429cfc426e82ccca31d5661867c","bytes":152459,"sha256":"cd553e521fe6fb4ad5b4b3f8541c1cd479a0de4231bb1afe45877a8953f10257"},"parent_program":{"path":"continuation/main_f32_current86_remaining_cfg_v1/apply_source.py","blob_sha":"eabcb25c676c03535db91400e45ac8ea2a32974b","bytes":26626,"sha256":"1244168f052cc2ddb675bfabebb748d73614a2d215eacc897c2723333cda213c"},"parent_input":{"path":"continuation/main_f32_current86_remaining_cfg_v1/input.json","blob_sha":"3c4e59b2ab46ae818df1dabb2390182c11b3c6c0","bytes":156111,"sha256":"96caaa3adf87f58716359f64017ff759672db311709c734269f776dcc1ef36f1"}};

  const checks=[],whole=[],raws=new Map();
  const need=(ok,message)=>{if(!ok)throw Error(message);checks.push(message);};
  const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
  const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  const p4=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  async function read(p){
    const key=p.path+"@"+p.blob_sha;if(raws.has(key))return raws.get(key);
    const got=await IO.read(p),raw=typeof got==="string"?got:got.raw;
    need(typeof raw==="string","whole UTF8 body: "+p.path);
    const id=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>id[k]===p[k]),"whole three identities: "+p.path);
    raws.set(key,raw);whole.push(p4(p));return raw;
  }
  function functions(raw){
    const matches=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)],out={};
    for(let i=0;i<matches.length;i++){let end=i+1<matches.length?matches[i+1].index:raw.indexOf("\nif __name__",matches[i].index);if(end<0)end=raw.length;out[matches[i][1]]=raw.slice(matches[i].index,end);}
    return out;
  }
  function args(body){const m=/^def [A-Za-z_]\w*\(([\s\S]*?)\):/.exec(body);need(!!m,"complete Python function signature");return m[1].split(",").map(s=>s.trim());}
  function contains(body,text,label){need(body.includes(text),label);}
  function constant(raw,name){const line=raw.split("\n").find(s=>s.startsWith(name+" = "));need(!!line,"complete constant "+name);return JSON.parse(line.slice((name+" = ").length));}
  function one(raw,before,after,label){need(before&&after&&before!==after&&raw.split(before).length===2,label+" unique before");const q=raw.replace(before,after);need(q.split(after).length===2&&q.replace(after,before)===raw,label+" whole inverse");return q;}
  const program=await read(BASE.program),parentProgram=await read(BASE.parent_program);
  const D=JSON.parse(await read(BASE.derivation)),Plan=JSON.parse(await read(BASE.plan)),PI=JSON.parse(await read(BASE.parent_input));
  const F=functions(program),PF=functions(parentProgram);
  need(same(constant(program,"PARENT"),p4(BASE.parent_program))&&same(constant(program,"PARENT_INPUT"),p4(BASE.parent_input)),"exact whole parent program and input constants");
  need(D.draft_status==="INTERFACE_REVIEW_DRAFT_NOT_EXECUTABLE"&&Plan.status==="DRAFT_NO_EXECUTABLE_INPUT_OR_READY","draft status is explicit and is not executable final input");
  need(!("after_runtime" in D)&&!("source82_after" in D)&&!("after_files" in D),"pending aggregate/source/after-file identities are absent rather than fabricated");
  need(same(D.pending_full_parent_replay,["after_runtime","source82_after","after_files.manifest","updated_module_plan_unit19"]),"explicit whole-parent derivation work still pending");
  need(same(Plan.program,p4(BASE.program))&&same(D.program,p4(BASE.program)),"both small draft records bind the complete candidate program");
  need(same(Plan.parent_input,p4(BASE.parent_input))&&same(Plan.parent_derivation,D.parent_derivation),"plan binds complete frozen parent");
  const PD=JSON.parse(await read(D.parent_derivation));
  need(same(D.parent_program,p4(BASE.parent_program))&&same(D.parent_input,p4(BASE.parent_input)),"draft derivation parent pins");
  need(same(PD.source82_after,D.source82_before)&&same(PD.client14,D.client14)&&same(PD.after_runtime,D.before_runtime),"complete parent descriptor maps and aggregate identity");
  need(Object.keys(D.source82_before).length===82&&Object.keys(D.client14).length===14,"exact separate source82 and client14 domains");
  need(Object.values(D.client14).reduce((s,p)=>s+p.bytes,0)===344707,"complete fourteen-client declared byte census");
  need(same(Plan.preserve_complete_parent_runtime,{file_count:PI.file_count,python_files:PI.python_files,full_file_bytes:PI.full_file_bytes,files:PI.files}),"all 451 original parent runtime descriptors retained exactly");
  need(PI.file_count===451&&PI.python_files===53&&PI.full_file_bytes===75161335,"fixed parent runtime census");
  need(PI.files.length===PI.file_count&&new Set(PI.files.map(p=>p.path)).size===PI.file_count&&PI.files.reduce((s,p)=>s+p.bytes,0)===PI.full_file_bytes&&PI.files.filter(p=>p.path.endsWith(".py")).length===PI.python_files,"full parent descriptor count/bytes/Python calculation; no whole451 claim");
  need(same(D.before_counts,D.after_counts)&&D.after_counts.functions===4396&&D.after_counts.blocks===44803&&D.after_counts.instructions===208973&&D.after_counts.units===64&&D.after_counts.external_calls===24242,"declared parameter-only source count invariance");
  need(same(D.source_deltas,{bytes:-1316,blocks:0,instructions:0,functions:0,units:0,external_calls:0}),"explicit source-only delta");
  need(Object.keys(D.original14_limits).length===14,"all fourteen original limits declared");
  for(const name of ["require","identity","initial_read","module"])need(F[name]===PF[name],"unchanged complete inherited utility: "+name);
  const baseArgs=["root","P","R","remaining_binding","I","input_fact"],roots=["recovery_output","source_output","client_output","adamw_output","fourteen_output","conv_output","remaining_output"];
  need(same(args(F.run_source),[...baseArgs,...roots,"output"])&&same(args(F.read_source),[...baseArgs,...roots,"output"])&&same(args(F.calculate),[...baseArgs,...roots,"output"]),"run/read/calculate exact fourteen positional arguments");
  need(args(PF.read_source).length===13&&same(args(PF.read_source).slice(6),roots.map(x=>x==="remaining_output"?"output":x)),"actual parent reader has thirteen arguments in the matching order");
  contains(F.bind,'return root, P, R, remaining_binding, I, input_fact',"candidate bind returns six slots");
  contains(F.bind,'remaining_binding = P.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])',"actual original parent bind called");
  contains(F.bind,'require(len(remaining_binding) == 6 and remaining_binding[0] == root,',"parent six-slot check remains");
  contains(F.bind,'program.resolve(strict=True) == Path(__file__).resolve(strict=True)',"exact executing program identity check");
  contains(F.bind,'for pin in I["files"]:\n        R.complete(R.relative(root, pin["path"]), pin)',"candidate bind reads all declared whole inputs");
  contains(F.bind,'sum(p["path"].endswith(".py") for p in I["files"]) == I["python_files"]',"candidate Python census is real exact sum");
  const parentCall='parent = P.read_source(*remaining_binding, recovery_output, source_output,\n                           client_output, adamw_output, fourteen_output, conv_output,\n                           remaining_output)';
  contains(F.construct,parentCall,"actual complete parent thirteen-position read call");
  need(F.construct.indexOf(parentCall)<F.construct.indexOf("facts = {}")&&F.construct.indexOf(parentCall)<F.construct.indexOf("before = "),"parent full read precedes current derivation and output calculations");
  contains(F.construct,'parent["status"] == "PASS_COMPLETE_STOPPED_REMAINING_CFG_PUBLIC_SOURCE_READBACK"',"exact parent stopped-read status");
  contains(PF.read_source,'"status": "PASS_COMPLETE_STOPPED_REMAINING_CFG_PUBLIC_SOURCE_READBACK"',"actual parent returns required stopped-read status");
  contains(PF.read_source,'raw == R.encode(value) and R.same(R.decode(raw), value)',"parent reader recomputes complete report and exact bytes");
  for(const s of ['parent["public_source_merge_complete"] is True','parent["qualification_transferred"] is False'])contains(F.construct,s,"current parent acceptance: "+s);
  const ancestorPins=PI.files.filter(p=>/main_f32_current86_(conv_pair|fourteen_forward|adamw|client_union)_v1\/apply_/.test(p.path));
  need(ancestorPins.length===4,"four exact small ancestry producer programs");
  const ancestors={};
  for(const p of ancestorPins)ancestors[p.path]=functions(await read(p));
  const getAncestor=tag=>{const p=ancestorPins.find(x=>x.path.includes("current86_"+tag+"_v1/"));need(!!p,"ancestry role "+tag);return {pin:p,F:ancestors[p.path]};};
  const conv=getAncestor("conv_pair"),forward=getAncestor("fourteen_forward"),adam=getAncestor("adamw"),client=getAncestor("client_union");
  contains(PF.bind,'return root, P, R, conv_binding, I, input_fact',"remaining parent bind links Conv at slot3");
  contains(conv.F.bind,'return root, F, R, fourteen_binding, I, input_fact',"Conv bind links fourteen at slot3");
  contains(forward.F.bind,'return root, A, R, adamw_binding, I, input_fact',"fourteen bind links AdamW at slot3");
  contains(adam.F.bind,'return root, C, R, client_binding, I, input_fact',"AdamW bind links complete client at slot1");
  contains(F.construct,"A = remaining_binding[3][3][1]","construct resolves actual AdamW utility module");
  contains(F.calculate,"A = remaining_binding[3][3][1]","calculate resolves same AdamW utility module");
  contains(F.calculate,"C = remaining_binding[3][3][3][1]","calculate resolves actual public-client module");
  const symbolicClient=["root","client_module","R","client_binding","I","fact"],symbolicForward=["root","adam_module","R",symbolicClient,"I","fact"],symbolicConv=["root","forward_module","R",symbolicForward,"I","fact"],symbolicRemaining=["root","conv_module","R",symbolicConv,"I","fact"];
  need(symbolicRemaining[3][3][1]==="adam_module"&&symbolicRemaining[3][3][3][1]==="client_module","nested complete six-slot indices resolve A and C correctly");
  for(const name of ["fixed","whole_tree","replace_whole","check_sources","module"])need(!!adam.F[name],"actual A callable exists: "+name);
  need(same(args(adam.F.check_sources),["B","R","base","expected"])&&same(args(client.F.import_complete_client),["R","output","expected"]),"actual A/C callable parameter contracts");
  contains(adam.F.check_sources,'return raw, units, summary, external',"original source builder wrapper returns four expected values");
  contains(F.calculate,'prior = A.check_sources(B, R, remaining_output / "source82", before)',"whole original physical SOURCE builder gate");
  contains(F.calculate,'candidate = A.check_sources(B, R, output / "source82", after)',"whole candidate physical SOURCE builder gate");
  contains(F.calculate,'imports = C.import_complete_client(R, output, D["client14"])',"actual complete fourteen-module import gate");
  contains(client.F.import_complete_client,'finally:\n        for name in list(sys.modules):',"original public SOURCE import namespace cleanup retained");
  contains(F.calculate,'R.same(imports, parent["report"]["value"]["actual_python_source_import"])',"complete import/export return compared to actual parent field");
  contains(PF.calculate,'"actual_python_source_import": imports',"parent report really supplies complete import/export field");
  const builderPin=PI.files.find(p=>p.blob_sha===D.source82_before["tools/current_runtime/build.py"].blob_sha);
  need(!!builderPin,"fixed builder complete input exists");const builder=await read(builderPin),BF=functions(builder);
  need(same(args(BF.check_sources),["manifest","source_root","bind"]),"original builder check_sources parameter contract");
  contains(BF.check_sources,"return raw, units, summary","actual builder returns three values to A wrapper");
  contains(BF.check_sources,'require(core.keys() == runtime["definitions"].keys()',"complete builder coverage gate");
  contains(BF.check_sources,'require(actual == sig and provider != entry["name"]',"complete imported ABI/effect gate");
  contains(BF.check_sources,'require(ready, "cyclic module imports")',"complete module dependency gate");
  contains(F.verify_hia,'old_raw, old_units, old_summary, old_external = old_state',"current verifier consumes actual four-slot source result");

  const capsuleRows=[],capsules=[];
  let priorRebuild=await read(D.original_pair_rebuild);
  need(D.original_capsules.length===2&&D.original_capsules[0].role==="mode"&&D.original_capsules[1].role==="post_mode","ordered mode then post-mode capsules");
  need(Plan.original_capsules.length===43,"all43 original capsule descriptors declared");
  const unionCaps=D.original_capsules.flatMap(c=>Object.values(c.files));
  need(same([...Plan.original_capsules].sort((a,b)=>a.path.localeCompare(b.path)),[...unionCaps].sort((a,b)=>a.path.localeCompare(b.path))),"plan exact original43 descriptors");
  for(const c of D.original_capsules){
    const map={};for(const [path,p]of Object.entries(c.files)){need(path===p.path&&path.startsWith(c.prefix),"exact original capsule path "+path);map[path.slice(c.prefix.length)]=await read(p);}
    const E=JSON.parse(map["SOURCE_INDEX.json"]),vkey=c.role==="mode"?"conv-mode":"conv-post-mode",V=E.variants[vkey];
    need(same(Object.keys(E.variants),[vkey]),"exact one original variant "+c.role);
    need(same(E.limits,D.original14_limits)&&Object.keys(E.limits).length===14,"all14 unchanged capsule limits "+c.role);
    const local=p=>{need(typeof map[p.path]==="string","complete local capsule dependency "+c.role+":"+p.path);const id=H.identity(map[p.path]);need(id.bytes===p.bytes&&id.sha256===p.sha256,"original two-key capsule identity "+c.role+":"+p.path);return map[p.path];};
    for(const key of ["index","transform","rebuild","cfg_transform"]){const p=c[key];need(map[p.path.slice(c.prefix.length)]===await read(p),"exact original program binding "+c.role+":"+key);}
    const X=JSON.parse(local(V.transform_extraction));
    need(X.public_prefix+X.selected_function===local(V.transform),"whole extracted original transform "+c.role);
    const INV=JSON.parse(local(E.rebuild_inverse));
    need(same({bytes:H.identity(priorRebuild).bytes,sha256:H.identity(priorRebuild).sha256},INV.before),"complete rebuild predecessor "+c.role);
    let projected=priorRebuild;
    for(const [i,e]of INV.edits.entries())projected=one(projected,e.before,e.after,c.role+" rebuild forward "+i);
    need(projected===map["rebuild.py"],"complete historical rebuild forward "+c.role);
    need(same({bytes:H.identity(projected).bytes,sha256:H.identity(projected).sha256},INV.after),"complete rebuild successor "+c.role);
    for(const [i,e]of [...INV.edits].reverse().entries())projected=one(projected,e.after,e.before,c.role+" rebuild inverse "+i);
    need(projected===priorRebuild,"complete historical rebuild inverse "+c.role);
    priorRebuild=map["rebuild.py"];
    const G=functions(local(V.transform)),J=functions(map["rebuild.py"]),CFG=functions(local(V.cfg_transform));
    const projectionName=c.role==="mode"?"conv_projection":"post_mode_projection";
    need(args(G[projectionName]).length===(c.role==="mode"?3:4),"actual original projection positional API "+c.role);
    contains(G[projectionName],c.role==="mode"?"return result,D":"return projected.encode(),D","actual projection returns body/proof "+c.role);
    for(const k of ["parse","operation","term","typed","dominators"])need(!!CFG[k],"actual original CFG callable "+c.role+":"+k);
    const proof=JSON.parse(local(V.projection.details)),scope=JSON.parse(local(V.projection.scope)),history=JSON.parse(local(V.history));
    const original=local(V.changed[D.changed_function.name].before),after=local(V.changed[D.changed_function.name].after);
    need(proof.whole_before===original&&proof.whole_projected_static_only===after,"whole original proof function endpoints "+c.role);
    need(V.changed[D.changed_function.name].owner===D.changed_function.owner&&scope.owner===D.changed_function.owner,"actual original helper owner "+c.role);
    need(Object.keys(V.changed).length===1&&Object.keys(V.changed)[0]===D.changed_function.name,"one original changed helper "+c.role);
    need(same(scope.literal_modes,{conv2d_tracking_core_r46_v1:0,conv_first_geometry:1}),"complete original two mode routes "+c.role);
    need(history.records.length===(c.role==="mode"?8:9)&&history.records.filter(x=>x.exit_code!==0).length===(c.role==="mode"?2:1),"original history populations and failures "+c.role);
    for(const r of history.records){need(r.complete&&r.durable&&r.terminal&&!r.truncated,"preserved original history record "+c.role+":"+r.exit_code);need(same(Object.keys(r.original_streams).sort(),["stderr","stdout"]),"complete original history stream descriptor set "+c.role);}
    need(history.no_original_failure_erased===true&&history.behavior_qualified===false,"no historical failure erased or behavior transfer "+c.role);
    contains(J.verify_history,c.role==="mode"?'len(H["records"])==8':'len(H["records"])==9',"actual original history reader population gate "+c.role);
    contains(J.verify_history,c.role==="mode"?'sum(r["exit_code"]!=0 for r in H["records"])==2':'sum(r["exit_code"]!=0 for r in H["records"])==1',"actual original history failure gate "+c.role);
    need(args(J.verify_history).join(",")==="ns,V","actual history API "+c.role);
    for(const p of Object.values(V.projection))if(p&&typeof p==="object"&&"path"in p&&"bytes"in p&&"sha256"in p)local(p);
    local(proof[c.role==="mode"?"parameter_verifier":"original_parameter_verifier"]);
    if(c.role==="mode"){
      contains(G.conv_projection,'exec(compile(segment,E["producer"]["path"]+"#whole-liveness","exec"),env)',"MODE executes original whole liveness segment");
      contains(G.conv_projection,"assert independent==full","MODE requires independent full fixed point equality");
      contains(G.conv_projection,'assert dead==D["dead_mode_parameters"]and len(dead)==10',"MODE exact original ten dead mode parameters");
      contains(G.conv_projection,'exec(compile(vcore,E["validator"]["path"]+"#whole-parameter-verifier","exec"),scope)',"MODE executes original parameter verifier");
      need(Object.keys(proof.dead_mode_parameters).length===10&&proof.removed_edge_arguments===29,"MODE complete proof population");
    }else{
      const fixed=JSON.parse(local(V.projection.fixed_point)),published=JSON.parse(local(V.projection.history)),md=JSON.parse(local(V.projection.mode_details)),dd=JSON.parse(local(V.projection.mode_derivation));
      local(md.parameter_verifier);local(published.original_parameter_verifier);local(dd.functions[D.changed_function.name].before);local(dd.functions[D.changed_function.name].after);
      contains(G.post_mode_projection,"assert live==original_full_live and rounds[-1]=={}","POST requires independent least fixed point");
      contains(G.post_mode_projection,'assert enc(full_fp)==read(E["fixed_point"]["path"],E["fixed_point"])',"POST compares complete fixed-point proof bytes");
      contains(G.post_mode_projection,'assert enc(full_projection)==read(E["details"]["path"],E["details"])',"POST compares complete projection proof bytes");
      contains(G.post_mode_projection,'assert enc(full_history)==read(E["history"]["path"],E["history"])',"POST recomputes complete previous-mode history bytes");
      contains(G.post_mode_projection,"T.typed(B);T.typed(PB);assert T.dominators(B,ee)==T.dominators(PB,pe)","POST actual typed and dominator calls");
      need(fixed.fixed_point_reached===true&&fixed.original_and_independent_solutions_equal===true&&fixed.finite_parameter_lattice_size===323,"complete original fixed-point facts bound");
      need(fixed.independent_rounds.length+1===fixed.independent_states.length&&Object.keys(fixed.independent_rounds.at(-1)).length===0,"complete fixed-point transcript lengths and terminal round");
      need(proof.removed_parameter_count===11&&proof.removed_edge_arguments===32&&published.removed_parameter_count===10&&published.removed_edge_arguments===29,"POST and preserved MODE removal domains remain distinct");
      need(Object.values(proof.removed_parameters).flat().every(v=>!v.startsWith("cap_mode_")),"POST removed parameters exclude prior cap_mode population");
    }
    capsuleRows.push({role:c.role,files:Object.values(c.files).map(p4),projection:c.transform,history:c.files[c.prefix+V.history.path],proof:c.files[c.prefix+V.projection.details.path],scope:c.files[c.prefix+V.projection.scope.path],whole_rebuild_forward_inverse:true});
    capsules.push({c,E,V,map,proof,scope,original,after,J,G,CFG});
  }
  contains(F.read_capsules,'def local_read(path, expected=None, raw_map=raws, reader=J):',"capsule-local reader captures each exact dictionary and reader");
  contains(F.read_capsules,'require(rel in raw_map, "original transform read stays in declared capsule")',"transform reader cannot leave original namespace");
  contains(F.read_capsules,'reader.pin(raw) == {k: expected[k] for k in ("bytes", "sha256")}',"original two-key dependency pin checked after full three-key intake");
  contains(F.read_capsules,'return capsules',"read_capsules returns complete ordered capsules");
  contains(F.project_helper,'middle, mode_proof = MG.conv_projection(mread, MV["projection"], before)',"real MODE transform call");
  contains(F.project_helper,'after, post_proof = PG.post_mode_projection(pread, PV["projection"], middle, B)',"real POST transform call with actual fixed builder");
  contains(F.project_helper,'return middle, after, mode_proof, post_proof',"actual two-transform result tuple");
  contains(F.verify_hia,'J.verify_history(root / item["prefix"], V)',"actual original history readers called on both declared namespaces");
  contains(F.verify_hia,'calls.append({"owner": unit["name"], "function": caller, "count": count,',"complete caller reconstruction uses physical new_units");
  contains(F.verify_hia,'R.same(calls, scope["all_actual_helper_callers"]) and len(calls) == 2',"full caller body/count/ABI equality remains a real gate");
  contains(F.verify_hia,'old_owners == new_owners and old["signatures"] == new["signatures"]',"complete global ownership and signature comparison remains");
  contains(F.verify_hia,'len(old["definitions"]) == len(new["definitions"]) == 4396',"complete global function population remains4396");
  contains(F.verify_hia,'old["definitions"][name].split(b"\\n", 1)[0]' .replace('old["definitions"][name]','raw'),"all whole function headers compared");
  contains(F.verify_hia,'if name != HELPER:\n            require(new["definitions"][name] == raw, "all4395 other whole functions")',"all4395 other complete bodies required unchanged");
  for(const k of ["before","mode","post_mode"])contains(F.verify_hia,'"'+k+'": verify_typed(',"actual complete typed helper state "+k);
  contains(F.verify_typed,'_, environments = G.typed(blocks)',"real original typed SSA/edge checker");
  contains(F.verify_typed,'dom = G.dominators(blocks, entry)',"real complete reachable/dominator checker");
  contains(F.verify_typed,'target in parsed["signatures"]',"complete call target must exist");
  contains(F.verify_typed,'types_ == sig[0] and (result.encode(),) == sig[1]',"complete call arguments and result checked");
  contains(F.verify_typed,'set(sig[2]).issubset(set(signature[2]))',"complete call effect contract checked");

  const mode=capsules[0],post=capsules[1],HELPER=D.changed_function.name;
  need(mode.after===post.original&&mode.original===post.map["functions/history/"+HELPER+".hepta"],"exact complete MODE/POST shared endpoints");
  for(const [body,key]of [[mode.original,"before"],[mode.after,"middle"],[post.after,"after"]])need(same(H.identity(body),D.changed_function[key]),"complete helper three identities "+key);
  function unitFunctions(raw){
    const defs={},imports={},ms=[...raw.matchAll(/^fn ([A-Za-z_]\w*)\([^\n]*\n/gm)];
    for(const m of ms){if(m[0].endsWith("external()\n")){imports[m[1]]=m[0];continue;}need(/entry\([^)]+\)\n$/.test(m[0]),"whole unit function entry "+m[1]);const end=raw.indexOf("\nend\n",m.index+m[0].length);need(end>=0,"whole unit function end "+m[1]);need(!(m[1]in defs),"unique whole unit function "+m[1]);defs[m[1]]=raw.slice(m.index,end+5);}
    return {defs,imports,prefix:raw.slice(0,ms[0].index)};
  }
  const beforeUnitPin=D.parent_after_files.find(r=>r.source_path===D.changed_function.source_path).pin;
  need(same(beforeUnitPin,PD.after_files.find(r=>r.source_path===D.changed_function.source_path).pin),"exact complete parent unit19 descriptor");
  const beforeUnit=await read(beforeUnitPin),afterUnit=await read(D.fixed_after_unit19);
  let unitProjected=one(beforeUnit,mode.original,mode.after,"whole unit MODE");
  unitProjected=one(unitProjected,post.original,post.after,"whole unit POST");
  need(unitProjected===afterUnit,"complete unit19 equals two original function projections");
  need(one(one(afterUnit,post.after,post.original,"whole unit inverse POST"),mode.after,mode.original,"whole unit inverse MODE")===beforeUnit,"complete unit19 two-stage full inverse");
  need(H.identity(beforeUnit).bytes-H.identity(afterUnit).bytes===1316,"complete unit19 exact1316-byte source reduction");
  const U=unitFunctions(beforeUnit),NU=unitFunctions(afterUnit);
  need(same(U.imports,NU.imports)&&U.prefix===NU.prefix&&same(Object.keys(U.defs),Object.keys(NU.defs)),"whole unit import/export/header/function order retained");
  let changed=[];
  for(const name of Object.keys(U.defs)){
    need(U.defs[name].split("\n",1)[0]===NU.defs[name].split("\n",1)[0],"whole unit exact function header "+name);
    if(U.defs[name]!==NU.defs[name])changed.push(name);
    else need(H.identity(U.defs[name]).blob_sha===H.identity(NU.defs[name]).blob_sha,"other unit function whole identity "+name);
  }
  need(same(changed,[HELPER]),"only one complete function in unit19 changes");
  need(U.defs[HELPER]===mode.original&&NU.defs[HELPER]===post.after,"actual whole-unit helper endpoints");
  function signature(raw){
    const m=/^fn [A-Za-z_]\w*\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n/.exec(raw);need(!!m,"complete HIA header grammar");
    const inputs=m[1]?m[1].split(",").map(p=>p.split(":")[1]):[],outputs=m[2]?m[2].split(","):[],effects=m[3]?m[3].split(",").sort():[];
    const tuple=a=>"("+a.map(x=>"b'"+x+"'").join(", ")+(a.length===1?",":"")+")";
    return {header:m[0],entry:m[4],inputs,outputs,effects,repr:"("+tuple(inputs)+", "+tuple(outputs)+", "+tuple(effects)+")"};
  }
  const sig=signature(mode.original);
  need(sig.inputs.length===9&&sig.entry==="b4"&&same(sig.outputs,["u64"]),"original complete helper nine-parameter entry");
  need(signature(mode.after).header===sig.header&&signature(post.after).header===sig.header,"whole top-level helper ABI header unchanged in both stages");
  for(const c of capsules){
    need(c.V.changed[HELPER].typed_ABI===sig.repr,"original scope helper ABI matches actual function "+c.c.role);
    const actual=[];
    for(const [name,body]of Object.entries(NU.defs)){
      const targets=[...body.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]),count=targets.filter(x=>x===HELPER).length;
      if(count){const id=H.identity(body),row={owner:"scan3920v1_19",function:name,count,ABI:signature(body).repr};row[c.c.role==="mode"?"body":"whole"]={bytes:id.bytes,sha256:id.sha256};actual.push(row);}
    }
    need(same(actual,c.scope.all_actual_helper_callers),"complete known unit19 callers agree with original whole scopes "+c.c.role);
    for(const [name,p]of Object.entries(c.V.wrappers))need(U.defs[name]===NU.defs[name]&&NU.defs[name]===c.map[p.path],"both complete wrapper bodies unchanged "+c.c.role+":"+name);
  }
  const calls=raw=>[...raw.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]);
  need(calls(mode.original).length===97&&same(calls(mode.original),calls(mode.after))&&same(calls(mode.after),calls(post.after)),"same97 ordered helper call sites in both projections");
  need(same(calls(beforeUnit),calls(afterUnit)),"complete unit19 ordered call sites unchanged");
  need((beforeUnit.match(/^block /gm)||[]).length===(afterUnit.match(/^block /gm)||[]).length&&beforeUnit.split(" = ").length===afterUnit.split(" = ").length,"complete unit block and instruction counts unchanged");
  function blocks(raw){
    const lines=raw.match(/[^\n]*\n/g);need(lines.join("")===raw&&lines.at(-1)==="end\n","complete helper line coverage");
    const out=[],map={};let cur;
    for(const line of lines.slice(1,-1)){
      const m=/^block (\w+)\(([^()]*)\)\n$/.exec(line);
      if(m){cur={name:m[1],header:line,params:m[2]?m[2].split(",").map(p=>p.split(":")):[],lines:[]};need(!(cur.name in map),"unique helper block "+cur.name);map[cur.name]=cur;out.push(cur);}
      else{need(!!cur&&line.startsWith("  "),"complete helper operation line");cur.lines.push(line);}
    }
    need(out.length===36&&out.every(b=>b.lines.length>0),"all36 nonempty helper blocks");
    return {head:lines[0],list:out,map};
  }
  const edge=s=>{const m=/^(\w+)\(([^()]*)\)$/.exec(s);need(!!m,"original successor syntax");return {edge:m[1],args:m[2]?m[2].split(","):[]};};
  function term(s){s=s.trim();if(s.startsWith("jump "))return edge(s.slice(5));if(s.startsWith("branch ")){const m=/^branch (\w+) (\w+\([^()]*\)) (\w+\([^()]*\))$/.exec(s);need(!!m,"complete original branch syntax");return {condition:m[1],true:edge(m[2]),false:edge(m[3])};}const m=/^ret\((\w+)\)$/.exec(s);need(!!m,"complete original return syntax");return {return:m[1]};}
  function projectEdges(before,after,removed,expectedParameters,expectedEdges,label){
    const old=blocks(before),now=blocks(after);need(old.head===now.head&&same(old.list.map(b=>b.name),now.list.map(b=>b.name)),label+" complete block order and header");
    let edges=0,parameters=0;
    function pair(left,right){
      if("return"in left){need(same(left,right),label+" identical return");return;}
      if("condition"in left){need(left.condition===right.condition,label+" original branch condition");pair(left.true,right.true);pair(left.false,right.false);return;}
      need(left.edge===right.edge,label+" original successor target");
      const gone=new Set(removed[left.edge]||[]),mask=old.map[left.edge].params.map(p=>!gone.has(p[0]));
      need(left.args.length===mask.length&&same(right.args,left.args.filter((v,i)=>mask[i])),label+" exact removed successor arguments");
      edges+=mask.filter(x=>!x).length;
    }
    let inverse=now.head;
    for(const b of old.list){
      const q=now.map[b.name],gone=new Set(removed[b.name]||[]);parameters+=gone.size;
      need(same(q.params,b.params.filter(p=>!gone.has(p[0]))),label+" ordered remaining parameters "+b.name);
      need(q.lines.slice(0,-1).join("")===b.lines.slice(0,-1).join(""),label+" complete noncontrol lines "+b.name);
      pair(term(b.lines.at(-1)),term(q.lines.at(-1)));
      for(const name of gone)need(!new RegExp("\\b"+name+"\\b").test(q.lines.join("")),label+" removed parameter no remaining use "+name);
      inverse+=b.header+q.lines.slice(0,-1).join("")+b.lines.at(-1);
    }
    inverse+="end\n";
    need(parameters===expectedParameters&&edges===expectedEdges,label+" exact parameter and edge populations");
    need(inverse===before,label+" complete helper textual inverse");
    return {before:H.identity(before),after:H.identity(after),blocks:36,removed_parameters:parameters,removed_edge_arguments:edges,complete_noncontrol_lines_identical:true,conditions_targets_and_order_preserved:true,complete_inverse:true};
  }
  const modeRemoved=Object.fromEntries(Object.entries(mode.proof.dead_mode_parameters).map(([b,p])=>[b,[p]]));
  const modeEdges=projectEdges(mode.original,mode.after,modeRemoved,10,29,"MODE");
  const postEdges=projectEdges(post.original,post.after,post.proof.removed_parameters,11,32,"POST");
  need(mode.original.length-mode.after.length===598&&post.original.length-post.after.length===718,"two exact complete source-byte reductions");
  contains(F.construct,'for row in PD["after_files"]:',"all five exact parent after files are whole inputs");
  contains(F.construct,'A.fixed(root, R, row["pin"], facts) == before[row["source_path"]]',"complete parent after-file bodies must equal physical parent SOURCE");
  contains(F.construct,'R.same({n: identity(b) for n, b in after.items()}, D["source82_after"])',"all82 current output identities are an exact dictionary equality");
  contains(F.construct,'R.same({n: identity(b) for n, b in client.items()}, D["client14"])',"all14 client output identities are an exact dictionary equality");
  contains(F.construct,'for row in D["after_files"]:',"all fixed final after files will be reread");
  contains(F.construct,'inverse == before',"all82 complete source bytes required to invert to parent");
  contains(F.construct,'len(D["changed_source_paths"]) == 3',"exact runtime/unit/manifest changed-source set");
  contains(F.calculate,'R.inventory(output) in (expected, sorted(expected + ["REPORT.json"]))',"exact96 products plus optional report inventory");
  contains(F.calculate,'require(raw == body, "complete candidate bytes equal fixed derivation")',"complete physical output bytes compared to derived bytes");
  contains(F.calculate,'compile(raw, name, "exec")',"all original14 client source modules compiled");
  contains(F.read_source,'raw == R.encode(value) and R.same(R.decode(raw), value)',"independent reader requires full report bytes and full value");
  contains(F.run_source,'R.write_new(output / "REPORT.json", R.encode(value))',"actual complete report emitted");
  contains(F.run_source,'return read_source(root, P, R, remaining_binding, I, input_fact, recovery_output,\n                       source_output, client_output, adamw_output, fourteen_output,\n                       conv_output, remaining_output, output)',"run returns the independent complete reader with all fourteen arguments");
  contains(F.run_source,'for base in (root, recovery_output, source_output, client_output,\n                                 adamw_output, fourteen_output, conv_output, remaining_output)',"new output disjoint from every existing parent tree");
  for(const k of ["native_executed","Torch_executed","numerical_qualification","compatibility_qualification","qualification_transferred"])contains(F.read_source,'"'+k+'": False',"current reader qualification remains false: "+k);
  contains(F.calculate,'"independent_capsule_image_savings_transferred": False',"historical image savings not transferred");
  contains(F.main,'result = (run_source if args.mode == "run" else read_source)(*bound, *previous, output)',"ordinary CLI dispatch uses exact six plus seven plus output order");
  need(!/\b(?:G|J|MG|PG|MJ|PJ)\.(?:cold|parent|prepare_variant)\s*\(/.test(program),"no historical whole capsule build or native preparation is invoked");
  need(!/\bsubprocess\b/.test(program),"candidate adds no compiler/native subprocess invocation");
  const currentInputKeys=[...new Set([...program.matchAll(/\bI\["([^"]+)"\]/g)].map(m=>m[1]))].sort();
  return {
    schema:"heptatorch.conv-parameters.peer-draft-production-interface.v1",
    status:"PASS_LIMITED_DRAFT_INTERFACE_REVIEW_NOT_EXECUTABLE_READY",
    candidate:p4(BASE.program),draft_derivation:p4(BASE.derivation),input_plan:p4(BASE.plan),
    checks:checks.length,complete_checks:checks,
    whole_inputs:whole.length,whole_input_bytes:whole.reduce((s,p)=>s+p.bytes,0),complete_whole_inputs:whole,
    declared_parent_runtime:{files:451,python_files:53,bytes:75161335,all_descriptors_retained:true,all_bodies_read:false},
    interface:{bind_slots:6,run_read_arguments:14,parent_read_arguments:13,parent_read_first:true,A:"remaining_binding[3][3][1] -> original AdamW utilities",C:"remaining_binding[3][3][3][1] -> original complete public-client producer",current_required_input_keys:currentInputKeys},
    capsule_bindings:capsuleRows,
    static_selected_source:{whole_before_unit:p4(beforeUnitPin),whole_after_unit:p4(D.fixed_after_unit19),whole_two_stage_inverse:true,unit_functions:Object.keys(U.defs).length,only_changed_function:HELPER,mode:modeEdges,post_mode:postEdges,ordered_helper_calls:97,selected_complete_unit_callers:2},
    actual_call_contracts:{original_MODE_and_POST_transforms:true,original_independent_fixed_point_and_complete_proof_byte_checks:true,actual_parent_thirteen_argument_reader_first:true,whole_before_and_after_builder_calls:true,whole_owner_ABI_callers_and_typed_checks:true,original_history_calls_with_failures_preserved:true,complete_output_and_report_bytes_compared:true,original14_client_import_and_cleanup:true},
    qualification:{actual_CPython_executed:false,actual_original_Python_transforms_executed_by_this_peer:false,full451_runtime_replay:false,full82_source_bodies_read:false,whole_aggregate_rebuilt:false,actual_compile:false,actual_native:false,numerical_qualification:false,refs_written:false,Actions_or_logs_or_artifacts_accessed:false},
    review_independence:{reviewer_was_4396_cold_workflow_author:true,reviewer_is_not_this_MODE_POST_producer_author:true,scope:"Independent finite ordinary producer/callee interface and selected whole capsule/unit source checks. Not independent requalification of prior4396 cold work."},
    unresolved_finalization:{executable_input_absent:true,full_output_aggregate_and_manifest_pending:true,final_runtime_and_publication_paths_pending:true,full_parent_replay_pending:true,actual_SOURCE_and_timing_pending:true},
    boundaries:["The candidate program is fixed but input-plan.json and draft derivation explicitly are not an executable final package.","Only required small producer programs, two original capsules, whole selected unit19 and descriptor records were read. The75MB parent closure was not replayed.","Existing source projection bodies and edge/parameter relations were checked statically; original Python transform, typed, history and complete parent readers remain mandatory at actual SOURCE execution.","Current global4396/64 ownership and module gates are verified as real production calls, not claimed to have executed in this peer.","No new numerical, protocol, memory, VM, compiler or native tests were introduced.","Original historical cold records remain historical and no source-size or image-size qualification is transferred."]
  };

};
