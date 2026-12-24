async function replayNativeContextCandidate(H, IO, G, seed) {
  let checks=0;
  const groups=[], details={}, caches=new Map(), reads=new Map();
  function need(value, message) { checks++; if(value!==true) throw Error("HOSTED_NATIVE_CONTEXT_REPLAY: "+message); }
  function eq(a,b) {
    if(a===b) return true;
    if(a===null||b===null||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b)) return false;
    if(Array.isArray(a)) return a.length===b.length&&a.every((v,i)=>eq(v,b[i]));
    const ak=Object.keys(a),bk=Object.keys(b);
    return ak.length===bk.length&&ak.every(k=>Object.prototype.hasOwnProperty.call(b,k)&&eq(a[k],b[k]));
  }
  const clone=v=>JSON.parse(JSON.stringify(v));
  const encoded=v=>JSON.stringify(v,null,2)+"\n";
  const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const pin=p=>({path:p.path,...id(p)});
  function exactIdentity(raw,p,label) { need(eq(H.identity(raw),id(p)),label+" complete three identities"); }
  async function whole(p) {
    need(p&&typeof p.path==="string"&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"fixed whole pin");
    const key=p.blob_sha+":"+p.bytes+":"+p.sha256;
    if(!caches.has(key)) { reads.set(key,pin(p)); caches.set(key,(async()=>{const raw=await IO.read(p);need(typeof raw==="string","complete UTF-8 text");exactIdentity(raw,p,p.path);return raw;})()); }
    return await caches.get(key);
  }
  async function batch(pins) {
    for(let i=0;i<pins.length;i+=6) {
      const out=await Promise.allSettled(pins.slice(i,i+6).map(whole));
      for(const r of out) if(r.status!=="fulfilled") throw r.reason;
    }
  }
  async function obj(p){return JSON.parse(await whole(p));}
  function mark(name,start,summary){groups.push({name,checks:checks-start,summary});}
  const regions=function regions(raw){const out={},m=[...raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)\b/gm)];for(let i=0;i<m.length;i++)out[m[i][1]]=raw.slice(m[i].index,i+1<m.length?m[i+1].index:raw.length);return out};
  const applyJSON=function apply(value,op,inverse=false){let q=value;for(const k of op.path.slice(0,-1))q=q[k];const key=op.path.at(-1);if(op.operation==="replace"){if(JSON.stringify(q[key])!==JSON.stringify(inverse?op.after:op.before))throw Error("replace old");q[key]=JSON.parse(JSON.stringify(inverse?op.before:op.after));}else if(op.operation==="add"){if(inverse){if(JSON.stringify(q[key])!==JSON.stringify(op.after))throw Error("add old");delete q[key];}else{if(key in q)throw Error("add exists");q[key]=JSON.parse(JSON.stringify(op.after));}}else if(op.operation==="append"){if(inverse){if(q[key].length!==op.before_length+op.values.length||JSON.stringify(q[key].slice(op.before_length))!==JSON.stringify(op.values))throw Error("append suffix");q[key]=q[key].slice(0,op.before_length);}else{if(q[key].length!==op.before_length)throw Error("append length");q[key].push(...JSON.parse(JSON.stringify(op.values)));}}else throw Error("unknown");};
  const heredocs=function exactWorkflowHeredocs(raw,H){const lines=raw.match(/[^\n]*\n|[^\n]+$/g)||[];let i=0,hs=[];const pattern=/<<(-?)\s*(['"]?)([A-Za-z_][A-Za-z0-9_]*)\2/g;while(i<lines.length){let header=lines[i];pattern.lastIndex=0;const ms=[...header.matchAll(pattern)];if(!ms.length){i++;continue}if(ms.length!==1||!header.startsWith("          "))throw Error("heredoc header at "+(i+1));const m=ms[0],start=i+1,delim=m[3],strip=m[1]==="-",isPy=/python/i.test(header.slice(10))||delim.startsWith("PY");i++;let body=[];while(i<lines.length){if(!lines[i].startsWith("          "))throw Error("heredoc indentation "+(i+1)+" from "+start);const ln=strip?lines[i].slice(10).replace(/^\t+/,""):lines[i].slice(10);if(ln.replace(/\n$/,"")===delim)break;body.push(ln);i++}if(i>=lines.length)throw Error("unclosed heredoc "+start);hs.push({start,end:i+1,header:header.trim(),delimiter:delim,python:isPy,body:body.join(""),identity:H.identity(body.join(""))});i++}return hs};
  function literalReplay(raw,edits,inverse,label) {
    let value=raw;
    for(const e of (inverse?[...edits].reverse():edits)) {
      const from=inverse?e.new:e.old,to=inverse?e.old:e.new;
      need(typeof from==="string"&&from.length>0&&typeof to==="string"&&Number.isSafeInteger(e.count)&&e.count>0,label+" complete literal");
      need(value.split(from).length-1===e.count,label+" exact complete literal occurrence");
      value=value.split(from).join(to);
    }
    return value;
  }
  async function codeRoute(r,label) {
    const before=await whole(r.before),after=await whole(r.after);
    need(literalReplay(before,r.edits,false,label)===after,label+" full forward bytes");
    need(literalReplay(after,r.edits,true,label)===before,label+" full inverse bytes");
    return {label,before:r.before,after:r.after,literal_groups:r.edits.length};
  }
  function registered(reg,p,label){need(eq(reg.get(p.path),p),label+" "+p.path);}
  function registry(o,count,py,label,field="files") {
    const list=o[field]; need(Array.isArray(list)&&list.length===count,label+" complete row count");
    const result=new Map();
    for(const p of list){need(!result.has(p.path),label+" unique "+p.path);need(Number.isSafeInteger(p.bytes)&&p.bytes>=0,label+" exact byte count");result.set(p.path,p);}
    need(list.filter(p=>p.path.endsWith(".py")).length===py,label+" Python body count");
    return result;
  }
  const byRole=Object.fromEntries(seed.operational.map(r=>[r.role,r.pin]));
  let start=checks;
  need(seed.operational.length===53&&Object.keys(byRole).length===53,"53 unique execution roles");
  await batch(seed.operational.map(r=>r.pin));
  need(seed.operational.reduce((n,r)=>n+r.pin.bytes,0)===8483850,"complete operational byte total");
  const READY=await obj(seed.ready);
  need(READY.publication.operational_payloads===53&&READY.publication.files.length===59,"complete READY publication count");
  for(const r of seed.operational){const p=READY.publication.files.find(p=>p.role===r.role);need(!!p&&p.before===null&&eq(p.after,r.pin),"READY exact execution pin "+r.role);}
  const proofs={}; for(const [k,p] of Object.entries(seed.proofs))proofs[k]=await obj(p);
  mark("whole-publication",start,{operational:53,operational_bytes:8483850,publication:59});
  start=checks;
  const code=proofs.CodeDerivations,component=await obj(byRole.component);
  need(code.routes.length===11&&code.routes.reduce((n,r)=>n+r.edits.length,0)===67,"11 current complete code routes and67 groups");
  details.code_routes=[];for(const r of code.routes)details.code_routes.push(await codeRoute(r,r.role));
  for(const r of code.complete_unchanged_regions){
    const route=code.routes.find(x=>x.role===r.role),before=regions(await whole(route.before)),after=regions(await whole(route.after));
    need(Object.keys(before).length===r.complete_parent_regions,"complete original top-level regions "+r.role);
    for(const d of r.complete_unchanged_regions){need(before[d.name]===after[d.name],"whole protected definition "+r.role+"."+d.name);exactIdentity(after[d.name],d.identity,"whole protected region "+d.name);}
    need(eq(Object.keys(before).filter(k=>before[k]!==after[k]),r.changed_regions),"full changed-region census "+r.role);
    need(eq(Object.keys(after).filter(k=>!(k in before)),r.added_regions),"full added-region census "+r.role);
  }
  need(component.complete_code_routes.length===4&&component.complete_code_routes.reduce((n,r)=>n+r.edits.length,0)===101,"four complete original component routes101 groups");
  details.component_routes=[];for(let i=0;i<4;i++)details.component_routes.push(await codeRoute(component.complete_code_routes[i],"component"+i));
  const driverRoute=await obj(byRole.finite_driver_derivation);
  details.original_finite_driver_route=await codeRoute(driverRoute,"original-f58-finite-driver");
  need(driverRoute.edits.length===11,"whole original driver11 groups");
  mark("complete-code-and-protected-bodies",start,{current_routes:11,current_groups:67,original_component_routes:4,original_component_groups:101,original_driver_groups:11});
  start=checks;
  const jr=[...proofs["complete-json-derivations"].routes,...proofs["complete-wrapper-json-derivation"].routes];
  need(jr.length===9&&jr.reduce((n,r)=>n+r.operations.length,0)===470,"nine complete JSON routes470 operations");
  details.JSON_routes=[];
  for(const r of jr){
    const before=await whole(r.before),after=await whole(r.after),a=JSON.parse(before),b=JSON.parse(after);
    need(encoded(a)===before&&encoded(b)===after,"lossless complete JSON parse "+r.role);
    const f=clone(a);for(const op of r.operations){applyJSON(f,op,false);checks++;}
    need(encoded(f)===after,"complete JSON forward "+r.role);
    const inv=clone(b);for(const op of [...r.operations].reverse()){applyJSON(inv,op,true);checks++;}
    need(encoded(inv)===before,"complete JSON inverse "+r.role);
    details.JSON_routes.push({role:r.role,before:r.before,after:r.after,operations:r.operations.length});
  }
  const orchestration=proofs.OrchestrationDerivations;
  need(orchestration.routes.length===4&&orchestration.routes.reduce((n,r)=>n+r.edits.length,0)===24,"four full orchestration routes24 groups");
  details.orchestration_routes=[];for(const r of orchestration.routes)details.orchestration_routes.push(await codeRoute(r,r.role));
  const ar=orchestration.routes.find(r=>r.after.blob_sha===byRole.integrated_archive.blob_sha);
  const oldar=regions(await whole(ar.before)),newar=regions(await whole(ar.after));
  need(orchestration.unchanged_original_archive_functions.length===6,"six original archive functions");
  for(const f of orchestration.unchanged_original_archive_functions){need(oldar[f.name]===newar[f.name],"full original archive function "+f.name);exactIdentity(newar[f.name],f.identity,f.name);}
  mark("complete-JSON-and-orchestration",start,{JSON_routes:9,JSON_operations:470,orchestration_routes:4,orchestration_groups:24,whole_archive_helpers:6});
  start=checks;
  const S=await obj(byRole.fixture),W=await obj(byRole.wrapper_input),FI=await obj(byRole.finite_source_input),
        E=await obj(byRole.native_execution_input),R=await obj(byRole.native_workflow_input);
  const sreg=registry(S,998,384,"canonical"),wreg=registry(W,1064,393,"canonical-wrapper"),
        fireg=registry(FI,1059,390,"finite-SOURCE"),rreg=registry(R,1492,515,"native-input");
  need(S.complete_fixed_file_count===998&&S.complete_fixed_Python_file_count===384,"canonical declarations");
  need(W.complete_wrapper_input_count===1064&&W.complete_wrapper_Python_count===393,"wrapper declarations");
  need(FI.complete_file_count===1059&&FI.complete_python_count===390&&FI.control_count===91&&FI.control_names.length===91,"finite91 declarations");
  need(FI.full_file_bytes===FI.files.reduce((n,p)=>n+p.bytes,0),"finite complete bytes");
  need(R.file_count===1492&&R.full_python_programs===515&&R.complete_declared_bytes===R.files.reduce((n,p)=>n+p.bytes,0),"native-input byte declarations");
  for(const p of S.files)registered(wreg,p,"whole canonical prefix in wrapper");
  need(eq(W.files.slice(0,998),S.files),"whole ordered canonical wrapper prefix");
  need(eq(R.files.slice(0,1064),W.files),"whole ordered wrapper native-input prefix");
  for(const p of FI.files)registered(rreg,p,"complete finite source in native-input");
  for(const p of seed.operational.map(r=>r.pin).filter(p=>p.path!==byRole.native_workflow_input.path&&p.path!==byRole.workflow.path))
    registered(rreg,p,"all current execution payloads except self/workflow");
  const beforeS=await obj(jr.find(r=>r.role==="fixture").before);

  need(beforeS.files.length===967&&eq(S.files.slice(0,967),beforeS.files),"all967 original current canonical rows preserved in order");
  const beforeFI=await obj(jr.find(r=>r.role==="finite_source_input").before);
  need(beforeFI.files.length===996&&eq(FI.files.slice(0,996),beforeFI.files),"all996 original finite SOURCE rows preserved in order");
  need(beforeFI.control_names.length===81&&eq(FI.control_names.slice(0,81),beforeFI.control_names),"all81 original current controls preserved in order");
  need(eq(E.numeric_source_input,byRole.finite_source_input)&&eq(E.canonical_fixture,byRole.fixture)&&eq(E.canonical_wrapper_input,byRole.wrapper_input),"execution current full source bindings");
  need(eq(R.native_execution_input,byRole.native_execution_input)&&eq(R.finite_source_input,byRole.finite_source_input)&&eq(R.canonical_wrapper_input,byRole.wrapper_input),"runner complete current bindings");
  need(eq(Object.keys(E.numeric_fixtures),seed.family_order)&&eq(R.keys,seed.family_order),"exact any-four then all-four insertion order");
  need(R.family_parallelism===2&&R.family_SOURCE_seconds===600&&R.collector_outer_seconds===2040&&R.kill_after_seconds===30,"exact outer process budgets");
  need(E.default_native_admission===null&&E.same_job_SOURCE_required===true&&E.old_image_qualification_transferred===false&&E.numerical_qualification===false&&E.full_PyTorch_qualification===false,"execution does not transfer qualification");
  mark("whole-current-registries",start,{canonical_files:998,canonical_python:384,finite_SOURCE_files:1059,finite_SOURCE_python:390,wrapper_files:1064,wrapper_python:393,native_input_files:1492,native_input_python:515,whole_body_compilation:"PENDING_ACTUAL_CPYTHON"});
  start=checks;
  const vraw=await whole(byRole.verifier);
  function constant(name){const m=vraw.match(new RegExp("^"+name+" = json\\.loads\\(r'''([\\s\\S]*?)'''\\)","m"));need(!!m,"entire verifier JSON constant "+name);return JSON.parse(m[1]);}
  const F=constant("FIXED"),N=constant("NATIVE_FIXED"), common=await obj(F.common_fixture),
        construction=await obj(F.common_construction), current=await obj(N.fixture), pipeline=await obj(F.common_source_input);
  need(eq(N.fixture,seed.common_fixture)&&eq(N.fixture,S.common_build_fixture)&&eq(N.fixture,S.build_fixture),"exact current common build fixture");
  need(eq(current.programs,N.programs)&&Object.keys(current.programs).length===6,"complete six-role current common program table");
  need(eq(S.native_build_programs,N.programs)&&eq(component.native_build_programs,N.programs),"all three strict complete six-role program tables");
  need(eq(S.current_native_activation,N.activation_guard)&&eq(component.current_native_activation,N.activation_guard),"current activation identities");
  need(eq(S.common_source_fixture,F.common_fixture)&&eq(S.source_construction,F.common_construction),"canonical reviewed SOURCE ancestor roles");
  const reqNames=["common_READY","common_root_review","common_fixture","common_construction","common_source_input","common_source_program","logical_fixture","logical_verifier","logical_runtime","logical_qualifier","logical_profile","logical_component","logical_frontend","tracked_owner","tracked_component","complete_units","finite_READY","runtime_base","historical123_manifest"];
  const required=[...reqNames.map(k=>F[k]),...Object.values(F.common_programs),...["fixture","source_guard","admission_input","activation_guard"].map(k=>N[k]),...Object.values(N.programs),...F.common_operational_repair_pins,...F.finite_text_inputs.map(x=>x.pin),...Object.values(S.programs)];
  for(const p of required)registered(sreg,p,"complete original verifier required input");
  need(eq(common.programs,Object.fromEntries(["prepare","build","gate"].map(k=>[k,F.common_programs[k]])))&&common.actual_current_native_suite_binding===null&&common.actual_native_admission===null&&common.native_execution_enabled===false,"reviewed common SOURCE exact three original programs remain held");
  need(construction.main.external_calls===F.native_counts.main_relocations&&construction.main.all_calls===F.native_counts.all_calls&&construction.probe.external_calls===F.native_counts.probe_relocations,"complete common source call predictions");
  need(eq(current.dependencies.current_build_source_gate,N.source_guard)&&eq(current.current_build_activation.input,N.admission_input),"current complete guard and input");
  const A=current.current_build_activation;
  need(A.fresh_same_job_SOURCE_required===true&&A.only_baseline_three_field_activation_permitted===true&&A.Runtime_admission_enabled===false&&A.numerical_qualification_enabled===false,"current common build-only scope");
  need(current.native_execution_enabled===true&&current.source_only===false&&current.numerical_bundle===null&&current.actual_tracked_common_build===null&&current.actual_native_admission===null&&current.actual_current_native_suite_binding===null,"unexecuted actual common evidence remains absent");
  for(const key of ["base_source","base_native","source_construction","union_source_inputs","candidate_component","complete_unit_inputs","owner_component","owner_source_input","complete_owner_probe_file","runtime_base","source_spec","public_contract","native_tools"])need(eq(current[key],common[key]),"unchanged complete original common role "+key);
  for(const p of current.files)registered(sreg,p,"all885 current common inputs");
  need(current.files.length===885,"current common complete registry count");
  need(pipeline.schema==="heptatorch.public-logical-reductions.tracked-common.pipeline-source-input.v1"&&eq(pipeline.program,F.common_source_program)&&eq(pipeline.fixed.fixture,F.common_fixture),"full reviewed pipeline input");
  need(pipeline.scope.complete_code_fixture_literal_routes===63&&pipeline.scope.complete_code_fixture_routes===9&&pipeline.scope.current_native_entrypoints_HELD===true&&pipeline.files.length===767&&pipeline.complete_fixed_file_count===767&&pipeline.complete_fixed_Python_file_count===300,"current descriptor repair exact scope");
  for(const p of pipeline.files)registered(sreg,p,"all767 reviewed pipeline inputs");
  const componentRelations={runtime:S.programs.runtime_candidate,qualifier:S.programs.qualifier,common_fixture:N.fixture,reviewed_common_source_fixture:F.common_fixture,native_build_programs:N.programs,current_native_activation:N.activation_guard,original_logical_source_component:F.logical_component,native_counts:F.native_counts,finite_counts:F.finite_counts,whole_public_refusal_owner_scope:F.refusal_scope};
  for(const [k,v] of Object.entries(componentRelations))need(eq(component[k],v),"complete verifier component relation "+k);
  need(component.full_parent_routes===true&&component.current_native_admission===null&&S.admitted_composition===null&&S.native_execution_enabled===false,"component and canonical stay held until actual guarded activation");
  const acceptPrograms=t=>eq(t,current.programs)&&eq(t,N.programs)&&eq(t,S.native_build_programs)&&eq(t,component.native_build_programs);
  let modelCases=0;need(acceptPrograms(clone(N.programs)),"exact six-table positive hosted relation");modelCases++;
  need(!acceptPrograms(Object.fromEntries(["prepare","build","gate"].map(k=>[k,N.programs[k]]))),"original missing-three whole-table refusal");modelCases++;
  for(const k of Object.keys(N.programs)){let bad=clone(N.programs);delete bad[k];need(!acceptPrograms(bad),"missing whole program role refused "+k);modelCases++;bad=clone(N.programs);bad[k].sha256="0".repeat(64);need(!acceptPrograms(bad),"wrong whole role pin refused "+k);modelCases++;}
  details.complete_program_table_model={cases:modelCases,positive:1,refusals:13,actual_Python:false,scope:"Complete JSON relation model; does not claim executing verifier or native admission."};
  const FReady=await obj(F.finite_READY);
  need(FReady.payloads.length===57,"all57 original finite payloads");
  for(const r of FReady.payloads)registered(sreg,r.after,"original finite payload registry");
  const binaries=FReady.payloads.map(r=>r.after).filter(p=>p.path.endsWith(".bin"));
  need(binaries.length===23&&binaries.reduce((n,p)=>n+p.bytes,0)===131192&&eq(binaries.filter(p=>p.bytes===0),[F.finite_empty_original]),"23 binary pins and exact unique empty pin");
  mark("actual-complete-JSON-consumer-relations",start,{current_common_program_roles:6,current_common_files:885,reviewed_pipeline_files:767,whole_program_table_hosted_model_cases:modelCases,original_binary_pins:23,original_binary_bytes:131192,binary_whole_reads:"REQUIRED_IN_ACTUAL_CPYTHON; NOT_CLAIMED_BY_THIS_TEXT_REPLAY"});
  start=checks;
  const numericSummary=[],totals={paired:0,reference:0,cold:0,native:0,torch:0};
  for(const key of seed.family_order){
    const currentPin=byRole["numeric_fixture:"+key],route=await obj(byRole["numeric_fixture_derivation:"+key]),
          nraw=await whole(currentPin),Nf=JSON.parse(nraw),before=await whole(route.before),original=JSON.parse(before);
    need(eq(route.after,currentPin)&&route.retained_original_files===692&&route.appended_files.length===332&&original.files.length===692,"whole original numeric route scope "+key);
    need(eq(Object.keys(original),route.before_key_order)&&eq(Object.keys(Nf),route.after_key_order),"numeric complete key order "+key);
    const forward=clone(original);
    for(const c of route.changes){need(Object.prototype.hasOwnProperty.call(forward,c.field)===c.before_present&&(!c.before_present||eq(forward[c.field],c.before)),"numeric full before field "+key+"/"+c.field);if(c.after_present)forward[c.field]=clone(c.after);else delete forward[c.field];}
    forward.files.push(...clone(route.appended_files));
    const orderedAfter=Object.fromEntries(route.after_key_order.map(k=>[k,forward[k]]));
    need(encoded(orderedAfter)===nraw,"numeric full original forward bytes "+key);
    const inverse=clone(Nf);
    need(eq(inverse.files.slice(692),route.appended_files),"numeric complete suffix "+key);
    inverse.files=inverse.files.slice(0,692);
    for(const c of [...route.changes].reverse()){need(Object.prototype.hasOwnProperty.call(inverse,c.field)===c.after_present&&(!c.after_present||eq(inverse[c.field],c.after)),"numeric full after field "+key+"/"+c.field);if(c.before_present)inverse[c.field]=clone(c.before);else delete inverse[c.field];}
    need(encoded(Object.fromEntries(route.before_key_order.map(k=>[k,inverse[k]])))===before,"numeric full original inverse bytes "+key);
    const nreg=registry(Nf,1024,390,"numeric "+key);
    need(Nf.complete_file_count===1024&&Nf.complete_python_count===390,"numeric counts "+key);
    need(eq(Nf.composition,E.composition)&&eq(Nf.composition,FI.expected_current_composition),"complete current composition "+key);
    need(eq(Nf.public_source_fixture,byRole.fixture)&&eq(Nf.native_build_programs,N.programs),"numeric canonical fixture and full6table "+key);
    for(const k of seed.consumer_fields)need(eq(Nf[k],S[k]),"original20 full consumer field "+key+"/"+k);
    for(const k of seed.consumer_programs)need(eq(Nf.programs[k],S.programs[k]),"original7 full program role "+key+"/"+k);
    need(eq(E.numeric_fixtures[key],currentPin)&&eq(FI.numeric_fixtures[key],currentPin),"execution and SOURCE exact numeric pin "+key);
    for(const p of Nf.files)registered(rreg,p,"all complete numeric inputs in run registry "+key);
    registered(nreg,byRole.fixture,"numeric canonical fixture registered "+key);
    const planPin=byRole["finite_plan:"+key],planRaw=await whole(planPin),plan=JSON.parse(planRaw);
    need(eq(Nf.plan,planPin)&&eq(FI.plans[key],planPin),"whole numeric plan bindings "+key);
    const originalPlan=F.finite_text_inputs.find(r=>r.role==="plan:"+key).pin;
    need(planRaw===await whole(originalPlan),"complete original finite plan unchanged "+key);
    need(plan.child_timeout_seconds===600&&Nf.child_timeout_seconds===600&&plan.native_children===2&&Nf.native_children===2&&plan.reference_children===1&&Nf.reference_children===1,"original numeric child budgets "+key);
    need(plan.whole_public_refusal_owner_equality_required===true&&plan.tracked_refusal_rows_may_not_be_omitted===true&&plan.activation_profile===null,"original whole Owner/refusal plan held "+key);
    need(plan.paired_case_count===Nf.paired_cases_per_child&&plan.native_reference_comparisons===Nf.native_reference_comparisons&&plan.native_cold_consistency_checks===Nf.native_cold_consistency_checks,"original whole comparison counts "+key);
    totals.paired+=plan.paired_case_count;totals.reference+=plan.native_reference_comparisons;totals.cold+=plan.native_cold_consistency_checks;totals.native+=plan.native_children;totals.torch+=plan.reference_children;
    numericSummary.push({key,original:route.before,current:currentPin,full_field_changes:route.changes.length,original_file_prefix:692,current_files:1024,plan:planPin,paired:plan.paired_case_count,reference:plan.native_reference_comparisons,cold:plan.native_cold_consistency_checks});
  }
  need(eq(totals,{paired:840,reference:1680,cold:840,native:16,torch:8}),"complete eight-family planned numerical populations");
  details.numeric_routes=numericSummary;
  mark("eight-original-finite-plans-and-full-consumers",start,{families:8,totals,actual_numeric_execution:false});

  start=checks;
  const wd=proofs.WorkflowDerivations,workflowRaw=await whole(byRole.workflow),
        nativeRaw=await whole(seed.native130_workflow),commonContract=await obj(seed.common_workflow_contract),
        sourceRaw=await whole(seed.canonical_SOURCE_ancestor);
  function shellSteps(raw) {
    const matches=[...raw.matchAll(/^      - name:/gm)],out=[];
    for(let i=0;i<matches.length;i++){let s=raw.slice(matches[i].index,i+1<matches.length?matches[i+1].index:raw.length);const boundary=s.search(/^  [A-Za-z_]\w*:\n/m);if(boundary>=0)s=s.slice(0,boundary);out.push(s);}
    return out;
  }
  const nativeSteps=shellSteps(nativeRaw),sourceSteps=shellSteps(sourceRaw);
  need(nativeSteps.length===72&&sourceSteps.length===7&&wd.steps.length===87,"complete workflow original and successor step counts");
  exactIdentity(wd.header.complete_before,wd.header.before,"whole workflow original header");
  exactIdentity(wd.header.complete_after,wd.header.after,"whole workflow final header");
  need(nativeRaw.startsWith(wd.header.complete_before),"original workflow header exact whole prefix");
  const finalSteps=[],keys=[],commonCensus=[];
  for(const s of wd.steps) {
    let original=null;
    if(s.source){
      if(s.source.source==="native130")original=nativeSteps[s.source.ordinal-1];
      else if(s.source.source==="common-final-contract")original=commonContract.complete_original_common_steps[s.source.ordinal-1].complete_before;
      else if(s.source.source==="Z-SOURCE-workflow")original=sourceSteps[s.source.ordinal-1];
      else throw Error("unknown complete workflow source");
      exactIdentity(original,s.source.identity,"full original step source "+s.key);
      exactIdentity(original,s.before_identity,"full original step "+s.key);
    }
    let after;
    if(s.derivation.operation==="copy-complete-original-step"){need(original!==null,"copy has original step");after=original;}
    else if(s.derivation.operation==="replace-complete-step"){need(original===s.derivation.complete_before,"entire source step before "+s.key);after=s.derivation.complete_after;}
    else{need(s.derivation.operation==="insert-complete-independent-step"&&original===null,"explicit independent insertion "+s.key);after=s.derivation.complete_after;}
    exactIdentity(after,s.after_identity,"whole current workflow step "+s.key);
    finalSteps.push(after);keys.push(s.key);
    if(/^C[0-9]+$/.test(s.key))commonCensus.push({key:s.key,entire_step_unchanged:original===after,before:s.before_identity,after:s.after_identity});
  }
  need(wd.header.complete_after+finalSteps.join("")===workflowRaw,"complete workflow forward reconstruction");
  need(new Set(keys).size===87&&commonCensus.length===24&&commonCensus.filter(x=>x.entire_step_unchanged).length===12,"all24 common steps,12 whole unchanged");
  const hs=heredocs(workflowRaw,H),py=hs.filter(x=>x.python);
  need(hs.length===59&&py.length===26,"complete exact original heredoc scanner59/26");
  need(eq(hs.map(({body,...row})=>row),wd.heredoc_census),"complete stored heredoc census");
  let previous=-1;for(const p of commonContract.required_original_Python_heredocs){const found=py.map((h,i)=>({h,i})).filter(x=>eq(x.h.identity,p));need(found.length===1&&found[0].i>previous,"original complete common Python body once in order");previous=found[0].i;}
  const getStep=k=>finalSteps[keys.indexOf(k)];
  function before(a,b){need(keys.indexOf(a)>=0&&keys.indexOf(a)<keys.indexOf(b),"actual workflow dependency "+a+" before "+b);}
  for(const [a,b] of [["C7","C9"],["C9","C10"],["C10","bridge31"],["bridge31","C8"],["C8","C11"],["C11","canonical-source-0"],["canonical-source-0","canonical-source-1"],["canonical-source-1","canonical-source-2"],["canonical-source-2","canonical-source-3"],["canonical-source-3","outer13"],["outer13","C12"],["C12","C13"],["C13","C14"],["C14","C15"],["C15","C19"],["C19","eight-families"],["F64","eight-families"],["eight-families","complete-native-emission"],["complete-native-emission","C21"],["C21","C24"]])before(a,b);
  need(workflowRaw.startsWith("name: "+R.workflow_name+"\n")&&R.job==="native"&&commonContract.workflow_name===R.workflow_name&&commonContract.job===R.job,"fixed actual workflow display name and job");
  const jobEnv=wd.header.complete_after.split("\n    env:\n").at(-1).split("\n    steps:\n")[0];
  need(!jobEnv.includes("runner.temp"),"job env has no unsupported runner context");
  for(const k of ["F62","F63","F64"])need(getStep(k).includes(".canonical-source/"),"actual dtype program executes from canonical root "+k);
  need(getStep("F41").includes(".canonical-source")&&getStep("F41").includes("prepare_reference_roots.py"),"real third canonical reference-root preparation");
  for(const k of ["F35","F36"])need(getStep(k).includes('UNION_SCOPE="$F64_SOURCE_SCOPE"'),"complete original F64 source scope local binding "+k);
  const roots=wd.archive_complete_fallback_roster;
  need(roots.length===19,"all19 complete fallback roots");
  const expectedPaths=roots.map(r=>'"'+(r.label==="workspace"?"$GITHUB_WORKSPACE/":"$RUNNER_TEMP/")+r.path.replace("{run_attempt}","$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT")+'"');
  {const s=getStep("C21"),first=s.indexOf("printf '%s\\n' "+expectedPaths[0]),last=s.indexOf('>"$status/complete-fallback-paths.txt"',first);need(first>=0&&last>first,"explicit full original fallback roster C21");const actual=s.slice(first,last).match(/"\$(?:GITHUB_WORKSPACE|RUNNER_TEMP)\/[^"]*"/g);need(eq(actual,expectedPaths),"complete shell fallback roster exact and ordered");}
  const expr=name=>"$"+"{{ "+name+" }}";
  const expectedSetup=roots.map(r=>expr(r.label==="workspace"?"github.workspace":"runner.temp")+"/"+r.path.replace("{run_attempt}",expr("github.run_id")+"-"+expr("github.run_attempt")));
  expectedSetup.push(expr("runner.temp")+"/hia-logical-tracked-common-build-archive-status-"+expr("github.run_id")+"-"+expr("github.run_attempt")+"/");
  const setupRaw=getStep("C24").split("\n          path: |\n")[1].split("\n          if-no-files-found:")[0];
  need(eq(setupRaw.split("\n").filter(x=>x.trim()).map(x=>x.trim()),expectedSetup),"complete setup failure fallback has identical19 roots plus status");
  need(getStep("C23").includes("path: "+expr("steps.common_archive.outputs.fallback_paths")),"normal raw fallback consumes whole computed original manifest");
  need(eq(roots,READY.outputs.complete_scope_and_fallback_roots),"READY full fallback roster");
  let blocks=0,maxRun=0,maxName=null;
  for(const s of shellSteps(workflowRaw)) {
    const m=/^        run: \|\n/m.exec(s);if(!m)continue;
    const ls=s.slice(m.index+m[0].length).match(/[^\n]*\n|[^\n]+$/g)||[];let body="";
    for(const l of ls){if(l.trim()!==""&&!l.startsWith("          "))break;body+=l.startsWith("          ")?l.slice(10):l;}
    blocks++;need(body.length<=21000,"GitHub run character limit "+s.split("\n")[0]);if(body.length>maxRun){maxRun=body.length;maxName=s.split("\n")[0].trim();}
  }
  need(blocks===80,"all80 complete workflow run blocks");
  details.workflow={pin:byRole.workflow,native_steps:87,transport_steps:3,common_steps:commonCensus,heredocs:hs.map(({body,...row})=>row),run_blocks:blocks,largest_run_characters:maxRun,largest_run_name:maxName,complete_raw_fallback_roots:roots};
  mark("whole-workflow-origins-order-and-heredocs",start,{native_steps:87,original_transport_steps:3,common_steps:24,common_whole_unchanged:12,heredocs:59,Python_heredocs:26,run_blocks:blocks,largest_run_characters:maxRun});

  start=checks;
  const PC=proofs.PathClosure, expectedClosure=[...R.files,byRole.native_workflow_input,byRole.workflow],expectedMap=new Map(expectedClosure.map(p=>[p.path,p]));
  need(PC.checked_paths===1494&&PC.records.length===1494&&expectedMap.size===1494,"exact1494 checkout closure");
  need(eq(PC.whole_current_registry,byRole.native_workflow_input)&&eq(PC.source_roots,[".frontend",".native-active",".canonical-source"]),"same run input and three checkout roots");
  need(PC.records.filter(r=>r.classification==="new_whole_payload").length===53&&PC.records.filter(r=>r.classification==="existing_same_blob").length===1441,"53 new and1441 existing");
  const declaredNew=new Map(seed.operational.map(r=>[r.pin.path,r.pin]));
  for(const r of PC.records){
    need(eq(r.pin,expectedMap.get(r.pin.path)),"whole path closure exact declaration "+r.pin.path);
    if(r.classification==="new_whole_payload"){need(r.before===null&&eq(declaredNew.get(r.pin.path),r.pin),"new exact payload "+r.pin.path);}
    else{need(r.before&&r.before.type==="blob"&&r.before.mode==="100644"&&r.before.sha===r.pin.blob_sha,"whole existing tree entry "+r.pin.path);}
    const patterns=Array.isArray(r.checkout_patterns)?r.checkout_patterns:[r.checkout_patterns];
    need(patterns.some(pattern=>pattern.startsWith("/")&&r.pin.path.startsWith(pattern.slice(1))),"actual sparse checkout coverage "+r.pin.path);
  }
  let actualTreeCount=0;
  if(G&&typeof G.readPath==="function") {
    for(let i=0;i<PC.records.length;i+=6){
      const rows=PC.records.slice(i,i+6);
      const results=await Promise.allSettled(rows.map(r=>G.readPath(PC.base_tree,r.pin.path)));
      for(let j=0;j<results.length;j++){const r=rows[j],x=results[j];if(x.status!=="fulfilled")throw x.reason;const got=x.value;need(r.classification==="new_whole_payload"?got===null:!!got&&got.type==="blob"&&got.mode==="100644"&&got.sha===r.pin.blob_sha,"actual immutable base tree exact "+r.pin.path);actualTreeCount++;}
    }
  } else throw Error("complete immutable base-tree reader is required");
  details.path_closure={base_head:PC.base_head,base_tree:PC.base_tree,actual_fixed_path_lookups:actualTreeCount,existing:1441,new:53,actual_binary_whole_read_claimed:false};
  mark("actual-fixed-base-tree-and-sparse-checkout-closure",start,details.path_closure);
  start=checks;
  const coordinator=await whole(byRole.coordinator),emitter=await whole(byRole.native_emitter),flow=await whole(byRole.finite_context_flow),outer=await whole(R.programs.outer_supervisor),outerSource=await whole(R.programs.outer_source),archiveInput=await obj(byRole.integrated_archive_input);
  for(const [name,p] of Object.entries(R.programs))registered(rreg,p,"complete orchestration program "+name);
  need(R.programs.outer_supervisor.blob_sha==="99399d5dee45eb1ad3a43d809a8276797077c43b"&&R.programs.outer_source.blob_sha==="17eefa3738d3b0cb20b7b09eb54a506b1998b5d7","reviewed fixed outer APIs");
  need(coordinator.includes("supervise_parent(")&&coordinator.includes("read_stopped_source(")&&!coordinator.includes('["timeout"'),"complete ProcessTree orchestration instead of timeout wrapper");
  need(R.complete_stopped_console_roles.length===351&&R.console_limit_bytes===2097152&&new Set(R.complete_stopped_console_roles.map(x=>x.role)).size===351,"one complete351-role bounded console roster");
  for(const key of seed.family_order){const prefix="heptatorch-logical-current-finite-{run_attempt}/"+key+"/";for(const tail of ["current-context/record.json","current-context/request.json","qualification/collection-context-gate.json","source-process/runner.json","collector-process/runner.json"]){need(R.complete_stopped_console_roles.some(r=>r.path===prefix+tail),"complete original process context output "+key+"/"+tail);}}
  need(W.expected_postprocess_gate_controls===13&&W.finite_postprocess_rejections===8&&W.finite_source_control_count===91,"independent13 canonical and8 finite SOURCE gates retained");
  need(FI.control_names.slice(81).length===10&&!!FI.original_return_boundary&&!!FI.original_return_parser,"actual original returned-object boundary10 controls");
  need(R.same_job_SOURCE_required===true&&R.old_qualification_transferred===false&&R.actual_native_qualification_granted===false&&R.numerical_qualification===false&&R.full_PyTorch_qualification===false,"current workflow input does not pregrant actual results");
  need(READY.actual_CPython===false&&READY.actual_native===false&&READY.native_qualification_granted===false&&READY.numerical_qualification===false&&READY.full_PyTorch_qualification===false,"READY keeps all actual qualification pending");
  mark("actual-runtime-pending-and-complete-output-bindings",start,{console_roles:351,console_budget:2097152,family_source_seconds:600,family_collector_seconds:2040,inner_child_seconds:600,canonical_gate:13,finite_controls:91,finite_gate:8,actual_CPython:false,actual_native:false});
  const readRows=[...reads.values()].sort((a,b)=>a.path.localeCompare(b.path)||a.blob_sha.localeCompare(b.blob_sha));
  return {schema:"heptatorch.logical-tracked.current-context.complete-hosted-replay.v1",status:"PASS_COMPLETE_HOSTED_REPLAY_ONLY",
    checks,groups,whole_text_bodies:readRows.length,whole_text_bytes:readRows.reduce((n,p)=>n+p.bytes,0),complete_whole_text_reads:readRows,
    fixed_operational_READY:seed.ready,details,
    scope:"Whole immutable text bodies, complete forward/inverse source and JSON routes, actual complete JSON consumer relations, exact fixed Git tree closure, and static full workflow interfaces. This hosted JavaScript replay is not CPython execution or numeric/native qualification.",
    actual_CPython:false,actual_HIA_compiler:false,actual_native:false,actual_Torch:false,native_qualification_granted:false,numerical_qualification:false,full_PyTorch_qualification:false};
}

