return (async function reviewInstalledProfileInterface(IO, H) {
    const P="continuation/installed_profile_isolated_reader_v1/";
    const fixed={
      derivation:{path:P+"complete-derivation.json",blob_sha:"c4f1c0b6f1525ac122f9797085e672f5572ad4cf",bytes:131937,sha256:"5d8cc2399f16a3b3839e7f28471f31fbab58ffacd4d0d3f5b6b848f8afd84a08"},
      input:{path:P+"runtime-input.json",blob_sha:"4f035aa13febdde9d7085a70f32aee93bca8943c",bytes:73155,sha256:"e3802ffb0ddb99ed25fcd519cc81b3b1edfc589597a89a92b2ac76822fd34cee"},
      helper:{path:P+"python/heptatorch_integrated/_isolated_reader.py",blob_sha:"d0f457187000086a2c7ec6feb90489b999f87d96",bytes:18305,sha256:"3ce7b7199526e8a79210f2ba5e479b662fc1a5b23147f5cd12608db5df1eb425"},
      wrapper:{path:P+"python/heptatorch_integrated/_profile.py",blob_sha:"ab2139107d287d1655dcc1d0cb9175f33cd4a1d9",bytes:12136,sha256:"a5fe1c86115fe4fd62df6b2af1bc9f1d12e30e66bf15d7cd41863b5a1ae07795"},
      installer:{path:P+"install_python.py",blob_sha:"a31ad1d4898f44c7dca71954fbe2a63ad0bb6dac",bytes:9320,sha256:"5ab67b230d12bafdf207739c9885baec403f087e01a2839d861e66fb4bd2fd3d"},
      producer:{path:"continuation/integrated_root_seed_profile_v1/build.py",blob_sha:"65b261e0e5d5ca121a974bd6c77d16839705ff46",bytes:82855,sha256:"487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"},
      producer_input:{path:"continuation/integrated_root_seed_profile_v1/input.json",blob_sha:"e76afc035407fe730a994985db8dc502dd8d6b36",bytes:141269,sha256:"eaeeb8654392c8baa92a4351ac8118f205db9e08620e3a0d78747069c3990946"},
      producer_controls:{path:"continuation/integrated_root_seed_profile_v1/source_controls.py",blob_sha:"299bf69a9185453e1e886db6842aefd1a4620b44",bytes:10114,sha256:"d8f43e43a743b059207f99fac218406c04f6830eacc639bd29badcfa63b4407b"}
    };
    let checkCount=0;
    const checks=[],reads=[],raws=new Map();
    function need(ok,label){checkCount++;if(!ok)throw Error("isolated-reader interface peer: "+label);checks.push(label);}
    function normalized(x){if(Array.isArray(x))return x.map(normalized);if(x&&typeof x==="object")return Object.fromEntries(Object.keys(x).sort().map(k=>[k,normalized(x[k])]));return x;}
    function same(a,b){return JSON.stringify(normalized(a))===JSON.stringify(normalized(b));}
    function id(pin){return {blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};}
    async function batch(pins){
      const fresh=pins.filter((p,i,a)=>!raws.has(p.path)&&a.findIndex(q=>q.path===p.path)===i);
      const settled=await Promise.allSettled(fresh.map(p=>IO.read(p)));
      for(let i=0;i<fresh.length;i++){
        const p=fresh[i],r=settled[i];need(r.status==="fulfilled","complete whole read "+p.path);
        const raw=r.value;need(typeof raw==="string","whole UTF8 "+p.path);
        need(same(H.identity(raw),id(p)),"whole three identities "+p.path);
        raws.set(p.path,raw);reads.push({...p});
      }
      for(const p of pins)need(same(H.identity(raws.get(p.path)),id(p)),"exact requested descriptor "+p.path);
    }
    function raw(p){const s=raws.get(p.path);need(typeof s==="string","complete body available "+p.path);return s;}
    function count(s,t){return t===""?0:s.split(t).length-1;}
    function body(s,name,kind="def"){
      const re=new RegExp("^"+kind+" "+name+"(?:\\(|:)","m"),m=re.exec(s);
      need(!!m,"whole "+kind+" "+name+" exists");
      const tail=s.slice(m.index+1),end=/\n(?=def |class |if __name__)/.exec(tail);
      return s.slice(m.index,end?m.index+1+end.index+1:s.length);
    }
    function defs(s){return [...s.matchAll(/^def ([A-Za-z_]\w*)\(/gm)].map(x=>x[1]);}
    function pyDict(s,name){
      const marker=name+" = ",matches=[...s.matchAll(new RegExp("^"+name+" = ","gm"))],start=matches.length===1?matches[0].index:-1;
      need(start>=0&&matches.length===1,"unique Python literal "+name);
      const begin=s.indexOf("{",start+marker.length);need(begin>=0,"dictionary start "+name);
      let level=0,quote=false,escape=false;
      for(let i=begin;i<s.length;i++){
        const c=s[i];
        if(quote){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')quote=false;continue;}
        if(c==='"'){quote=true;continue;}
        if(c==="{")level++;else if(c==="}"&&--level===0)return JSON.parse(s.slice(begin,i+1));
      }
      throw Error("incomplete literal "+name);
    }
    function has(s,t,label){need(s.includes(t),label);}
    await batch([fixed.derivation,fixed.input]);
    const D=JSON.parse(raw(fixed.derivation)),I=JSON.parse(raw(fixed.input));
    need(same(D.new_runtime_input,fixed.input),"D binds exact final runtime input");
    need(same(D.added_program,fixed.helper),"D binds complete new helper");
    need(D.program_routes.length===2,"exactly two edited existing programs");
    need(D.identical_full_file_aliases.length===5,"exactly five whole-file aliases");
    await batch([
      fixed.helper,fixed.wrapper,fixed.installer,fixed.producer,fixed.producer_input,fixed.producer_controls,
      D.old_factory_input,
      ...D.program_routes.flatMap(r=>[r.before,r.after]),
      ...D.identical_full_file_aliases.flatMap(r=>[r.before,r.after])
    ]);
    const OI=JSON.parse(raw(D.old_factory_input)),PI=JSON.parse(raw(fixed.producer_input));
    const routeFacts=[];
    for(const route of D.program_routes){
      need(["wrapper","installer"].includes(route.role),"only declared edited role "+route.role);
      need(same(route.after,fixed[route.role]),"fixed final "+route.role+" pin");
      let before=raw(route.before),after=raw(route.after),forward=before;
      need(route.edits.length===4,"four complete literals "+route.role);
      const edits=[];
      for(const [index,e] of route.edits.entries()){
        need(e.count===1&&e.old.length>0&&e.new.length>0&&e.old!==e.new,"nonempty distinct single literal "+route.role+"/"+index);
        need(count(forward,e.old)===1,"unique forward literal "+route.role+"/"+index);
        forward=forward.replace(e.old,e.new);
        edits.push({index,old_identity:H.identity(e.old),new_identity:H.identity(e.new)});
      }
      need(forward===after,"whole forward derivation "+route.role);
      let inverse=after;
      for(let i=route.edits.length-1;i>=0;i--){
        const e=route.edits[i];need(count(inverse,e.new)===1,"unique inverse literal "+route.role+"/"+i);
        inverse=inverse.replace(e.new,e.old);
      }
      need(inverse===before,"whole inverse derivation "+route.role);
      need(same(defs(before),defs(after)),"top-level function roster unchanged "+route.role);
      const changed=[],unchanged=[];
      for(const name of defs(before)){
        const b=body(before,name),a=body(after,name);
        if(b===a)unchanged.push({name,identity:H.identity(a)});else changed.push({name,before:H.identity(b),after:H.identity(a)});
      }
      need(same(unchanged,route.unchanged_complete_functions),"all stated unchanged complete functions "+route.role);
      need(unchanged.length===(route.role==="wrapper"?12:4),"exact unchanged complete function count "+route.role);
      need(same(changed.map(x=>x.name),route.role==="wrapper"?["_read_full_profile","open_profile"]:["package_from_complete_bytes","install"]),"only explicit changed function bodies "+route.role);
      routeFacts.push({role:route.role,before:route.before,after:route.after,literals:edits,changed,unchanged});
    }
    const aliasFacts=[];
    for(const a of D.identical_full_file_aliases){
      need(a.before.path!==a.after.path&&same(id(a.before),id(a.after)),"distinct alias path identical full pin "+a.role);
      need(raw(a.before)===raw(a.after),"whole alias byte equality "+a.role);
      aliasFacts.push(a);
    }
    const index=new Map(I.files.map(p=>[p.path,p])),oldIndex=new Map(OI.files.map(p=>[p.path,p]));
    need(index.size===I.files.length&&I.files.length===146&&I.file_count===146,"exact unique146 runtime descriptors");
    need(I.files.filter(p=>p.path.endsWith(".py")).length===74&&I.python_count===74,"exact74 Python descriptors");
    need(I.files.reduce((s,p)=>s+p.bytes,0)===25185998&&I.full_file_bytes===25185998,"exact25185998 descriptor bytes");
    need(OI.file_count===137&&OI.files.length===137&&oldIndex.size===137,"complete137 predecessor descriptor roster");
    for(const p of OI.files)need(same(index.get(p.path),p),"old137 complete descriptor retained "+p.path);
    const additions=I.files.filter(p=>!oldIndex.has(p.path));
    const expectedAdditions=[...Object.values(I.programs),D.old_factory_input].sort((a,b)=>a.path.localeCompare(b.path));
    need(additions.length===9&&Object.keys(I.programs).length===8,"eight new program aliases plus old runtime input");
    need(same([...additions].sort((a,b)=>a.path.localeCompare(b.path)),expectedAdditions),"exact added descriptor roster without hidden replacement");
    need(same(I.original_factory_input,D.old_factory_input),"original factory input path explicit");
    need(same(I.retained,OI.retained)&&I.retained.file_count===68&&I.retained.files.length===68,"all original68 retained descriptors and binding unchanged");
    need(same(D.complete_new_runtime,{file_count:I.file_count,files:I.files,full_file_bytes:I.full_file_bytes,python_count:I.python_count}),"D complete new runtime equals actual input");
    need(same(D.original_runtime_preserved,{file_count:OI.file_count,files:OI.files,full_file_bytes:OI.full_file_bytes,python_count:OI.python_count,retained:OI.retained}),"D preserves entire original runtime map");
    for(const p of Object.values(I.programs))need(same(index.get(p.path),p),"each new program in exact runtime "+p.path);
    need(same(I.producer,D.producer),"producer contract full equality D/input");
    need(same(I.producer.program,fixed.producer)&&same(I.producer.input,fixed.producer_input),"unchanged65b/e76 authority");
    need(same(I.producer.source_counts,PI.after_counts)&&same(PI.after_counts,{functions:4230,blocks:43460,instructions:199786}),"strict final86 complete source counts");
    need(I.producer.source_units===53&&I.producer.unchanged_original_objects===44&&I.producer.external_calls===22463,"53units44objects22463");
    need(same(I.producer.all_original_limits,PI.limits)&&Object.keys(PI.limits).length===14,"all14 original limits retained");
    need(same(I.producer.all_original_budgets,PI.budgets),"all original producer budgets retained");
    const helper=raw(fixed.helper),wrapper=raw(fixed.wrapper),installer=raw(fixed.installer),producer=raw(fixed.producer);
    const clientAlias=D.identical_full_file_aliases.find(a=>a.role==="installed original client");
    const supervisorAlias=D.identical_full_file_aliases.find(a=>a.role==="original process supervisor");
    const sourceAlias=D.identical_full_file_aliases.find(a=>a.role==="original21 SOURCE");
    const smokeAlias=D.identical_full_file_aliases.find(a=>a.role==="original3 functional examples");
    const client=raw(clientAlias.after),supervisor=raw(supervisorAlias.after),source=raw(sourceAlias.after),smoke=raw(smokeAlias.after);
    const AFTER=pyDict(client,"AFTER"),programs=pyDict(installer,"PROGRAMS");
    need(same(AFTER,PI.client14)&&same(AFTER,I.complete_client14)&&same(AFTER,D.contracts.complete_final_client14_unchanged),"all14 client identities equal original producer and current factory");
    for(const s of [helper,wrapper]){
      need(same(pyDict(s,"READER"),fixed.producer)&&same(pyDict(s,"INPUT"),fixed.producer_input),"exact producer program/input constants");
    }
    need(same(pyDict(helper,"SUPERVISOR"),id(supervisorAlias.before)),"exact original supervisor bytes in helper");
    need(same(pyDict(wrapper,"ISOLATED_READER"),fixed.helper),"wrapper whole helper pin");
    const packageNames=["__init__.py","_client.py","_profile.py","_isolated_reader.py","_supervisor.py"];
    need(same(Object.keys(programs).sort(),[...packageNames].sort()),"exact new five-member installed package");
    for(const [name,p] of Object.entries(programs)){
      need(same(index.get(p.path),p),"installer member bound in runtime "+name);
      need(same(H.identity(raws.get(p.path)),id(p)),"installer member whole verified "+name);
    }
    has(wrapper,'PACKAGE_FILES = ("__init__.py", "_client.py", "_profile.py", "_isolated_reader.py", "_supervisor.py")',"wrapper same five-member installed roster");
    const child=body(helper,"child"),parent=body(helper,"read_full_profile"),open=body(wrapper,"open_profile"),install=body(installer,"install");
    const priorHelper={"path":"continuation/installed_profile_isolated_reader_v1/python/heptatorch_integrated/_isolated_reader.py","blob_sha":"949747116ce188c6b2ee27afd775331fd6960b7f","bytes":18098,"sha256":"61ef5bbf08bb11fe80b341e352530a76bcd5bbcb01943b54893c8c3d29c5cbdf"};
    const priorHelperRaw=await IO.read(priorHelper);
    need(same(H.identity(priorHelperRaw),id(priorHelper)),"whole previous peer helper identity");
    reads.push({...priorHelper});
    const internalGate="        need(all(report[\"complete_internal_streams\"][name][\"bytes\"] == 0\n                 for name in (\"stdout\", \"stderr\")),\n             \"original successful SOURCE reader has no unconsumed stdout/stderr\")\n";
    need(H.identity(internalGate).bytes===207&&count(helper,internalGate)===1,"exact single207B internal stream gate");
    need(helper.replace(internalGate,"")===priorHelperRaw,"entire helper inverse to previously reviewed version");
    need(parent.indexOf('custody.read(Path(pin["path"]), pin, READBACK_LIMIT)')<parent.indexOf(internalGate)&&parent.indexOf(internalGate)<parent.indexOf('returned["exit_code"] == 0'),"internal emptiness after full stream reads and before success");
    need(I.isolated_reader_contract.unconsumed_internal_stdout_stderr_forbidden===true,"final runtime states exact internal empty-stream gate");

    has(producer,"def read_profile(repository, input_path, input_sha256, profile_root, *, profile=PROFILE):","producer four positional and profile keyword API");
    has(child,'value = P.read_profile(repository, input_path, INPUT["sha256"], profile_root,\n                                       profile=PROFILE)',"actual child calls original complete read_profile API");
    need(count(helper,"P.read_profile(")===1&&!parent.includes("P.read_profile("),"full SOURCE reader only invoked in real isolated child");
    has(raw(fixed.producer_controls),'sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode',"original strict SOURCE flags remain in unchanged producer control");
    has(raw(fixed.producer_controls),'"integrated SOURCE runs under actual CPython3.12 -I -S -B"',"original SOURCE refusal remains");
    has(parent,'argv = [str(interpreter_path), "-I", "-S", "-B", *child_argv]',"real subprocess interpreter flags");
    has(child,'sys.flags.isolated == 1 and sys.flags.no_site == 1',"child observes real no-site flags");
    has(child,'sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0',"child observes bytecode and optimization flags");
    has(child,'dict(os.environ) == {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}',"child exact actual BASE3");
    has(child,"and Path.cwd() == repository","child actual repository cwd");
    has(supervisor,"env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'}","original supervisor supplies exact BASE3");
    has(supervisor,"cwd=cwd, start_new_session=True","original independent OS child session");
    has(parent,"S.execute(argv, supervisor_output, READ_SECONDS, cwd=repository,\n                             mirror_stderr=False)","original execute three positional and two keywords");
    has(parent,"P.api(), custody, S, supervisor_output, argv, READ_SECONDS, returned,\n            (0, 1), empty_stderr=False","original stopped eight positional and explicit stderr mode");
    has(producer,"def stopped(A, custody, S, directory, argv, seconds, returned, allowed, empty_stderr=True):","actual stopped signature compatible");
    const stop=body(producer,"stopped");
    for(const t of ['value["stdout_EOF"] is True','value["stderr_EOF"] is True','value["forced_cleanup"] is False','not value.get("timed_out")','not value.get("execution_error")','value["cleanup_errors"] == []','value["running_descendants_after_cleanup"] == []','now["start_ticks"] != row["start_ticks"]','"all_exact_incarnations_stopped"']){
      if(t==='"all_exact_incarnations_stopped"')has(stop,"all_exact_incarnations_stopped=True","complete exact descendant stop result");
      else has(stop,t,"original stopped predicate "+t);
    }
    has(stop,'dict(bytes=value[name + "_bytes"], sha256=value[name + "_sha256"])',"both complete actual stream identities");
    has(supervisor,"row['ppid'] in alive or row['session'] in sessions","original nested-process tracking rule");
    has(supervisor,"signal.pidfd_send_signal(descriptor, wanted)","original exact incarnation signal mechanism");
    need(!/sys\.flags\s*=|sys\.dont_write_bytecode\s*=|os\.environ\[[^\n]+\]\s*=|os\.environ\.(?:update|clear)/.test(helper+wrapper+installer),"no fabricated interpreter flags or environment mutation");
    need(!/signal\.(?:alarm|setitimer)|ThreadPoolExecutor/.test(helper+wrapper),"no new public global alarm or thread-based execution");
    has(child,"with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):","reader-only child internal stream capture");
    need(!parent.includes("contextlib.redirect_stdout"),"parent does not redirect shared stdout during public body");
    has(parent,'report["pid"] == returned["pid"] and report["ppid"] == os.getpid()',"actual child receipt PID and real parent PID binding");
    has(parent,'report["argv"] == child_argv and report["cwd"] == str(repository)',"actual child argv/cwd checked");
    has(parent,'same(report["reader"], READER) and same(report["input"], INPUT)',"child exact program/input checked");
    has(parent,'same(report["helper"], request["helper"])',"child full helper checked");
    has(parent,'same(report["supervisor"], request["supervisor"])',"child full supervisor checked");
    has(parent,'returned["exit_code"] == 0 and returned["stderr_bytes"] == 0',"successful child exit and complete outside stderr required");
    has(parent,'and returned["stdout_bytes"] == 0',"complete outside stdout required empty");
    has(parent,'and "error" not in report',"child error cannot grant qualification");
    has(child,"observation[\"error\"] = error_record(error)","original child error and traceback retained");
    has(child,'write(output / "child-report.json", observation)',"complete child observation retained");
    has(parent,'error.add_note("complete isolated profile-reader evidence retained at " + str(output))',"parent failure links complete evidence");
    has(parent,'pin = write(output / "reader-proof.json", proof)',"complete stopped parent proof retained");
    has(parent,"EVIDENCE.append(pin)","evidence indexed only after whole proof write");
    has(parent,'output = Path(tempfile.mkdtemp(prefix="heptatorch-profile-reader-", dir=evidence_parent))',"fresh independent retained evidence directory");
    has(parent,'not evidence_parent.is_relative_to(repository)',"evidence outside repository root");
    has(parent,'not evidence_parent.is_relative_to(profile_root)',"evidence outside profile root");
    need(!/rmtree|unlink|remove\(/.test(helper),"helper does not delete retained evidence");
    has(parent,"custody.stable()","all parent input custody rechecked");
    has(child,'for path, pin in ((helper_path, request["helper"]),',"child complete critical files rechecked");
    has(parent,"return result, raw","parent complete stable tuple return");
    has(wrapper,"result, raw = _isolated_reader.read_full_profile(repository, profile_root, ISOLATED_READER)","wrapper consumes exact three-argument tuple");
    has(wrapper,"raw == _encode(result)","complete stable encoded result equality");
    has(wrapper,"_validate_binding(frozen, profile_root)","complete original product and client binding still used");
    has(open,"current, raw = _read_full_profile(repository, profile_root)","fresh entry read");
    has(open,"after, after_raw = _read_full_profile(repository, profile_root)","fresh post-cleanup read");
    need(count(open,"_read_full_profile(")===2,"exact two public context full reads");
    need(open.indexOf("with open_checked_client(")<open.indexOf("yield bound")&&open.indexOf("yield bound")<open.indexOf("finally:")&&open.indexOf("finally:")<open.indexOf("after, after_raw"),"post-read after with-context cleanup");
    has(open,'raw == after_raw',"complete pre/post bytes equal");
    has(open,"primary = error\n        raise","original body/cleanup primary reraised");
    has(open,"if primary is None:\n                raise","normal-exit reread failure not suppressed");
    has(open,'primary.add_note("post-context complete profile read: " + repr(retention))',"secondary reread failure noted on body primary");
    has(open,'for note in getattr(retention, "__notes__", ()):',"child retention location notes propagated");
    has(client,'self._binary["path"], expected_sha256=self._binary["sha256"]',"unchanged native binary and mandatory expected SHA");
    has(client,"for session in reversed(self._sessions):","all factory sessions reverse cleanup preserved");
    has(client,"bound._finish(*sys.exc_info())","original body cleanup error semantics preserved");
    has(client,"bound._finish(None, None, None)","normal original factory cleanup preserved");
    has(client,"with import_client(sources, client_root, package_name) as api:","client unloading surrounds whole factory lifecycle");
    has(installer,'need(len(reader_evidence) == 3, "initial read plus complete public entry and exit reads")',"installer records initial plus public pre/post three actual reads");
    has(install,"readback, raw = api._read_full_profile(repository, profile_root)","installer initial complete fresh read");
    has(install,"with package.open_profile(output, profile=PROFILE) as bound:","installer reopens same public signature");
    has(install,"native_process_started_by_installer=False","installer does not start a numerical session");
    need(!install.includes(".session("),"no installer native session construction");
    has(install,'output / "isolated-reader-evidence.json"',"complete installer reader evidence retained");
    has(smoke,'loader = importlib.import_module("heptatorch_integrated")',"existing smoke imports actual installed facade");
    has(smoke,"with loader.open_profile(installation, profile=PROFILE) as profile:","existing three smoke public API still matches");
    has(smoke,'reference="Exact finite sum-of-squares values and gradients; no Torch execution."',"original three examples are independent of Torch site imports");
    has(source,'actual_profile_build_readback_executed=False',"original21 SOURCE is not new reader execution");
    has(source,'need([row["case"] for row in records] == expected_names, "complete21 fixed SOURCE controls")',"original21 population retained");
    need(same(I.deadline_scope,D.deadline_scope),"D/runtime complete deadline scope equal");
    const budget=D.deadline_scope;
    need(budget.individual_reader_child_seconds===600&&budget.original_installation_phase_seconds===600&&budget.original_smoke3_outer_seconds===600&&budget.original_source21_seconds===300&&budget.original_stopped_installation_read_phase_seconds===600,"all explicit original phase caps retained");
    need(budget.worst_case_three_reads_fit_original_install_600===false&&budget.worst_case_two_reads_fit_original_smoke_600===false,"no false worst-case fit claim");
    need(budget.public_body_has_no_new_global_deadline===true&&budget.parent_complete_readback_IO_has_no_separate_wall_clock_proof===true,"public body and uncapped parent I/O boundary explicit");
    need(budget.actual_existing_workload_timing_qualification==="pending","actual timing remains pending");
    need(I.actual_CPython_execution===false&&I.actual_HIA_execution===false&&I.native_numeric_qualification===false&&I.full_PyTorch_qualification===false,"no actual or numerical qualification transferred");
    need(D.qualification.actual_CPython_compile===false&&D.qualification.actual_site_enabled_public_context===false&&D.qualification.actual_installation===false&&D.qualification.actual_smoke3===false,"candidate execution remains expressly pending");
    const runtimeRead=body(producer,"read_profile"),sourceRead=body(producer,"read_source"),sourceValue=body(producer,"source_value");
    has(runtimeRead,"read_source(","producer full read still executes full SOURCE reader");
    has(sourceRead,"source_value(","source report reader rederives source value");
    has(sourceValue,"verify_source(","source derivation invokes original controls");
    for(const t of ["all108","all114","all57","all44","22463"])need(producer.includes(t),"original complete producer gate retained "+t);
    const functionPins=[
      ["isolated_reader.child",child],["isolated_reader.read_full_profile",parent],
      ["wrapper._read_full_profile",body(wrapper,"_read_full_profile")],["wrapper.open_profile",open],
      ["installer.install",install],["supervisor.execute",body(supervisor,"execute")],
      ["producer.api",body(producer,"api")],["producer.stopped",stop],
      ["producer.read_profile",runtimeRead],["producer.read_source",sourceRead],
      ["producer.source_value",sourceValue],["original_client.open_checked_client",body(client,"open_checked_client")],
      ["original_client.BoundProfile",body(client,"_BoundProfile","class")]
    ].map(([name,text])=>({name,identity:H.identity(text)}));
    const uniqueBodies=new Map(reads.map(p=>[p.blob_sha,p]));
    return {
      schema:"heptatorch.installed-profile.isolated-reader.independent-interface-peer.v1",
      status:"PASS_FINITE_STATIC_INTERFACE_REVIEW_ONLY",
      target:{helper:fixed.helper,wrapper:fixed.wrapper,installer:fixed.installer,runtime_input:fixed.input,derivation:fixed.derivation},
      reviewer_independence:{
        candidate_helper_wrapper_installer_author:false,
        earlier_integrated_source_composition_author:true,
        earlier_smoke_caller_no_site_fix_author:true,
        independent_scope:"This new isolated-reader, wrapper, installation and frozen producer/supervisor interface review only.",
        not_claimed:"Independent authorship or re-review of all underlying HIA source, all146 runtime bodies, all68 retained bodies, or unsealed final READY."
      },
      method:{
        hosted_JavaScript_static_source_review:true,CPython_compile_or_execution:false,
        native_Torch_or_protocol_execution:false,new_functional_protocol_memory_population:0,
        refs_logs_artifacts_accessed:false,
        deterministic_complete_literal_forward_and_inverse:true,
        whole_programs_read:reads,whole_logical_count:reads.length,
        whole_logical_bytes:reads.reduce((n,p)=>n+p.bytes,0),
        unique_whole_body_count:uniqueBodies.size,
        unique_whole_body_bytes:[...uniqueBodies.values()].reduce((n,p)=>n+p.bytes,0),
        static_check_count:checkCount
      },
      whole_derivations:routeFacts,identical_file_aliases:aliasFacts,
      complete_function_pins:functionPins,
      closure:{
        checked_by_complete_input_descriptors:{runtime_files:146,Python_files:74,bytes:25185998,predecessor_retained_files:137,new_program_paths:8,extra_prior_runtime_input_paths:1,retained_files:68},
        read_all146_or68_bodies:false,
        complete_final_client14_identity_map:AFTER,
        original_producer:{program:fixed.producer,input:fixed.producer_input,controls:fixed.producer_controls,source_counts:PI.after_counts,limits:PI.limits,budgets:PI.budgets}
      },
      interfaces:{
        public:"open_profile(installation, *, profile=PROFILE)",
        session:"session(*, timeout=120, trace_directory=None, deterministic_algorithms=False, fill_uninitialized_memory=True)",
        helper:"read_full_profile(repository, profile_root, helper_pin) -> (complete_value, complete_encoded_bytes)",
        original_reader:"read_profile(repository, input_path, input_sha256, profile_root, *, profile=PROFILE)",
        original_supervisor:"execute(argv, directory, 600, cwd=repository, mirror_stderr=False)",
        original_stopped:"stopped(P.api(), custody, S, directory, argv, 600, returned, (0,1), empty_stderr=False)",
        required_parent:"Ordinary site-enabled CPython3.12 is accepted by parent; real fixed reader executes only in actual -I -S -B BASE3 child.",
        installed_member_names:packageNames,
        installed_package_is_explicit_successor:true,
        existing_three_member_installations_automatically_migrated:false,
        original_source_assertions_and_14_client_sessions_unchanged:true
      },
      findings:[
        "The wrapper returns the unchanged complete65b value and stable bytes; child observations and stopped-process evidence remain in separate retained reports.",
        "The actual parent interpreter and environment are not altered. Every complete SOURCE read starts the canonical interpreter with -I -S -B and original BASE3 supervisor environment, then verifies actual child flags, request, roots, program/input identities, PID, streams, EOF and descendant stop.",
        "The original public wrapper validated only on entry. This successor adds a fresh whole read after original factory session cleanup and private module unloading; complete install/current/exit values and encoded bytes must agree.",
        "Original body or factory cleanup errors remain primary when the post-context read also fails. A child reader failure is retained with full traceback and streams; this review does not claim transfer of the original cross-process Python exception object.",
        "Installer creates a fresh explicit five-file package, performs one initial full read and a public entry/exit pair, and retains three complete reader proofs. It does not start a native numerical session.",
        "Original21 SOURCE controls and original3 numerical smoke programs are complete byte-identical aliases. The21 controls target client import/factory behavior and do not execute the newly added public reader.",
        "The final helper adds exactly207B requiring both already whole-read internal streams to be empty before success; removing this unique gate restores the prior whole helper. No confirmed positive-interface blocker was identified in these fixed complete programs. This is static review only and is not a successful installation, ordinary-site execution, native result or timing qualification."
      ],
      deadline_scope:budget,
      limitations:[
        "Each reader child has600s; original supervisor cleanup branches and complete parent-side proof I/O add work beyond that child cap.",
        "Three maximum-duration reads cannot fit the original600s installation cap; two maximum-duration reads plus application work cannot fit the original600s smoke cap. The original outer caps are retained and authoritative; no worst-case success claim is made.",
        "No global600s deadline is imposed on the public with-body. No new bound is proved for parent-side full-file I/O or arbitrary external termination.",
        "A pre-read validation failure can occur before child-report creation. Original supervisor receipt/streams and any written files remain; missing child evidence fails admission rather than becoming success.",
        "Arbitrary external termination can prevent final evidence writes; the unchanged outer supervisor may reject interrupted work. This peer does not prove successful report retention under every external kill.",
        "Runtime descriptor closure was compared completely, but only the explicitly listed whole files were read in this finite peer.",
        "Future workflow caller integration, complete final author READY, CPython compilation, ordinary-site execution and the existing3 smoke outcomes remain pending."
      ],
      qualifications:{CPython:false,site_enabled_public_loader:false,installation:false,native_numerical:false,full_PyTorch:false,deadline_fit:false,prior_run_transferred:false},
      checks
    };
  });
