async function runFrozenSourceOracleReview(IO,H) {
  const INPUT={"path":"continuation/pytorch_frozen_source_oracle_v1/input.json","blob_sha":"f83c83968e16c306af8b29eb58ded187c90480d2","bytes":22539,"sha256":"ef10756da1f0c3ba96d65c15b2a94ffc931d65e60ce7a9d12e8b0c9936593dc0"}, WORKFLOW={"path":".github/workflows/hia-pytorch-frozen-source-cpu.yml","blob_sha":"62c1f208e87290b1c79d2be7b5f2ca31750c5fdb","bytes":10194,"sha256":"a6481eb91497c8293722da7a7d6e00d68ee15f3b04f76cb580ed2979932751d7"}, WHEEL_INDEX={"path":"continuation/i64_heaviside_v1/receipt-contract-v1/original-wheel-anchor/index.json","blob_sha":"e8c3b503d7ef9d33fd47c32616475039fb1d8cbf","bytes":2688,"sha256":"be7230fa0be3f28c9b3d699039171fb9f2c820e7826e5f908fce07ae0167324b"};
  const rows=[], reads=[], cache=new Map();
  const simple=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
  function canon(x){if(Array.isArray(x))return x.map(canon);if(x&&typeof x==="object"){const y={};for(const k of Object.keys(x).sort())y[k]=canon(x[k]);return y;}return x;}
  function need(ok,name,value=null){if(!ok)throw Error(name);rows.push({name,value});}
  async function whole(pin){if(cache.has(pin.path)){const raw=cache.get(pin.path);need(same(H.identity(raw),simple(pin)),"reused complete file "+pin.path);return raw;}const raw=await IO.read(pin);need(same(H.identity(raw),simple(pin)),"complete three identities "+pin.path);cache.set(pin.path,raw);reads.push(pin);return raw;}
  const parts=JSON.parse(await whole(WHEEL_INDEX));let anchor="",offset=0;
  for(let n=0;n<parts.parts.length;n++){const part=parts.parts[n];need(part.ordinal===n&&part.byte_offset===offset,"original wheel partition "+n);const raw=await whole(part.pin);anchor+=raw;offset+=H.utf8(raw).length;}
  need(same(H.identity(anchor),parts.identity),"whole prior wheel anchor, not part identities");
  cache.set(parts.original_path,anchor);reads.push({path:parts.original_path,...parts.identity,whole_reassembly:true});
  const inputRaw=await whole(INPUT),input=JSON.parse(inputRaw),workflow=JSON.parse(await whole(WORKFLOW));
  for(const pin of input.files)await whole(pin);
  need(input.file_count===input.files.length&&input.file_bytes===input.files.reduce((n,p)=>n+p.bytes,0),"complete input census",[input.file_count,input.python_files,input.file_bytes]);
  need(new Set(input.files.map(p=>p.path)).size===input.files.length,"unique exact inputs");
  need(input.python_files===input.files.filter(p=>p.path.endsWith(".py")).length,"all compile candidates counted");
  function delimiters(raw,path){
    const stack=[];let index=0,line=1,literals=0,pairs=0;
    while(index<raw.length){
      const ch=raw[index];
      if(ch==="\n"){line++;index++;continue;}
      if(ch==="#"){while(index<raw.length&&raw[index]!=="\n")index++;continue;}
      if(ch==="'"||ch==='"'){
        const triple=raw.slice(index,index+3)===ch.repeat(3),mark=triple?ch.repeat(3):ch;
        index+=mark.length;let closed=false;
        while(index<raw.length){if(raw[index]==="\\"){index+=2;continue;}
          if(raw.slice(index,index+mark.length)===mark){index+=mark.length;closed=true;break;}
          if(raw[index]==="\n")line++;index++;}
        if(!closed)throw Error("unterminated Python literal "+path+":"+line); literals++;continue;
      }
      if("([{".includes(ch))stack.push({ch,line});
      if(")]}".includes(ch)){const last=stack.pop();if(!last||"([{".indexOf(last.ch)!==")]}".indexOf(ch))throw Error("Python delimiter pairing "+path+":"+line);pairs++;}
      index++;
    }
    need(stack.length===0,"complete Python lexical delimiters "+path,{string_literals:literals,delimiter_pairs:pairs});
  }
  for(const pin of input.files.filter(p=>p.path.endsWith(".py")))delimiters(cache.get(pin.path),pin.path);
  const locked=JSON.parse(cache.get(input.locks.upstream.path)),oracle=JSON.parse(cache.get(input.locks.oracle.path)),wheel=JSON.parse(anchor);
  need(locked.commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"&&input.source.commit===locked.commit,"exact frozen commit");
  need(oracle.oracle.git_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"&&input.source.previous_wheel_commit===oracle.oracle.git_commit,"separate existing wheel Git commit");
  need(locked.commit!==oracle.oracle.git_commit&&!input.authority.equates_distinct_commits,"no equivalence promotion");
  need(wheel.wheel.sha256===oracle.oracle.wheel.sha256&&wheel.wheel.bytes===209530490&&wheel.member_count===13337,"whole prior official wheel declaration");
  need(input.build_version==="2.15.0+cpu.frozen31a77fc9","distinct new wheel version");
  const evidence=JSON.parse(cache.get(input.source_evidence.path));
  function join(parts){const n=parts.reduce((n,x)=>n+x.length,0),out=new Uint8Array(n);let k=0;for(const p of parts){out.set(p,k);k+=p.length;}return out;}
  function hex(h){return Uint8Array.from(h.match(/../g).map(x=>parseInt(x,16)));}
  function cmp(a,b){const x=H.utf8(a),y=H.utf8(b);for(let n=0;n<Math.min(x.length,y.length);n++)if(x[n]!==y[n])return x[n]-y[n];return x.length-y.length;}
  function directTree(entries){
    const order=[...entries].sort((a,b)=>cmp(a.path+(a.type==="tree"?"/":""),b.path+(b.type==="tree"?"/":"")));
    const raw=join(order.flatMap(x=>[H.utf8((x.mode==="040000"?"40000":x.mode)+" "+x.path+"\0"),hex(x.sha)]));
    return H.gitObjectSha(raw,"tree");
  }
  const root=evidence.complete_root_tree;
  need(root.truncated===false&&root.tree.length===74,"whole official root tree census");
  need(directTree(root.tree)===input.source.tree&&root.sha===input.source.tree,"actual Git root object reassembled");
  need(evidence.commit_document.sha===input.source.commit&&evidence.commit_document.tree.sha===root.sha,"official commit metadata root binding");
  need(evidence.commit_document.parents.length===1&&evidence.commit_document.parents[0].sha===oracle.oracle.git_commit,"recorded parent relation is not equal identity");
  function recursiveTree(response){
    need(response.truncated===false,"untruncated direct-submodule tree "+response.sha);
    const groups=new Map();
    for(const row of response.tree){const k=row.path.lastIndexOf("/"),parent=k<0?"":row.path.slice(0,k),name=k<0?row.path:row.path.slice(k+1);if(!groups.has(parent))groups.set(parent,[]);groups.get(parent).push({...row,path:name});}
    const observed=new Map();
    for(const [name,children]of [...groups].sort((a,b)=>(b[0]?b[0].split("/").length:0)-(a[0]?a[0].split("/").length:0))){
      for(const child of children)if(child.type==="tree"){const full=name?name+"/"+child.path:child.path;need(observed.get(full)===child.sha,"whole nested Git tree "+full);}
      observed.set(name,directTree(children));
    }
    need(observed.get("")===response.sha,"whole recursive tree root "+response.sha);
    return response.tree.filter(x=>x.mode==="160000");
  }
  const links=[];
  for(const tree of evidence.complete_direct_submodule_trees){
    const expected=root.tree.find(x=>x.path===tree.prefix);need(expected&&expected.sha===tree.response.sha,"submodule subtree belongs to root "+tree.prefix);
    for(const row of recursiveTree(tree.response))links.push({path:tree.prefix+"/"+row.path,commit:row.sha});
  }
  links.sort((a,b)=>cmp(a.path,b.path));
  need(links.length===36&&same(links,input.source.direct_gitlinks)&&same(links,evidence.direct_gitlinks),"all 35 third_party plus one android Gitlinks");
  need(same(input.source.subtree_roots,Object.fromEntries(locked.tree_counts.map(x=>[x.path,x.git_tree_sha1]))),"unchanged eight locked subtree roots");
  need(same(input.source.subtree_counts,locked.tree_counts.map(({path,blobs,gitlinks})=>({path,blobs,gitlinks}))),"unchanged eight locked populations");
  need(same(input.source.fixed_source_blobs,Object.fromEntries(locked.source_files.map(x=>[x.path,x.git_blob_sha1]))),"four complete source inventory blob requirements");
  need(input.upstream_files.length===12&&same(input.upstream_files,evidence.build_originals),"all twelve complete original build files");
  const pp=cache.get(input.upstream_files.find(x=>x.upstream_path==="pyproject.toml").pin.path);
  const ci=cache.get(input.upstream_files.find(x=>x.upstream_path===".ci/docker/requirements-ci.txt").pin.path);
  need(pp.includes('build-backend = "scikit_build_core.build"')&&pp.includes('"scikit-build-core>=1.0"'),"actual frozen PEP517 backend");
  for(const pin of["build==1.5.0","scikit-build-core==1.0.0","cmake==3.31.6","ninja==1.13.0","mkl-static==2024.2.0","mkl-include==2024.2.0"])
    need(ci.split("\n").some(x=>x===pin||x.startsWith(pin+" ;"))&&input.requirements.includes(pin),"original frozen CI build dependency "+pin);
  need(input.requirements.includes("numpy==2.3.5")&&cache.get(input.locks.reference_requirements.path).includes("numpy-2.3.5-"),"preserved existing NumPy reference version");
  need(input.requirements.every(x=>/^[A-Za-z0-9_.-]+==[0-9][A-Za-z0-9.+-]*$/.test(x)),"all direct versions exact, no unbound roots");
  need(same(cache.get(input.requirements_file.path).split("\n").filter(x=>x&&!x.startsWith("#")),input.requirements),"whole direct requirements source");
  const build=cache.get(input.programs.build.path),probe=cache.get(input.programs.probe.path),driver=cache.get(input.programs.driver.path);
  const gates=[
    [build,'need(head == expected_commit, "every checkout matches its exact parent Gitlink")',"recursive exact Gitlink checkout"],
    [build,'need(tree == expected_tree, "whole recursive Git tree reconstructed from all entries")',"all complete Git tree bytes"],
    [build,'need(fact["blob_sha"] == row["object"], "every complete worktree blob matches Git")',"all actual file bytes"],
    [build,'semantic_source(before) == semantic_source(after)',"no changed canonical source after compilation"],
    [build,'read_snapshot_files(after, output / "work/source")',"stopped source physical read"],
    [build,'archive_readback(output / "source-tracked-complete.tar.gz", before)',"stopped archive payload"],
    [build,'actual_wheel == wheel',"stopped every wheel member"],
    [build,'"--require-hashes", "--no-compile"',"offline hash-locked dependencies"],
    [build,'dependency_versions_pinned_before_acquisition=False',"honest prior dependency limit"],
    [build,'transitive_versions_and_all_hashes_frozen_before_build=True',"all actual hashes before build"],
    [build,'"--wheel", "--no-isolation"',"frozen backend wheel build"],
    [build,'probe["process"]["pid"] == child["pid"]',"actual identity child PID"],
    [build,'build["environment"] == report["build_environment"]',"original build environment equality"],
    [probe,'version["git_version"] == request["source_commit"]',"exact actual git_version"],
    [probe,'version["version"] == request["build_version"]',"distinct actual version"],
    [probe,'torch.backends.cuda.is_built() is False',"actual CPU CUDA build identity"],
    [probe,'origin.is_relative_to(environment) and extension.is_relative_to(environment)',"private installed import origins"],
    [driver,'seconds = value["budgets"]["parent_seconds" if mode == "run" else "read_seconds"]',"bounded original parents"],
    [driver,'LIMIT = 2 * 1024 * 1024',"single original console cap"],
    [driver,'OWNED_LEAF-',"complete original console framing"],
    [driver,'priority = ("source-build-failure", "stopped-reader-failure",',"primary errors get complete payload priority"],
  ];
  for(const [raw,literal,name]of gates)need(raw.includes(literal),name);
  need(!/full_PyTorch_qualification\s*=\s*True|native_numeric_qualification\s*=\s*True/.test(build+probe+driver),"no unearned HIA/numeric/full acceptance");
  need(build.includes('self.check()\n        self.stage = name')&&build.includes("supervisor.check()\n        result.update(status=PASS"),"phase deadline checks before transition and final authority");
  const job=workflow.jobs["frozen-pytorch-cpu-source"],steps=job.steps;
  need(Object.keys(workflow.jobs).length===1&&job["runs-on"]==="ubuntu-24.04"&&job["timeout-minutes"]===360,"one independent fixed CPU job");
  need(same(workflow.permissions,{contents:"read"})&&workflow.concurrency["cancel-in-progress"]===false,"read-only permissions and no replacement cancellation");
  need(same(workflow.on.push.branches,["hia/continuation-20261215"]),"designated branch only");
  need(steps.length===7,"complete seven-step execution workflow");
  const checkout=steps[0].with["sparse-checkout"].split("\n");
  need(same(checkout,[...input.files.map(p=>p.path),INPUT.path,WORKFLOW.path]),"exact full checkout list");
  need(new Set(checkout).size===checkout.length&&checkout.length===23,"unique complete checkout population");
  const preflight=steps[2].run;
  need(preflight.includes('compile(body, str(path), "exec", dont_inherit=True, optimize=0)')&&preflight.includes('ast.parse(body, filename=str(path))'),"real CPython parse and compile before execution");
  need(preflight.includes('python_count == value["python_files"]')&&preflight.includes('sum(row["bytes"] for row in facts) == value["file_bytes"]'),"derived preflight counts, no stale literal size");
  need(preflight.includes('["/usr/bin/bash","-n"]'),"all workflow shell bodies checked");
  const hashes=steps.filter(x=>x.run).flatMap(x=>x.run.match(new RegExp(INPUT.sha256,"g"))||[]);
  need(hashes.length===4,"preflight and all three modes use final input SHA");
  for(const [mode,index,limit]of[["run",3,303],["read",4,22],["emit",5,5]]){
    need(steps[index].run.includes('workflow.py" '+mode+" ")&&steps[index]["timeout-minutes"]===limit,"actual bounded mode "+mode);
  }
  for(const index of [3,4])need(!/\bcat\b/.test(steps[index].run)&&steps[index].run.includes('> "$ORACLE_TRANSPORT/driver-'),"outer stdout and stderr only use the shared bounded emitter "+index);
  for(const role of ["driver-run.stdout","driver-run.stderr","driver-read.stdout","driver-read.stderr"])need(driver.includes(role),"complete outer original retained as emission role "+role);
  need(steps[4].if.includes("always()")&&steps[5].if.includes("always()")&&steps[6].if.includes("always()"),"readback/console/artifact retained after failure");
  need(steps[6].with["compression-level"]===0&&steps[6].with["include-hidden-files"]===true&&steps[6].with.path.includes("/work/**")&&steps[6].with.path.includes("!"),"complete binary source archives/wheels retained");
  need(input.budgets.parent_seconds===18000&&input.budgets.read_seconds===1200&&input.budgets.build_seconds===10800,"fixed new source-build budgets");
  need(input.budgets.source_seconds+2*input.budgets.source_check_seconds+input.budgets.dependency_seconds+input.budgets.build_seconds+input.budgets.install_seconds+input.budgets.identity_seconds+300<=input.budgets.parent_seconds,"all new phase maxima within new parent cap");
  return {schema:"heptatorch.frozen-pytorch-source.hosted-review.v1",status:"PASS_COMPLETE_FROZEN_SOURCE_ORACLE_CANDIDATE_BINDINGS_ONLY",
    actual_CPython:false,actual_source_acquisition:false,actual_CPU_compilation:false,actual_Torch_executed:false,
    actual_HIA:false,native_numeric_qualification:false,full_PyTorch_qualification:false,
    checks:rows.length,complete_reads:reads,complete_read_count:reads.length,complete_read_bytes:reads.reduce((n,p)=>n+p.bytes,0),
    input:INPUT,workflow:WORKFLOW,complete_input_census:[input.file_count,input.python_files,input.file_bytes],
    frozen_commit:locked.commit,previous_wheel_commit:oracle.oracle.git_commit,source_commits_equal:false,
    root_tree_reconstructed:true,direct_submodule_count:links.length,existing_oracle_files_changed:false,
    notes:["The six-part prior wheel manifest is fully reassembled in this invocation.","Git tree checks use complete API tree metadata; full upstream file/submodule checkout occurs only in the new actual job.","Python hosted checking covers lexical delimiter balance only; actual CPython compilation is a separate first workflow gate.","Hosted checks do not execute Python, source acquisition, compilation, Torch, or HIA."],predicate_results:rows};
}
