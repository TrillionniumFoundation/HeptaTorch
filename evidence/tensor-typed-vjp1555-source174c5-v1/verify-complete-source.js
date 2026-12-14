return function verify(){
const s=load("vjp1555_source_semantic_objects"),plan=load("vjp1555_source_physical_plan").value,report=s.report,Q=s.contract.planned_namespace,payload=load("vjp1555_frozen_source_payload"),copies=load("vjp1555_frozen_SOURCE_expected_copies");
const cfg=JSON.parse(load("vjp1555_source_body_source-config.json").raw),pack=JSON.parse(load("vjp1555_source_body_package-source-manifest.json").raw),fn=JSON.parse(load("vjp1555_source_body_function-identities.json").raw),inventory=JSON.parse(load("vjp1555_source_body_input-inventory.json").raw);
const names=plan.rows.map(r=>r.name).filter(n=>!["aggregate.hepta","parent1542.hepta"].includes(n));
if(names.length!==14||plan.rows.length!==16)throw Error("fixed14 metadata plus two whole source info");
const bodies=[];
for(const original of plan.rows){
 const r={...original};
 if(r.name==="report.json"){
  if(r.bytes!==null||r.sha256!==null||r.mode!==420)throw Error("retain original explicitly unbound report plan");
  r.bytes=17067;r.sha256="b032b8be333eccf657206556b53f074fa305db73c375acf72cb49bff1a9c31cc";
 }
 const info=load("vjp1555_source_info_"+r.name);
 if(!info||info.value.path!==r.path||info.value.size!==r.bytes||info.value.sha256!==r.sha256||info.value.mode!==r.mode||info.value.metadata.link_count!==1)throw Error("all16 exact info "+r.name);
 if(!names.includes(r.name))continue;
 const b=load("vjp1555_source_body_"+r.name);
 if(!b||h.pin(b.raw).sha256!==r.sha256||b.pin.bytes!==r.bytes||b.version!==info.value.version)throw Error("all14 complete bodies "+r.name);
 bodies.push(b);
}
if(h.canonical(report)!==h.canonical(load("vjp1555_source_stdout_report").value)||cfg.source_contract_sha256!==load("vjp1555_source_body_source-contract.json").pin.sha256||cfg.source_build_contract_sha256!==load("vjp1555_source_body_source-build-contract.json").pin.sha256||h.canonical(cfg.copy_files)!==h.canonical(copies))throw Error("actual stdout/stdin/contracts/copies");
const expected={...copies,...payload.inline_files};
if(Object.keys(copies).length!==175||Object.keys(payload.inline_files).length!==41||Object.keys(expected).length!==216||pack.length!==216)throw Error("full216 expected union");
const seen=new Set();
for(const row of pack){
 const p=expected[row.path];
 if(!p||seen.has(row.path)||row.source_path!==Q+"/"+row.path||["bytes","sha256","git_blob_sha1","mode"].some(k=>row[k]!==p[k]))throw Error("whole package endpoint "+row.path);
 seen.add(row.path);
 if(row.path!=="source-contract.json"&&(s.contract.local_inputs[row.path]!==row.sha256||s.contract.local_modes[row.path]!==row.mode))throw Error("all215 contract endpoints");
 const pr=s.proof.inputs[row.source_path],ir=inventory[row.source_path];
 if(!pr||pr.bytes!==row.bytes||pr.sha256!==row.sha256||!ir||ir.bytes!==row.bytes||ir.sha256!==row.sha256||ir.mode!==row.mode)throw Error("proof/inventory exact current source");
}
for(const[name,row]of Object.entries(payload.inline_files)){const p=h.pin(row.text);if(p.bytes!==row.bytes||p.sha256!==row.sha256||p.git_blob_sha1!==row.git_blob_sha1)throw Error("frozen inline source");}
if(fn.length!==1555||new Set(fn.map(r=>r.name)).size!==1555||fn.filter(r=>r.unchanged).length!==1541||fn.filter(r=>r.added).length!==13||fn.filter(r=>!r.unchanged&&!r.added).length!==1||fn.filter(r=>!r.unchanged&&!r.added)[0].name!=="command")throw Error("full function census");
if(report.source_variants!==14||report.source_identity_refusals!==28||report.captured_identity_positive_checks!==2||report.typed_SSA_bodies!==14||s.controls.controls.length!==14||s.controls.controls.reduce((n,r)=>n+r.refusals.length,0)!==28||s.typed.checked_bodies.length!==14||s.typed.functions!==1555)throw Error("full14/28/2");
if(load("vjp1555_source_body_typed-ssa14.json").raw!==payload.inline_files["frozen1555/local-ssa1555-v1.json"].text)throw Error("whole frozen SSA unchanged");
const manifest=JSON.parse(load("vjp1555_source_body_partition/manifest.json").raw),partition=JSON.parse(load("vjp1555_source_body_partition/partition.json").raw);
if(h.canonical(manifest)!==h.canonical(s.build.expected_manifest)||manifest.units.length!==30||report.partition_units!==30||h.canonical(partition.summary)!==h.canonical(report.partition_summary)||h.canonical(s.build.limits)!==h.canonical(report.fixed_limits))throw Error("whole exact partition/build contract");
return {schema:"heptatorch.nativeops.own1555.actual174c5-complete-metadata-validation.v2",status:"PASS_14_WHOLE_METADATA_AND16_INDEPENDENT_INFOS",job_id:"1a2738b5e43-10ced-174c5",metadata_files:14,metadata_bytes:bodies.reduce((n,b)=>n+b.pin.bytes,0),independent_file_infos:16,frozen_source_package_files:216,copied_sources:175,inline_sources:41,local_contract_pins:215,source_proof_current_inputs:216,complete_actual_input_inventory_rows:Object.keys(inventory).length,functions:1555,unchanged_parent_functions:1541,changed_parent_functions:1,added_functions:13,source_variants:14,identity_refusals:28,positive_checks:2,SSA_bodies:14,own_partition_units:30,complete_actual_report_equals_original_stdout:true,complete_source_config_equals_original_stdin:true,raw_large_integer_versions_retained:true,aggregate_and_parent_physical_bodies_retransported:false,aggregate_and_parent_independent_whole_infos_positive:true,source_frozen_aggregate_Git:s.build.candidate,parent_frozen_Git:s.build.parent,compiler_native_Torch_reference_executed:false};
};