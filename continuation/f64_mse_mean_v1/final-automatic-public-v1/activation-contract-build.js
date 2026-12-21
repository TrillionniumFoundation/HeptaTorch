"use strict";
function createMseActivationContract(U,G){
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)}),clone=x=>JSON.parse(JSON.stringify(x));
 const canonical=x=>Array.isArray(x)?x.map(canonical):(x&&typeof x==="object")?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),pair=p=>({bytes:p.bytes,sha256:p.sha256});
 async function build(fixed,readWhole,capture){
  const checks=[],inputs=[],seen=new Map(),need=(x,l)=>{checks.push({label:l,passed:!!x});if(!x)throw Error("MSE activation C: "+l);};
  async function read(p,l){need(p&&typeof p.path==="string"&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&/^[0-9a-f]{64}$/.test(p.sha256),"exact input pin "+l);
   const raw=await readWhole(p,l);need(eq(id(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole "+l);
   need(!seen.has(p.path)||eq(id(raw),seen.get(p.path)),"one physical identity "+p.path);seen.set(p.path,id(raw));inputs.push(p);return raw;}
  const before=await read(fixed.parent_contract,"complete original automatic contract"),old=JSON.parse(before),A=clone(old);
  const P=JSON.parse(await read(fixed.public_contract,"complete final public contract"));
  const I=JSON.parse(await read(fixed.reporting_interface,"complete explicit reporting lineage interface"));
  const D=JSON.parse(await read(fixed.source_input_sets,"full exact SOURCE input descriptors"));
  const N=JSON.parse(await read(I.native_contract,"immutable actual3991 native template"));
  const S=JSON.parse(await read(I.source_contract,"explicit current reporting source contract"));
  A.workflow=".github/workflows/hia-public-training3991-mse-native.yml";A.source_kind="training3991msejoint";
  A.source=pair(I.source);A.source_definition_publication=fixed.source_publication;
  A.local_inputs=clone(fixed.local_inputs);A.dependencies={...old.dependencies,...clone(fixed.dependency_successors)};
  A.required_source_reports.complete_artifact_files=75;
  A.immutable_limits.actual_source_external_calls=32313;A.immutable_limits.Owner_probe_external_calls=32320;
  A.complete_source_interface=P.complete_lowlevel_interface;
  A.complete_SOURCE_input_counts=Object.fromEntries(["current_source_report","parent3963_source_report","parent3960_source_report","consumer_source_report","complete_checkout_closure"].map(k=>[k,D[k].count]));
  A.complete_preparation_repository_inputs=D.preparation_repository_inputs;
  A.complete_preparation_input_counts={repository:D.preparation_repository_inputs.length,generated:D.preparation_generated_input_paths.length};
  A.reporting_chain={source_reporting_successor:S.reporting_successor,executed_parent3963_checker:S.reporting_successor.parent_reporting_checker,additional_preparation_repository_inputs:D.additional_preparation_repository_inputs,all_historical_checker_paths_preserved:true,all_original_strict_report_predicates_preserved:true};
  A.complete_source_artifact_paths=["public/source.json",...D.preparation_output_paths.map(p=>"native/"+p)];
  A.standalone_consumer_collection_relation={complete_declared_inventory:I.reporting_inputs,standalone_role:"consumer/consumer-source-report.json",combined_public_role:"public/source.json",all74_native_paths_unchanged:true,standalone_consumer_report_not_claimed_as_public_execution:true};
  A.additional_native_gate={...old.additional_native_gate,entry:A.dependencies.cumsum_gate_runner,image_binding:A.dependencies.cumsum_image_binding,new_native_steps:44,actual_additional_cases:0};
  A.MSE_native_gate={entry:A.dependencies.MSE_supervisor,worker:A.dependencies.MSE_worker,wire_reader:A.dependencies.MSE_wire_reader,fixed_reference_population:21,native_MSE_cases:15,shared_parameter_cases:1,comparisons:30,shared_comparisons:2,supervised_processes:6,requires_original135_comparisons:270,requires_separate126_comparisons:252,actual_comparisons:0,classification:"SAME_NEW_IMAGE_FINITE_MSE_GATE_ACTUAL_PENDING"};
  A.source_reconstruction={...old.source_reconstruction,interface:fixed.reporting_interface,source:pair(I.source)};
  A.activation_protocol=old.activation_protocol.map(s=>s.replaceAll("unified3963","unified3991"));
  A.activation_protocol.push("only after the complete original135 and separate126 terminals, run15 MSE and1 shared-Parameter cases against the same two admitted images");
  A.activation_protocol.push("the MSE fixed lane4 and one-thread reference profile is enforced through immutable source and private-wheel provenance; no Python tensor backend is substituted");
  need(eq(A.source,N.candidate_source)&&eq(A.source,P.candidate_source)&&eq(A.source,S.source),"one exact pair source across all consumers");
  need(eq(A.dependencies.source_contract,I.source_contract)&&eq(A.dependencies.hia_checker,I.source_checker)&&eq(A.dependencies.native_template,I.native_contract),"actual reporting execution identities");
  need(eq(A.dependencies.interface_contract,fixed.public_contract)&&eq(pair(A.dependencies.package_template),pair(I.native_contract)),"public and immutable package template");
  need(eq(A.complete_SOURCE_input_counts,{current_source_report:273,parent3963_source_report:248,parent3960_source_report:164,consumer_source_report:24,complete_checkout_closure:288}),"complete exact current and historical SOURCE population");
  need(A.complete_preparation_input_counts.repository===87&&A.complete_preparation_input_counts.generated===66,"real87 source and66 materialized preparation inputs");
  need(A.complete_source_artifact_paths.length===75&&new Set(A.complete_source_artifact_paths).size===75&&D.preparation_output_paths.length===74,"whole public1 plus native74 artifact population");
  need(A.native_image===null&&A.native_qualification_granted===false&&N.native_execution_enabled===false&&N.actual_source_qualification===null,"immutable SOURCE templates grant no native result");
  need(eq(A.activation_changes,["native_execution_enabled","actual_source_qualification","status"])&&A.original_source_steps===3&&A.original_source_minutes===15&&A.original_native_steps===42&&A.original_native_minutes===360,"all original timing, steps, and three active fields");
  for(const key of["schema","repository","ref","exact_context","qualification","complete_population_order","complete_population_counts","source_receipt_logical_file_policy"])need(eq(A[key],old[key]),"unchanged original "+key);
  for(const key of["external_calls","complete_reference_cases","complete_native_comparisons","blob_bytes","file_bytes","source_tree_bytes","HTTP_bytes","source_report_file_bytes"])need(A.immutable_limits[key]===old.immutable_limits[key],"unchanged hard bound "+key);
  for(const [k,p]of Object.entries(A.local_inputs))await read(p,"actual automatic program "+k);
  for(const [k,p]of Object.entries(A.dependencies))await read(p,"actual automatic dependency "+k);
  const changes=[];for(const key of new Set([...Object.keys(old),...Object.keys(A)])){if(!eq(old[key],A[key]))changes.push({field:key,before_present:Object.hasOwn(old,key),after_present:Object.hasOwn(A,key),before:old[key]??null,after:A[key]??null});}
  const restored=clone(A);for(const e of changes.slice().reverse()){if(e.before_present)restored[e.field]=e.before;else delete restored[e.field];}
  need(eq(restored,old),"complete original automatic contract inverse");
  const raw=JSON.stringify(A,null,2)+"\n",after={path:"tools/public_tensor_training_f64_mse_main3908_v1/activation/contract.json",...id(raw)};
  const result={schema:"heptatorch.mse3991.complete-automatic-contract-construction.v1",source_only:true,fixed,complete_inputs:inputs,complete_checks:checks,checks:checks.length,complete_before:before,complete_after:raw,complete_top_level_edits:changes,after,actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false};
  const out=JSON.stringify(result,null,2)+"\n";if(capture)await capture("complete-automatic-contract-before-return",out);return out;
 }return{build};
}