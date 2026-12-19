function reviewPublic3908Actual(raws, profile, contract, parse, I) {
 "use strict";
 const checks=[];function need(ok,label){if(!ok)throw Error("public3908 actual: "+label);checks.push(label);}
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),run=JSON.parse(raws.run),jobs=JSON.parse(raws.jobs),artifacts=JSON.parse(raws.artifacts);
 const job=jobs.jobs.find(j=>j.id===155978326427);
 need(run.id===50550499199&&run.run_attempt===1&&run.head_sha==="54b6c4b63b0ff6b2c0ca5349d99b0a652028dc89"&&run.status==="completed"&&run.conclusion==="success","exact complete successful original run");
 need(job&&job.status==="completed"&&job.conclusion==="success"&&job.steps.every(s=>s.conclusion==="success"),"all complete ordinary workflow steps succeeded");
 const lines=raws.log.split("\n").map((line,index)=>{const m=line.match(/^\uFEFF?\d{4}-\d{2}-\d{2}T[^\s]+\s(.*)$/);return{index,body:m?m[1]:null};});
 const starts=lines.filter(x=>x.body==="{");need(starts.length===1,"one complete raw public result beginning");
 const start=starts[0].index,end=lines.find(x=>x.index>start&&x.body==="}")?.index;
 need(end!==undefined&&lines.slice(start,end+1).every(x=>x.body!==null),"whole original timestamp-prefixed JSON through EOF");
 const launcherRaw=lines.slice(start,end+1).map(x=>x.body).join("\n")+"\n",parsed=parse(launcherRaw),value=parsed.value;
 const invocationRows=lines.filter(x=>x.body?.startsWith('{"actual_launcher_result":'));
 need(invocationRows.length===1,"one complete original invocation record");
 const invocationRaw=invocationRows[0].body+"\n",invocation=parse(invocationRaw).value;
 need(equal(I.identity(launcherRaw),invocation.actual_launcher_result)&&equal(I.identity(launcherRaw),{bytes:562837,sha256:"802d333ada38bd7027ce8cea5caf2deaa39de94b12ba28b8b647834a7d2f09be"}),"all562837 original result bytes equal actual producer identity");
 need(parsed.stats.exact_unsafe_integer_tokens===4&&parsed.stats.all_unsafe_numeric_lexemes_preserved===true,"all four original nanosecond integers retained exactly");
 need(invocation.schema==="heptatorch.public-current3908.actual-cli-invocation.v1"&&invocation.returncode===0&&invocation.context.GITHUB_RUN_ID==="50550499199"&&invocation.context.GITHUB_SHA===run.head_sha&&invocation.context.GITHUB_JOB==="native","actual ordinary CLI invocation and same official context");
 need(invocation.argv[4].endsWith("/tools/runtime_cli/current.py")&&invocation.argv[5]==="--profile"&&invocation.argv[6]==="main3908"&&invocation.elapsed_nanoseconds==="161266376937","ordinary public entry and lossless actual elapsed duration");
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
  need(q.report.bytes===4490041&&/^[0-9a-f]{64}$/.test(q.report.sha256),"complete original per-cold audit identity "+side);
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
 need(lines.some(x=>x.body==="Ran 21 tests in 0.481s")&&lines.some(x=>x.body==="OK"),"all21 actual CPython launcher tests before native entry");
 const terminals=[];for(const line of lines){if(line.body?.startsWith("{")&&line.body!=="{"){try{const v=JSON.parse(line.body);if(v.status)terminals.push(v);}catch{}}}
 const transport=terminals.find(x=>x.status==="PASS_COMPLETE_EXPLICIT_REPORT_WINDOWS");
 need(transport&&transport.original_global_encoded_cap===4194304&&transport.original_global_encoded_characters===6716016&&transport.original_global_predicate_passed===false&&transport.original_failure_reclassified===false,"original global transport refusal preserved beside complete bounded windows");
 need(artifacts.artifacts.length===1&&artifacts.artifacts[0].id===17334479087&&artifacts.artifacts[0].size_in_bytes===142333919&&artifacts.artifacts[0].digest==="sha256:86574303e91b9cf2cc03f78b8e577ec38ddb15559b3c88a5d3dfaab8bbe35cfa","whole official finalized evidence artifact identity");
 return{launcherRaw,invocationRaw,review:{schema:"heptatorch.public-current3908.root-actual-result-receipt.v1",status:"PASS_COMPLETE_ACTUAL_PUBLIC3908_RESULT_AND_ORIGINAL_RELOCATION_STACK_READBACK",run:run.id,job:job.id,head:run.head_sha,original_launcher:I.identity(launcherRaw),original_invocation:I.identity(invocationRaw),original_source:value.source,original_native:value.native,actual_phase_count:8,actual_CPython_launcher_tests:21,original_machine_path_records_per_image:stackCounts,original_forwarder_records_per_image:24,actual_external_relocations_per_image:32732,strict_limit:32768,whole_cold_products_compared:132,original_physical_numeric_parse:parsed.stats,actual_original_transport_terminal:transport,complete_artifact_metadata:artifacts.artifacts[0],complete_original_artifact_payload_received_here:false,whole_native_ELF_bytes_received_here:false,actual_numerical_application_executed:false,canonical_default_changed:false,full_pytorch_rewrite_complete:false,check_count:checks.length,complete_checks:checks}};
}