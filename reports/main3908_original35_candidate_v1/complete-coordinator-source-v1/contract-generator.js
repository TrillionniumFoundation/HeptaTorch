function generateMain3908CompleteCoordinatorContract(input,U) {
 const need=(v,m)=>{if(!v)throw Error("complete35 contract: "+m);};
 const pin=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const valid=p=>Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256);
 const path=n=>typeof n==="string"&&n.length>0&&!n.startsWith("/")&&!n.includes("\\")&&n.split("/").every(x=>x&&x!=="."&&x!=="..");
 need(input.schema==="heptatorch.main3908.original35.complete-coordinator-contract-input.v1","input schema");
 need(U.identity(input.complete_original_plan).bytes===13664&&U.identity(input.complete_original_plan).sha256==="16a3992c146b44abc81e03d5fc65fe9cfc4e9476cd7fc8b91259c7dcc8004c76","whole canonical qualification plan");
 const plan=JSON.parse(input.complete_original_plan);
 need(plan.required_functions===800&&plan.required_units===15&&plan.required_groups===35&&plan.required_cases===16365,"unchanged canonical800 population");
 const groups=Object.keys(plan.required_suites);
 need(groups.length===35&&Object.values(plan.required_suites).reduce((a,b)=>a+b,0)===16365&&plan.required_f64_view_gate.cases===1124&&plan.required_f64_view_gate.native_sessions===1175,"whole original numerical obligations");
 const roles={inherited_candidate87:[],published_generator19:[],new_coordinator:[]},files={};
 for(const[role,rows,count]of [["inherited_candidate87",input.published_candidate87,87],["published_generator19",input.published_generator19,19]]){
  need(Array.isArray(rows)&&rows.length===count,role+" complete count");
  for(const row of rows){need(path(row.path)&&valid(row)&&!files[row.path],role+" unique whole source");files[row.path]=pin(row);roles[role].push(row.path);}
 }
 for(const row of input.complete_new_files){
  need(path(row.path)&&valid(row)&&!files[row.path]&&typeof row.complete_raw==="string","new complete production file");
  const observed=U.identity(row.complete_raw);
  need(observed.bytes===row.bytes&&observed.sha256===row.sha256,"new production whole identity");
  files[row.path]=pin(row);roles.new_coordinator.push(row.path);
 }
 need(roles.new_coordinator.length===11,"eleven complete new production members before self-bound contract/workflow");
 const repair=input.complete_existing_boundary_repair;
 need(repair.path==="tests/main3908_original35_candidate_v1/current_runtime_resources/qualify.py"&&valid(repair),"one explicit inherited full-proof serialization repair");
 const oldPin=files[repair.path],newPin=pin(repair);
 const repairLedgerPath="tests/main3908_original35_candidate_v1/coordinator-resource-proof-edits.json";
 const repairLedger=JSON.parse(input.complete_new_files.find(x=>x.path===repairLedgerPath).complete_raw);
 need(oldPin.sha256===repairLedger.original.sha256&&oldPin.bytes===repairLedger.original.bytes&&
      newPin.sha256===repairLedger.current.sha256&&newPin.bytes===repairLedger.current.bytes&&
      U.identity(repairLedger.complete_before).sha256===oldPin.sha256&&
      U.identity(repairLedger.complete_after).sha256===newPin.sha256,"entire inherited before/current source identities");
 const edits=repairLedger.complete_edits;
 need(edits.length===1&&edits[0].count===1&&repairLedger.complete_before.split(edits[0].before).length-1===1&&
      repairLedger.complete_before.replace(edits[0].before,edits[0].after)===repairLedger.complete_after&&
      repairLedger.complete_after.replace(edits[0].after,edits[0].before)===repairLedger.complete_before,
      "one entire inherited source edit and inverse");
 files[repair.path]=newPin;
 const originals={};
 for(const name of Object.keys(input.original_files).sort()){
  const row=input.original_files[name];need(path(name)&&valid(row)&&!files[name],"separate original source identity");
  originals[name]=pin(row);
 }
 const names=Object.keys(files).sort(),packageFiles=Object.fromEntries(names.map(n=>[n,files[n]]));
 need(!names.includes("tests/main3908_original35_candidate_v1/coordinator-contract.json"),"no circular contract self pin");
 for(const n of ["tests/qualify_current_runtime.py","validation/current-runtime800/qualification-plan.json","tools/current_runtime/qualification.py","tests/pytorch_oracle.py","tests/pytorch_cpu_generator_oracle.py","compatibility/pytorch-oracle-lock.json","compatibility/upstream-lock.json"])need(originals[n],"complete original "+n);
 const contract={schema:"heptatorch.main3908.original35.complete-coordinator-source-contract.v1",
  status:"SOURCE_ONLY_PENDING_COMPLETE_CPYTHON_PREFLIGHT_AND_ACTUAL_GENERATOR_PREREQUISITES",
  canonical_parent:"5d19332f36bbc7b6a8193c1098c64d0bc96ec287",
  candidate_profile:"main3908",
  candidate_source:{bytes:12839315,sha256:"b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"},
  candidate_native:{bytes:14401536,sha256:"29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166"},
  candidate_functions:3908,candidate_units:64,candidate_calls:43583,candidate_actual_relocations:32732,
  original_groups:groups,original_comparisons:plan.required_suites,original_comparison_total:16365,
  separate_F64_view_comparisons:1124,separate_F64_view_native_sessions:1175,
  canonical800_modified:false,original_numeric_or_resource_predicates_modified:false,
  historical_qualification_transferred:false,Generator_actual_source_and_preparation_required:true,
  source_preflight:{path:"tools/current_runtime/main3908_original35_qualification_v1/complete-source-check.py",native_enabled:false,reference_execution_enabled:false},
  file_roles:roles,package_files:packageFiles,original_files:originals,
  complete_existing_boundary_repairs:[{path:repair.path,original:oldPin,current:newPin,ledger:files[repairLedgerPath]}],
  unchanged_existing_source_files:105,explicitly_repaired_existing_source_files:1,
  current_source_file_count:names.length,original_source_file_count:Object.keys(originals).length,
  complete_source_file_count:names.length+Object.keys(originals).length,
  complete_source_bytes:[...Object.values(originals),...Object.values(packageFiles)].reduce((s,x)=>s+x.bytes,0),
  original_file_scope:"Complete before-coordinator dependencies from the recorded published packages. Only the three explicit canonical beforeimages are independently checked at canonical_parent; later Generator source dependencies retain their separate publication lineage.",
  source_publications:input.source_publications,
  runtime_status:"HOLD_COMPLETE_GENERATOR_ACTUAL_SOURCE_AND_NINE_PREPARATIONS_REQUIRED",
  private_Generator_run:{controller:"tools/current_runtime/main3908_original35_qualification_v1/generator-run.py",
    interpreter:"original explicit torch_python",flags:["-B"],original_run_timeout_seconds:600,
    original11_provenance_before_native_case_loop:true,original_numeric_phase_bodies_unchanged:true,
    separate_isolated_CPython_phases:["source","prepare","qualify","custody"],
    separate_controller_timeout_seconds:{qualify:600,custody:600},preparation_outer_deadline_invented:false},
  source_preflight_result_limits:{inline_complete_report_bytes:1048576,whole_report_written_first:true},
  native_executed_during_generation:false,Torch_executed_during_generation:false,
  original_numeric_qualification_granted:false};
 return{contract,raw:JSON.stringify(contract,null,2)+"\n"};
}