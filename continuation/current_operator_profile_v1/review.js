async function reviewOperatorProfile(IO,H,RI) {
  const observations=[],reads=new Map(),bodies=new Map(),identities=new Map();let checks=0;
  const wholeIdentity=raw=>{if(!identities.has(raw))identities.set(raw,H.identity(raw));return identities.get(raw);};
  const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?
    Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
  const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  const need=(ok,message)=>{checks++;if(!ok)throw Error(message);};
  const identity=p=>Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,p[k]]));
  async function read(p) {
    const key=p.path+"|"+p.blob_sha;
    if(bodies.has(key))return bodies.get(key);
    const raw=await IO.read(p);need(same(wholeIdentity(raw),identity(p)),"complete three identities: "+p.path);
    reads.set(key,{path:p.path,...identity(p)});bodies.set(key,raw);return raw;
  }
  async function batch(rows) {
    for(let i=0;i<rows.length;i+=5) {
      const result=await Promise.allSettled(rows.slice(i,i+5).map(read));
      for(const r of result)need(r.status==="fulfilled",r.status==="rejected"?String(r.reason):"complete input");
    }
  }
  function one(text,before,after,label) {
    need(before.length>0&&before!==after&&text.split(before).length===2,"unique literal: "+label);
    const out=text.replace(before,after);
    need(out.split(after).length===2&&out.replace(after,before)===text,"complete inverse: "+label);
    return out;
  }
  function python(raw) {
    const ms=[...raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)/gm)];
    return Object.fromEntries(ms.map((m,i)=>[m[1],raw.slice(m.index,ms[i+1]?.index??raw.length).trimEnd()+"\n"]));
  }
  const D=JSON.parse(await read(RI.derivation));
  const I=JSON.parse(await read(D.execution.input)),W=JSON.parse(await read(D.execution.workflow_input));
  await batch(W.files);
  const index=Object.fromEntries(W.files.map(p=>[p.path,p]));
  const body=p=>bodies.get(p.path+"|"+p.blob_sha);
  const census=rows=>({files:rows.length,python:rows.filter(p=>p.path.endsWith(".py")).length,
    bytes:rows.reduce((n,p)=>n+p.bytes,0)});
  need(same(census(W.files),{files:74,python:34,bytes:18667149}),"entire current74 workflow census");
  need(same(census(I.files),{files:64,python:25,bytes:18452758}),"entire source64 profile census");
  need(W.file_count===74&&W.python_count===34&&W.full_file_bytes===18667149,"declared current census");
  need(I.files.every(p=>same(p,index[p.path])),"all64 original profile inputs preserved");
  need(same(W.inputs.build,D.execution.input),"fixed public profile input");
  for(const p of [...Object.values(W.programs),...Object.values(W.inputs)])
    need(same(p,index[p.path]),"exact execution role in full closure "+p.path);
  const G=JSON.parse(body(I.fixed.original_gc_input)),C=JSON.parse(body(I.fixed.original_contract));
  const CD=JSON.parse(body(I.fixed.composition_derivation)),F=JSON.parse(body(I.fixed.function_packet));
  need(same(I.source71,G.candidate_source71)&&same(I.client14,G.candidate_client14),"complete source71 and final14 domains");
  need(same(I.original_source70,C.after_source70)&&Object.keys(C.after_source70).length===70,"original physical70 identity registry");
  need(Object.keys(I.source71).length===71&&Object.keys(I.client14).length===14,"complete new71 and14");
  need(same(I.limits,C.limits)&&Object.keys(I.limits).length===14,"all14 original limits");
  need(Object.keys(I.unchanged_objects).length===45&&Object.entries(I.unchanged_objects).every(([n,p])=>same(p,C.products[n])),"exact45 original object expectations");
  need(same(I.qualification,W.qualification)&&I.qualification.native_numeric_qualification===false
       &&I.qualification.full_PyTorch_qualification===false
       &&I.qualification.original_functional_SOURCE_controls_reexecuted===false,"bounded new source/build authority");

  const M=JSON.parse(body(I.fixed.aggregate_parts));need(same(M,I.aggregate_parts)&&M.parts_count===21,"fixed21-part complete source carrier");
  let offset=0;const parts=[];
  for(let n=0;n<M.parts.length;n++) {
    const row=M.parts[n],raw=body(row.pin);
    need(row.ordinal===n&&row.byte_offset===offset&&raw!==undefined,"whole contiguous source part "+n);
    need(same(row.pin,index[row.pin.path]),"whole part declared in closure "+n);
    parts.push(raw);offset+=row.pin.bytes;
  }
  const original=parts.join("");need(offset===14593108&&same(wholeIdentity(original),CD.shared_runtime),"whole original6fa reassembled independently");
  let runtime=original;
  need(F.changed_functions.length===2&&F.new_functions.length===19,"complete inputs function population");
  for(const row of F.changed_functions) {
    need(same(wholeIdentity(row.before_body),row.before_identity)&&same(wholeIdentity(row.body),row.identity),"two complete changed function identities");
    runtime=one(runtime,row.before_body,row.body,row.name);
  }
  const added=F.new_functions.map(row=>{
    need(same(wholeIdentity(row.body),row.identity),"whole new function "+row.name);return row.body;
  }).join("");
  runtime+=added;need(same(wholeIdentity(runtime),CD.inputs_runtime),"complete reachable71ece stage");
  for(const row of CD.operator_three_complete_routes) {
    need(same(wholeIdentity(row.before.body),identity(row.before))&&same(wholeIdentity(row.after.body),identity(row.after)),"whole operator route "+row.name);
    runtime=one(runtime,row.before.body,row.after.body,row.name);
  }
  const parent=runtime;need(same(wholeIdentity(parent),CD.final_runtime)&&same(wholeIdentity(parent),G.before_runtime),"complete acb9 parent");
  runtime=one(runtime,body(I.fixed.gc_before),body(I.fixed.gc_after),"fixed GC entry");
  need(same(wholeIdentity(runtime),I.after_runtime),"complete final775ed aggregate");
  let inverse=one(runtime,body(I.fixed.gc_after),body(I.fixed.gc_before),"GC inverse");
  for(const row of [...CD.operator_three_complete_routes].reverse())inverse=one(inverse,row.after.body,row.before.body,"operator inverse "+row.name);
  need(inverse.endsWith(added),"entire appended19 suffix");inverse=inverse.slice(0,-added.length);
  for(const row of [...F.changed_functions].reverse())inverse=one(inverse,row.body,row.before_body,"inputs inverse "+row.name);
  need(inverse===original,"entire775ed to6fa inverse");
  const counts={functions:[...runtime.matchAll(/^fn /gm)].length,
    blocks:[...runtime.matchAll(/^block /gm)].length,instructions:runtime.split(" = ").length-1};
  need(same(counts,{functions:4230,blocks:43453,instructions:199759}),"whole final source structural counts");
  const generated=JSON.parse(JSON.stringify(C.after_source70));
  generated["tools/current_runtime/source/runtime.hepta"]=wholeIdentity(runtime);
  for(const overlay of I.source_overlays) {
    need(same(overlay.carrier,index[overlay.carrier.path]),"whole fixed source overlay carrier");
    generated[overlay.name]=wholeIdentity(body(overlay.carrier));
  }
  need(same(generated,I.source71)&&I.source_overlays.length===10,"all71 identities from70 plus10 overlays and whole runtime");
  need(Object.entries(I.client_carriers).every(([n,p])=>same(wholeIdentity(body(p)),I.client14[n])),"all14 complete selected client identities");
  const manifest=JSON.parse(body(I.source_overlays.find(r=>r.name.endsWith("/manifest.json")).carrier));
  need(manifest.units.length===53&&manifest.runtime.functions===4230&&manifest.runtime.blocks===43453
       &&manifest.runtime.instructions===199759&&manifest.runtime.sha256===I.after_runtime.sha256,"whole final53 manifest");
  need(I.external_calls===22463&&I.external_calls===G.external_source_call_sites.after,"fixed prior complete-source22463 contract retained");
  observations.push({kind:"whole-source-derivation",original:wholeIdentity(original),inputs:CD.inputs_runtime,
    parent:wholeIdentity(parent),after:wholeIdentity(runtime),counts,
    whole_forward_and_inverse:true,source71:generated,client14:I.client14,
    fixed_prior_source_external_call_contract:22463,original_object_expectations:45,
    unchanged_source_objects_are_future_physical_build_conditions:true,
    physical_original70_tree_not_hosted_here:true});
  const program=body(D.execution.build),pd=python(program);
  const originalFunctions=D.preserved_original_functions;
  const gd=python(body(originalFunctions.originals.gc));
  const qd=python(body(originalFunctions.originals.cold));
  const rd=python(body(originalFunctions.originals.phase_reader));
  for(const name of originalFunctions.utility_names)need(pd[name]===gd[name],"entire unchanged utility/class "+name);
  for(const name of originalFunctions.cold_names)need(pd[name]===qd[name],"entire unchanged cold helper "+name);
  need(pd.stopped===rd.stopped.replaceAll("require(","need("),"entire original stopped reader with only helper-name binding");
  need(pd.compare_builds===D.compare_builds.after.trimEnd()+"\n"
       &&qd.compare_builds===D.compare_builds.before.trimEnd()+"\n","complete comparison before/after functions");
  need(D.compare_builds.before.replaceAll("46","45").replaceAll("22398","22463")===D.compare_builds.after,
       "only exact45-object and22463-relocation comparison constants changed");
  need(program.includes('def read_profile(repository, input_path, input_sha256, profile_root, *, profile=PROFILE):')
       &&program.includes('need(same(decode(encode(result)), result), "public reader returns only stable JSON-native values")')
       &&program.includes('all108_tool_processes_stopped=True')
       &&program.includes('all114_product_instances_read=True')
       &&program.includes('source["value"], changed_units=changed_units)'),"complete portable public reader and cold interface");
  const workflow=body(D.execution.workflow),beforeWorkflow=await read(D.workflow_hashlib_repair.before);
  need(one(beforeWorkflow,D.workflow_hashlib_repair.before_literal,D.workflow_hashlib_repair.after_literal,
       "workflow global hashlib")===workflow,"full prior workflow inverse");
  let emitted=D.emitter_priority.before;
  for(const e of D.emitter_priority.edits){
    need(emitted.split(e.before).length-1===e.count,"exact complete emitter literal count");
    emitted=emitted.split(e.before).join(e.after);
  }
  need(emitted===D.emitter_priority.after&&workflow.includes(emitted),"complete priority emission derived from original function");
  let emitterInverse=emitted;
  for(const e of [...D.emitter_priority.edits].reverse()){
    need(emitterInverse.split(e.after).length-1===e.count,"exact emitter inverse count");
    emitterInverse=emitterInverse.split(e.after).join(e.before);
  }
  need(emitterInverse===D.emitter_priority.before,"whole original complete/index emission inverse");
  const originalEmitter=body(W.programs.emitter_original);
  need(originalEmitter.includes(D.emitter_priority.before)
       &&workflow.includes("E.read_complete(path)")&&workflow.includes("E.packet(")
       &&workflow.includes('index = emit_priority(E, scope, roles, sys.stdout.buffer, W["priority_roles"])'),
       "same original whole reader and exact priority entry");
  need(W.emission_roles.length===82&&W.emission_role_count===82
       &&new Set(W.emission_roles.map(r=>r.role)).size===82
       &&new Set(W.emission_roles.map(r=>r.path)).size===82,"entire unique82 role ledger");
  const cases=["f32_square_sum_default_backward","f64_square_sum_default_backward","f32_square_sum_selected_leaf_backward"];
  const priority=["workflow-summary","original-failure-fields","functional-report",
    ...cases.flatMap(c=>[c+"-case",c+"-transport"]),"stage-read-runner.stdout","stage-install-runner.stdout"];
  need(same(priority,W.priority_roles)&&W.console_bytes===2**21,"all11 required functional priority roles and one2MiB");
  const profileProgram=body(index["tools/current_operator_profile_v1/python/heptatorch_profiles/_profile.py"]);
  need(profileProgram.includes(D.execution.build.sha256)&&profileProgram.includes(D.execution.input.sha256)
       &&profileProgram.includes('result = module.read_profile(\n            repository, input_path, INPUT["sha256"], profile_root, profile=PROFILE)')
       &&profileProgram.includes('need(_same(before, current), "entire install-time and current profile readbacks match")'),
       "exact full reader and complete stable installation comparison");
  const cli=body(W.programs.installer),client=body(index["tools/current_operator_profile_v1/python/heptatorch_profiles/_client.py"]);
  need(cli.includes("with package.open_profile(output, profile=profile)")||cli.includes("with package.open_profile(output, profile=PROFILE)"),
       "installer actually reopens the public profile");
  need(client.includes("expected_sha256")&&client.includes('self._binary["sha256"]'),"session factory binds the actual expected binary hash");
  const rootFunctional=body(D.execution.functional);
  need(rootFunctional===body(W.programs.functional)&&rootFunctional.includes("with loader.open_profile(installation, profile=PROFILE)")
       &&rootFunctional.includes("with profile.session(timeout=timeout, trace_directory=trace)")
       &&rootFunctional.includes("read_transport(trace, profile.binary, record.get(\"pid\"))"),
       "entire unchanged root three-case public script and stopped transport");
  observations.push({kind:"execution-interfaces",utility_functions_preserved:originalFunctions.utility_names,
    cold_functions_preserved:originalFunctions.cold_names,public_reader:"four positions plus explicit profile",
    python_loader21:"actual pending",functional3:"actual pending",all82_emission_roles:W.emission_roles,
    priority_roles:priority,console_bytes:2**21});

  const yaml=await read(D.execution.workflow_yaml),preflight=body(D.execution.preflight);
  const current=[...W.files.map(p=>p.path),D.execution.workflow_input.path,D.execution.workflow_yaml.path].sort();
  const retained=W.retained_files.map(p=>p.path);
  need(current.length===76&&new Set(current).size===76&&retained.length===68,"exact76 current and68 retained checkout paths");
  need(same(current,D.exact_current_checkout)&&same(retained,D.exact_retained_checkout),"complete declared checkout lists");
  need(same(W.retained_files,I.retained_files)&&W.retained_commit===I.retained_commit
       &&W.retained_tree===I.retained_tree,"entire old retained68 identity contract preserved");
  const expectedYaml=D.workflow_template.replaceAll("@GH@",String.fromCharCode(36)+"{{")
    .replace("__CURRENT_PATHS__",current.map(p=>"            "+p).join("\n"))
    .replace("__RETAINED_PATHS__",retained.map(p=>"            "+p).join("\n"))
    .replaceAll("__W_SHA__",D.execution.workflow_input.sha256)
    .replace("__PREFLIGHT_BODY__",preflight.trimEnd().split("\n").map(s=>"          "+s).join("\n"));
  need(yaml===expectedYaml,"whole workflow derived from exact paths, SHA and full preflight source");
  const blocks=[...yaml.matchAll(/          sparse-checkout: \|\n((?: {12}[^\n]*\n)+)/g)]
    .map(m=>m[1].trimEnd().split("\n").map(s=>s.slice(12)));
  need(same(blocks,[current,retained]),"actual YAML contains only the two exact sparse checkouts");
  const inline=yaml.split("<<'PROFILE_PREFLIGHT'\n")[1]?.split("\n          PROFILE_PREFLIGHT\n")[0];
  need(inline!==undefined&&inline.split("\n").map(s=>s.slice(10)).join("\n")+"\n"===preflight,
       "whole inline preflight equals its standalone complete file");
  need(yaml.split(D.execution.workflow_input.sha256).length-1===3
       &&!yaml.includes("cat ")&&yaml.includes('2> "$OPERATOR_PROFILE_SCOPE/emitter.stderr"'),
       "all three exact workflow hashes and no unbudgeted stream cat");
  need(same(W.phase_seconds,{"python-source":300,build:4200,read:600,install:600,functional:600})
       &&Object.values(W.phase_seconds).reduce((a,b)=>a+b,0)===6300&&W.workflow_seconds===6600
       &&W.workflow_step_minutes===112&&W.job_minutes===150,
       "fixed new outer budgets contain unchanged original inner limits");
  const caps=[...yaml.matchAll(/timeout-minutes: (\d+)/g)].map(m=>Number(m[1]));
  need(caps[0]===150&&caps.slice(1).reduce((a,b)=>a+b,0)===148,"all finite step caps total148 inside150-minute job");
  const oldMake=await read(D.makefile.before),newMake=await read(D.makefile.after);
  need(newMake===oldMake+D.makefile.appendix&&newMake.slice(0,oldMake.length)===oldMake,
       "every original Makefile byte retained and optional targets appended");
  need(/^all: current-runtime$/m.test(oldMake)&&!oldMake.includes("operator775-")
       &&D.makefile.appendix.includes(D.execution.input.sha256)
       &&D.makefile.appendix.includes("operator775-install:")
       &&D.makefile.appendix.includes("operator775-functional:"),
       "original default and explicit new build/install targets");
  const oldReadme=await read(D.root_readme.before),newReadme=await read(D.root_readme.after);
  need(one(oldReadme,D.root_readme.before_literal,D.root_readme.after_literal,"root README link")===newReadme,
       "single optional-profile README link and whole inverse");
  const defaultManifest=JSON.parse(await read(D.default_build_source.manifest));
  await read(D.default_build_source.builder);
  need(defaultManifest.runtime.functions===800&&defaultManifest.units.length===15,
       "current800 default source identity retained as an independent profile");
  const newReadmeBody=await read(D.new_readme);
  need(newReadmeBody.includes(I.after_runtime.sha256)&&newReadmeBody.includes("506")
       &&newReadmeBody.includes("full-acceptance")&&newReadmeBody.includes("2 MiB"),
       "usage and finite qualification boundaries recorded");

  const R=JSON.parse(await read(RI.python_ready));
  need(same(R.producer.program,D.execution.build)&&same(R.producer.input,D.execution.input)
       &&same(R.functional_entry,D.execution.functional),"complete fixed installer and supplied functional source binding");
  await batch(R.payload);
  need(R.dependencies.every(p=>same(p,index[p.path])),"entire installed loader dependency list is in workflow closure");
  await batch(RI.peers);
  observations.push({kind:"complete-workflow",current_checkout:current,retained_checkout:retained,
    current_census:census(W.files),retained68_hosted_full_read_claimed:false,
    default_makefile_prefix_identity:wholeIdentity(oldMake),default_profile_functions:800,
    stage_seconds:W.phase_seconds,total_stage_seconds:6300,outer_seconds:6600,
    step_seconds:6720,explicit_step_cap_minutes:148,job_minutes:150,
    exact_inline_preflight:true,original_inner_budgets:I.budgets});
  return {schema:"heptatorch.operator-profile.hosted-complete-review.v1",
    status:"PASS_COMPLETE_HOSTED_DERIVATION_AND_INTERFACE_REVIEW_ONLY",checks,
    whole_files:reads.size,whole_file_bytes:[...reads.values()].reduce((n,p)=>n+p.bytes,0),
    complete_reads:[...reads.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha<b.blob_sha?-1:a.blob_sha>b.blob_sha?1:0),observations,
    actual_CPython:false,actual_HIA:false,actual_Torch:false,actual_installation:false,
    native_numeric_qualification:false,full_PyTorch_qualification:false,
    refs_written:false,default_profile_changed:false,
    new_protocol_or_memory_tests:false,actual_workflow_execution_required:true};
}
