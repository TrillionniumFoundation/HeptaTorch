function auditSinglemul77(I,B) {
"use strict";
const notes=[],need=(v,m)=>{if(!v)throw Error(m);notes.push(m);};
const norm=v=>Array.isArray(v)?v.map(norm):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])])):v;
const eq=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
const pin=s=>B.pin(s),match=(s,p,m)=>need(eq(pin(s),{bytes:p.bytes,sha256:p.sha256}),m);
for(const [k,v]of Object.entries(I.specs))match(I.raw[k],v,"whole input "+k);
const P=JSON.parse(I.raw.capsule),O=JSON.parse(I.raw.basis),H=JSON.parse(I.raw.cold_sources),M=JSON.parse(I.raw.cold_metadata),R=JSON.parse(I.raw.reference_sources);
const t=(p,n)=>{need(typeof p.files[n]?.text==="string","complete member "+n);return p.files[n].text;},j=(p,n)=>JSON.parse(t(p,n));
const C=j(P,"probe/runtime-config.json"),X=j(P,"probe/source-index.json"),deps=j(P,"probe/original277-source-pins.json");
const memberPins=[];
for(const[label,p,count]of[["candidate",P,77],["cold-sources",H,78],["cold-metadata",M,37],["reference-sources",R,46]]){
 need(Object.keys(p.files).length===count,label+" complete population");
 for(const[n,f]of Object.entries(p.files)){match(f.text,f.pin||f,label+" whole "+n);memberPins.push({package:label,name:n,...pin(f.text)});}
}
match(t(P,"probe/source-index.json"),P.source_manifest,"candidate source index identity");
need(Object.keys(X.files).length===69&&X.schema==="heptatorch.f64-singlemul80.native-source.r157.v1"&&X.actual_cold_units===30&&X.actual_products_per_build===97,"current69 source manifest");
for(const[n,v]of Object.entries(X.files))match(t(P,"probe/"+n),v,"indexed "+n);
const preserved=[];
for(const n of["probe/engine.py","probe/model.py","probe/derive.py","probe/model-derivation.json","probe/original277-source-pins.json"]){
 need(t(P,n)===t(O,n),"whole original80 unchanged "+n);preserved.push({name:n,...pin(t(P,n))});
}
need(Object.keys(deps).length===277&&eq(pin(t(P,"probe/original277-source-pins.json")),C.original277_manifest),"original277 dependency population");
const chains=[];
function inverse(before,after,row,label){
 match(before,row.original,label+" original");match(after,row.effective,label+" effective");let s=before;
 for(const[e,i]of row.edits.map((e,i)=>[e,i])){
  need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"&&e.after.length>0&&Number.isInteger(e.count)&&e.count>0,label+" edit shape "+i);
  need(s.split(e.before).length-1===e.count&&!s.includes(e.after),label+" original strict occurrence "+i);s=s.split(e.before).join(e.after);
 }
 need(s===after,label+" whole forward");
 for(let i=row.edits.length-1;i>=0;i--){const e=row.edits[i];need(s.split(e.after).length-1===e.count,label+" reverse occurrence "+i);s=s.split(e.after).join(e.before);}
 need(s===before,label+" whole inverse");chains.push({label,edits:row.edits.length,original:pin(before),effective:pin(after),whole_forward:true,whole_inverse:true,strict_after_not_present:true});
}
for(const[n,count]of[["probe/whole-source-inverses.json",9],["probe/whole-immediate-inverses.json",8]]){
 const a=j(P,n);need(Object.keys(a.files).length===count,n+" population");
 for(const[name,row]of Object.entries(a.files))inverse(t(P,"probe/"+row.basis),t(P,"probe/"+name),row,n+"::"+name);
}
for(const[a,b,r]of[
 ["original-singlediv80-controller.py","controller.py","controller-inverse.json"],
 ["original-div48-controller.py","original-singlediv80-controller.py","basis-singlediv80-controller-inverse.json"],
 ["original-sub36-controller.py","original-div48-controller.py","basis-div48-controller-inverse.json"],
 ["probe/basis-singlelinear-source-bridge.py","probe/source-bridge.py","probe/source-bridge-linear-parent-inverse.json"]
])inverse(t(P,a),t(P,b),j(P,r),r);
inverse(t(P,"probe/basis-singlediv80-source-bridge.py"),t(P,"probe/basis-singlelinear-source-bridge.py"),j(P,"probe/basis-singlelinear-source-bridge-rows.json").whole_immediate_inverse_row,"complete80-to-linear bridge");
need(chains.length===22,"all22 whole source inverse chains");
match(t(P,"probe/source-bridge.py"),{bytes:15494,sha256:"b2900cf58fceb96df145c5d8f9fc73579d763a1b980fcff1d58e830bc6541644"},"independently frozen source bridge unchanged");
const all={...H.files,...M.files},coldNames=[...Object.keys(H.files),"source/config.json","cold/config.json","source-config-inverse.json","cold-config-inverse.json"].sort();
need(coldNames.length===82&&new Set(coldNames).size===82&&eq(C.cold_source_files,coldNames)&&eq(Object.keys(C.cold_source_pins).sort(),coldNames),"exact78 plus4 cold source paths");
for(const n of coldNames)match(all[n].text,C.cold_source_pins[n],"bound cold source "+n);
need(eq(Object.keys(C.cold_files).sort(),Object.keys(M.files).sort()),"all37 cold metadata paths");
for(const[n,v]of Object.entries(C.cold_files))match(t(M,n),v,"bound cold metadata "+n);
need(eq(C.source,{bytes:11161855,sha256:"3f534214e1577ff18213972d8291356b902b37ba293bc2e1bdf12fa4d0546c75"})&&eq(C.native,{bytes:12562432,sha256:"58d343ff754922e686f373787328235d9e330bfcbc4e6fb6e3c4630cbda5d2b8"})&&eq(C.parent,{bytes:11157158,sha256:"b753218da1294f561fe1f30659121ac32884c63bbe20d7a73185bbf3d0e3f05e"}),"fixed source native parent");
need(C.cold_root==="/data/heptatorch-ng6-singlemul3400-h-cold-r157-v1"&&C.arguments.binary===C.cold_root+"/paired/native-first/heptatorch"&&C.arguments.build_report===C.cold_root+"/paired/native-first/build.json"&&C.arguments.parent_source==="/data/heptatorch-ng6-singlelinear3400-h-cold-r156-v1/source-out/aggregate.hepta","complete current physical arguments");
const pair=j(M,"paired/report.json"),outer=j(M,"report.json"),source=j(M,"source-out/source-admission.json");
need(pair.status==="PASS_COMPLETE_PAIRED_COLD_BUILD"&&outer.status==="PASS_IDENTICAL_SINGLEMUL3400_SOURCE_TWO_COLD_BUILDS_AND_ALL97_LOCAL_PRODUCTS","actual paired record identities");
for(const v of[pair,outer])need(eq(v.source,C.source)&&eq(v.native,C.native)&&v.all_inputs_unchanged&&!v.Torch_executed&&!v.native_application_executed&&!v.default_runtime_promoted&&!v.previous_numerical_qualification_transferred,"cold qualification scope");
need(pair.complete_products_identical&&pair.complete_products_and_reports_reread_after_both_builds&&outer.complete_products_and_modes_match_both_local_builds,"recorded complete cold predicates");
need(source.status==="PASS_FULL3400_SOURCE_AND_COMPLETE_B753_PARENT_INVERSE"&&source.functions===3400&&source.parent_functions===3400&&source.unchanged_parent_functions===3396&&source.all_original_SSA_function_checks===3400&&source.whole_parent_inverse_exact&&eq(source.source,C.source)&&eq(source.parent,C.parent),"complete current3400 four-body admission");

const products=j(M,"paired/native-first-products.json"),second=j(M,"paired/native-second-products.json"),expected=j(H,"expected-local-products.json");
need(Object.keys(products).length===97&&eq(products,second)&&eq(products,expected),"all97 product identities and exact modes both builds and local list");
need(eq({bytes:products.heptatorch.bytes,sha256:products.heptatorch.sha256},C.native)&&eq({bytes:products["runtime.hepta"].bytes,sha256:products["runtime.hepta"].sha256},C.source),"native and full source product bindings");
const builds=[];
for(const name of["native-first","native-second"]){
 const b=j(M,"paired/"+name+"/build.json");
 need(b.status==="PASS_NATIVE_BUILD_ONLY"&&!b.objects_reused&&b.all_inputs_unchanged&&b.functions===3400&&b.source_sha256===C.source.sha256&&b.native_bytes===C.native.bytes&&b.native_sha256===C.native.sha256,"complete actual build "+name);
 need(b.units.length===30&&b.units_planned===30&&b.processes.length===31&&new Set(b.units.map(u=>u.name)).size===30,"all30 units and31 processes "+name);
 need(b.compiler_sha256==="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"&&b.linker_sha256==="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68","original fixed tools "+name);
 for(let i=0;i<30;i++){const u=b.units[i],q=b.processes[i];
  need(u.name===q.name&&u.compiler_exit===0&&u.compiler_stderr_bytes===0&&q.stdout_sha256===u.object_sha256&&q.stdout_bytes===u.object_bytes&&q.input_sha256===u.source_sha256,"unit and process "+name+" "+i);
  for(const[suffix,p]of[[".hepta",{bytes:q.input_bytes,sha256:q.input_sha256}],[".o",{bytes:u.object_bytes,sha256:u.object_sha256}],[".stderr",{bytes:q.stderr_bytes,sha256:q.stderr_sha256}]]){
   const x=products[u.name+suffix];need(eq({bytes:x.bytes,sha256:x.sha256},p),"recorded whole unit product "+name+" "+u.name+suffix);
  }
 }
 const link=b.processes[30];need(link.name==="link"&&link.stdout_sha256===C.native.sha256&&link.stdout_bytes===C.native.bytes,"whole actual link output "+name);
 need(b.processes.every(q=>q.started===true&&q.exit_code===0&&q.stdout_EOF===true&&q.stderr_EOF===true&&q.stderr_bytes===0),"complete original process metadata "+name);
 builds.push({name,report:pin(t(M,"paired/"+name+"/build.json")),units:30,processes:31,products:97});
}
const coverage=[];
for(const n of coldNames){const path=C.cold_root+"/"+n,w=C.cold_source_pins[n],where=[];
 for(const[label,r]of[["outer",outer],["paired",pair],["source",source]])if(r.inputs?.[path]){need(eq(r.inputs[path],w),"recorded source identity "+label+" "+n);where.push(label);}
 if(C.cold_files[n]){need(eq(C.cold_files[n],w),"whole metadata protects source "+n);where.push("whole-metadata-table");}
 need(where.length>0,"all82 source inputs have expected identity "+n);coverage.push({name:n,pin:w,expected_identity_paths:where});
}
const RI=j(R,"source-index.json");
match(t(R,"source-index.json"),C.reference_source_manifest,"reference source manifest");
need(Object.keys(C.reference_source_files).length===45&&eq(RI.files,C.reference_source_files)&&eq(C.reference_source_manifest,R.source_manifest)&&eq(Object.keys(R.files).sort(),[...Object.keys(RI.files),"source-index.json"].sort()),"all45 plus1 executed reference source files");
for(const[n,w]of Object.entries(RI.files))match(t(R,n),w,"bound reference source "+n);
need(C.reference_root==="/data/heptatorch-ng6-singlemul80-fixed-reference-r157-v1"&&R.root===C.reference_root+"/source","same actual reference source root");
for(const[a,b]of[["cases.json","cases.json"],["cases.py","cases.py"],["population-origin.json","population-origin.json"],["basis-fixed215-singlemul80-run.py","run.py"]])need(t(P,"probe/"+a)===t(R,b),"whole executed reference source retained "+a);
need(eq(C.reference_files,JSON.parse(I.raw.reference_pins))&&Object.keys(C.reference_files).length===11,"all11 fixed actual reference pins");
const refMeta=[];
for(const[k,v]of Object.entries(I.reference_metadata)){match(I.raw[k],C.reference_files[v.path],"complete reference metadata "+v.path);refMeta.push({path:v.path,blob:v.blob,...pin(I.raw[k])});}
need(refMeta.length===8,"all8 small actual reference files");
const small=path=>JSON.parse(I.raw[Object.keys(I.reference_metadata).find(k=>I.reference_metadata[k].path===path)]);
const ro=small("actual/report.json"),receipt=small("actual/process/runner.json"),intent=small("actual/process/request-intent.json"),eleven=small("actual/actual-provenance/report.json"),observed=small("actual/actual-provenance/singlemul80-report.json"),refAdmission=small("source-admission.json");
need(ro.status==="PASS_COMPLETE_FIXED_TORCH80_F64_MULTIPLICATION_AND_FULL_CUSTODY"&&ro.error===null&&ro.Torch_executed&&!ro.native_executed&&!ro.native_qualified&&ro.all_inputs_unchanged&&ro.entire_before_after_custody_equal&&ro.lock_released_before_join,"recorded original reference coordinator guards");
need(ro.private_files===17467&&ro.official_members===12567&&eq(ro.environment,C.environment)&&eq(ro.source_manifest,C.reference_source_manifest),"same fixed environment and custody counts");
need(eq(ro.actual_native_reference,C.reference_files["actual/actual-provenance/native-reference.json"])&&eq(observed.native_reference,ro.actual_native_reference),"complete numeric report binding");
for(const[n,v]of[["actual/complete-private-before.json",ro.before],["actual/complete-private-after.json",ro.after]])need(v.path===C.reference_root+"/"+n&&eq({bytes:v.bytes,sha256:v.sha256},C.reference_files[n])&&eq(C.reference_files[n],C.custody),"whole custody pin "+n);
need(eq(ro.actual_eleven_report,C.reference_files["actual/actual-provenance/report.json"])&&eq(ro.actual_singlemul80_report,C.reference_files["actual/actual-provenance/singlemul80-report.json"])&&eq(observed.original_eleven_report,ro.actual_eleven_report),"complete small report bindings");
need(eq(ro.process,receipt)&&eq(ro.request_intent,intent)&&eq(receipt.argv,intent.argv)&&receipt.timeout_seconds===intent.timeout_seconds&&receipt.started===true&&receipt.exit_code===0&&receipt.stdout_EOF===true&&receipt.stderr_EOF===true&&receipt.stderr_bytes===0&&!receipt.forced_cleanup&&!receipt.timed_out&&!receipt.execution_error&&receipt.cleanup_errors.length===0&&receipt.running_descendants_after_cleanup.length===0&&receipt.terminated_process_groups.length===0,"same whole receipt command EOF and cleanup fields");
for(const s of["stdout","stderr"])need(eq(C.reference_files["actual/process/runner."+s],{bytes:receipt[s+"_bytes"],sha256:receipt[s+"_sha256"]}),"whole actual stream "+s);
need(Number.isSafeInteger(receipt.pid)&&eleven.actual_process.pid===receipt.pid&&observed.actual_process.pid===receipt.pid&&eq(eleven.actual_process.argv,receipt.argv)&&eq(observed.actual_process.argv,receipt.argv)&&eleven.actual_process.cwd===intent.cwd&&observed.actual_process.cwd===intent.cwd,"same actual PID argv cwd");
need(eleven.oracle_provenance.status==="PASS"&&Object.keys(eleven.oracle_provenance.checks).length===11&&Object.values(eleven.oracle_provenance.checks).every(v=>v===true)&&eleven.actual_cpu_capability==="AVX2"&&observed.actual_cpu_capability==="AVX2"&&eleven.torch_threads===1&&observed.torch_threads===1,"all original11 provenance facts");
need(observed.cases===80&&observed.actual_events===240&&observed.actual_backward_calls===204&&observed.observed_exceptions===0&&observed.observed_successes===80&&observed.error===null&&!observed.host_expected_numeric_values_computed&&!observed.native_executed&&!observed.native_qualified&&observed.all_inputs_unchanged&&observed.rng_unchanged&&observed.rng_before_hex===observed.rng_after_hex,"original recorded reference population and unchanged RNG");
need(eq(observed.case_source,pin(t(P,"probe/cases.json")))&&eq(observed.application_driver,pin(t(R,"driver.py")))&&eq(observed.source_manifest,C.reference_source_manifest),"complete reference source driver and literal case identity");
const vp=j(P,"probe/fixed215-validation-derivation.json"),vr=t(R,"run.py");match(vr,vp.whole_original,"whole fixed215 coordinator");
const start=vr.indexOf(vp.start_marker),end=vr.indexOf(vp.end_marker,start);
need(start>=0&&end>start&&vp.dedent_spaces===8&&vp.complete_original_validation_block_unchanged,"complete original validation extraction");
const validation=vr.slice(start,end).split("\n").map(s=>s.startsWith("        ")?s.slice(8):s).join("\n")+"\n";
need(validation===t(P,"probe/fixed215-validation-block.py"),"all original current215 validation statements unchanged");match(validation,vp.block,"entire original validation block pin");

const rows=j(P,"probe/cases.json"),prior=j(R,"basis-singlediv80-cases.json"),origin=j(P,"probe/population-origin.json");
need(rows.length===80&&prior.length===80&&origin.projection.length===80&&eq(origin.parent_case_ids,Array.from({length:80},(_,i)=>i)),"all80 complete parent case projection");
const changes=[],population={cases:80,events:0,backwards:0,errors:0,mutations:0,release_actions:0,left_only:0,right_only:0};
for(let i=0;i<80;i++){
 const a=rows[i],old=prior[i],pr=origin.projection[i];
 need(a.id===i&&old.id===i&&old.name.startsWith("div/")&&a.name==="mul/"+old.name.slice(4)&&a.operation==="mul"&&a.operation_selector===3,"exact operation projection "+i);
 need(a.scope==="single_grad_same_shape"&&!a.shared_parent&&a.requires_grad.length===2&&a.requires_grad.every(v=>typeof v==="boolean")&&a.requires_grad[0]!==a.requires_grad[1]&&eq(a.tensors[0].shape,a.tensors[1].shape),"bounded distinct single-gradient same-shape case "+i);
 let expected={...old,name:a.name,operation:"mul",operation_selector:3};
 if([59,65,71,77].includes(i)){
  need(eq(old.requires_grad,[false,true])&&old.actions.filter(v=>v==="backward_saved_error").length===1&&old.error_events===1,"only right-only unsaved mutation case "+i);
  expected={...expected,actions:old.actions.map(v=>v==="backward_saved_error"?"backward_after_unsaved_mutation":v),error_events:0};
  need(pr.action_changes.length===1&&pr.action_changes[0].original_action==="backward_saved_error"&&pr.action_changes[0].action==="backward_after_unsaved_mutation"&&pr.action_changes[0].seed_index===1&&pr.action_changes[0].retain_graph===false,"exact original seed and retain rule "+i);
  changes.push({id:i,original_actions:old.actions,actions:a.actions,original_errors:1,errors:0,seed_index:1,retain_graph:false});
 }else need(pr.action_changes.length===0,"unchanged complete event sequence "+i);
 need(eq(a,expected),"all case fields retained except exact declared projection "+i);
 need(pr.id===i&&pr.parent_singlediv80_id===i&&eq(pr.actions,a.actions)&&eq(pr.original_actions,old.actions)&&pr.error_events===a.error_events&&pr.original_error_events===old.error_events&&eq(pr.saved_operands,[a.requires_grad[1],a.requires_grad[0]])&&eq(pr.gradient_flags,a.requires_grad)&&pr.retained===a.retained&&!pr.shared_parent&&pr.physical_inputs_unchanged,"complete Saved dependency projection "+i);
 need(a.error_events===a.actions.filter(v=>v==="backward_saved_error"||v==="backward_freed_error").length,"genuine Saved and freed error census "+i);
 for(const x of a.tensors){
  need(x.dtype===4&&x.shape.length===x.strides.length&&x.shape.length<=4&&x.shape.concat(x.strides,[x.offset]).every(v=>Number.isSafeInteger(v)&&v>=0)&&/^(?:[0-9a-f]{16})*$/.test(x.physical_hex),"whole bounded F64 literal geometry "+i);
  const count=x.shape.reduce((a,b)=>a*b,1),last=count?x.offset+x.shape.reduce((s,n,k)=>s+(n-1)*x.strides[k],0):x.offset;
  need(count<=256&&(count?last<x.physical_hex.length/16:x.offset<=x.physical_hex.length/16),"fixed literal storage coverage "+i);
 }
 population.events+=a.actions.length;population.backwards+=a.actions.filter(v=>v.startsWith("backward_")).length;
 population.errors+=a.error_events;population.mutations+=a.actions.filter(v=>v.startsWith("mutate_")).length;population.release_actions+=a.actions.filter(v=>v.startsWith("release_")).length;population[a.requires_grad[0]?"left_only":"right_only"]++;
}
need(new Set(rows.map(r=>r.name)).size===80&&eq(observed.row_names,rows.map(r=>r.name)),"all80 unique observed case names");
need(eq(population,{cases:80,events:240,backwards:204,errors:16,mutations:24,release_actions:12,left_only:40,right_only:40}),"full80 lifecycle population");
const canonical=JSON.stringify(norm(rows));need(/^[\x00-\x7f]*$/.test(canonical)&&pin(canonical).sha256===origin.population_sha256,"canonical entire literal population hash");
need(refAdmission.status==="PASS_COMPLETE_ORIGINAL_SOURCE_INVERSES_AND_ALL80_LITERAL_CASES"&&refAdmission.cases===80&&refAdmission.events===240&&refAdmission.backwards===204&&refAdmission.errors===16&&refAdmission.mutations===24&&refAdmission.releases===12&&eq(refAdmission.population,pin(t(P,"probe/cases.json")))&&eq(refAdmission.source_manifest,C.reference_source_manifest)&&refAdmission.all_literal_geometry_bits_and_original_lifetimes_preserved&&refAdmission.only_declared_operation_and_unsaved_dependency_action_changed&&refAdmission.original_fixed215_full_custody_and_eleven_PIDs_argv_checks_preserved&&!refAdmission.expected_numeric_values_Versions_or_layouts_generated,"actual reference source record matches independent reconstruction");

const predicates=[];
for(const[name,fragments]of [
 ["probe/cold-reader.py",['generated,proof=composer.compose(parent_source)','need(read(source)==generated','all(p["started"] is True','for unit,process in zip(units,processes)']],
 ["probe/binding.py",['for name,want in C["cold_files"].items()','len(expected)==97','first["units"]==second["units"]==30']],
 ["probe/reader.py",['for name,want in C["reference_files"].items()','exec(compile(validation','counts=validate_rows(rows,observed)','current_private_installation_rescanned_here=False']],
 ["probe/run.py",['record==expected["results"][index]','check_sources(a.evidence,expected["source_files"])','same whole successful actual native diagnostic','0 if failures else 16','bound==after']],
 ["controller.py",['native["results"]==pure["results"]','value["genuine_Saved_errors"]==16','value["successful_backward_calls"]==188','every independent whole original case report','receipt["stdout_EOF"] is True']]
]){
 const lines=t(P,name).split("\n");
 for(const fragment of fragments){const matches=lines.map((line,i)=>({line:i+1,text:line})).filter(x=>x.text.includes(fragment));need(matches.length>0,"retained consumer predicate "+name+" "+fragment);predicates.push({path:name,fragment,matches});}
}
const capture=new Set();
for(const n of Object.keys(deps))capture.add("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/"+n);
for(const n of Object.keys(X.files))capture.add(P.root+"/probe/"+n);capture.add(P.root+"/probe/source-index.json");
for(const n of Object.keys(C.reference_source_files))capture.add(C.reference_root+"/source/"+n);capture.add(C.reference_root+"/source/source-index.json");
for(const n of C.cold_source_files)capture.add(C.cold_root+"/"+n);
for(const n of Object.keys(C.fixed215_source_files))capture.add(n);capture.add(C.environment_path);
need([...capture].every(s=>!s.includes("/../")&&!s.includes("/./")),"all direct absolute capture paths");
return {
 schema:"heptatorch.singlemul80.final77.independent-source-data-audit.r157.v1",
 status:"PASS_COMPLETE_IMMUTABLE_SOURCE_AND_METADATA_AUDIT",
 scope:{source_only:true,candidate_Python_modules_executed:false,candidate_preflight_executed:false,native_executed:false,Torch_executed:false,observer_executed:false,H_requests:0,physical_files_rescanned_here:false,large_numeric_or_custody_files_decoded_here:false,runtime_qualification_transferred:false,full_pytorch_rewrite_complete:false,large_metadata_inode_timestamps_not_compared_as_JS_numbers:true},
 input_specs:I.specs,whole_member_pins:memberPins,original_preserved:preserved,whole_inverse_chains:chains,
 source_manifest:{pin:P.source_manifest,indexed_members:69,original_helpers:277,physical_capture_path_union:capture.size,physical_capture_Path_sort_order_not_claimed:true},
 current_binding:{source:C.source,native:C.native,parent:C.parent,arguments:C.arguments,cold_source_count:82,cold_metadata_count:37,builds,recorded_products_per_build:97,recorded_modes_exactly_equal:true,complete_source_input_expected_identity_coverage:coverage},
 reference_binding:{root:C.reference_root,manifest:C.reference_source_manifest,source_files:46,complete_fixed11_pins:C.reference_files,small_metadata:refMeta,actual_recorded_pid:receipt.pid,original11_recorded_checks:eleven.oracle_provenance.checks,whole_original_validation_block:pin(validation),environment:C.environment,custody:C.custody},
 population:{...population,successful_backwards:188,complete_pin:pin(t(P,"probe/cases.json")),parent_pin:pin(t(R,"basis-singlediv80-cases.json")),canonical_sha256:origin.population_sha256,exact_action_changes:changes,all_other_fields_retained:true},
 predicate_locations:predicates,checks_completed:notes.length,checks:notes,
 limitations:[
  "No candidate Python module, preflight, controller, reader, native image, Torch, observer, or H process was executed in this audit.",
  "The complete recorded97-product inventories and37 build metadata files were checked. Physical product bytes and the277 physical helper files were not opened here.",
  "The three large numeric/custody reference files were bound by the complete fixed eleven-file table and eight actual metadata files, not decoded here.",
  "The original complete current215 validation block was restored as source, not executed here. No current private installation rescan is claimed.",
  "Actual original80 execution and full raw replay remain separate mandatory gates; failed-run zero counters remain sentinels, not evidence of no execution.",
  "No default promotion, global family proof, general memory proof, broader dtype/rank/layout claim, or full PyTorch equivalence follows."
 ]};
}
