"use strict";
async function replayFixedTorchMseSemantics(input,readRaw,U,G,capture) {
 const checks=[],read_rows=[],complete_results={};
 function need(value,label){checks.push({label,passed:!!value});if(!value)throw new Error(label);}
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 need(input.schema==="heptatorch.f64-mean-mse.source-replay-input.v1","exact replay input schema");
 need(input.entries.length===9&&new Set(input.entries.map(x=>x.role)).size===9,"complete nine-source input roster");
 const rawByRole={};
 const reads=await Promise.allSettled(input.entries.map(async row=>{
  const raw=await readRaw(row.pin);const actual=identity(raw);
  for(const key of ["blob_sha","bytes","sha256"])if(actual[key]!==row.pin[key])throw new Error("whole input "+row.role+" "+key);
  return{role:row.role,raw,identity:actual};
 }));
 for(let i=0;i<reads.length;i++){
  const r=reads[i];
  if(r.status!=="fulfilled")throw r.reason;
  rawByRole[r.value.role]=r.value.raw;read_rows.push({role:r.value.role,...r.value.identity});
 }
 const population=JSON.parse(rawByRole.population),evidence=JSON.parse(rawByRole.source_evidence);
 need(population.case_count===21&&population.cases.length===21,"complete new 21 cases");
 const classes={};for(const row of population.cases)classes[row.native_scope]=(classes[row.native_scope]||0)+1;
 need(classes.CURRENT_CONTIGUOUS_F64_MSE_CANDIDATE===15&&classes.MEAN_REDUCTION_COMPONENT_REFERENCE===5&&classes.REFERENCE_ONLY_NONCONTIGUOUS_NATIVE_PENDING===1,"15 candidate plus 5 mean component plus 1 noncontiguous reference");
 need(population.scope.old_population_files_changed===0&&population.scope.old_populations_preserved.public===135&&population.scope.old_populations_preserved.cumsum_typed===126,"old135/126 populations explicitly preserved");
 const training=population.cases.find(x=>x.operation==="linear_mse_adamw_two_steps");
 need(training&&training.steps.length===2&&training.weight.shape.join(",")==="1,2"&&training.bias.shape.join(",")==="1","exact two-step F64 Linear training design");
 for(const [i,step] of training.steps.entries())for(const role of ["input","target"]){
  const x=step[role];need(x.shape.reduce((a,b)=>a*b,1)===x.words.length&&x.words.every(w=>/^[0-9a-f]{16}$/.test(w)),"complete training step "+i+" "+role);
 }
 need(evidence.originals.length===15&&evidence.sections.length===24,"15 original upstream files and 24 complete source sections");
 const refs=["31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457","d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"].sort();
 for(const row of evidence.originals)need(row.repository==="pytorch/pytorch"&&JSON.stringify(row.refs.slice().sort())===JSON.stringify(refs)&&row.both_fixed_ref_files_entirely_identical&&row.HeptaTorch_blob_copy_created===false,"two fixed upstream refs "+row.path);
 for(const row of evidence.sections){
  const actual=identity(row.complete_raw);
  need(actual.blob_sha===row.blob_sha&&actual.sha256===row.sha256&&actual.bytes===row.bytes&&row.byte_end-row.byte_start===row.bytes,"complete source section "+row.label);
 }
 const section=name=>evidence.sections.find(x=>x.label===name).complete_raw;
 need(section("CPU mean_out whole function").includes("at::sum_out(result_temp, self, opt_dim, keepdim, sum_out_dtype).div_(dim_prod);"),"CPU mean sum then divide");
 need(section("MSE CPU backward scalar/vector full function").includes("scalar_val * (self_val - t1_val) * t2_val"),"direct backward multiplication order");
 need(section("derivative_mse_loss(").includes("mse_loss_backward(grad, target, self, reduction)"),"target independently swaps input operands");
 need(section("SavedVariable unpack full function").includes("saved_version_ != current_version"),"original Saved version comparison retained as required semantics");
 need(section("exact parallel grain constant").includes("GRAIN_SIZE = 32768"),"parallel crossover exact original constant");
 const ref=rawByRole.reference;
 need(ref.includes('TORCH_GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"')&&ref.includes("torch.version.git_version == TORCH_GIT"),"future observer exact Torch revision guard");
 need(ref.includes("output.backward(seed)")&&ref.includes("target = source.detach().requires_grad_(True)")&&ref.includes("destination.copy_(replacement)"),"actual reference seed/alias/mutation operations present");
 need(ref.includes("prediction.retain_grad()")&&ref.includes("optimizer.step()")&&ref.includes('set(state) == {"step", "exp_avg", "exp_avg_sq"}'),"full two-step state and retained prediction observations");
 need(ref.includes('"numeric_qualified_by_observer": False')&&ref.includes('"wheel_or_environment_admitted_by_observer": False'),"observer alone does not qualify native or environment");
 const old=JSON.parse(rawByRole.interpreter_derivation);
 need(old.parse_function.complete_raw===rawByRole.hia_peer.slice(rawByRole.hia_peer.indexOf(" function parseFunction("),rawByRole.hia_peer.indexOf("\n function invoke("))),"old actual HIA parser copied completely");
 let reverse=old.invoke.complete_after;
 for(const edit of old.invoke.edits.slice().reverse()){
  need(reverse.split(edit.after).length===2,"unique exact interpreter inverse");
  reverse=reverse.replace(edit.after,edit.before);
 }
 need(reverse===old.invoke.complete_before,"interpreter inverse restores exact original body");
 function record(label,value){
  complete_results[label]=JSON.parse(JSON.stringify(value));
  if(capture)capture(label,value);
 }
 const models=new Function(rawByRole.models+";return runFixedTorchMeanMseModels;")();
 let sourceReturn;try{sourceReturn=models(population);}catch(error){record("source_model_failure",{name:error.name,message:error.message,stack:error.stack});throw error;}
 record("complete_source_model_return",sourceReturn);
 need(JSON.stringify(sourceReturn)===JSON.stringify(JSON.parse(rawByRole.expected_models)),"complete independent IEEE source-model return equal");
 const hia=new Function(rawByRole.hia_peer+";return runMseHiaArithmeticPeer;")();
 let hiaReturn;try{hiaReturn=hia(JSON.parse(rawByRole.component));}catch(error){record("hia_model_failure",{name:error.name,message:error.message,stack:error.stack,complete_partial_result:error.complete_partial_result||null});throw error;}
 const hiaCapture={returned:hiaReturn,thrown:null};record("complete_hia_peer_capture",hiaCapture);
 need(JSON.stringify(hiaCapture)===JSON.stringify(JSON.parse(rawByRole.expected_hia_capture)),"complete actual-body NON_NATIVE peer capture equal");
 return{schema:"heptatorch.f64-mean-mse.complete-source-replay.v1",status:"PASS_SOURCE_ONLY",source_checks:checks.length,complete_checks:checks,complete_read_inputs:read_rows,complete_results,case_scopes:classes,model_checks:sourceReturn.checks,arithmetic_peer_assertions:hiaReturn.checks,arithmetic_peer_scenarios:hiaReturn.cases,CPython_executed:false,Torch_executed:false,native_executed:false,old135_or126_rerun:false,upstream_whole_file_reads_repeated:false,upstream_scope:"Stored exact excerpts/identities reverified; original 30 full official reads occurred during initial SOURCE research.",reference_worker_integration:"PENDING",current_image_qualified:false};
}
