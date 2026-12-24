async function reviewOwnerCleanup(IO,H,E) {
  const checks=[],files=new Map(),cache=new Map(),transports=[];
  const need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
  const stable=v=>Array.isArray(v)?v.map(stable):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])])):v;
  const same=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
  const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  async function read(p){
    need(p&&typeof p.path==="string"&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256),"typed complete pin "+p.path);
    let raw=cache.get(p.blob_sha);
    if(raw===undefined){
      if(p.blob_sha===E.original_wheel.blob_sha){
        const m=JSON.parse(await read(E.wheel_parts));
        need(same(m.logical_original,E.original_wheel)&&m.parts.length===4,"exact complete original wheel transport");
        const parts=[];for(const q of m.parts)parts.push(await read(q));raw=parts.join("");
        transports.push({original:p,parts:m.parts,separator_bytes:0});
      }else raw=await IO.read(p);
      cache.set(p.blob_sha,raw);
    }
    need(same(H.identity(raw),id(p)),"all three complete identities "+p.path);
    files.set(p.path+"@"+p.blob_sha,p);return raw;
  }
  function regions(raw){
    const rows=[...raw.matchAll(/^(def|class) ([A-Za-z_]\w*)[(:]/gm)];
    return Object.fromEntries(rows.map((m,i)=>{let end=i+1<rows.length?rows[i+1].index:raw.indexOf("\nif __name__",m.index);if(end<0)end=raw.length;return[m[2],raw.slice(m.index,end).trimEnd()+"\n"];}));
  }
  const D=JSON.parse(await read(E.derivation)),W=JSON.parse(await read(E.workflow_input)),B=JSON.parse(await read(E.original_workflow_input));
  need(D.code_routes.length===6&&D.json_routes.length===2,"six complete code and two complete JSON routes");
  const bodies={},beforeBodies={},routes=[];
  for(const route of D.code_routes){
    const before=await read(route.before),after=await read(route.after);let v=before;
    for(const e of route.complete_literal_groups){
      need(typeof e.before==="string"&&typeof e.after==="string"&&e.before.length>0&&e.after.length>0&&e.before!==e.after&&Number.isSafeInteger(e.occurrences)&&e.occurrences>0,"typed exact nonempty literal "+route.role);
      need(v.split(e.before).length-1===e.occurrences,"exact forward multiplicity "+route.role);v=v.split(e.before).join(e.after);
    }
    need(v===after,"complete code forward "+route.role);
    for(const e of route.complete_literal_groups.slice().reverse()){
      need(v.split(e.after).length-1===e.occurrences,"exact inverse multiplicity "+route.role);v=v.split(e.after).join(e.before);
    }
    need(v===before,"complete code inverse "+route.role);
    bodies[route.role]=after;beforeBodies[route.role]=before;
    routes.push({role:route.role,before:route.before,after:route.after,literal_groups:route.complete_literal_groups.length,complete_forward:true,complete_inverse:true});
  }
  for(const route of D.json_routes){
    const before=JSON.parse(await read(route.before)),after=JSON.parse(await read(route.after));let v=JSON.parse(JSON.stringify(before));
    for(const e of route.complete_field_operations){
      need(Array.isArray(e.path)&&e.path.length===1&&typeof e.path[0]==="string"&&typeof e.before_present==="boolean"&&typeof e.after_present==="boolean","whole top-level JSON field operation");
      const k=e.path[0];need(Object.prototype.hasOwnProperty.call(v,k)===e.before_present&&(!e.before_present||same(v[k],e.before)),"exact JSON forward old field "+route.role+"."+k);
      if(e.after_present)v[k]=e.after;else delete v[k];
    }
    need(same(v,after),"complete JSON forward "+route.role);
    for(const e of route.complete_field_operations.slice().reverse()){
      const k=e.path[0];need(Object.prototype.hasOwnProperty.call(v,k)===e.after_present&&(!e.after_present||same(v[k],e.after)),"exact JSON inverse old field "+route.role+"."+k);
      if(e.before_present)v[k]=e.before;else delete v[k];
    }
    need(same(v,before),"complete JSON inverse "+route.role);
    routes.push({role:route.role,before:route.before,after:route.after,complete_field_operations:route.complete_field_operations.length,complete_forward:true,complete_inverse:true});
  }
  const fileMap=new Map();let bytes=0,py=0;
  for(const p of W.files){need(!fileMap.has(p.path),"unique runtime path "+p.path);fileMap.set(p.path,p);await read(p);bytes+=p.bytes;py+=p.path.endsWith(".py")?1:0;}
  need(W.files.length===181&&W.file_count===181&&W.python_count===108&&py===108&&bytes===W.full_file_bytes&&bytes===9382633,"entire actual successor runtime census");
  need(same(W.files.map(p=>p.path),W.files.map(p=>p.path).slice().sort()),"all runtime files use exact Python sorted order");
  for(const p of B.files)need(same(fileMap.get(p.path),p),"every original175 runtime whole pin retained "+p.path);
  const newFiles=W.files.filter(p=>!B.files.some(q=>q.path===p.path));
  need(newFiles.length===6&&newFiles.filter(p=>p.path.endsWith(".py")).length===5,"only six independent diagnostic runtime additions");
  for(const k of ["budgets","cold_input","core_input","core_program","public_context_fields","recovery_input","recovery_program_files","recovery_programs","retained_commit","retained_files","retained_tree","client_program","client_input","reference_program","reference_input","case_count","backward_attempts_each_image","original_None_refusals_each_image","native_images","phase_deadlines_seconds","deadlines_seconds","execution"])
    need(same(W[k],B[k]),"complete original fixed pipeline field unchanged "+k);
  need(W.case_count===28&&W.backward_attempts_each_image===46&&W.original_None_refusals_each_image===2&&W.native_images===2,"exact unchanged actual native population");
  need(same(W.programs.original_emitter,B.programs.original_emitter)&&same(W.programs.owner_priority_emitter,E.priority_emitter),"original and derivative emitter explicitly distinct");
  const NI=JSON.parse(await read(W.native_input)),BNI=JSON.parse(await read(E.original_native_input));
  need(same(NI.programs.native,W.native_program),"native input whole self pin");
  const niKeys=Object.keys(NI).filter(k=>k!=="programs");
  need(same(niKeys.sort(),Object.keys(BNI).filter(k=>k!=="programs").sort())&&niKeys.every(k=>same(NI[k],BNI[k])),"all original native reference, fixture, Owner and client bindings unchanged");
  const protectedNames={NativeCandidate:["released"],Runner:["bootstrap","main"],Preflight:["main"],PriorityEmitter:["emit_complete_or_index"],Emitter:["main"]};
  const preserved={};
  for(const [role,changed] of Object.entries(protectedNames)){
    const old=regions(beforeBodies[role]),current=regions(bodies[role]);preserved[role]=[];
    for(const [name,body]of Object.entries(old)){
      need(typeof current[name]==="string","all original definitions retained "+role+"."+name);
      if(!changed.includes(name)){need(body===current[name],"complete unchanged original definition "+role+"."+name);preserved[role].push(name);}
    }
  }
  const N=regions(bodies.NativeCandidate),R=regions(bodies.Runner),Q=regions(bodies.PriorityEmitter),EM=regions(bodies.Emitter);
  need(N.released.includes('A.need(counts == [0] * 8 and memory.geometry_holds() == {}, message)')&&N.released.includes("return counts"),"unchanged strict eight-table and geometry zero predicate");
  for(const field of D.complete_failure_fields)need(N.released.includes(field),"complete diagnostic field retained "+field);
  need(N.released.includes("complete_raw = memory.raw")&&N.released.includes("gzip.compress(complete_raw, compresslevel=9, mtime=0)")&&N.released.includes('base64.b64encode(compressed).decode("ascii")'),"all original Owner bytes retained without slicing");
  need(N.released.includes("for kind in range(1, 9)")&&N.released.includes("range(1, memory.slots + 1)")&&N.released.includes("str(memory.q(offset + index * 8)) for index in range(8)"),"all live tables and all eight u64 words preserved as strings");
  need(N.owner_cleanup_source_controls.includes("range(10)")&&N.owner_cleanup_source_controls.includes("gzip.decompress(packed) == before")&&N.owner_cleanup_source_controls.includes("except ValueError as error:"),"actual diagnostic function is invoked by ten bounded synthetic SOURCE controls");
  need(N.owner_cleanup_source_controls.includes("kind == 0 and result == [0] * 8")&&N.owner_cleanup_source_controls.includes("rejected_nonempty_tables=8,rejected_geometry_holds=1"),"one accepted empty and all nine strict nonempty rejections remain required");
  need(R.main.indexOf("native_source.owner_cleanup_source_controls(A)")<R.main.indexOf('phase("cold"'),"new actual serialization SOURCE precedes original cold phase");
  need(R.main.includes('read_owner_cleanup_source(A,custody,root,scope,W),owner_cleanup_source')&&R.read_owner_cleanup_source.includes("A.same(value,N.owner_cleanup_source_controls(A))"),"saved whole diagnostic SOURCE is independently recomputed and final readback compared");
  need(R.main.includes('put(scope / "owner-cleanup-source.json",diagnostic_controls)')&&R.read_owner_cleanup_source.includes("custody.read(path,limit=2 << 20)"),"new whole SOURCE output written and read with explicit bound");
  need(Q.emit_complete_or_index.includes('used=sum(len(row["index"]) for row in entries)')&&Q.emit_complete_or_index.includes("assert used<=LIMIT"),"all original complete indices reserved before payload allocation");
  need(Q.emit_complete_or_index.includes('row["role"] not in priority_roles')&&Q.emit_complete_or_index.includes('if priority_fits:\n        assert all(row["mode"]=="complete" for row in priority_rows)'),"priority applies inside actual bounded allocation with completeness assertion");
  need(EM.priority_controls.includes('["index-only", "complete", "complete"]')&&EM.priority_controls.includes("complete == original")&&EM.priority_controls.includes('base64.b64decode(part["base64"],validate=True)'),"competing actual emitter fixture requires complete two-file PART reconstruction");
  need(EM.main.includes("E.controls(scope)")&&EM.main.includes("priority_controls(E, scope)")&&EM.main.indexOf("priority_controls(E, scope)")<EM.main.indexOf("receipt = E.emit_complete_or_index"),"original two controls and new priority control run before actual emission");
  need(same(W.console.roles.slice(0,B.console.roles.length),B.console.roles)&&W.console.roles.length===178,"all176 original output roles preserved in order plus two actual SOURCE reports");
  need(same(W.console.priority_roles,["native-a-before-failure","native-a-after-failure","native-b-before-failure","native-b-after-failure"])&&W.console.priority_roles.every(role=>W.console.roles.some(row=>row[0]===role)),"exact original primary phase failure roles are priority targets");
  need(W.console.one_shared_budget_bytes===2097152&&W.console.all_full_original_files_retained===true&&W.console.no_partial_JSON_payload===true,"unchanged one shared2MiB and complete artifact retention");
  const wf=bodies.Workflow;
  const sparse=[...wf.matchAll(/          sparse-checkout: \|\n((?:            [^\n]*\n)+)/g)].map(m=>m[1].trim().split("\n").map(v=>v.trim()));
  need(sparse.length===2,"exact original current and retained sparse checkouts");
  need(same(sparse[0],[...W.files.map(p=>p.path),E.workflow_input.path,E.workflow.path].sort())&&sparse[0].length===183,"whole current181 plus workflow input and workflow exactly checked out");
  const oldSparse=[...beforeBodies.Workflow.matchAll(/          sparse-checkout: \|\n((?:            [^\n]*\n)+)/g)].map(m=>m[1].trim().split("\n").map(v=>v.trim()));
  need(same(sparse[1],oldSparse[1])&&sparse[1].length===68,"all68 original retained files exact and unchanged");
  const heredocs=[...wf.matchAll(/<<'PY'[^\n]*\n([\s\S]*?)          PY\n/g)];
  need(heredocs.length===1&&heredocs[0][1].split("\n").map(l=>l.startsWith("          ")?l.slice(10):l).join("\n")===bodies.Preflight,"entire preflight heredoc equals exact pinned complete program");
  need(wf.split(E.workflow_input.sha256).length-1===3&&wf.split('"$PWD/'+E.workflow_input.path+'"').length-1===3,"all three actual workflow input paths and hashes propagated");
  need(wf.includes('"'+W.programs.runner.path+'"')&&wf.includes('"'+W.programs.emit.path+'"'),"actual runner and emitter CLI bind independent successor");
  for(const token of ["timeout-minutes: 360","timeout-minutes: 350","timeout-minutes: 5","timeout-minutes: 2","cancel-in-progress: false","include-hidden-files: true","compression-level: 0","retention-days: 30"])
    need(wf.includes(token)&&beforeBodies.Workflow.includes(token),"original workflow boundary retained "+token);
  const evidence=[];for(const p of D.original_actual_evidence){await read(p);evidence.push(p);}
  const peer=JSON.parse(await read(D.independent_finite_gc_peer));
  need(D.original_HIA_changed===false&&D.diagnostic_does_not_declare_residual_table_cause===true&&D.actual_CPython_executed===false&&D.native_numeric_qualification===false,"source review does not invent new execution or a GC cause");
  return {schema:"heptatorch.public-backward-retain-none.owner-cleanup.hosted-review.v1",
    status:"PASS_COMPLETE_DIAGNOSTIC_DERIVATION_AND_INTERFACE_REVIEW",
    actual_CPython_executed:false,actual_HIA_executed:false,actual_Torch_executed:false,native_numeric_qualification:false,
    check_count:checks.length,complete_checks:checks,
    whole_files:[...files.values()].sort((a,b)=>(a.path+"@"+a.blob_sha).localeCompare(b.path+"@"+b.blob_sha)),
    whole_file_count:files.size,whole_file_bytes:[...files.values()].reduce((n,p)=>n+p.bytes,0),
    complete_transport_reassemblies:transports,complete_routes:routes,complete_original_definitions_preserved:preserved,
    runtime:{files:181,python:108,bytes,original175_preserved:true},checkout:{current:183,retained:68},
    original_actual_failure:evidence,gc_peer:D.independent_finite_gc_peer,
    actual_pending:{serialization_SOURCE:10,original_emitter_SOURCE:2,priority_SOURCE:1,two_cold:true,Torch28_46:true,native28_46_each_image:true},
    unchanged_zero_assertion:true,whole_Owner_diagnostic_preserved:true,priority_console_complete_when_group_fits:true};
}
return reviewOwnerCleanup;
