function reviewMSE20WorkflowExtensionSource(input,bodies,H){
 const checks=[],reads=[],negative=[];
 function need(ok,name){if(!ok)throw Error("MSE20 workflow SOURCE review: "+name);checks.push(name);}
 function canon(v){if(Array.isArray(v))return v.map(canon);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])]));return v;}
 function same(a,b){return JSON.stringify(canon(a))===JSON.stringify(canon(b));}
 function triple(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
 function read(role){const p=input.roles[role],raw=bodies[p.blob_sha];need(typeof raw==="string"&&same(H.identity(raw),triple(p)),"whole "+role);reads.push(p);return raw;}
 function fn(raw,name){const start=raw.indexOf("function "+name+"(");need(start>=0,"complete function "+name);const rest=raw.slice(start),next=rest.slice(1).search(/\nfunction [A-Za-z0-9_]+\(/);return (next<0?rest:rest.slice(0,next+1)).replace(/\n+$/,"\n");}
 need(input.schema==="heptatorch.mse-binary-queue.workflow-extension-source-review-input.v1","input schema");
 const raw={},v={};for(const name of Object.keys(input.roles)){raw[name]=read(name);if(input.roles[name].path.endsWith(".json"))v[name]=JSON.parse(raw[name]);}
 const X=new Function(raw.program+";return {F:MSE20_FIXED,build:buildMSE20WorkflowExtension,inspect:inspectMSE20Base62,union:mse20Union,guard:mse20OutputGuard,steps:mse20Steps,runSize:mse20RunSize};")();
 need(typeof X.build==="function"&&typeof X.inspect==="function","real JavaScript program parses and exposes both entries");
 const F=X.F,D=v.diagnostic,P=v.public,T=v.typed,B=v.binding,ready=v.producer_ready,I=v.integration,protocol=v.protocol,derivation=v.derivation;
 need(same(F.code_ready,input.roles.producer_ready)&&same(F.code_roster,input.roles.producer_roster)&&same(F.integration,input.roles.integration),"frozen complete producer proof roles");
 need(same(ready.publication_body_roster,F.code_roster)&&same(ready.integration,F.integration),"producer final joins");
 for(const [role,p]of Object.entries(F.production)){
   need(v.producer_roster.files.some(row=>same(row,p))&&I.production.some(row=>same(row,p)),"whole producer roster/interface member "+role);
 }
 need(F.production.readback.blob_sha==="b384c5abea31cd340ab3ffbb63057fcbe6e389b4"&&F.production.builder.blob_sha==="adfabe280300aba12bf00b5b8f3ce2aeee9b56da","Root census correction is the sole fixed producer");
 need(F.expected_base_steps===62&&F.output_steps===64&&F.run_scalar_limit===21000,"exact base and final limits");
 need(same(protocol.builder,input.roles.program)&&protocol.entry==="buildMSE20WorkflowExtension(input, completeBodiesByCanonicalPath, H)","actual builder invocation");
 need(protocol.execution.base_steps===62&&protocol.execution.final_steps===64&&protocol.execution.new_steps===2&&protocol.execution.source_after_base_ordinal===19&&protocol.execution.actual_after_base_ordinal===53,"documented exact insertion positions");
 need(same(Object.keys(protocol.exact_late_roles).sort(),["base_downstream","base_workflow","binding","diagnostic","public","typed"]),"exact six actual late roles");
 need(same(protocol.fixed_complete_read_inputs,[F.code_ready,F.code_roster,F.integration,...Object.values(F.production)]),"all thirteen fixed complete reads");
 need(same(protocol.unchanged_logger,F.logger)&&F.logger.blob_sha==="ad3072820c4a03556f4570b4f74ed0122dea4a54","original complete failure-aware logger");
 need(D.schema==="heptatorch.mse-binary-queue.actual-diagnostic.v1"&&D.pending_image===false&&D.population===20&&D.comparisons===40&&D.processes===4&&D.numeric_processes===3,"actual Root-generated twenty-case declaration");
 need(D.actual_native_qualification===null&&D.actual_Torch_qualification===null,"actual D grants no execution qualification");
 need(same(D.public_installation_contract,input.roles.public)&&same(D.typed_gate_contract,input.roles.typed)&&same(D.image_binding,input.roles.binding),"actual P/T/B roles");
 need(same(P.source_contract,D.source_contract)&&same(P.native_contract,D.native_contract)&&same(P.native_template,D.native_template),"current public exact SOURCE/native/template");
 need(same(T.required_current_image.source_contract,D.source_contract)&&same(T.required_current_image.native_contract,D.native_contract)&&same(B.source_contract,D.source_contract)&&same(B.native_contract,D.native_contract),"typed binding actual image");
 need(B.source_publication_commit===D.source_publication_commit&&/^[0-9a-f]{40}$/.test(D.source_publication_commit),"actual supplied source commit");
 need(D.native_template.path!==D.native_contract.path&&same(triple(D.native_template),triple(D.native_contract)),"mutable path excluded through separate immutable template");
 need(Object.keys(D.production_files).length===7&&D.required_functions.length===7&&D.unchanged_saved_check.name==="f64binaryad_saved_check","seven Python and seven complete HIA obligations");
 for(const name of ["cases","common","worker","readback","run","check_source","reference_profile"]){const p=F.production[name];need(same(D.production_files[p.path],p),"actual D production "+name);}
 need(same(D.function_components,I.function_components)&&same(D.population_plan,F.production.plan),"complete fixed two components and unchanged plan");
 need(same(D.timeouts,{source:600,native:600,reference:600})&&same(D.boundaries.per_backend,{binary_nodes:20,MSE_nodes:20,backward_calls:21,explicit_seeds:10,permutation_views:2,no_grad_copies:2}),"real per-process limits and operation census");
 need(D.boundaries.Saved_refusals===2&&D.boundaries.Saved_expectation_checked_after_all_complete_observations===true,"Saved outcomes preserved for actual comparison");
 for(const name of ["diagnostic-sha256","output"])need(raw.check_source.includes('p.add_argument("--'+name+'"'),"real SOURCE CLI --"+name);
 need(raw.run.includes('p.add_argument("--diagnostic-sha256",required=True)')&&raw.run.includes('for name in ("installation","build","dtype-runtime","repository","reference-python","output"):'),"real runner actual CLI");
 for(const literal of ['C.admit(env,M,a.installation)','image["native_source_repository"]','"complete canonical CLI prerequisite "+name','"comparisons/complete40-before-equality.json"','report["failure"]=C.error(error)','C.write(out/"custody.json"'])need(raw.run.includes(literal),"real runner preserves "+literal);
 need(raw.check_source.includes('population=20,controls=6')&&raw.check_source.includes('population_controls=14')&&raw.check_source.includes('complete_module_controls'),'real SOURCE controls remain separately reported');
 for(const name of derivation.unchanged_helpers_after_only_identifier_renaming){
   const before=fn(raw.parent_program,"sub18"+name).replaceAll("sub18","mse20").replaceAll("SUB18_FIXED","MSE20_FIXED");
   need(before===fn(raw.program,"mse20"+name),"complete original helper unchanged "+name);
 }
 need(derivation.complete_parent_builder===fn(raw.parent_program,"buildSub18WorkflowExtension")&&derivation.complete_current_builder===fn(raw.program,"buildMSE20WorkflowExtension"),"complete builder before and after bodies");
 let forward=derivation.complete_parent_builder;
 for(const edit of derivation.ordered_unique_edits){need(forward.split(edit.before).length-1===edit.count,"source edit "+edit.before);forward=forward.split(edit.before).join(edit.after);}
 need(forward===derivation.complete_current_builder,"complete source builder forward");
 for(const edit of [...derivation.ordered_unique_edits].reverse()){need(forward.split(edit.after).length-1===edit.count,"source inverse "+edit.after);forward=forward.split(edit.after).join(edit.before);}
 need(forward===derivation.complete_parent_builder,"complete source builder inverse");
 for(const literal of [
  'source_after_base_step:19,actual_after_base_step:53','complete_base_steps_preserved:62','finalSteps[19].body===extra.source&&finalSteps[54].body===extra.actual',
  'finalSteps[55].body===base.steps[53].body','inverseText===rawWorkflow','JSON.stringify(inverseMap,null,2)+"\\n"===rawMap','i<62',
  'workflow.slice(0,finalSteps[0].start)===base.header','runs.every(x=>x.bytes<=21000)','archive_success_never_changes_runner_failure:true'
 ])need(raw.program.includes(literal),"complete preservation "+literal);
 const guardSource=X.guard(F.source_relative),guardActual=X.guard(F.actual_relative);
 for(const s of [guardSource,guardActual])for(const literal of ['runner = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)','root.resolve(strict=True) == root == expected','destination.parent == root','destination.resolve() == destination','not os.path.lexists(destination)'])need(s.includes(literal),"actual output guard "+literal);
 function reject(name,callback,expected){try{callback();}catch(error){need(error instanceof Error&&error.message.includes(expected),"rejected "+name);negative.push({name,complete_message:error.message,classification:"HOSTED_JS_SOURCE_OR_METADATA_REFUSAL_ONLY"});return;}throw Error("required refusal missing: "+name);}
 reject("unknown output descendant",()=>X.guard("mse-binary20-diagnostic/../escape"),"unrecognized");
 reject("old actual base60 is not an actual base62",()=>X.inspect(raw.historical_base60_workflow,raw.historical_base60_map,H),"exact sixty-two");
 reject("missing correct top input schema",()=>X.build({}, {},H),"exact input schema");
 reject("extra late role",()=>X.build({schema:protocol.input_schema,roles:{extra:{}}},{},H),"exact six late roles");
 const p=F.production.common,base={source_files:[{path:p.path,bytes:p.bytes,sha256:p.sha256}]};
 function clone(o){return JSON.parse(JSON.stringify(o));}
 const merged=X.union(base,D,T,{diagnostic:input.roles.diagnostic},need);
 need(merged.union[0].path===p.path&&merged.union[0].blob_sha===p.blob_sha&&merged.updated.length===1,"actual metadata helper preserves and enriches exact existing row");
 need(new Set(merged.union.map(p=>p.path)).size===merged.union.length&&!merged.union.some(p=>p.path===D.native_contract.path),"actual metadata helper entire union and mutable exclusion");
 let wrong=clone(D);wrong.production_files[p.path].bytes++;
 reject("conflicting source length",()=>X.union(base,wrong,T,{diagnostic:input.roles.diagnostic},need),"no identity/metadata conflict");
 wrong=clone(D);wrong.production_files[D.native_contract.path]=D.native_contract;
 reject("active canonical native path",()=>X.union(base,wrong,T,{diagnostic:input.roles.diagnostic},need),"exclude active canonical");
 wrong=clone(D);wrong.production_files["../escape"]={...p,path:"../escape"};
 reject("unsafe additional source path",()=>X.union(base,wrong,T,{diagnostic:input.roles.diagnostic},need),"complete SOURCE row");
 need(raw.note.includes("The original Sub12 logger is preserved byte for byte")&&raw.note.includes("Root alone publishes"),"complete integration and publication limitations");
 return {schema:"heptatorch.mse-binary-queue.workflow-extension-finite-source-review.v1",
  status:"FINITE_SOURCE_PROGRAM_AND_ACTUAL_DECLARATION_INTERFACE_PASS",
  complete_inputs:reads,checks,check_count:checks.length,negative_controls:negative,negative_control_count:negative.length,
  actual_D:input.roles.diagnostic,actual_P:input.roles.public,actual_T:input.roles.typed,actual_B:input.roles.binding,
  helper_union_scope:"Only a pure metadata helper was exercised with the actual D/T and one actual existing row; this is not a generated base62 or a whole workflow execution.",
  actual_base62_received:false,complete_workflow_generated:false,actual_CPython:false,actual_Actions:false,actual_native:false,actual_Torch:false,ref_writes:0};
}
