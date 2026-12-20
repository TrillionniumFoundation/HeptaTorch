async function reviewExpSourceCI(input,readRaw,U,G){
 const checks=[],reads=[],files={};
 function need(ok,label,details){checks.push({label,pass:ok===true,...(details===undefined?{}:{details})});if(ok!==true){const e=new Error("Exp SOURCE/CI review: "+label);e.complete_checks=checks;throw e;}}
 const canonical=v=>Array.isArray(v)?"["+v.map(canonical).join(",")+"]":v&&typeof v==="object"?"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}":JSON.stringify(v);
 const equal=(a,b)=>canonical(a)===canonical(b);
 const pin=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 for(const row of input.sources){
  need(typeof row.role==="string"&&!Object.hasOwn(files,row.role),"unique fixed role "+row.role);
  const raw=await readRaw(row.blob_sha),got=pin(raw);
  need(got.blob_sha===row.blob_sha&&got.bytes===row.bytes&&got.sha256===row.sha256,"complete immutable input "+row.role);
  files[row.role]=raw;reads.push({role:row.role,...got});
 }
 const doc=role=>JSON.parse(files[role]);
 const deriv=doc("script_derivations"),roster=doc("production_roster"),lock=doc("source_lock"),model=doc("model"),plan=doc("complete_plan"),parent=doc("parent_inputs"),sourceIndex=doc("source_index"),packing=doc("packing"),manifest=doc("preflight_manifest"),workflow=doc("workflow"),readback=doc("whole_production_readback"),before=doc("before_observation");
 const ns="tools/current_runtime/main3908_exp_source_v1",pre="tools/current_runtime/main3908_exp_preflight_v1",wf=".github/workflows/hia-main3908-exp-source-preflight.yml";
 need(roster.complete_files===103&&roster.files.length===103&&new Set(roster.files.map(r=>r.path)).size===103,"all103 unique complete production paths");
 need(roster.files.every(r=>r.before===null&&r.mode==="100644"&&r.type==="blob"),"new regular blob paths only");
 need(roster.files.reduce((s,r)=>s+r.bytes,0)===39440648&&roster.complete_file_bytes===39440648,"complete production byte extent");
 const byPath=Object.fromEntries(roster.files.map(r=>[r.path,r]));
 for(const r of roster.files)need(!r.path.includes("README.md")||r.path===ns+"/README.md","no root README modification "+r.path);
 need(!roster.files.some(r=>/checkpoint|public_tensor_autograd|main3777/.test(r.path)),"no current API/Abs lineage/checkpoint/original3777 overwrite");
 const codeRoles={compose:"compose.py",prepare:"prepare.py",partition:"partition.py",source_lock:"source-lock.json",original_builder:"build_portable.py",model:"model.json",source_index:"source-index.json",packing:"packing-order-correction.json",source_manifest:"manifest.json",complete_plan:"complete-plan.json",parent_inputs:"parent-inputs.json",readme:"README.md"};
 for(const [role,name]of Object.entries(codeRoles)){
  const p=byPath[ns+"/"+name],q=pin(files[role]);
  need(!!p&&p.blob_sha===q.blob_sha&&p.bytes===q.bytes&&p.sha256===q.sha256,"whole source roster binding "+name);
 }
 for(const [role,path]of [["preflight_verify",pre+"/verify.py"],["preflight_manifest",pre+"/input-pins.json"],["workflow",wf]]){
  const p=byPath[path],q=pin(files[role]);need(p.blob_sha===q.blob_sha&&p.bytes===q.bytes&&p.sha256===q.sha256,"whole control roster binding "+path);
 }
 need(Object.keys(lock.files).length===99&&lock.functions===3908&&lock.units===64&&lock.original_builder_changed===false&&lock.numeric_limits_unchanged===true,"exact99 locked inputs plus source lock");
 const sourceRows=roster.files.filter(r=>r.path.startsWith(ns+"/"));
 need(sourceRows.length===100&&sourceRows.reduce((n,r)=>n+r.bytes,0)===39312312,"source package100 complete bytes");
 for(const r of sourceRows){
  const name=r.path.slice(ns.length+1),expected=name==="source-lock.json"?U.identity(files.source_lock):lock.files[name];
  need(!!expected&&r.bytes===expected.bytes&&r.sha256===expected.sha256,"complete source-lock pin "+name);
 }
 need(lock.source.bytes===12837451&&lock.source.sha256==="71a61e77af2afcd6bfc3f229b9636fbd73a6ef876e4a92e5f0b6c861d01cc26b"&&lock.parent.bytes===12839315&&lock.parent.sha256==="b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165","both original and candidate aggregate identities");
 need(lock.actual_native_image===null&&lock.qualification==="HOLD","source lock has no inherited native image");
 need(readback.complete_files===103&&readback.complete_bytes===39440648&&readback.reads.length===103&&readback.all_whole_Git_and_SHA256_identities_match===true,"complete previously performed103 remote full reads");
 for(let i=0;i<roster.files.length;i++){
  const a=roster.files[i],b=readback.reads[i];need(a.path===b.path&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256&&b.whole_content_received===true&&b.source_only===true,"every full read matches frozen roster "+i);
 }
 need(before.complete_before_responses.length===3&&before.source_paths_absent===100&&before.preflight_paths_absent===2&&before.workflow_absent===1&&before.no_ref_mutation===true,"complete new-namespace before-image boundary");
 for(const r of before.complete_before_responses)need(r.response.isError===true&&r.response.structuredContent.error_code==="NOT_FOUND"&&r.response.structuredContent.error_data.status==="404","explicit immutable-head404 "+r.name);
 const oldRef=JSON.parse(before.observed_ref_response.structuredContent.content);
 need(oldRef.ref==="refs/heads/hia/continuation-20261215"&&oldRef.object.sha===before.head,"actual observed work branch and fixed before commit");
 need(before.head==="0677e1ed30214cd2585b6ca088c8628fd6b18272","exact before snapshot");
 need(sourceIndex.source_parts.length===17,"all17 bounded source pieces");
 let offset=0;
 for(let i=0;i<sourceIndex.source_parts.length;i++){
  const r=sourceIndex.source_parts[i],p=byPath[ns+"/"+r.path];
  need(r.ordinal===i&&r.offset===offset&&r.bytes>0&&r.bytes<=800000&&p.bytes===r.bytes&&p.sha256===r.sha256&&p.blob_sha===r.blob_sha,"exact source piece identity and range "+i);offset+=r.bytes;
 }
 need(offset===lock.source.bytes,"all source bytes to exact EOF");
 const recovery=doc("source_part_recovery");
 need(equal(recovery.whole_original,lock.parent)&&equal(recovery.whole_candidate,lock.source)&&recovery.no_HIA_native_or_Torch_execution===true,"preserved one-body recovery extent and no execution");
 need(model.original_functions===3908&&model.changed_original_functions===1&&model.unchanged_original_functions===3907&&model.all_original_ABIs_preserved===3908,"whole source model original population");
 need(model.new_core_functions===0&&model.new_objects===0&&model.private_core_definitions_added===0&&model.duplicate_core_definitions_added===0,"no synthetic/private/duplicate core definitions");
 need(model.actual_source_CPython_receipt===null&&model.actual_native_image===null&&model.qualification==="HOLD","model does not transfer actual qualification");
 need(model.complete_body_edits.length===1&&model.complete_body_edits[0].name==="expf"&&model.complete_body_edits[0].prefix_bytes_retained===870,"single exact expf whole body repair");
 const edit=model.complete_body_edits[0];
 need(equal(U.identity(edit.complete_before),edit.before)&&equal(U.identity(edit.complete_after),edit.after)&&edit.complete_before.slice(0,870)===edit.complete_after.slice(0,870),"old/new whole expf bytes and original870 guard prefix");
 need(edit.complete_after.includes("call(v27) {\"function\":\"widen32\"}")&&edit.complete_after.includes("call(v30) {\"function\":\"trans64_2448_exp\"}")&&edit.complete_after.includes("call(v31) {\"function\":\"narrow64\"}"),"exact widen64 exp64 narrow32 finite route");
 need(model.complete_body_relocations.length===19&&model.complete_body_relocations.every(r=>r.body_changed===false),"nineteen unchanged complete body relocations");
 need(model.complete_parent_unit_bindings.length===64&&model.complete_candidate_unit_bindings.length===64,"both64 complete unit bindings");
 const changed=model.complete_candidate_unit_bindings.filter(r=>r.changed).map(r=>r.name).sort();
 need(equal(changed,[2,19,34,35,60,61].map(i=>"main_callforward_3908_v1_"+String(i).padStart(2,"0"))),"exact six changed units including original DFS unit02");
 need(model.complete_candidate_unit_bindings.filter(r=>!r.changed).length===58,"58 full unit texts unchanged");
 need(model.complete_original_exp_callers.length===16&&model.complete_original_exp_callers.reduce((n,r)=>n+r.multiplicity,0)===17&&model.complete_original_exp_callers.every(r=>r.complete_body_unchanged===true),"all16 full existing callers and17 sites unchanged");
 need(packing.complete_group_order_corrections.length===3&&equal(packing.complete_group_order_corrections,model.complete_packing_order_adjustment)&&packing.all_body_bytes_preserved===true&&packing.all_ABIs_preserved===true,"three complete old/new DFS body order changes");
 need(plan.profile==="main3908-exp-native-source-v1"&&plan.manifest.name===plan.profile&&plan.units_planned===64&&plan.total_native_defined_functions===3936,"unique new source/build profile");
 need(equal(plan.source,lock.source)&&equal(plan.manifest,doc("source_manifest"))&&plan.manifest_raw===files.source_manifest,"entire source manifest bytes and whole plan");
 need(equal(plan.fixed_core_unit_order,[...Array(19).keys(),61,...Array.from({length:42},(_,i)=>19+i)].map(i=>"main_callforward_3908_v1_"+String(i).padStart(2,"0"))),"explicit64-unit module order preserves all names");
 need(equal(packing.complete_module_order,plan.unit_roster.map(r=>r.name)),"packing and actual unit roster same complete order");
 need(plan.complete_function_count===3908&&plan.global_exports===3919&&plan.complete_import_declarations_checked===6085&&plan.total_call_sites===43561&&plan.predicted_external_call_sites===32729,"complete source counts and actual import census");
 need(plan.source_call_prediction.original_strict_threshold===32768&&plan.source_call_prediction.original_global_prediction_accepted===true&&plan.source_call_prediction.external_calls===32729&&32729<32768,"unchanged strict external-call threshold");
 need(plan.native_linker_requirement.actual_binary_identity===null&&plan.native_linker_requirement.actual_full_native_receipt_required===true&&plan.native_linker_requirement.qualification==="HOLD","new native image required, no inherited image");
 const originalLimitsMatch=files.original_builder.match(/^LIMITS = (\{[\s\S]*?\})\nNAME =/m);
 need(!!originalLimitsMatch&&equal(JSON.parse(originalLimitsMatch[1]),plan.unchanged_original_builder_limits)&&equal(plan.unchanged_original_builder_limits,model.unchanged_hard_limits),"whole unchanged original builder hard limits");
 need(G(files.original_builder,U)==="53eb2173ddc8175772a8b14f5ab491d2cf8658fe"&&files.original_builder.includes('require(ready, "cyclic module imports")')&&files.original_builder.includes('core unit must export all its functions')&&files.original_builder.includes('external signature/effect mismatch'),"entire original builder with module DAG/full exports/full typed imports");
 need(plan.original_Python_builder_check_sources_executed===false&&plan.compiler_executed===false&&plan.linker_executed===false&&plan.native_executed===false&&plan.Torch_executed===false,"SOURCE emission is not original CPython or native execution");
 for(let i=0;i<plan.unit_roster.length;i++){
  const row=plan.unit_roster[i],receipt=plan.unit_storage_receipts[i],p=byPath[ns+"/"+row.path];
  need(!!p&&p.bytes===row.source.bytes&&p.sha256===row.source.sha256&&p.blob_sha===receipt.blob_sha,"whole current unit pin "+row.name);
  need(row.functions<=65&&row.signatures<=256&&row.blocks<=1000&&row.instructions<=3600,"original complete unit packing "+row.name);
 }
 function topFunctions(raw){const m=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)],out={};for(let i=0;i<m.length;i++){const start=m[i].index,stop=i+1<m.length?m[i+1].index:raw.indexOf("\nif __name__",start);out[m[i][1]]=raw.slice(start,stop<0?raw.length:stop).replace(/\n+$/,"\n");}return out;}
 for(const row of deriv.text_files){
  need(equal(pin(row.complete_before),row.before)&&equal(pin(row.complete_after),row.after),"complete script before/after identity "+row.name);
  let forward=row.complete_before;
  for(const e of row.complete_edits){need(forward.slice(e.offset,e.offset+e.before.length)===e.before,"forward whole text coordinate "+row.name+"/"+e.ordinal);forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);}
  need(forward===row.complete_after,"whole script forward exact "+row.name);
  let reverse=row.complete_after;
  for(const e of row.complete_edits.slice().reverse()){need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"inverse whole text coordinate "+row.name+"/"+e.ordinal);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}
  need(reverse===row.complete_before,"whole script inverse exact "+row.name);
  const old=topFunctions(row.complete_before),now=topFunctions(row.complete_after);
  for(const b of row.top_level_function_binding)need(equal(U.identity(now[b.name]),b.after)&&equal(old[b.name]?U.identity(old[b.name]):null,b.before)&&(old[b.name]===now[b.name])===b.unchanged,"whole top-level function binding "+row.name+"/"+b.name);
  const role={"compose.py":"compose","prepare.py":"prepare","partition.py":"partition","preflight/verify.py":"preflight_verify"}[row.name];
  need(files[role]===row.complete_after,"production is exact derived script "+row.name);
 }
 const composeProof=deriv.text_files.find(x=>x.name==="compose.py"),prepareProof=deriv.text_files.find(x=>x.name==="prepare.py"),verifyProof=deriv.text_files.find(x=>x.name==="preflight/verify.py"),partitionProof=deriv.text_files.find(x=>x.name==="partition.py");
 need(composeProof.top_level_function_binding.filter(x=>x.unchanged).length===11&&prepareProof.top_level_function_binding.filter(x=>x.unchanged).length===7,"all eleven original composer helpers and seven preparation helpers exact");
 need(verifyProof.complete_edits.length===23&&partitionProof.complete_edits.length===7,"exact verifier23 and partition7 edits");
 for(const term of ['len(rows) == 207','parent_module.main()','P.main()','P.build.main(build_argv)','"--check-only"','sys.argv = original_argv','complete_original_parent_report=parent_report','complete_original_build_report=build_report','traceback.format_exc()','qualification="HOLD"'])need(files.prepare.includes(term),"real unchanged parent/check-only/failure interface "+term);
 for(const term of ['sorted(set(build.CALL.findall(core[name])))','names == sorted(names, key=positions.__getitem__)','assigned[callee] <= index','ni <= 3600 and nb <= 1000','len(names) <= 65','external_calls < 32768','build.check_sources(manifest, out, build.read_file)'])need(files.partition.includes(term),"original partition/DFS/source bound retained "+term);
 for(const term of ['S.check_function(name, raw)','A.highest_slot(raw)','highest <= 2047','before["signatures"][name] == after["signatures"][name]','current.count(after_body) == 1','literal == coordinate == old','every_affected_caller_actual_regression_required=True','full_binary32_domain_proved=False'])need(files.compose.includes(term),"whole actual SOURCE implementation predicate "+term);
 const makeManifest=new Function("return ("+files.manifest_generator+");")();
 need(makeManifest(deriv.old_preflight_manifest_complete,files.source_lock,files.parent_inputs,files.model,U)===files.preflight_manifest,"entire307-input preflight manifest independently reconstructed");
 need(deriv.new_preflight_manifest_complete===files.preflight_manifest&&manifest.complete_inputs===307&&manifest.input_bytes===135141144&&manifest.Python_source_count===25,"exact full preflight input extent");
 need(Object.keys(parent.files).length===207&&parent.fixed_ref==="3d0a00ea6dab5a34c67dcb9399724001f7681098","all207 unchanged original parent inputs");
 for(const [path,id]of Object.entries(parent.files))need(equal(manifest.inputs[path],id),"entire original parent pin retained "+path);
 for(const row of sourceRows)need(equal(manifest.inputs[row.path],{bytes:row.bytes,sha256:row.sha256}),"all new100 candidate pins "+row.path);
 const oldManifest=JSON.parse(deriv.old_preflight_manifest_complete);
 need(equal(manifest.limits,oldManifest.limits)&&equal(manifest.Owner_source,oldManifest.Owner_source)&&equal(manifest.RNG_source,oldManifest.RNG_source),"every original report bound and complete supports unchanged");
 need(manifest.source_publication===null&&manifest.actual_native_image===null&&manifest.native_image_inherited===false&&manifest.whole_binary32_domain_qualified===false&&manifest.affected_caller_native_regression_qualified===false&&manifest.qualification==="HOLD","preflight descriptive and future native qualifications remain absent");
 const expectedLine=files.preflight_verify.split("\n").find(s=>s.startsWith("MANIFEST_PIN = "));
 need(!!expectedLine&&equal(JSON.parse(expectedLine.slice("MANIFEST_PIN = ".length)),U.identity(files.preflight_manifest)),"actual verifier complete manifest pin");
 const oldWorkflow=JSON.parse(deriv.workflow.complete_before);
 need(deriv.workflow.complete_after===files.workflow&&Object.keys(workflow.jobs).join()==="source_preflight"&&workflow.jobs.source_preflight.steps.length===7,"same seven authored workflow steps");
 const inverse=JSON.parse(files.workflow);
 for(const e of deriv.workflow.complete_value_edits.slice().reverse()){let p=inverse;for(const k of e.path.slice(0,-1))p=p[k];need(p[e.path.at(-1)]===e.after,"whole workflow changed value "+e.path.join("/"));p[e.path.at(-1)]=e.before;}
 need(equal(inverse,oldWorkflow),"all15 workflow values reverse to complete original");
 const oldSteps=oldWorkflow.jobs.source_preflight.steps,steps=workflow.jobs.source_preflight.steps;
 for(let i=0;i<7;i++)for(const field of ["uses","if","shell","id"])need(equal(steps[i][field],oldSteps[i][field]),"unchanged workflow control "+i+"/"+field);
 need(workflow.jobs.source_preflight["timeout-minutes"]===30&&workflow.jobs.source_preflight["runs-on"]==="ubuntu-24.04"&&equal(workflow.permissions,{contents:"read"}),"unchanged30-minute runner and read-only permissions");
 need(equal(workflow.on.push.branches,["hia/continuation-20261215"])&&equal(workflow.on.push.paths,[ns+"/**",pre+"/**",wf]),"new source-only branch/path activation");
 const sparse=steps[0].with["sparse-checkout"].split("\n");
 need(equal(sparse,[...Object.keys(manifest.inputs),pre+"/verify.py",pre+"/input-pins.json",wf].sort().map(p=>"/"+p))&&sparse.length===310,"all310 complete checkout paths including actual workflow");
 const expectedController=JSON.parse(steps[1].run.split("\n").find(s=>s.startsWith("expected = ")).slice(11));
 need(equal(expectedController,{[pre+"/verify.py"]:U.identity(files.preflight_verify),[pre+"/input-pins.json"]:U.identity(files.preflight_manifest)}),"actual inline controller pins for both complete files");
 need(steps[2].run.includes("python3.12 -I -S -B "+ns+"/prepare.py")&&steps[3].run.includes("--phase after")&&steps[4].run.includes("--phase export"),"actual isolated CPython prepare/after/export entry points");
 need(steps[4].if==="$"+"{{ always() }}"&&steps[5].if==="$"+"{{ always() }}"&&steps[6].if==="always() && steps.evidence.outputs.artifact-id != ''","original complete failure export and archive always paths");
 const resultManifest=doc("source_result_manifest");
 need(resultManifest.logical_aggregate_created===false&&resultManifest.whole.bytes===19722259&&resultManifest.whole.sha256==="bdca3f1d1342cc3f7ac2822d5a38810209f6713b1226b107a913dee5fad52331"&&resultManifest.parts.length===25,"prior complete126769 SOURCE result25 pieces retained without fetching logical aggregate");
 return {schema:"heptatorch.main3908.exp.production-source-ci-review.v1",status:"PASS_COMPLETE103_SOURCE_CANDIDATES_AND_FIXED_CPYTHON_ENTRY_ONLY",checks,check_count:checks.length,complete_reads:reads,complete_read_bytes:reads.reduce((n,r)=>n+r.bytes,0),production_files:103,source_files:100,complete_production_bytes:39440648,unchanged_original_functions:3907,changed_original_functions:1,unchanged_body_relocations:19,changed_units:6,unchanged_units:58,functions:3908,units:64,all_calls:43561,external_calls:32729,imports:6085,preflight_inputs:307,preflight_input_bytes:135141144,authored_workflow_steps:7,existing_callers:16,existing_call_sites:17,actual_CPython_receipt:null,actual_native_image:null,Python_executed:false,HIA_executed:false,Torch_executed:false,native_executed:false,all_affected_caller_native_regressions_received:false,whole_binary32_domain_proved:false,qualification:"HOLD"};
}