function reviewTensor3908OriginalTerminal(raws, profile, contract, parse, I) {
 "use strict";
 const checks=[];function need(ok,label){if(!ok)throw Error("public3908 actual: "+label);checks.push(label);}
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),run=JSON.parse(raws.run),jobs=JSON.parse(raws.jobs),artifacts=JSON.parse(raws.artifacts);
 const job=jobs.jobs.find(j=>j.id===155988895868);
 need(run.id===50553892940&&run.run_attempt===1&&run.workflow_id===460857647&&run.path===".github/workflows/hia-public-tensor-main3908-frontend.yml"&&run.head_sha==="18d3f862fffa30d527e15cb7be60b1829e816460"&&run.status==="completed"&&run.conclusion==="success","exact complete successful original run");
 need(job&&jobs.total_count===1&&jobs.jobs.length===1&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===run.head_sha&&job.status==="completed"&&job.conclusion==="success"&&job.steps.length===55&&job.steps.every(s=>s.status==="completed"&&s.conclusion===([42,46].includes(s.number)?"skipped":"success")),"all complete ordinary workflow steps succeeded");
 const lines=raws.log.split("\n").map((line,index)=>{const m=line.match(/^\uFEFF?\d{4}-\d{2}-\d{2}T[^\s]+\s(.*)$/);return{index,body:m?m[1]:null};});
 const starts=lines.filter(x=>x.body==="{");need(starts.length===1,"one complete raw public result beginning");
 const start=starts[0].index,end=lines.find(x=>x.index>start&&x.body==="}")?.index;
 need(end!==undefined&&lines.slice(start,end+1).every(x=>x.body!==null),"whole original timestamp-prefixed JSON through EOF");
 const launcherRaw=lines.slice(start,end+1).map(x=>x.body).join("\n")+"\n",parsed=parse(launcherRaw),value=parsed.value;
 const invocationRows=lines.filter(x=>x.body?.startsWith('{"actual_launcher_result":'));
 need(invocationRows.length===1,"one complete original invocation record");
 const invocationRaw=invocationRows[0].body+"\n",invocation=parse(invocationRaw).value;
 need(equal(I.identity(launcherRaw),invocation.actual_launcher_result)&&equal(I.identity(launcherRaw),{bytes:563079,sha256:"8b65e1792931de4c6d1a0bf3c35dd78a02f04df92fc07401d61539ece6f4215d"}),"all563079 original result bytes equal actual producer identity");
 need(parsed.stats.exact_unsafe_integer_tokens===4&&parsed.stats.all_unsafe_numeric_lexemes_preserved===true,"all four original nanosecond integers retained exactly");
 need(invocation.schema==="heptatorch.public-current3908.actual-cli-invocation.v1"&&invocation.returncode===0&&invocation.context.GITHUB_RUN_ID==="50553892940"&&invocation.context.GITHUB_SHA===run.head_sha&&invocation.context.GITHUB_JOB==="tensor"&&invocation.context.GITHUB_RUN_ATTEMPT==="1"&&invocation.context.GITHUB_REPOSITORY==="TrillionniumFoundation/HeptaTorch","actual ordinary CLI invocation and same official context");
 need(invocation.argv[4].endsWith("/tools/runtime_cli/current.py")&&invocation.argv[5]==="--profile"&&invocation.argv[6]==="main3908"&&invocation.elapsed_nanoseconds==="223350712603","ordinary public entry and lossless actual elapsed duration");
 need(value.schema==="heptatorch.public-current-native.result.v1"&&value.status==="PASS_CURRENT3908_PUBLIC_DOUBLE_COLD_BUILD_ONLY"&&value.profile==="main3908"&&value.exit_status===0,"actual public3908 terminal success");
 need(equal(value.source,profile.source)&&equal(value.source,contract.candidate)&&equal(value.native,profile.native),"same complete3908 source and recorded full native image");
 const phases=["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold","custody"];
 need(value.phases.length===8&&equal(value.phases.map(x=>x.phase),phases),"all eight original phases in exact order");
 for(const row of value.phases){
  need(row.status==="PASS"&&row.returncode===0&&row.exit_status===0,"successful actual phase "+row.phase);
  need(row.argv[4].endsWith("/"+profile.controller)&&row.argv[row.argv.indexOf("--phase")+1]===row.phase&&row.argv[row.argv.indexOf("--root")+1]===value.output,"whole original controller command "+row.phase);
  need(row.cwd===row.argv[row.argv.indexOf("--base")+1],"original phase working directory "+row.phase);
 }
 need(value.units_per_cold===64&&value.fresh_runtime_children===130&&value.fresh_linker_children===8&&value.whole_cold_products_compared===132,"complete exact64-unit130-child132-product result");
 need(value.actual_ELF_relocation_rows_per_cold===32732&&value.all_source_call_sites===43583&&value.original_strict_global_relocation_limit===32768,"unchanged actual global relocation and source-call populations");
 for(const flag of ["runtime_qualified","application_executed","Torch_executed","full_pytorch_rewrite_complete","canonical_default_changed"])need(value[flag]===false,"actual build-only scope "+flag);
 const audits=value.complete_original_relocation_readbacks,stackCounts={};
 need(equal(Object.keys(audits),["a","b"]),"both complete original ELF and stack reader results");
 for(const side of ["a","b"]){
  const q=audits[side],stack=q.original_machine_stack,frames=q.complete_forwarder_frame_records;
  need(q.status==="PASS_COMPLETE_ACTUAL_ELF_ROWS_AND_ORIGINAL_MACHINE_STACK"&&q.actual_ELF_relocation_rows===32732&&q.all_source_calls===43583&&q.strict_limit===32768&&q.actual_ELF_relocation_rows<q.strict_limit,"original strict actual ELF readback "+side);
  need(equal(q.report,side==="a"?{bytes:4494586,sha256:"1d6436e6f31823b330baf141d8c2283f2172be1ab984a4102915b877aae21c52"}:{bytes:4494714,sha256:"0fc6066d3fc1fe8c16792c08e0497691430aa2e9ed4a0d572200e7d6c1ca7761"}),"complete original per-cold audit identity "+side);
  const paths=Object.entries(stack.per_function_path_bytes);stackCounts[side]=paths.length;
  need(paths.length===10017,"all original machine-path records "+side);
  let maximum=0;for(const [name,n]of paths){need(/^\d+:\d+$/.test(name)&&Number.isSafeInteger(n)&&n>=0&&n<=stack.maximum_path_bytes,"original whole machine-path bound "+side+"/"+name);maximum=Math.max(maximum,n);}
  need(maximum===stack.maximum_path_bytes&&stack.maximum_path_bytes===348544&&stack.required_stack_bytes===352640&&stack.required_stack_bytes===maximum+4096&&stack.reserved_helper_and_startup_bytes===4096&&stack.maximum_path_bytes<=contract.limits.stack_path_bytes&&stack.required_stack_bytes<=contract.limits.stack_bytes,"complete original stack maxima and unchanged budgets "+side);
  const names=frames.map(r=>r.complete_actual_record.name);
  need(frames.length===24&&new Set(names).size===24&&equal([...names].sort(),[...contract.complete_forwarder_names].sort()),"all actual24 forwarder frames "+side);
  for(const row of frames)need(row.complete_actual_record.imported===false&&row.complete_actual_record.decoded_frame===640&&row.complete_actual_record.size===162,"original complete local forwarding frame "+side+"/"+row.unit);
  const fact=value.image_physical_facts[side];need(equal(fact.identity,profile.native)&&fact.physical.length===7&&fact.physical[3]===14401536&&(fact.physical[2]&0o170000)===0o100000&&(fact.physical[2]&0o111)!==0&&fact.physical[6]===1,"whole recorded executable and complete physical tuple "+side);
 }
 need(equal(audits.a.original_machine_stack,audits.b.original_machine_stack)&&equal(audits.a.complete_forwarder_frame_records,audits.b.complete_forwarder_frame_records),"both complete original stack and forwarding records equal");
 need(!equal(value.image_physical_facts.a.physical.slice(0,2),value.image_physical_facts.b.physical.slice(0,2)),"independently created executable files");
 need(lines.filter(x=>x.body==="PASS_FINITE_PUBLIC_TENSOR_BOTH_COLD_APPLICATIONS").length===1&&lines.filter(x=>x.body==="PASS_FINITE_PUBLIC_TENSOR_MAIN3908_SOURCE_OWNED_API").length===1,"original application and full readback status lines retained without inferring their file bytes");
 const terminals=[];for(const line of lines){if(line.body?.startsWith("{")&&line.body!=="{"){try{const v=JSON.parse(line.body);if(v.status)terminals.push(v);}catch{}}}
 const transport=terminals.find(x=>x.status==="PASS_COMPLETE_EXPLICIT_REPORT_WINDOWS");
 need(transport&&transport.original_global_encoded_cap===4194304&&transport.original_global_encoded_characters===6726384&&transport.original_global_predicate_passed===false&&transport.original_failure_reclassified===false,"original global transport refusal preserved beside complete bounded windows");
 need(artifacts.total_count===2&&artifacts.artifacts.length===2,"both complete original evidence descriptors");
 const expectedArtifacts=[{id:17337316089,name:"hia-public-tensor-main3908-native-50553892940-1",bytes:142128634,sha256:"95691a3ce586e93ae04c585771240cdfeafc0d01176c7ef2217ab437dfb461bc"},{id:17337097402,name:"hia-public-dtype-frontend-50553892940-1",bytes:1634123692,sha256:"46eba6e4270199d3201589461d6bbf712f57a5057157bddd3a23e01f9a3c1c59"}];
 for(const [i,e] of expectedArtifacts.entries()){const a=artifacts.artifacts[i];need(a.id===e.id&&a.name===e.name&&a.size_in_bytes===e.bytes&&a.digest==="sha256:"+e.sha256&&a.expired===false&&a.workflow_run.id===run.id&&a.workflow_run.head_sha===run.head_sha,"complete official original artifact "+e.name);}
 const archive=terminals.filter(x=>x.status==="PASS_COMPLETE_MODE_PRESERVING_ARCHIVE_READBACK");need(archive.length===1&&archive[0].archive_sha256==="9c8442a0a181200caf1cad346aea73e17d2633510296bb6c21236977b326000a"&&archive[0].full_payload_bytes===4159221547&&archive[0].members===44386&&archive[0].qualification==="transport-only","complete original full archive summary");
 const dtype=terminals.filter(x=>x.status==="PASS_COMPLETE_ORIGINAL_DTYPE_PUBLIC_ENTRY_TWO_COLD_AND_SCOPED_PICKLE");need(dtype.length===1&&dtype[0].actual_public_argument_rows===60372&&dtype[0].actual_property_observations===658&&dtype[0].actual_object_controls===2504&&dtype[0].actual_surviving_owner_modes===8&&dtype[0].actual_pickle_value_protocol_pairs===684&&dtype[0].actual_pickle_type_protocol_pairs===12&&dtype[0].actual_owned_processes===6&&dtype[0].full_frontend_qualified===false,"complete printed original dtype summary and finite boundary");
 return{launcherRaw,invocationRaw,review:{schema:"heptatorch.public-tensor3908.complete-terminal-and-original-launcher-receipt.v1",status:"PASS_COMPLETE_ACTUAL_PUBLIC3908_RESULT_AND_ORIGINAL_RELOCATION_STACK_READBACK",run:run.id,job:job.id,head:run.head_sha,original_launcher:I.identity(launcherRaw),original_invocation:I.identity(invocationRaw),original_source:value.source,original_native:value.native,actual_phase_count:8,historical_CPython_launcher_tests_transferred:false,original_machine_path_records_per_image:stackCounts,original_forwarder_records_per_image:24,actual_external_relocations_per_image:32732,strict_limit:32768,whole_cold_products_compared:132,original_physical_numeric_parse:parsed.stats,actual_original_transport_terminal:transport,complete_artifact_metadata:artifacts,complete_original_archive_summary:archive[0],complete_printed_dtype_summary:dtype[0],complete_original_step_records:job.steps,complete_original_artifact_payload_received_here:false,whole_native_ELF_bytes_received_here:false,actual_original_Tensor_application_steps_succeeded:true,complete_Tensor_application_reports_received_here:false,complete_Tensor_wire_journal_and_Owner_bytes_received_here:false,independent_Tensor_numerical_qualification:false,prior_test_or_native_qualification_transferred:false,canonical_default_changed:false,full_pytorch_rewrite_complete:false,check_count:checks.length,complete_checks:checks}};
}