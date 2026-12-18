function reviewNative17IndependentPublication(finalRaw, rosterRaw, parents, freshCandidates, freshFixed, identity) {
  const NS = "tests/rankn_double_matmul17_native3394_v1/";
  const GATE = "tools/current_runtime/rankn_f32_leaf_fill_native3394_v1/";
  const WF = ".github/workflows/hia-rankn-double-matmul17-native3394.yml";
  const GATEWF = ".github/workflows/hia-rankn-f32-leaf-fill3394-native.yml";
  const LEGACY = "tools/current_runtime/current_f32_small_reduce_validation_v1/common.py";
  const need = (ok, message) => { if (!ok) throw new Error(message); };
  const canonical = value => {
    if (Array.isArray(value)) return value.map(canonical);
    if (value && typeof value === "object") return Object.fromEntries(Object.keys(value).sort().map(k => [k,canonical(value[k])]));
    return value;
  };
  const equal = (a,b,message) => need(JSON.stringify(canonical(a)) === JSON.stringify(canonical(b)), message);
  const pin = (raw,wanted,label) => { const actual=identity(raw); equal(actual,{bytes:wanted.bytes,sha256:wanted.sha256},label); return actual; };
  pin(finalRaw,{bytes:2389843,sha256:"6c34c762ee03bae1de58c043c0d702adbe8367d9b00eade5e6706adc9f280966"},"complete final packet");
  pin(rosterRaw,{bytes:9918,sha256:"e5ea6d3dfb28e92affe7ae84ac882ee61fda2067051a18d4d49f057c738cc091"},"complete final roster");
  const packet=JSON.parse(finalRaw), roster=JSON.parse(rosterRaw), files=Object.fromEntries(packet.complete_files.map(r=>[r.path,r.content]));
  need(packet.complete_files.length===30 && Object.keys(files).length===30 && roster.files.length===30,"exact thirty-file population");
  equal(Object.keys(freshCandidates).sort(),Object.keys(files).sort(),"all complete candidate readback inputs");
  const receiving=roster.files.map(r=>{
    need(typeof freshCandidates[r.path]==="string" && freshCandidates[r.path]===files[r.path],"fresh whole candidate equality "+r.path);
    pin(freshCandidates[r.path],r,"candidate "+r.path);
    const packetRow=packet.complete_files.find(x=>x.path===r.path);
    pin(files[r.path],packetRow,"packet file "+r.path);
    need(/^[0-9a-f]{40}$/.test(r.blob),"immutable receiving blob "+r.path);
    return {path:r.path,blob:r.blob,...identity(files[r.path]),whole_byte_equal:true};
  });
  const parentsParsed={};
  for(const [name,locator] of [["original13",packet.original13_packet],["original17",packet.original17_packet],["native_gate",packet.original_native_gate_packet]]) {
    pin(parents[name],locator,"entire original parent "+name);
    parentsParsed[name]=JSON.parse(parents[name]);
  }
  const contract=JSON.parse(files[NS+"contract.json"]), provenance=JSON.parse(files[NS+"source-provenance.json"]);
  const fixtures=JSON.parse(files[NS+"fixtures.json"]), workflow=JSON.parse(files[WF]);
  const v2=provenance.native_gate_revision;
  const parentGate=Object.fromEntries(parentsParsed.native_gate.files.map(r=>[r.path,r.content]));
  const original13=Object.fromEntries(parentsParsed.original13.files.map(r=>[r.path.split("/").pop(),r.content]));
  const expectedFixed={...contract.producer_inputs,...contract.original_stage_inputs,[LEGACY]:{bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"}};
  equal(Object.keys(freshFixed).sort(),Object.keys(expectedFixed).sort(),"exact thirty distinct complete fixed inputs");
  const fixed=Object.keys(expectedFixed).sort().map(path=>({path,...pin(freshFixed[path],expectedFixed[path],"fresh whole fixed input "+path)}));
  need(Object.keys(contract.producer_inputs).length===12&&Object.keys(contract.original_stage_inputs).length===17,"12 original V2 inputs and17 reference/transport inputs");
  need(v2.complete_original_contract===parentGate[GATE+"contract.json"]&&v2.complete_original_workflow===parentGate[GATEWF],"revision starts from whole fixed V1 gate");
  need(v2.complete_current_contract===freshFixed[GATE+"contract.json"]&&v2.complete_current_workflow===freshFixed[GATEWF],"revision equals fresh complete V2 gate");
  for(const path of Object.keys(contract.producer_inputs)) {
    if(path!==GATE+"contract.json"&&path!==GATEWF) need(freshFixed[path]===parentGate[path],"all ten original native controller files remain byte identical "+path);
  }
  const originalNativeContract=JSON.parse(parentsParsed.original13.complete_original_native_contract);
  equal(contract.original_stage_inputs,originalNativeContract.original_stage_inputs,"entire original17-stage pin set");
  for(const [name,raw] of Object.entries(provenance.complete_original_native_sources)) need(raw===original13[name],"entire original13 native source "+name);
  const count=(whole,fragment)=>{need(fragment.length>0,"nonempty literal transaction");return whole.split(fragment).length-1;};
  function transaction(original,current,ledger,label) {
    pin(original,ledger.original,label+" original"); pin(current,ledger.current,label+" current");
    let forward=original, positional=original;
    const steps=[];
    for(let index=0;index<ledger.edits.length;index++) {
      const e=ledger.edits[index], beforePin=e.original||e.before_source, afterPin=e.current||e.after_source;
      pin(forward,beforePin,label+" before "+index);
      need(Number.isSafeInteger(e.at)&&e.at>=0&&forward.slice(e.at,e.at+e.before.length)===e.before,label+" whole-coordinate context "+index);
      need(count(forward,e.before)===1,label+" complete literal unique before "+index);
      const a=forward.replace(e.before,e.after);
      const b=positional.slice(0,e.at)+e.after+positional.slice(e.at+e.before.length);
      need(a===b,label+" independent whole forwards "+index);
      pin(a,afterPin,label+" after "+index);
      forward=a;positional=b;
      steps.push({index,at:e.at,before:identity(e.before),after:identity(e.after),original:beforePin,current:afterPin});
    }
    need(forward===current&&positional===current,label+" complete result equality");
    let byGlobal=current, byCoordinate=current;
    for(let index=ledger.edits.length-1;index>=0;index--) {
      const e=ledger.edits[index];
      need(count(byGlobal,e.after)===1,label+" complete inverse unique after "+index);
      need(byCoordinate.slice(e.at,e.at+e.after.length)===e.after,label+" inverse coordinate "+index);
      byGlobal=byGlobal.replace(e.after,e.before);
      byCoordinate=byCoordinate.slice(0,e.at)+e.before+byCoordinate.slice(e.at+e.after.length);
      pin(byGlobal,e.original||e.before_source,label+" inverse pin "+index);
      need(byGlobal===byCoordinate,label+" two independent inverses "+index);
    }
    need(byGlobal===original&&byCoordinate===original,label+" whole original exactly restored");
    return {label,original:identity(original),current:identity(current),edits:steps,whole_literal_forward:true,whole_coordinate_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true};
  }
  const transactions=provenance.whole_source_derivations.map(r=>{
    if(r.file!=="torch_case.py") need(r.complete_original===original13[r.file],"whole original-derived module "+r.file);
    return transaction(r.complete_original,files[NS+r.file],r.ledger,r.file);
  });
  transactions.push(transaction(v2.complete_original_contract,v2.complete_current_contract,v2.contract_ledger,"native gate V1-to-V2 complete contract"));
  transactions.push(transaction(v2.complete_original_workflow,v2.complete_current_workflow,v2.workflow_ledger,"native gate V1-to-V2 complete workflow"));
  transactions.push(transaction(freshFixed[GATE+"cold.py"],files[NS+"complete-cold-reader.py"],JSON.parse(files[NS+"cold-reader-edits.json"]),"cold read-only whole module"));
  transactions.push(transaction(freshFixed[GATEWF],files[WF],packet.complete_workflow_ledger,"complete application workflow"));
  function definition(source,qualified) {
    function block(raw,name,indent) {
      const lines=raw.match(/[^\n]*\n|[^\n]+$/g)||[], matches=[];
      const declaration=new RegExp("^"+" ".repeat(indent)+"(?:def|class) "+name.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")+"(?:\\b)");
      let offset=0;
      for(let i=0;i<lines.length;i++){if(declaration.test(lines[i]))matches.push({i,offset});offset+=lines[i].length;}
      need(matches.length===1,"unique lexical whole definition "+name);
      const start=matches[0];let end=start.offset+lines[start.i].length,last=end;
      for(let i=start.i+1;i<lines.length;i++){const line=lines[i],m=line.match(/^( *)(\S)/);if(m&&m[1].length<=indent)break;end+=line.length;if(line.trim())last=end;}
      return raw.slice(start.offset,last);
    }
    let raw=source,indent=0;
    for(const piece of qualified.split(".")){raw=block(raw,piece,indent);indent+=4;}
    return raw;
  }
  const protectedDefinitions=[];
  for(const row of provenance.protected_original_definitions) for(const name of row.names) {
    const old=definition(provenance.complete_original_native_sources[row.original_file],name), now=definition(files[NS+row.file],name);
    need(old===now,"entire protected definition "+row.file+":"+name);
    protectedDefinitions.push({file:row.file,name,...identity(now),entire_original_byte_equal:true});
  }
  need(protectedDefinitions.length===29,"29 full protected original definitions");
  for(const name of ["failure.py","archive.py"])need(files[NS+name]===original13[name],"entire original failure/archive module "+name);
  function abi(raw) {
    const head="SOURCE_ABI = ",start=raw.indexOf(head);
    need(start>=0&&raw.indexOf(head,start+1)<0,"unique whole SOURCE_ABI assignment");
    const end=raw.indexOf("\n}\n",start);need(end>start,"complete source ABI literal boundary");
    return JSON.parse(raw.slice(start+head.length,end+2));
  }
  const wholeABI=abi(files[NS+"observer.py"]);
  need(Object.keys(wholeABI).length===69,"69 complete original ABI bodies");
  equal(wholeABI,abi(original13["observer.py"]),"all69 complete original ABI functions preserved");
  equal(wholeABI,provenance.complete_original69_ABI,"all69 provenance bodies preserved");
  pin(JSON.stringify(canonical(wholeABI)),contract.original69_ABI,"canonical complete original69 ABI pin");
  const expectedFields=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"];
  const tensorFields=raw=>{
    const m=raw.match(/^TENSOR_FIELDS = \(([\s\S]*?)\)\n/m);need(!!m,"whole14 fields declaration");
    return [...m[1].matchAll(/"([^"]+)"/g)].map(x=>x[1]);
  };
  equal(tensorFields(files[NS+"qualify.py"]),expectedFields,"exact all14 comparison fields");
  equal(tensorFields(original13["qualify.py"]),expectedFields,"original14 comparison unchanged");
  need(definition(files[NS+"qualify.py"],"tensor_equal")===definition(original13["qualify.py"],"tensor_equal"),"complete original14 comparator byte equal");
  const original17=parentsParsed.original17;
  need(fixtures.cases.length===17&&original17.complete_cases.length===17,"all17 complete original fixture recipes");
  const plan=new Function("return ("+provenance.complete_static_plan_generator+");")();
  const planned=[];
  for(let i=0;i<17;i++) {
    equal(fixtures.cases[i].recipe,original17.complete_cases[i],"complete original fixture "+i);
    need(original17.complete_reference_results[i].name===fixtures.cases[i].recipe.name,"complete original reference case name "+i);
    equal(fixtures.cases[i].reference,original17.complete_reference_results[i].reference,"complete original independent reference "+i);
    const actual=plan(fixtures.cases[i].recipe,i);
    equal(actual,fixtures.cases[i].plan,"complete exact event/Owner/tensor static plan "+i);
    need(actual.complete_noninitial_event_templates.every(x=>x.opcode!==93),"no retain setter93 "+i);
    planned.push({index:i,name:fixtures.cases[i].recipe.name,complete_plan:identity(JSON.stringify(actual)),frames:actual.public_frames,commands:actual.public_commands,refusals:actual.refusals,Owners:actual.owner_observations,tensors:actual.tensors});
  }
  const perCold={public_frames:planned.reduce((n,x)=>n+x.frames,0),public_commands:planned.reduce((n,x)=>n+x.commands,0),refusals:planned.reduce((n,x)=>n+x.refusals,0),owner_observations:planned.reduce((n,x)=>n+x.Owners,0),tensors:planned.reduce((n,x)=>n+x.tensors,0)};
  equal(perCold,{public_frames:1544,public_commands:1527,refusals:202,owner_observations:1948,tensors:331},"independent whole17 static population");
  equal(perCold,contract.planned_population.per_cold,"contract population exact");
  need(fixtures.cases[15].recipe.forward_refusal.name==="third"&&fixtures.cases[15].recipe.forward_refusal.error===7,"case15 retains exact original expected7");
  const third=fixtures.cases[15].plan.complete_noninitial_event_templates.filter(x=>x.label==="forward:third");
  need(third.length===1&&third[0].opcode===32&&third[0].expected_status===7,"third actual public32 expected7");
  const runner=freshFixed["tests/rankn_expand_v1/run.py"];
  need(runner.includes('need(actual == status, (label, "actual transaction status", actual, status))'),"unchanged actual Runner exact response status assertion");
  need(files[NS+"native.py"].includes('"NOT_EXECUTED_AFTER_EARLIER_FAILURE"'),"explicit all34 unattempted states");
  need(!files[NS+"cases.py"].includes("expected = 9")&&!files[NS+"plan.py"].includes("expected_status=9"),"no known case15 status rewrite");
  const gateContract=JSON.parse(freshFixed[GATE+"contract.json"]);
  need(contract.native_gate.publication_commit==="bc088b8509520857c5d772ee0444f520c47ca83d"&&contract.native_gate.source_publication_commit==="3601727be8bc62623d1209d57ccb799af57924c6","exact corrected V2 publications");
  pin(freshFixed[GATE+"contract.json"],contract.native_gate.contract,"whole original V2 native contract");
  equal(contract.source,{bytes:11128797,sha256:"01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103"},"exact immutable3394 whole source");
  equal(contract.source,gateContract.candidate,"same source required by original cold producer");
  need(contract.source_functions===3394&&gateContract.functions===3394&&gateContract.units===62&&gateContract.cold_builds===2&&gateContract.expected_application_compiler_linker_children===126,"actual cold bound62/2/126 population");
  equal(contract.native_gate.original_limits,gateContract.limits,"entire original compiler/linker/stack limits");
  equal(contract.native_gate.source_partition_limits,gateContract.source_partition_limits,"entire original source partition limits");
  for(const key of ["native_tool_timeout_seconds","outer_phase_timeout_seconds","original_toolchain_phase_timeout_seconds"])equal(contract.native_gate[key],gateContract[key],"fixed native phase budget "+key);
  for(const [key,value] of Object.entries(contract.supervision_seconds))equal(value,originalNativeContract.supervision_seconds[key],"original application supervision "+key);
  equal(contract.supervision_seconds,{private_venv:120,each_original_installation_or_materialization:900,cold_binding:900,actual_reference:300,actual_native:1800,pure_replay:900,qualification:900},"full original application budgets");
  need(contract.source_gate_timeout_seconds===900&&contract.qualification==="HOLD"&&contract.runtime_qualified===false&&contract.full_pytorch_rewrite_complete===false,"source-only qualification and unchanged900 source gate");
  for(const key of ["candidate_native","actual_native_run","actual_reference_run"])need(contract[key]===null,"actual future identity remains unset "+key);
  const originalWorkflow=JSON.parse(freshFixed[GATEWF]),oldSteps=originalWorkflow.jobs.native.steps,newSteps=workflow.jobs.native.steps;
  need(oldSteps.length===13&&newSteps.length===21&&workflow.jobs.native["timeout-minutes"]===360,"13 original plus8 application stages under360 minutes");
  const mapping=[0,1,2,4,8,9,10,11,12,14,15,16,17];
  for(let i=1;i<13;i++)equal(oldSteps[i],newSteps[mapping[i]],"complete preserved original workflow stage "+i);
  const oldCheckout=JSON.parse(JSON.stringify(oldSteps[0])),newCheckout=JSON.parse(JSON.stringify(newSteps[0]));
  const added=[NS.slice(0,-1),WF,LEGACY],oldSparse=oldCheckout.with["sparse-checkout"].split("\n").filter(Boolean),newSparse=newCheckout.with["sparse-checkout"].split("\n").filter(Boolean);
  equal(newSparse,[...oldSparse,...added],"old entire checkout plus exact three additions");
  delete oldCheckout.name;delete newCheckout.name;delete oldCheckout.with["sparse-checkout"];delete newCheckout.with["sparse-checkout"];
  equal(oldCheckout,newCheckout,"every other original checkout setting preserved");
  equal(workflow.permissions,{contents:"read"},"read-only Actions token");
  equal(workflow.on.push,{branches:["hia/continuation-20261215"],paths:[NS+"**",WF]},"dedicated branch and exact application paths");
  need(workflow.concurrency["cancel-in-progress"]===false&&!Object.hasOwn(workflow.jobs.native,"env"),"no job runner.temp context or automatic cancellation");
  need(newSteps.every(x=>x["continue-on-error"]!==true),"no original or application failure ignored");
  for(const i of [14,15,16,17,18,19,20])need(newSteps[i].if==="always()","failed-stage custody retained "+i);
  need(newSteps[3].with.ref===contract.baseline_commit&&newSteps[3].with["persist-credentials"]===false,"original reference baseline independent checkout");
  equal(newSteps[3].with["sparse-checkout"].split("\n").filter(Boolean),Object.keys(contract.original_stage_inputs).sort().map(x=>"/"+x),"all17 reference paths");
  const applicationOptions=["producer-root","native-baseline","upstream","source","cold","private-root","output"];
  const cli=newSteps[13].run;
  equal([...cli.matchAll(/ --([a-z-]+) /g)].map(x=>x[1]),applicationOptions,"actual application CLI argument names and order");
  need(files[NS+"run.py"].includes('for name in ("producer-root", "native-baseline", "upstream", "source", "cold", "private-root", "output"):'),"parser consumes all7 exact required path arguments");
  need(newSteps[7].run.includes('G.C.stage(supervisor, staged, root, "source-admission", argv, 900)')&&newSteps[7].run.includes('original_gate_workflow_is_a_pinned_input_not_the_application_workflow=True'),"source900 and separate actual-vs-original workflow context");
  for(const i of [6,7,13,18])need(newSteps[i].env.F32DOUBLE17_ROOT==="${{ runner.temp }}/hia-current3394-native17"&&newSteps[i].env.F32DOUBLE17_PRIVATE==="${{ runner.temp }}/hia-current3394-native17-private","same per-step evidence/private paths "+i);
  need(newSteps[19].uses==="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"&&newSteps[19].with.path==="${{ runner.temp }}/hia-current3394-native17-artifact/"&&newSteps[19].with["if-no-files-found"]==="error","fixed upload and direct permitted runner.temp path");
  const code=new Function("return ("+packet.complete_publication_review_program+");")();
  const authorReplay=code(packet,parents,identity);
  equal(authorReplay,packet.complete_hosted_publication_review,"complete original publication review output independently replayed");
  const generated=new Function("return ("+packet.complete_workflow_generator+");")()(freshFixed[GATEWF],files[NS+"contract.json"],files[NS+"common.py"],identity);
  need(generated.workflow===files[WF],"complete original workflow generator independently reproduced");
  return {
    schema:"heptatorch.current3394.original17-native-independent-publication-peer.v1",
    status:"PASS_COMPLETE_SOURCE_AND_WORKFLOW_REVIEW_ONLY",
    qualification:"HOLD",
    subject:{blob:"5b41ccec91d88b1b90cf674a54b62719af907b44",...identity(finalRaw)},
    roster:{blob:"899d747e7f9cf6342c2fd0ab16c65b836c8bcb18",...identity(rosterRaw)},
    parents:Object.fromEntries(Object.entries(parents).map(([name,raw])=>[name,identity(raw)])),
    complete_receiving_files:receiving,complete_receiving_bytes:receiving.reduce((n,x)=>n+x.bytes,0),
    complete_fresh_fixed_inputs:fixed,complete_fixed_input_bytes:fixed.reduce((n,x)=>n+x.bytes,0),
    whole_transactions:transactions,whole_transaction_count:transactions.length,whole_edit_count:transactions.reduce((n,x)=>n+x.edits.length,0),
    full_protected_definitions:protectedDefinitions,protected_definition_bytes:protectedDefinitions.reduce((n,x)=>n+x.bytes,0),
    lexical_definition_method:"Exact full unique indentation-delimited def/class blocks, including Native class methods; independently compared whole byte strings. This is a source comparison, not Python AST or CodeType execution.",
    unchanged_entire_failure_and_archive:true,
    original69_ABI:contract.original69_ABI,all_original69_bodies_byte_preserved:true,
    original14_comparison_fields:expectedFields,entire_original_tensor_equal_byte_preserved:true,
    complete_original17_recipe_reference_and_plan_comparisons:planned,per_cold_planned_population:perCold,
    whole_v2_gate:contract.native_gate,original_application_supervision_seconds:contract.supervision_seconds,
    source_gate_seconds:900,job_minutes:360,
    exact_application_CLI:applicationOptions,original_step_mapping:mapping,
    all_original_workflow_steps_preserved:true,source_generator_whole_result_equal:true,
    complete_author_publication_replay:authorReplay,
    known_case15:{
      original_name:fixtures.cases[15].recipe.name,original_expected_status:7,
      root_reported_source_status:9,root_reported_source_status_is_not_an_actual_native_receipt:true,
      original_Runner_assertion_kept:true,
      exact_comparison_9_equals_7:false,
      actual_native_status9_would_fail:true,
      unattempted_status:"NOT_EXECUTED_AFTER_EARLIER_FAILURE",
      native17_actual_attempt_received_by_this_peer:false
    },
    retained_evidence:{
      full_original_argv_and_native_PATH_empty:true,whole_actual_process_EOF_required:true,
      complete_original_Owner_CAS_required:true,paired_Owner_pointers_not_required_equal_across_processes:true,
      whole_same_transaction_Owner_atomicity_still_required:true,
      original_Torch11_predicates_and_before_import_custody_preserved:true,
      failure_original_status_preserved:true,archive_does_not_upgrade_result:true
    },
    executed_here:{hosted_JS_source_review:true,whole_inverse_replay:true,existing_author_review:true,
      Python:false,HIA_VM:false,compiler:false,native:false,Torch:false,workflow_dispatch:false,ref_update:false},
    not_performed:["CPython source admission and CodeType comparison","3394 whole HIA69 comparison against a freshly reconstructed native input","actual62-unit double cold126-child build","all34 native application processes","all17 pinned Torch trajectories","3088 actual public frames and3896 whole Owner observations","662 actual14-field tensor comparisons","pure actual transport/Owner replay","actual private-environment custody and archive EOF","actual workflow schema/run admission"],
    new_native_application_qualified:false,full_PyTorch_rewrite_complete:false
  };
}
