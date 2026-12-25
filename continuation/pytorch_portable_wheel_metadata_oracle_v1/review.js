async function reviewPortableMetadataAuthority(IO, H, RI) {
  const checks = [], whole = [], bodies = new Map();
  const canonical = v => Array.isArray(v) ? v.map(canonical) :
    v && typeof v === "object" ? Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])) : v;
  const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const key=p=>p.path+":"+p.blob_sha;
  function need(ok,name,evidence=true) {
    if(!ok) throw new Error(name);
    checks.push({name,evidence});
  }
  function account(p,raw,assembled=false) {
    need(same(H.identity(raw),id(p)),"complete identities: "+p.path);
    if(bodies.has(key(p))) need(bodies.get(key(p))===raw,"same full body: "+p.path);
    else { bodies.set(key(p),raw); whole.push({...p,assembled}); }
    return raw;
  }
  async function read(p) {
    if(bodies.has(key(p))) return bodies.get(key(p));
    return account(p,await IO.read(p));
  }
  async function batch(pins) {
    const unique = new Map();
    for(const p of pins) if(!bodies.has(key(p))) unique.set(key(p),p);
    const list=[...unique.values()].sort((a,b)=>key(a)<key(b)?-1:key(a)>key(b)?1:0);
    const result=await Promise.allSettled(list.map(p=>IO.read(p)));
    for(let n=0;n<list.length;n++) {
      need(result[n].status==="fulfilled","complete file available: "+list[n].path);
      account(list[n],result[n].value);
    }
  }
  const body=p=>bodies.get(key(p));
  const value=p=>JSON.parse(body(p));
  function literalCount(raw,text) { return raw.split(text).length-1; }
  function definitions(raw) {
    const matches=[...raw.matchAll(/^(def|class) (\w+)[(:]/gm)];
    const main=raw.indexOf("\nif __name__");
    return Object.fromEntries(matches.map((m,n)=>{
      let end=n+1<matches.length?matches[n+1].index:raw.length;
      if(main>=m.index && main<end) end=main+1;
      return [m[2],{kind:m[1]==="def"?"function":"class",raw:raw.slice(m.index,end)}];
    }));
  }
  function descriptor(raw,name) {
    const match=raw.match(new RegExp("^"+name+" = (\\{[\\s\\S]*?\\n\\})","m"));
    need(!!match,"complete fixed descriptor: "+name);
    return JSON.parse(match[1]);
  }
  function applyOperations(original,operations,inverse) {
    const out=JSON.parse(JSON.stringify(original));
    const ops=inverse?[...operations].reverse():operations;
    for(const op of ops) {
      need(Array.isArray(op.path)&&op.path.length>0,"finite exact JSON field path");
      let parent=out;
      for(const segment of op.path.slice(0,-1)) {
        need(parent!==null&&typeof parent==="object"&&Object.prototype.hasOwnProperty.call(parent,segment),
             "existing JSON parent: "+op.path.join("."));
        parent=parent[segment];
      }
      const name=op.path[op.path.length-1],has=Object.prototype.hasOwnProperty.call(parent,name);
      const kind=inverse?({add:"remove",remove:"add",replace:"replace"})[op.op]:op.op;
      const before=inverse?op.after:op.before, after=inverse?op.before:op.after;
      if(kind==="add") { need(!has,"absent JSON field added: "+op.path.join(".")); parent[name]=after; }
      else if(kind==="remove") { need(has&&same(parent[name],before),"exact JSON field removed: "+op.path.join(".")); delete parent[name]; }
      else {
        need(kind==="replace"&&has&&same(parent[name],before),"exact JSON field replaced: "+op.path.join("."));
        parent[name]=after;
      }
    }
    return out;
  }
  need(RI.schema==="heptatorch.portable-wheel-metadata-authority.review-input.v1","fixed review input schema");
  const D=JSON.parse(await read(RI.derivation)),I=JSON.parse(await read(RI.input)),
        AI=JSON.parse(await read(RI.acquisition_input));
  const idx=JSON.parse(await read(RI.wheel_index));
  need(idx.parts.length===6&&idx.identity.bytes===2227036,"explicit full six-part original wheel list");
  let joined="",offset=0;
  for(let n=0;n<idx.parts.length;n++) {
    const p=idx.parts[n];
    need(p.ordinal===n&&p.byte_offset===offset,"complete wheel slice order "+n);
    joined+=await read(p.pin);offset+=p.pin.bytes;
  }
  const wheel={path:idx.original_path,...idx.identity};
  account(wheel,joined,true);
  need(offset===wheel.bytes,"complete original wheel-list byte extent");
  const routePins=D.routes.flatMap(r=>[r.before,r.after]);
  const ledgerPins=D.json_ledgers.flatMap(r=>[r.before,r.after]);
  await batch([...I.files,...AI.files,...routePins,...ledgerPins,...D.unchanged_whole_modules,
    D.old_acquisition_ready,D.old_portable_ready,RI.producer_ready,RI.handoff,RI.artifact_contract,RI.readme]);
  const oldI=value(D.json_ledgers.find(x=>x.name==="portable-input").before);
  const oldAI=value(D.json_ledgers.find(x=>x.name==="acquisition-input").before);
  await batch([...oldI.files,...oldAI.files,oldI.producer.input,oldI.producer.workflow]);
  const OI=value(I.producer.input),oldOI=value(oldI.producer.input),WF=value(I.producer.workflow);
  const handoff=value(RI.handoff),contract=value(RI.artifact_contract),producerReady=value(RI.producer_ready);
  need(D.routes.length===8&&D.routes.reduce((n,r)=>n+r.literals.length,0)===19,
    "complete eight program routes and nineteen literal groups");
  const routes=[];
  for(const route of D.routes) {
    const before=body(route.before),after=body(route.after);
    let forward=before;
    for(const item of route.literals) {
      need(typeof item.before==="string"&&item.before.length>0&&typeof item.after==="string"&&item.after.length>0&&
        item.before!==item.after&&Number.isInteger(item.count)&&item.count>0,
        "nonempty changed literal with exact positive count: "+route.name);
      need(literalCount(forward,item.before)===item.count,"forward literal count: "+route.name,item.count);
      forward=forward.split(item.before).join(item.after);
    }
    need(forward===after,"complete forward bytes: "+route.name,id(route.after));
    let inverse=after;
    for(const item of [...route.literals].reverse()) {
      need(literalCount(inverse,item.after)===item.count,"inverse literal count: "+route.name,item.count);
      inverse=inverse.split(item.after).join(item.before);
    }
    need(inverse===before,"complete inverse bytes: "+route.name,id(route.before));
    routes.push({name:route.name,before:route.before,after:route.after,literal_groups:route.literals.length});
  }
  need(D.json_ledgers.length===3&&D.json_ledgers.reduce((n,l)=>n+l.operations.length,0)===86,
    "complete three JSON ledgers and eighty-six field operations");
  for(const ledger of D.json_ledgers) {
    need(same(applyOperations(value(ledger.before),ledger.operations,false),value(ledger.after)),
      "complete JSON forward: "+ledger.name);
    need(same(applyOperations(value(ledger.after),ledger.operations,true),value(ledger.before)),
      "complete JSON inverse: "+ledger.name);
  }
  let functions=0,classes=0,changed=0;
  for(const protection of D.complete_function_protection) {
    const before=definitions(body(protection.before)),after=definitions(body(protection.after));
    need(same(Object.keys(before),Object.keys(after)),"complete definition names/order: "+protection.name);
    const expected=[...protection.unchanged_complete_definitions.map(d=>d.name),
                    ...protection.allowed_bound_functions.map(d=>d.name)].sort();
    need(same(Object.keys(before).sort(),expected),"every complete definition classified: "+protection.name);
    for(const d of protection.unchanged_complete_definitions) {
      const a=before[d.name],b=after[d.name];
      need(a.raw===b.raw&&a.kind===b.kind&&a.kind===d.kind&&same(H.identity(a.raw),id(d)),
        "unchanged complete "+d.kind+": "+protection.name+"/"+d.name,id(d));
      if(d.kind==="function") functions++;else if(d.kind==="class")classes++;else need(false,"unknown definition kind");
    }
    for(const d of protection.allowed_bound_functions) {
      need(same(H.identity(before[d.name].raw),d.before)&&same(H.identity(after[d.name].raw),d.after),
        "complete explicitly changed function: "+protection.name+"/"+d.name);
      changed++;
    }
  }
  need(functions===97&&classes===4&&changed===4&&same(D.complete_definition_counts,{function:97,class:4}),
    "97 unchanged complete functions and four complete classes; four explicit changed functions");
  function census(J,count,python,bytes,label,ordered=true) {
    const paths=J.files.map(p=>p.path);
    need(new Set(paths).size===paths.length&&(!ordered||same(paths,[...paths].sort())),label+" exact unique complete path domain");
    need(paths.length===count&&J.file_count===count&&J.python_files===python&&J.file_bytes===bytes&&
      paths.filter(p=>p.endsWith(".py")).length===python&&J.files.reduce((n,p)=>n+p.bytes,0)===bytes,
      label+" independently recomputed complete census",{files:count,python,bytes});
    for(const p of J.files) need(same(H.identity(body(p)),id(p)),label+" actual complete body: "+p.path);
  }
  census(I,29,11,2935066,"portable consumer");
  census(AI,35,15,3027484,"artifact acquisition");
  census(OI,22,6,2773264,"original CPU producer",false);
  need(same(I.producer,AI.original_producer),"one exact original authority in both inputs");
  need(same(I.producer.input,producerReady.input)&&same(I.producer.program,producerReady.implementation)&&
    same(I.producer.workflow,producerReady.workflow),"whole original READY authority binding");
  need(same(I.source_commit,OI.source.commit)&&I.source_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"&&
    I.source_tree==="156b7013e253ac50abaa4de8a4d2e6dd7acbbb56"&&I.build_version==="2.15.0+cpu.frozen31a77fc9",
    "fixed exact31a source tree and version; no wheel commit equivalence");
  for(const name of ["source","source_evidence","build_version","build_environment","requirements","requirements_file","locks",
                    "budgets","canonical_source_materialization"])
    need(same(OI[name],oldOI[name]),"original producer contract preserved: "+name);
  for(const name of ["budgets","build_version","consumer_job","consumer_scope","origin_requirements","schema","source_commit","source_tree"])
    need(same(I[name],oldI[name]),"consumer contract preserved: "+name);
  for(const name of ["budgets","consumer_job","original_source_commit","permissions","repository","schema","scopes"])
    need(same(AI[name],oldAI[name]),"acquisition contract preserved: "+name);
  for(const p of D.unchanged_whole_modules)
    need(same(I.files.find(q=>q.path===p.path),p)&&body(p)===body(oldI.files.find(q=>q.path===p.path)),
      "complete original shared module retained: "+p.path);
  const producer24=[...OI.files,I.producer.input,I.producer.workflow].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  need(producer24.length===24&&new Set(producer24.map(p=>p.path)).size===24,"original producer exact24 Git proof paths");
  for(const p of producer24) need(same(I.files.find(q=>q.path===p.path),p),"producer24 exact identity in consumer: "+p.path);
  for(const p of I.files) need(same(AI.files.find(q=>q.path===p.path),p),"all consumer files in acquisition: "+p.path);
  need(same(AI.portable_input,RI.input)&&same(AI.artifact_contract,RI.artifact_contract),
    "exact consumer input and artifact contract bindings");
  const expectedAcq=[...I.files,RI.input,RI.artifact_contract,...Object.values(AI.programs)].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  need(same(expectedAcq,AI.files),"35-file acquisition closure is exact portable29 plus six");
  for(const [role,p] of Object.entries(I.programs))need(same(I.files.find(q=>q.path===p.path),p),"consumer role: "+role);
  for(const [role,p] of Object.entries(AI.programs))need(same(AI.files.find(q=>q.path===p.path),p),"acquisition role: "+role);
  const S=body(AI.programs.support);
  for(const [name,p] of [["COMMON",I.programs.common],["PORTABLE_INPUT",RI.input],["ORIGINAL_INPUT",I.producer.input],
                      ["ORIGINAL_WORKFLOW",I.producer.workflow],["ADMISSION",I.programs.admission]])
    need(same(descriptor(S,name),p),"complete acquisition authority constant: "+name);
  for(const role of ["acquire","checkout","preflight"])
    need(same(descriptor(body(AI.programs[role]),"SUPPORT"),AI.programs.support),"complete support binding: "+role);
  need(WF.name==="Build exact frozen PyTorch CPU source with top-level wheel metadata"&&
    S.includes('WORKFLOW_NAME = "'+WF.name+'"'),"actual successor workflow display-name binding");
  need(same(Object.keys(WF.jobs),["frozen-pytorch-cpu-canonical"])&&
    WF.jobs["frozen-pytorch-cpu-canonical"]["timeout-minutes"]===360,"original real job and360 minute bound");
  const uploads=WF.jobs["frozen-pytorch-cpu-canonical"].steps.filter(s=>typeof s.uses==="string"&&s.uses.startsWith("actions/upload-artifact@"));
  need(uploads.length===1&&uploads[0].with["compression-level"]===0&&uploads[0].with["include-hidden-files"]===true&&
    uploads[0].with["retention-days"]===14&&uploads[0].with.name==="frozen-pytorch-cpu-canonical-"+'$'+"{{ github.run_id }}-"+'$'+"{{ github.run_attempt }}",
    "complete real original artifact name, hidden-file and retention contract");
  const od=definitions(body(I.producer.program)).wheel_details.raw;
  need(od.includes('if name.count("/") == 1 and name.endswith(".dist-info/METADATA"):')&&
    od.includes('collect = name.endswith(".dist-info/METADATA") or name.endswith(".dist-info/WHEEL")'),
    "only top-level distribution selected while nested metadata still fully collected");
  need(handoff.namespace==="continuation/pytorch_portable_wheel_metadata_oracle_v1/acquisition-v1"&&
    same(handoff.input,RI.acquisition_input)&&same(handoff.programs,AI.programs)&&
    same(handoff.authority_derivation,RI.derivation),"complete acquisition handoff binds final package");
  need(same(handoff.required_downstream.input,RI.input)&&same(handoff.required_downstream.consumer,I.programs.consumer)&&
    same(handoff.required_downstream.original_admission,I.programs.admission),"complete downstream consumer/admission handoff");
  need(handoff.required_downstream.initial_run_seconds===4200&&handoff.required_downstream.initial_read_seconds===2400&&
    handoff.required_downstream.actual_initial_readback_required===true,"mandatory real initial run4200 plus read2400 retained");
  need(handoff.process_domain.acquire_parent_seconds===1200&&handoff.process_domain.checkout_parent_seconds===600&&
    handoff.process_domain.run_includes_full_stopped_readback===true&&
    handoff.process_domain.additional_acquisition_read_stage_required===false,"bounded acquisition and complete internal stopped reread");
  need(handoff.future_outer_minutes.total===357&&handoff.future_outer_minutes.job===360&&
    handoff.future_outer_minutes.not_measured===true,"future outer357/360 declared as unmeasured");
  need(same(contract.producer_checkout.input,I.producer.input)&&same(contract.producer_checkout.original_program,I.producer.program)&&
    same(contract.producer_workflow,I.producer.workflow),"exact external origin source authority");
  need(same(contract.origin.exact_keys,["schema","producer","artifact","layout","members","reports"])&&
    contract.exact_source_oracle_qualification_required===true&&
    contract.successful_readback_status==="PASS_COMPLETE_EXACT_FROZEN_CPU_SOURCE_BUILD_READBACK",
    "six-field origin and strict successful original qualification remain mandatory");
  need(contract.current_artifact_identity===null&&contract.successful_artifact_provided===false&&
    contract.actual_acquisition_executed===false&&contract.actual_workflow_provided===false&&
    contract.wheel_filename_or_bytes_guessed===false,"no fabricated artifact, wheel, execution or workflow");
  need(I.authority.parameterized_candidate_only===true&&AI.authority.successful_artifact_supplied===false&&
    AI.known_boundary.original_d1f_failed_source_is_not_admitted===true,"old failed producer never admitted");
  need(D.all_old_files_preserved===true&&D.consumer_API_and_scope_unchanged===true&&
    D.acquisition_API_and_budget_unchanged===true,"frozen predecessors and exact API/budget inheritance");
  const falseFields=["actual_CPython_execution","actual_Torch","actual_acquisition","actual_source_success"];
  for(const f of falseFields)need(D.qualifications[f]===false,"no new execution claim: "+f);
  need(D.qualifications.no_actual_workflow&&D.qualifications.no_numeric_or_HIA_qualification&&
    D.qualifications.no_ref_write&&D.qualifications.no_success_fixture,"explicit finite qualification limits");
  return {
    schema:"heptatorch.portable-wheel-metadata-authority.hosted-review.v1",
    status:"PASS_COMPLETE_HOSTED_AUTHORITY_SUCCESSOR_ONLY",
    review_input:RI,checks:checks.length,complete_files:whole.length,
    complete_bytes:whole.reduce((n,p)=>n+p.bytes,0),
    full_files:whole,assertions:checks,routes,
    json_operations:D.json_ledgers.map(l=>({name:l.name,count:l.operations.length})),
    complete_definitions:{unchanged_functions:functions,unchanged_classes:classes,explicitly_changed_functions:changed},
    consumer_census:{files:I.file_count,python:I.python_files,bytes:I.file_bytes},
    acquisition_census:{files:AI.file_count,python:AI.python_files,bytes:AI.file_bytes},
    exact_source_commit:I.source_commit,producer:I.producer,
    limits:{actual_CPython:false,actual_Git_fetch:false,actual_download:false,actual_Torch:false,
      successful_artifact:false,source_oracle_qualification:false,numerical_qualification:false,
      actual_workflow:false,ref_write:false,successful_fixture:false}
  };
}
