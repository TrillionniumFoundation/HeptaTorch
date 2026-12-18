function reviewNormal99NativeProduction(input, identity) {
  "use strict";
  const checks=[];
  const canon=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canon).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";
  const need=(ok,label,detail)=>{if(!ok)throw Error("normal99 independent peer: "+label);checks.push({label,...(detail===undefined?{}:{detail})});};
  const eq=(a,b,label)=>need(canon(a)===canon(b),label);
  const pin=(raw,want,label)=>{const got=identity(raw);eq(got,want,label);return got;};
  pin(JSON.stringify(input.fixed_independent_original_pins),{"bytes":2631,"sha256":"cbaaa752a0a7a88ceb2bf955262a34e2175a56224965ba0518ca68235716b1b9"},"fixed independently received metadata:fixed_independent_original_pins");
  pin(JSON.stringify(input.fixed_original_stage_inputs),{"bytes":2264,"sha256":"0b2ed530a10ae19f1a614f218716f09710c123455dba5237dcf392acda8fca53"},"fixed independently received metadata:fixed_original_stage_inputs");
  pin(JSON.stringify(input.fixed_producer_inputs),{"bytes":2901,"sha256":"547f52a6d921a31d8867727f4faad2da532cc2b48604d86126456fb979902d95"},"fixed independently received metadata:fixed_producer_inputs");
  pin(JSON.stringify(input.fixed_native_gate),{"bytes":1507,"sha256":"c1e692b8b7ec9ea1758440cf356c9595a4902ed63fd6a9456505e91409ec7415"},"fixed independently received metadata:fixed_native_gate");
  pin(JSON.stringify(input.fixed_supervision_seconds),{"bytes":173,"sha256":"f50aa4190e60d0b98c0e4643763078a61ecbf9f408eb446ec41a7da9e1b03394"},"fixed independently received metadata:fixed_supervision_seconds");
  pin(input.roster_raw,{bytes:10055,sha256:"506ea04a9e08c7eeee67e6857eccb160bcb03b386d43771a5e1599fe422ce122"},"corrected immutable27 roster");
  pin(input.previous_roster_raw,{bytes:8466,sha256:"0142ccb5e598df3ee1dbcb474215680a692ea26b83bfc2dd606321e20c88b784"},"preserved failed prepublication27 roster");
  pin(input.complete_source_model_input_raw,{bytes:275762,sha256:"d96fbe91e7aa8de07ab394e3e2ed5fb73b1225e7c754fbb2c13930aed3ab7e45"},"original source-model input wholebytes");
  pin(input.complete_python_definition_scanner,{bytes:1891,sha256:"73622ae6898b6a310fde39d699f5f85057c1ee98efd525c0594e9a2920cc48cf"},"fixed complete textual definition scanner");
  const scan=new Function("return ("+input.complete_python_definition_scanner+");")();
  const roster=JSON.parse(input.roster_raw),previous=JSON.parse(input.previous_roster_raw);
  const ns="tests/legacy_f32_leaf202_catstack99_native3434_v1/",files=input.files,source=JSON.parse(input.complete_source_model_input_raw);
  need(roster.namespace+"/"===ns&&roster.files.length===27&&new Set(roster.files.map(x=>x.path)).size===27,"closed27 independent namespace");
  eq(Object.keys(files).sort(),roster.files.map(x=>x.path).sort(),"no omitted or extra peer input files");
  const pins={};for(const r of roster.files){need(r.path.startsWith(ns),"dedicated file path:"+r.path);pins[r.path]=pin(files[r.path],{bytes:r.bytes,sha256:r.sha256},"whole production:"+r.path);}
  need(Object.values(pins).reduce((n,x)=>n+x.bytes,0)===2610214,"entire corrected production2610214bytes");
  const get=n=>files[ns+n],json=n=>JSON.parse(get(n));
  const provenance=json("source-provenance.json"),contract=json("contract.json"),fixture=json("fixture.json"),plan=json("public-plan.json"),wire=json("source-public-events.json"),origin=json("source-model-origin.json");
  const defs=Object.fromEntries(Object.entries(files).filter(([p])=>p.endsWith(".py")).map(([p,raw])=>[p.slice(ns.length),scan(raw)]));
  const raw=(file,name)=>{need(!!defs[file]?.[name],"whole callable present:"+file+":"+name);return defs[file][name].raw;};
  const text=(file,name,needle,label)=>{need(raw(file,name).includes(needle),label);};
  const oldByPath=Object.fromEntries(previous.files.map(r=>[r.path,r]));
  const changed=roster.files.filter(r=>r.sha256!==oldByPath[r.path].sha256).map(r=>r.path.slice(ns.length));
  eq(changed.slice().sort(),["cases.py","boundary.py","torch_case.py","source-provenance.json","contract.json"].sort(),"exact3 code and2 dependent metadata changes only");
  const unchanged=roster.files.filter(r=>r.sha256===oldByPath[r.path].sha256);
  need(unchanged.length===22,"22 prepublication files unchanged");
  const inherited=[];
  for(const [name,body] of Object.entries(provenance.complete_original_sources)){
    pin(body,input.fixed_independent_original_pins[name],"independently received donor:"+name);
    inherited.push({name,identity:identity(body)});
  }
  eq(Object.keys(provenance.complete_original_sources).sort(),Object.keys(input.fixed_independent_original_pins).sort(),"complete24 donor roster");
  const locations=(s,q)=>{need(q.length>0,"nonempty literal edit");let a=[],i=0;while((i=s.indexOf(q,i))>=0){a.push(i);i+=q.length;}return a;};
  const inverseReports=[];
  for(const row of provenance.whole_source_derivations){
    let current=row.complete_original;const original=current,ledger=row.ledger,stages=[];
    pin(current,ledger.original,"derivation old:"+row.file);
    need(/^[\x00-\x7f]*$/.test(current),"ASCII source positions:"+row.file);
    for(const [j,step] of ledger.steps.entries()){
      const before=current;pin(before,step.before_identity,"step before:"+row.file+":"+j);
      const positions=locations(before,step.before);
      eq(positions,step.positions,"all exact source coordinates:"+row.file+":"+j);
      need(positions.length===step.count&&step.count>0,"exact edit multiplicity:"+row.file+":"+j);
      current=before.split(step.before).join(step.after);
      pin(current,step.after_identity,"step after:"+row.file+":"+j);
      need(current.split(step.after).join(step.before)===before,"whole global inverse:"+row.file+":"+j);
      let back=current;for(let k=positions.length-1;k>=0;k--){const at=positions[k]+k*(step.after.length-step.before.length);need(back.slice(at,at+step.after.length)===step.after,"inverse extent:"+row.file+":"+j+":"+k);back=back.slice(0,at)+step.before+back.slice(at+step.after.length);}
      need(back===before,"whole coordinate inverse:"+row.file+":"+j);
      stages.push({label:step.label,before:step.before_identity,after:step.after_identity,count:positions.length,positions,whole_global_inverse:true,whole_coordinate_inverse:true});
    }
    need(current===get(row.file),"entire produced file equals frozen production:"+row.file);
    pin(current,ledger.current,"whole final derivation:"+row.file);
    let back=current;for(const step of ledger.steps.slice().reverse())back=back.split(step.after).join(step.before);
    need(back===original,"complete multistage inverse:"+row.file);
    inverseReports.push({file:row.file,old:identity(original),current:identity(current),stages,whole_inverse:true});
  }
  need(inverseReports.length===13,"10 original adaptations plus3 explicit template corrections");
  const protectedBodies=[];
  for(const r of provenance.protected_original_definitions){
    const old=scan(provenance.complete_original_sources[r.original_file]),now=defs[r.file];
    for(const name of r.names){need(old[name]?.raw===now[name]?.raw&&!!old[name],"whole protected original:"+r.file+":"+name);protectedBodies.push({file:r.file,name,identity:identity(old[name].raw)});}
  }
  for(const r of provenance.unchanged_entire_original_files)need(get(r.file)===provenance.complete_original_sources[r.original_file],"complete unchanged file:"+r.file);
  const allProtected=[];
  for(const r of provenance.protected_original_definitions){
    const old=scan(provenance.complete_original_sources[r.original_file]),now=defs[r.file];
    for(const top of r.names)for(const name of Object.keys(old).filter(x=>x===top||x.startsWith(top+"."))){need(now[name]?.raw===old[name].raw,"protected nested definition:"+r.file+":"+name);allProtected.push({file:r.file,name,identity:identity(old[name].raw)});}
  }
  eq(Object.keys(contract.local_inputs).sort(),roster.files.map(r=>r.path.slice(ns.length)).filter(x=>x!=="contract.json").sort(),"all26 local pins closed");
  for(const [name,want] of Object.entries(contract.local_inputs))pin(get(name),want,"contract local pin:"+name);
  eq(contract.source,{bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"},"actual current3434 whole source required");
  need(contract.source_functions===3434&&contract.qualification==="HOLD"&&contract.runtime_qualified===false&&contract.candidate_native===null&&contract.actual_native_run===null&&contract.actual_reference_run===null,"source preparation never declares native execution");
  eq(contract.original_stage_inputs,input.fixed_original_stage_inputs,"original17 custody/transport/source pins unchanged");
  eq(contract.producer_inputs,input.fixed_producer_inputs,"all17 same fixed native3434 producer inputs");
  const expectedGate={...input.fixed_native_gate};
  need(expectedGate.original_compile_and_link_budgets_unchanged===true,"old shared budgets explicitly protected");
  delete expectedGate.original_compile_and_link_budgets_unchanged;
  Object.assign(expectedGate,{existing_images_only:true,compiler_or_linker_reexecution_by_profile:false,complete_base_pin_count:215,complete_repository_pin_count:29,complete_local_pin_count:11});
  eq(contract.native_gate,expectedGate,"same image/62 units/two cold builds/all original budgets with exact new source-census metadata");
  eq(contract.supervision_seconds,input.fixed_supervision_seconds,"all original process budgets unchanged");
  need(contract.source_gate_timeout_seconds===900,"same900 second source-gate budget");
  need(get("fixture.json")===source.complete_fixture_raw&&get("public-plan.json")===source.complete_public_plan_raw,"whole original normal99 fixture and public plan exactly preserved");
  eq(source.complete_fixture,fixture,"complete parsed fixture");
  eq(source.complete_public_plan,plan,"complete parsed public plan");
  eq(contract.planned_population,{recipes:1,native_processes:2,empty_initializers:2,public_commands:198,public_frames:200,actual_refusals_if_all_cases_pass:0,whole_owner_reads:200,complete_tensor_comparisons:64,reference_trajectories:1,reference_supervised_numerical_processes:1,per_cold:{public_frames:100,public_commands:99,refusals:0,owner_observations:100,tensors:32,boundaries:9},semantic_reference_exceptions:0,native_wire_refusals_without_Torch_translation:0,planning_is_not_execution:true},"strict planned process and observation population");

  need(plan.events.length===99&&plan.capture_boundaries.length===9,"all99 events and9 boundaries");
  eq(plan.events.map(x=>x.index),Array.from({length:99},(_,i)=>i),"exact original event order");
  need(plan.events.every(x=>x.expected_status==="0"&&x.words.length===8),"normal successful eight-word requests only");
  const asHex=a=>Array.from(a,x=>x.toString(16).padStart(2,"0")).join("");
  const fromHex=s=>{need(typeof s==="string"&&s.length%2===0&&/^[0-9a-f]*$/.test(s),"complete lower hex bytes");return Uint8Array.from(s.match(/../g)||[],x=>parseInt(x,16));};
  const put64=(a,p,x)=>{let q=BigInt(x);need(q>=0n&&q<(1n<<64n),"normal request word in u64");for(let k=0;k<8;k++){a[p+k]=Number(q&255n);q>>=8n;}};
  const u64=(a,p)=>{need(p>=0&&p+8<=a.length,"full u64 response extent");let q=0n;for(let k=7;k>=0;k--)q=(q<<8n)|BigInt(a[p+k]);return q;};
  const handles={},completeWire=[];
  let sourceAttempts=0;
  const resolve=s=>{const m=/^\$\{([^}]+)\}$/.exec(s);if(m){need(Object.hasOwn(handles,m[1]),"normal role acquired before use:"+m[1]);return handles[m[1]];}need(/^[0-9]+$/.test(s),"literal unsigned word");return BigInt(s);};
  need(wire.complete99_public_source_histories.length===99&&wire.root_publication==="feab9cb2d2b609f87e9712748bd757e22b67936c","full actual source99 custody only");
  eq(wire.whole_report,{bytes:3505777,sha256:"88d5b442704b1effaf399b6baaf92f088b465afbbd09f6be13bb717743db808b"},"fixed original report identity");
  eq(wire.source,contract.source,"same current3434 source recorded");
  for(let i=0;i<99;i++){
    const event=plan.events[i],old=wire.complete99_public_source_histories[i],words=event.words.map(resolve);
    let payload=new Uint8Array();
    if(event.payload.kind==="literal-f32"){
      need(words[0]===1n&&words[7]===96n,"literal factory payload offset");
      payload=fromHex(event.payload.hex);
    }else if(event.payload.kind==="public-handle-list"){
      need((words[0]===34n||words[0]===35n)&&words[2]===96n&&event.payload.count===3&&event.payload.roles.length===3,"only original cat/stack whole list payload");
      const values=[3n,...event.payload.roles.map(name=>resolve("$"+"{"+name+"}"))];
      payload=new Uint8Array(32);values.forEach((v,k)=>put64(payload,8*k,v));
    }else need(event.payload.kind==="none","normal no-payload request");
    const req=new Uint8Array(96+payload.length);req.set([72,84,79,82,67,72,48,51]);
    put64(req,8,1n);put64(req,16,BigInt(req.length));put64(req,24,0n);words.forEach((v,k)=>put64(req,32+8*k,v));req.set(payload,96);
    need(old.label===event.label&&old.status==="0"&&old.error==="0","same complete success event:"+i);
    need(asHex(req)===old.request_hex,"all request bytes reconstructed independently:"+i);
    pin(req,old.request,"complete original source request:"+i);
    eq([words.map(String)],old.request_words,"all request words:"+i);
    const response=fromHex(old.response_hex);
    pin(response,old.response,"complete original source response:"+i);
    need(asHex(response.slice(0,8))==="48544f5253503033"&&u64(response,8)===3n&&u64(response,16)===1n&&u64(response,24)===0n,"original complete successful response header:"+i);
    need(u64(response,32)===words[0]&&u64(response,40)===0n&&u64(response,48).toString()===old.value&&64n+u64(response,56)===BigInt(response.length),"whole original reply value and exact payload extent:"+i);
    const value=u64(response,48);
    if(event.bind_result){need(value!==0n&&((value>>24n)&255n)===1n&&(value>>32n)>0n&&!Object.hasOwn(handles,event.bind_result),"actual successful typed public acquisition:"+i);handles[event.bind_result]=value;}
    else need(value===resolve(event.expected_value),"complete expected public value:"+i);
    if(event.whole_owner_unchanged)eq(old.before,old.after,"previous actual source readonly identity:"+i);
    need(old.attempts.length>=1&&old.attempts.at(-1).committed===true&&old.attempts.at(-1).entry_status==="0","source retry stays separate from public request:"+i);
    sourceAttempts+=old.attempts.length;
    completeWire.push({index:i,label:event.label,opcode:words[0].toString(),request:old.request,response:old.response,source_internal_attempts:old.attempts.length});
  }
  eq(Object.fromEntries(Object.entries(handles).map(([k,v])=>[k,String(v)])),wire.complete_actual_returned_public_handles,"all10 original actual source public handles");
  need(Object.keys(handles).length===10&&sourceAttempts===100,"source99 public and100 internal attempts are distinct");
  need(plan.events.filter(e=>e.label.endsWith(":query")).length===32&&plan.events.filter(e=>e.label.endsWith(":read")).length===32,"all32 query/read observations");
  need(plan.events.filter(e=>e.words[0]==="202"&&["2","3"].includes(e.words[2])).length===24,"all24 original current202 query/read frames");
  eq(plan.events.filter(e=>e.words[0]==="57").map(e=>e.index),[20,43],"both ordinary57 positions");
  eq(plan.events.filter(e=>e.words[0]==="92").map(e=>e.index),[32,33,55,56],"four original clears between roots and before release");
  eq(plan.events.filter(e=>e.label.startsWith("release:")).map(e=>[e.label,e.words[0],e.words[2]]),
     [["release:cat","147","5"],["release:stack","147","5"],["release:a","202","4"],["release:b","202","4"],["release:cat_grad_a","147","5"],["release:cat_grad_b","147","5"],["release:stack_grad_a","147","5"],["release:stack_grad_b","147","5"],["release:seed_cat","147","5"],["release:seed_stack","147","5"]],"all10 actual native release routes");
  const math={};
  for(const op of fixture.operations){
    const out=op.parents.flatMap(role=>fixture.inputs[role].values);
    eq(out,plan.reference.forward[op.name].values,"whole exact forward coordinate plan:"+op.name);
    const seed=fixture.seeds[op.name].values.map(BigInt),grad={a:[0n,0n],b:[0n,0n]};
    for(let occurrence=0;occurrence<op.parents.length;occurrence++)for(let j=0;j<2;j++)grad[op.parents[occurrence]][j]+=seed[2*occurrence+j];
    for(const role of ["a","b"])eq(grad[role].map(Number),plan.reference.gradients[op.name][role].values,"exact independent repeated-parent sum:"+op.name+":"+role);
    math[op.name]={forward:out,gradients:Object.fromEntries(Object.entries(grad).map(([k,v])=>[k,v.map(String)])),independent_seed:true,cleared_before_other_root:true};
  }
  eq(math.cat.gradients,{a:["6","8"],b:["3","4"]},"cat full gradient coordinates");
  eq(math.stack.gradients,{a:["0","4"],b:["3","0"]},"stack full gradient coordinates");
  const corrected=[
    ["cases.py","encode",'resolve("$" + "{" + name + "}", handles)',"resolve(\" + name + \", handles)"],
    ["torch_case.py","role",'word.startswith("$" + "{") and word.endswith("}")','word.startswith(") and word.endswith(")'],
    ["boundary.py","observe",'event["words"][1] == "$" + "{" + role + "}"','event["words"][1] == " + role + "']
  ];
  const correctionFacts=[];
  for(const [file,name,good,bad] of corrected){
    need(raw(file,name).includes(good)&&!raw(file,name).includes(bad),"normal symbolic expression corrected:"+file);
    need(provenance.complete_original_sources["core-draft/"+file].includes(bad),"old confirmed textual failure retained:"+file);
    const row=provenance.whole_source_derivations.find(x=>x.file===file);
    need(row&&row.ledger.steps.length===1,"exact one-expression full source correction:"+file);
    correctionFacts.push({file,definition:name,old:row.ledger.original,current:row.ledger.current,exact_old_expression:bad,exact_new_expression:good,Python_executed:false});
  }

  const sourceRules=[
    ["cases.py","encode",'wire.packet([tuple(command)]) == raw',"new encoder must equal original whole protocol request"],
    ["cases.py","execute",'current = run.owner("initialize:committed")',"one original initialized Owner before public99"],
    ["cases.py","execute",'run.call([command], label, 0)',"actual native call for each normal event"],
    ["cases.py","execute",'current = run.owner(label + ":committed")',"one complete Owner read after each public command"],
    ["native.py","main",'for variant in ("a", "b"):',"both independent existing cold images"],
    ["native.py","main",'adapter.boundary = boundary',"exact readonly boundary module attached to native adapter"],
    ["native.py","main",'cases.execute(adapter, item)',"native uses new99 plan with actual dynamic replies"],
    ["native.py","main",'adapter.finish(runtime)',"original EOF and normal-exit gate remains mandatory"],
    ["native.py","main",'len(result["cases"]) == 2',"two actual application processes"],
    ["native.py","main",'sum(row["frames"] for row in result["cases"]) == 200',"all200 actual frames including two initializers"],
    ["native.py","main",'sum(row["owner_observations"] for row in result["cases"]) == 200',"all200 whole actual Owner observations"],
    ["native.py","main",'sum(row["rollback_frames"] for row in result["cases"]) == 0',"no invented negative case population"],
    ["native.py","main",'G.dump(directory / "report.json", record)',"actual per-process report saved in finally"],
    ["native.py","main",'NOT_EXECUTED_AFTER_EARLIER_FAILURE',"unattempted second image remains visible"],
    ["native.py","main",'G.dump(output / "report.json", result)',"whole native outcome saved on failure"],
    ["replay.py","pure_report",'replay.boundary = boundary',"same readonly boundary code consumed by pure reader"],
    ["replay.py","pure_report",'observed = cases.execute(replay, item)',"pure replay consumes actual full transport and Owner bytes"],
    ["replay.py","pure_report",'G.need(observed == G.parse(actual_raw)',"entire native trajectory compared, not summary only"],
    ["replay.py","pure_report",'replay.finish()', "all complete streams and EOF consumed"],
    ["replay.py","pure_report",'boundary=boundary_code',"actual boundary full code bound in native receipt"],
    ["reference.py","main",'helper.begin(G.ROOT, output, Path(__file__), False)',"original custody begins before import"],
    ["reference.py","main",'provenance["status"] == "PASS" and len(provenance["checks"]) == 11',"all original eleven Torch provenance predicates"],
    ["reference.py","main",'capability == c10_capability == "AVX2"',"actual backend and C dispatch both AVX2"],
    ["reference.py","main",'torch.get_num_threads() == 1',"actual reference uses original one thread"],
    ["reference.py","main",'helper.finish_reference(state)',"whole fixed wheel checked after numerical program"],
    ["reference.py","main",'helper.finish_capture(state)',"reference cleanup and failure custody preserved"],
    ["reference.py","main",'len(result["trajectories"]) == 1',"one complete actual mathematical recipe"],
    ["reference.py","main",'actual_semantic == 0 and actual_wire == 0',"no translated source refusal counted as Torch"],
    ["torch_case.py","trajectory",'torch.cat([tensors[name] for name in parents], dim=0)',"actual ordered cat including duplicate a"],
    ["torch_case.py","trajectory",'torch.stack([tensors[name] for name in parents], dim=0)',"actual ordered stack including duplicate a"],
    ["torch_case.py","trajectory",'tensors[root].backward(tensors[seed], retain_graph=False)',"two actual separate-root seeded Torch backwards"],
    ["torch_case.py","trajectory",'all(tensors[name].grad is None for name in ("a", "b"))',"no unacknowledged cross-root accumulation"],
    ["torch_case.py","trajectory",'tensors[parent].grad = None',"actual normal leaf clearing"],
    ["torch_case.py","trajectory",'tensors[event["bind_result"]] = tensors[parent].grad',"held references are actual Torch gradient objects"],
    ["torch_case.py","trajectory",'need(observed == held_initial[name]',"held complete gradient observations unchanged across clear and release"],
    ["torch_case.py","trajectory",'warnings.catch_warnings(record=True)',"warnings retained rather than globally suppressed"],
    ["torch_case.py","compare_trajectory",'original_tensor_equal(native_row["comparison"], reference_row["tensor"])',"original14 fields with full Storage bytes compared"],
    ["qualify.py","compare",'G.need(left == right',"entire native trajectories equal across both cold images"],
    ["qualify.py","compare",'before == after and G.identity(before)',"every paired full Owner byte compared"],
    ["qualify.py","compare",'G.need(raw_a == raw_b',"entire actual request and response streams compared"],
    ["qualify.py","compare",'tensors == 64 and frames == 200 and refusals == 0 and len(states) == 100',"complete native/Torch comparison population"],
    ["qualify.py","main",'installed_wheel_members_verified"] == 12567',"all original fixed installed wheel members"],
    ["qualify.py","main",'actual_mapped_torch_cpu_code_verified"] is True',"actual mapped reference code verified"],
    ["cold_binding.py","bind",'registry["failed_phases"] == []',"only actual successful complete original cold registry"],
    ["cold_binding.py","bind",'expected_application_compiler_linker_children"] == 126',"original62 by2 plus2 links preserved"],
    ["cold_binding.py","bind",'G.need(rebuilt == original',"all original cold predicates replayed from complete evidence"],
    ["cold_binding.py","bind",'reads.bind(directory / "heptatorch", original["native"])',"exact existing images bound by whole bytes"],
    ["cold_binding.py","bind",'source_binding.bind(core, source_binding_raw)',"strict current-to-historical source bridge kept"],
    ["cold_binding.py","bind",'normal_source = cases.validate_source(core, normal_contract)',"all49 whole HIA source facts checked against actual current aggregate"],
    ["run.py","main",'--binding", str(binding)',"same source/image binding supplied to actual native and replay"],
    ["run.py","main",'receipt["stderr_bytes"] == 0',"original strict reference stderr and exit gate"],
    ["run.py","main",'private_before = environment_inventory(private',"entire private environment retained"],
    ["run.py","main",'G.dump(output / "report.json", result)',"controller failure/terminal result always persisted"],
    ["check.py","main",'compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)',"future CPython source gate compiles every complete module"],
    ["check.py","main",'source_wire = source_wire_conformance(',"future CPython encoder checks all99 original wire bytes"],
    ["check.py","source_wire_conformance",'source_handles_sent_to_native=False',"source handles are only frozen source-gate evidence"],
    ["check.py","source_wire_conformance",'source_growth_trials_sent_as_public_frames=False',"source internal100 attempts never become native requests"]
  ];
  const interfaceEvidence=[];
  for(const [file,name,needle,label] of sourceRules){text(file,name,needle,label);interfaceEvidence.push({file,name,identity:identity(raw(file,name)),required_source:needle,meaning:label});}
  const boundaryRules=[
    ["capture_owned",'d[2] == TAG + sw[2] + d[29]',"logical address includes original slice offset"],
    ["capture_owned",'at = index, d[29]',"logical gather begins at Storage slice offset"],
    ["capture_owned",'physical_hex=physical.hex()', "complete physical Storage remains exposed"],
    ["capture_owned",'tensor[2:] == [d[27], d[28], d[29], max(0, sw[3] - d[29]), node, 0]',"all Tensor metadata binds the complete Storage and Version"],
    ["capture_owned",'result == memory.capture(token)["complete"]',"all published public-count1 captures equal unchanged original Memory"],
    ["observe",'for kind in range(1, 9):',"all eight live row tables enumerated"],
    ["observe",'set(conservation["all_live_Tensor_captures"]) == set(live_rows["1"])',"one complete descriptor for every live Tensor"],
    ["observe",'sw[5] == len(refs) and sw[6] == 1 and sw[7] == 0',"complete Storage reference conservation"],
    ["observe",'vw[3] == len(refs) and vw[4:] == [0, 0, 0, 0]',"complete Version reference conservation"],
    ["observe",'for hold in census["6"]:',"all private Hold Storage references included"],
    ["observe",'d[38] in (0, 1) and d[52] == 0',"complete descriptor liveness and restored audit markers"],
    ["observe",'content(captured) == content(baselines[role])',"unchanged values/layout after independently proving full references"],
    ["observe",'all(d[index] == 0 for index in (20, 32, 60, 67, 68, 69, 70, 71))',"visited legacy work/cache fields must be exactly zero"],
    ["observe",'hold["original_generation_still_live"] is False',"visited original work Hold generation retired"],
    ["observe",'all(ref["kind"] == 1 for ref in referrers)',"adopted work Storage only lives through complete Tensor owners"],
    ["observe",'saved["storage_token"] not in conservation["Storage_referrers"]',"retired work Storage has no remaining live referrer"],
    ["observe",'gd[29] + 8 <= sw[3]',"normal b gradient may be an8-byte logical slice of24 physical bytes"],
    ["observe",'gd[50] == gd[26] == 1',"full active private gradient binding count"],
    ["observe",'gc["physical_hex"] == gs["complete_bytes_hex"]',"all actual shared physical gradient bytes retained"],
    ["observe",'expected = [3, int(tensors["a"]["node"]), 1, int(tensors["b"]["node"]), 1, int(tensors["a"]["node"]), 1]',"all seven parent table words preserve repeated a edge"],
    ["observe",'hold["original_generation_still_live"] is False and current_storage["original_generation_still_live"] is False',"both parent table generations retired on normal release"],
    ["observe",'d[26] == d[50] == 0',"held gradients survive only by public refs after clear"],
    ["observe",'empty = memory.empty()', "original whole empty-Owner predicate"],
    ["observe",'q(0) == 0 and identity(raw) == before',"read-only observer leaves all Owner bytes and error unchanged"]
  ];
  for(const [name,needle,label] of boundaryRules){text("boundary.py",name,needle,label);interfaceEvidence.push({file:"boundary.py",name,identity:identity(raw("boundary.py",name)),required_source:needle,meaning:label});}
  const posConserve=raw("boundary.py","observe").indexOf('for token, refs in conservation["Storage_referrers"].items():');
  const posMasked=raw("boundary.py","observe").indexOf('content(captured) == content(baselines[role])');
  need(posConserve>=0&&posMasked>posConserve,"independent all-row conservation precedes content comparison reference markers");
  text("boundary.py","content",'storage[5] = version[3] = "INDEPENDENT_ALL_LIVE_ROW_REFERENCE_CENSUS"',"only two independently verified reference fields represented by census marker");
  const sourceContract=json("source-contract.json");
  need(Object.keys(sourceContract.original49_complete_functions).length===49,"all49 complete source contracts supplied");
  const all49=[];
  for(const [name,r] of Object.entries(sourceContract.original49_complete_functions)){pin(r.body,r.identity,"complete fixed contract body:"+name);all49.push({name,identity:r.identity,source_unit:r.source_unit,source_offset:r.source_offset});}
  eq(sourceContract.source,contract.source,"all source facts declare the same exact whole3434");
  eq(sourceContract.source_observer_input,contract.source_model_evidence.execution_input,"source facts bind original admitted observer input");
  const limits={
    Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,
    original_large_Owner_report_redecoded:false,whole_HIA_aggregate_reloaded:false,
    runtime_qualified:false,source_model_success_transferred:false,
    workflow_file_in_this27_file_roster:false,
    future_required:["CPython source gate including complete99 encoder on original wire module","actual existing3434 image processes and complete EOF","actual pinned Torch32 observations and original14-field comparison","entire actual pure replay/Owner custody and final qualifier"]
  };
  return {
    schema:"heptatorch.catstack99.native.independent-source-peer.v1",
    status:"PASS_CORRECTED27_SOURCE_INTERFACES_AND_COMPLETE_DERIVATIONS_ONLY",
    qualification:"HOLD_RUNTIME_NOT_EXECUTED",
    reviewed_roster:identity(input.roster_raw),preserved_failed_roster:identity(input.previous_roster_raw),
    complete_source_input:identity(input.complete_source_model_input_raw),
    complete_production:pins,complete_independent_donor_pins:inherited,
    complete13_whole_derivations:inverseReports,complete_unchanged_protected_definitions:protectedBodies,
    complete_unchanged_nested_definitions:allProtected,
    confirmed_three_prepublication_template_failures_and_exact_corrections:correctionFacts,
    unchanged22_files:unchanged.map(r=>({path:r.path,bytes:r.bytes,sha256:r.sha256})),
    complete99_original_source_wire_crosscheck:completeWire,
    original_source_public99_internal_attempts100:{public:99,source_internal_attempts:sourceAttempts,native_requests_injected:0},
    original_normal_fixture_math:math,complete_source_interface_obligations:interfaceEvidence,
    all49_fixed_HIA_source_contracts:all49,all49_against_whole_HIA_at_this_peer:false,
    original_frozen_source_model_observer:identity(source.complete_boundary_reader),
    actual_python_port_runtime_qualification:false,
    remaining_documentation_legacy_labels:{"cold_binding.py":"Some unchanged diagnostic text says3424; exact admitted whole pin, 3434 function count, current source bridge and actual image bytes are3434. No former execution qualification is transferred."},
    checks,checks_count:checks.length,...limits
  };
}