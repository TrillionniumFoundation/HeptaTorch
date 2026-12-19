function reviewMain3884StepWordApplicationSources(input,U){
 const rows=[],id=x=>U.identity(x),json=x=>JSON.stringify(x,null,2)+"\n";
 const check=(v,label,detail=null)=>{if(!v)throw Error("3884 source review: "+label);rows.push({label,ok:true,...(detail===null?{}:{detail})});};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const sameMap=(a,b)=>JSON.stringify(Object.fromEntries(Object.entries(a).sort()))===JSON.stringify(Object.fromEntries(Object.entries(b).sort()));
 const core=input.core_result,pub=input.publication_result,wf=input.workflow_result,C=pub.contract,NS=C.namespace;
 check(input.schema==="heptatorch.main3884.step32.final-source-review-input.v1","fixed complete finite source input");
 check(core.namespace===NS&&NS==="tests/main3884_step64_public16x2_v1","independent current application namespace");
 check(same(C.source,{bytes:12706504,sha256:"d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6"}),"exact3884 source only");
 const nativeOld=input.publication_input.native_controller,native=JSON.parse(pub.complete_native_contract_derivation.complete_after),nativeBefore=nativeOld.contract;
 check(native.functions===3884&&native.units===63&&native.Owner_imports===21,"complete current3884 core and support population");
 check(same(C.Owner_source,native.Owner_source)&&native.Owner_source.bytes===26483&&native.Owner_source.sha256==="09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19","original21-import Owner source unchanged");
 check(native.expected_application_compiler_linker_children===128&&native.current_fresh_linker_native_children===8,"128 runtime and8 fresh linker children remain separate");
 check(native.native_execution_enabled===true&&C.execution_enabled===true,"execution admitted only after complete actual source report qualification");
 check(native.source_preflight_actual_receipt.actual_CPython_source_report_qualification===true&&same(C.source_preflight_actual_receipt,native.source_preflight_actual_receipt),"actual source receipt remains whole native producer object");
 for(const key of ["limits","source_partition_limits","source_packing_limits","compiler","qualified_streamed_linker","recorded_builder","original_global_source_prediction","Owner_source","repository_inputs","local_inputs"])
  check(same(native[key],nativeBefore[key]),"unchanged complete native contract field "+key);
 check(same(C.native_original_limits,native.limits)&&same(C.source_partition_limits,native.source_partition_limits)&&same(C.source_packing_limits,native.source_packing_limits),"all application copies of original source and runtime limits");
 check(same(C.qualified_streamed_linker,native.qualified_streamed_linker)&&same(C.qualified_recorded_builder,native.recorded_builder),"original complete qualified tool and recorded builder retained");
 let inverse=JSON.parse(pub.complete_native_contract_derivation.complete_after);
 inverse.step_word_application_entry_pending=true;delete inverse.step_word_application_entry;
 check(json(inverse)===pub.complete_native_contract_derivation.complete_before,"complete native contract metadata reverse");
 check(native.step_word_application_entry_pending===false&&native.step_word_application_entry.namespace===NS&&native.step_word_application_entry.planned_native_case_processes===64&&native.step_word_application_entry.actual_native_case_processes===null,"explicit pending-current-image application entry");
 check(Object.keys(pub.files).length===27&&Object.keys(C.local_inputs).length===26,"exact27 application production files");
 for(const [name,pin]of Object.entries(C.local_inputs))check(same(id(pub.files[name]),pin),"complete local application pin "+name);
 check(json(C)===pub.files["contract.json"],"complete serialized final application contract");
 check(same(C.native_producer.contract,id(pub.complete_native_contract_derivation.complete_after))&&same(C.source_contract,C.native_producer.contract),"same exact native contract in both application bindings");
 check(C.native_producer.publication===null&&C.current_runtime_image===null&&C.current_runtime_ELF===null&&C.current_runtime_stack===null,"no invented publication, native image, ELF or stack");
 for(const key of ["old_image_qualification_inherited","current_native_qualification_transferred","old_c55d_or8492_image_reused","application_executed","compiler_executed","linker_executed","Torch_executed","runtime_qualified","original_reference_received","independent_ieee_helper_oracle_runtime_qualification"])
  check(C[key]===false,"unexecuted qualification boundary "+key);
 check(C.original_Adam16_gate_unchanged===true&&C.old_Adam16_result_inherited===false,"existing Adam16 source gate preserved independently");
 const prov=JSON.parse(pub.files["source-provenance.json"]);
 check(same(prov,core.complete_provenance)&&prov.complete_derived_files.length===9,"complete original nine derived files and source ledger");
 let edits=0;
 for(const r of prov.complete_derived_files){
  check(same(id(r.complete_before),r.before_identity)&&same(id(r.complete_after),r.after_identity),"both entire source identities "+r.name);
  let s=r.complete_before;
  for(const e of r.edits){check(s.split(e.before).length-1===e.occurrences,"exact forward edit context "+r.name+"/"+edits);s=s.split(e.before).join(e.after);edits++;}
  check(s===r.complete_after&&s===pub.files[r.name],"entire derived production "+r.name);
  for(const e of [...r.edits].reverse()){check(s.split(e.after).length-1===e.occurrences,"exact inverse edit context "+r.name+"/"+e.reason);s=s.split(e.after).join(e.before);}
  check(s===r.complete_before&&r.whole_forward_equal&&r.whole_inverse_equal,"complete source reverse "+r.name);
 }
 check(edits===35,"exact35 explicit source edits");
 const commonPin=id(pub.files["common.py"]);
 for(const file of ["build_admission.py","run_native.py","observe_resource.py","controller.py","reference.py","check_source.py"])
  check(pub.files[file].includes(commonPin.sha256),"full common source pin consumed "+file);
 check(pub.files["observe_resource.py"].includes("dict(bytes="+commonPin.bytes+",sha256="+JSON.stringify(commonPin.sha256)+")"),"resource observer binds exact helper size as well as digest");
 for(const name of ["basis-resource.py","basis-supervisor.py"]){
  check(pub.files[name]===input.core_input.parent[name],"entire original resource/process implementation "+name);
  check(same(id(pub.files[name]),C[name==="basis-resource.py"?"basis_resource":"basis_supervisor"]),"whole original helper contract "+name);
 }
 check(same(C.original_resource_limits,input.publication_input.parent_contract.original_resource_limits)&&same(C.comparison,input.publication_input.parent_contract.comparison),"unchanged complete original resource and exact numerical comparison objects");
 check(C.effective_resource_child_timeout_seconds===1200&&C.outer_phase_timeout_seconds===1800&&C.original_wire_request_response_timeout_seconds===120&&C.original_wire_finish_timeout_seconds===15,"actual child/outer/wire/finish deadlines unchanged");
 check(C.public_fields.length===12&&C.archived_reference_fields.length===14&&C.comparison.f32_tolerance===0&&C.comparison.f64_tolerance===0&&C.comparison.signed_zero_exact===true,"original12 public14 archived fields and exact finite signed words");
 const observe=s=>s.slice(s.indexOf("def observe("),s.indexOf("\ndef main(",s.indexOf("def observe(")));
 const per=[];
 for(const profile of ["f32step16","f64step16"]){
  const original=input.core_input.profiles[profile],p=C.profiles[profile],rawCase=pub.files[profile+"/cases.json"],plan=JSON.parse(rawCase),pfx=profile+"/";
  check(rawCase===original["cases.json"]&&same(id(rawCase),p.cases),"all original case source bytes "+profile);
  check(plan.cases.length===16&&plan.expected_case_count===16&&plan.expected_cycle_count===128&&plan.expected_snapshot_count===3168,"entire original case/cycle/snapshot population "+profile);
  check(same(plan.comparison,C.comparison)&&same(plan.native_tensor_fields,C.public_fields)&&same([...plan.original_tensor_fields].sort(),[...C.archived_reference_fields].sort()),"original full field and error policy "+profile);
  check(plan.cases.every(x=>x.parameters.every(t=>t.dtype===4))&&p.parameter_dtype===4&&p.initial_step_dtype===(profile==="f32step16"?0:4),"parameter dtype kept independent from scalar-step dtype "+profile);
  check(p.frame_count===(profile==="f32step16"?12728:12744)&&p.case_count===16&&p.cycle_count===128&&p.snapshot_count===3168,"fixed original complete observation plan "+profile);
  for(const name of ["public_wire.py","reader.py","compare_component.py"]){
   check(pub.files[pfx+name]===original[name],"entire original execution/decoder/comparison source "+pfx+name);
   check(pub.files[pfx+name]===input.historical_sources[p.historical_package+"/"+name],"fresh historical full source equality "+pfx+name);
  }
  const b=original["native.py"],a=pub.files[pfx+"native.py"];
  check(observe(a)===observe(b)&&observe(a).startsWith("def observe("),"full original observe body unchanged "+profile);
  const bSource=b.match(/^SOURCE=.*$/m)?.[0],bNative=b.match(/^NATIVE=.*$/m)?.[0];
  check(typeof bSource==="string"&&typeof bNative==="string","both original source and image declarations "+profile);
  check(b.replace(bSource,"SOURCE="+JSON.stringify(C.source)).replace(bNative,"NATIVE=None")===a,"only source and closed old-image declarations differ "+profile);
  check(pub.files[pfx+"historical-source-lock.json"]===original["source-lock.json"],"complete old package lock retained "+profile);
  const oldLock=JSON.parse(original["source-lock.json"]),oldMap={};
  for(const row of oldLock.files){check(!Object.prototype.hasOwnProperty.call(oldMap,row.path),"unique old package file "+profile+"/"+row.path);oldMap[row.path]={bytes:row.bytes,sha256:row.sha256};}
  const actualPaths=Object.keys(C.historical_inputs).filter(x=>x.startsWith(p.historical_package+"/")).map(x=>x.slice(p.historical_package.length+1));
  check(same(actualPaths.sort(),[...Object.keys(oldMap),"source-lock.json"].sort()),"exact complete old source population "+profile);
  for(const[name,pin]of Object.entries(oldMap))check(same(C.historical_inputs[p.historical_package+"/"+name],pin),"full original old package pin "+profile+"/"+name);
  check(oldLock.files.length===(profile==="f32step16"?47:24),"unchanged original source-lock population "+profile);
  const local=JSON.parse(pub.files[pfx+"source-lock.json"]);
  check(local.files.length===6&&same(local.files.map(x=>x.path).sort(),["cases.json","native.py","public_wire.py","reader.py","compare_component.py","historical-source-lock.json"].sort()),"closed current six-file observer package "+profile);
  for(const row of local.files)check(same(id(pub.files[pfx+row.path]),{bytes:row.bytes,sha256:row.sha256}),"whole current observer source-lock pin "+profile+"/"+row.path);
  check(pub.files[pfx+"public_wire.py"].includes("HTOPT067")&&pub.files[pfx+"reader.py"].includes("HTOPT067"),"same original public request and independent reader magic "+profile);
  for(const key of ["changed_request_magic_rejected","changed_reported_tensor_bytes_rejected","changed_response_ledger_rejected","changed_public_fill_scalar_word_rejected","changed_reported_public_fill_value_rejected"])
   check(pub.files[pfx+"compare_component.py"].includes("'"+key+"'"),"all original independent pure-reader controls "+profile+"/"+key);
  check(pub.files[pfx+"compare_component.py"].includes("C.AUDIT==dict(process_attempts=0,Torch_import_attempts=0)")&&pub.files[pfx+"compare_component.py"].includes("is_view_and_storage_hex_qualification=False"),"original pure audit and exact12 scope preserved "+profile);
  const ref=p.reference_originals;
  check(Object.keys(ref.complete_original_files).length===10&&Object.values(ref.complete_original_files).reduce((s,x)=>s+x.bytes,0)===ref.complete_original_bytes,"all ten entire historical reference files "+profile);
  check(same(ref.complete_original_files[ref.mathematics_relative_path],p.reference)&&same(ref.historical_custody,ref.complete_original_files["complete-private-after.json"]),"whole mathematical and before/after custody pins "+profile);
  check(ref.historical_private_files_rechecked_here===false&&ref.historical_physical_environment_recreated===false&&ref.new_Torch_execution===false,"historical/current custody boundary "+profile);
  per.push({profile,complete_cases:id(rawCase),complete_observer:id(a),complete_reader:id(pub.files[pfx+"reader.py"]),complete_comparator:id(pub.files[pfx+"compare_component.py"]),reference:p.reference,original_files:10,original_bytes:ref.complete_original_bytes,source_only:true});
 }
 check(same(C.expected_populations.per_image,{cases:32,cycles:256,snapshots:6336,fields:76032,frames:25472})&&same(C.expected_populations.both_images,{cases:64,cycles:512,snapshots:12672,fields:152064,frames:50944}),"both frozen complete profile populations on two new images");
 check(C.expected_populations.independent_native_case_processes===64&&C.expected_populations.runtime_compiler_linker_children===128&&C.expected_populations.separate_fresh_linker_children===8,"runtime observations and both build populations are distinct");
 check(C.historical_reference.complete_original_files===20&&C.historical_reference.complete_original_bytes===58095591&&C.historical_reference.actual_references_materialized_here===false,"complete historical20 payloads pending actual restoration");
 check(C.historical_publication==="b9fce978e015a616e846d98bddafaba52b2df14b"&&Object.keys(C.historical_inputs).length===135&&Object.keys(C.historical_git_blobs).length===135&&C.historical_sparse_paths.length===4,"exact fixed complete135 historical input graph");
 const hist=input.historical_readback,unique=new Set(),paths=new Set();
 check(hist.publication===C.historical_publication&&hist.unique_blobs===100&&hist.path_count===135&&hist.unique_bytes===6281372&&hist.archives_decoded===false&&hist.reference_report_payloads_received===false,"actual whole source and encoded transports received without claiming decoded observations");
 for(const r of hist.complete_rows){
  check(!unique.has(r.blob_sha)&&same(r.whole_identity,{bytes:r.bytes,sha256:r.sha256})&&r.complete_raw_received===true,"one complete historical immutable source "+r.blob_sha);unique.add(r.blob_sha);
  for(const p of r.paths){check(!paths.has(p)&&C.historical_git_blobs[p]===r.blob_sha&&same(C.historical_inputs[p],r.whole_identity),"every historical source path bound "+p);paths.add(p);}
 }
 check(unique.size===100&&paths.size===135,"whole unique source/path multiplicities close");
 const reference=pub.files["reference.py"],controller=pub.files["controller.py"],binding=pub.files["build_admission.py"],run=pub.files["run_native.py"],resource=pub.files["observe_resource.py"];
 for(const s of ["finally:sys.argv=original","all ten original reference files","same original eleven-predicate process","actual_references_materialized_here","PASS_COMPLETE_HISTORICAL_REFERENCE_BYTES_AND_SOURCE_ONLY"])
  check(s==="actual_references_materialized_here"?C.historical_reference[s]===false:reference.includes(s),"historical restoration exact boundary "+s);
 for(const s of ['"--index",str(origin/"transport-index.json")','"--output",str(target/"complete-originals.tar.gz")','"--archive",str(target/"complete-originals.tar.gz")','"--parts",str(origin/"parts")','original=target/"restored/original/reference-step-word"'])
  check(reference.includes(s),"complete original restoration CLI "+s);
 const originals=input.original_reference_sources;
 check(originals.f32_reassemble===input.historical_sources[C.profiles.f32step16.reference_originals.historical_root+"/reassemble.py"]&&originals.f32_verify===input.historical_sources[C.profiles.f32step16.reference_originals.historical_root+"/verify.py"]&&originals.f64_restore===input.historical_sources[C.profiles.f64step16.reference_originals.historical_root+"/restore.py"],"three complete original restoration implementations pinned");
 for(const s of ["--index","--output","--report"])check(originals.f32_reassemble.includes(s),"original F32 assembler CLI "+s);
 for(const s of ["--archive","--output","--report","PASS_ALL10_COMPLETE_REFERENCE_ORIGINALS","r['identity']['mode']","whole"])check(s==="whole"?originals.f32_verify.includes("pin(a.archive.read_bytes())==EXPECTED"):originals.f32_verify.includes(s),"original F32 whole archive verifier "+s);
 check(originals.f64_restore.includes('for k in ("index","parts","output"):ap.add_argument("--"+k,type=Path,required=True)'),"original F64 generated three-option CLI");
 for(const s of ["PASS_COMPLETE_ORIGINALS_REASSEMBLED_AND_RESTORED","process_attempts","Torch_import_attempts"])check(originals.f64_restore.includes(s),"original F64 complete restore API "+s);
 for(const s of ["registry[\"context\"]==current_context","list(R.NORMAL)","len(R.NORMAL)==7","old.check_receipt","old.check_native","K.check_native_arguments","S.check_partition","S.bind","L.rebind","len(compared)==130","Owner_imports=21"])
  check(binding.includes(s),"same-workspace original cold/source admission "+s);
 check(binding.includes('"--context"')===false&&binding.includes('"context","output"')&&controller.includes('"--context",str(output/"outer-context.json")'),"outer context transported explicitly into isolated binding child");
 check(binding.includes('current_context.get("GITHUB_REPOSITORY")')&&!binding.includes("os.environ"),"no empty isolated child environment substitutes for actual outer context");
 check(controller.includes("set(outer)==set(c[\"context_keys\"])")&&controller.includes('G.save(output/"outer-context.json"'),"whole official outer context is saved and exactly matched");
 check(controller.includes('for side in ("a","b"):')&&controller.includes('for profile in ("f32step16","f64step16"):')&&controller.includes('result["native_wrapper_attempted"]=True'),"all four complete observation attempts are independent");
 check(controller.includes('except BaseException:\n                    result["complete_failure"]=traceback.format_exc()')&&controller.includes('G.save(target/"result.json",result);checkpoint()'),"each profile retains failure before next independent attempt");
 check(controller.includes('actual_total_native_case_processes=None')&&controller.includes("if complete:")&&controller.includes('totals==c["expected_populations"]["both_images"]'),"actual totals null until all four complete comparisons");
 check(controller.includes('initial_binding.pop("outer_context_input")')&&controller.includes("final_binding==initial_binding"),"final full cold custody equality excludes only separately recorded context input");
 check(controller.includes("P.execute(argv,directory,1800,cwd=producer)")&&controller.includes('original.check_receipt(receipt,directory)'),"original outer supervisor actual timeout and EOF predicates");
 check(run.includes("N.observe(binary,folder,case)")&&!run.includes("N.main(")&&run.includes("N.SOURCE==G.SOURCE and N.NATIVE is None"),"original public observer called without old fixed image main");
 check(run.includes('result["rows"].append(row)')&&run.includes('same_raw==image_raw and same_fact==image_fact'),"complete returned original rows and image identity kept after every case");
 check(resource.includes("P.execute(argv,a.output/\"control\",1200")&&resource.includes("original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged"),"all original sampled resource and process semantics retained");
 const baseWF=input.workflow_input.native_workflow;
 check(wf.complete_steps.length===18&&baseWF.complete_steps.length===15&&wf.complete_parent_reverse_equal,"one final18-step workflow derived from native15");
 check(Object.keys(wf.complete_source_pins).length===228&&sameMap(wf.complete_historical_pins,C.historical_inputs),"exact228 current and135 historical WF pins");
 const fullFiles={...Object.fromEntries(Object.entries(nativeOld.files).map(([n,r])=>[native.namespace+"/"+n,r])),...Object.fromEntries(Object.entries(pub.files).map(([n,r])=>[NS+"/"+n,r]))};
 fullFiles[pub.complete_native_contract_derivation.path]=pub.complete_native_contract_derivation.complete_after;fullFiles[wf.workflow_path]=wf.complete_current_workflow;
 check(Object.keys(fullFiles).length===46&&input.production_roster.length===46,"complete46 final production population");
 const pathsFinal=new Set();
 for(const r of input.production_roster){check(!pathsFinal.has(r.path)&&same(id(fullFiles[r.path]),{bytes:r.bytes,sha256:r.sha256}),"complete final production bytes "+r.path);pathsFinal.add(r.path);}
 for(const[path,pin]of Object.entries(wf.complete_source_pins)){
  if(path in fullFiles)check(same(id(fullFiles[path]),pin),"workflow directly pins final producer "+path);
  else check(same(baseWF.complete_source_pins[path],pin),"unchanged complete source/report input pin "+path);
 }
 check(wf.unchanged_parent_steps.length===12,"all12 other native steps unchanged");
 for(const r of wf.unchanged_parent_steps)check(baseWF.complete_steps[r.old_index]===wf.complete_steps[r.new_index]&&same(id(wf.complete_steps[r.new_index]),r.identity),"whole retained native workflow step "+r.old_index);
 for(const r of wf.complete_step_edits){
  let value=r.complete_before;for(const e of r.complete_edits){check(value.split(e.before).length-1===e.count,"whole WF forward context "+r.old_index+"/"+e.reason);value=value.split(e.before).join(e.after);}
  check(value===r.complete_after&&value===wf.complete_steps[r.new_index],"complete edited WF step "+r.old_index);
  for(const e of [...r.complete_edits].reverse()){check(value.split(e.after).length-1===e.count,"whole WF reverse context "+r.old_index+"/"+e.reason);value=value.split(e.after).join(e.before);}
  check(value===r.complete_before,"whole WF step reverse "+r.old_index);
 }
 check(wf.complete_new_steps.length===3&&same(wf.complete_new_steps.map(x=>x.new_index),[3,5,12]),"only original historical checkout, all pins and full application steps added");
 const w=wf.complete_current_workflow,steps=wf.complete_steps;
 check(steps[3].includes(C.historical_publication)&&steps[3].includes('.toolchain/step3884-historical-reference'),"historical source uses exact independent original root");
 check(steps[12].includes("steps.cold.outcome == 'success'")&&steps[12].includes("steps.historical.outcome == 'success'")&&!steps[12].includes("continue-on-error"),"both required actual prerequisites and application failure propagation");
 check(steps[12].includes("--contract-sha256 "+id(pub.files["contract.json"]).sha256)&&steps[14].includes("--contract-sha256 "+id(pub.complete_native_contract_derivation.complete_after).sha256),"both complete contract CLI pins");
 check(steps[13].includes('id: "custody"')&&steps[14].includes('id: "archive"')&&steps[15].includes('id: "upload"')&&steps[16].includes('id: "retry"'),"original complete custody/archive/upload order after all application attempts");
 check(steps[16].includes("steps.upload.outcome == 'failure'")&&steps[17].includes("FIRST_DIGEST"),"original upload retry and final whole artifact identity");
 check(!/^    env:\r?$/m.test(w)&&w.includes("timeout-minutes: 360"),"valid step-only env and unchanged finite job budget");
 check(!w.includes("workflow_run")&&!w.includes("schedule:"),"single exact workflow entry without recurring or dependent reruns");
 check(wf.application_executed===false&&wf.workflow_dispatched===false&&wf.actual_new_native_image===null,"workflow source is not actual execution");
 check(input.workflow_repair.production_emitted_before_failure===false&&input.workflow_repair.actual_failure.includes("exact forward count 3"),"original generator indentation failure retained");
 return {schema:"heptatorch.main3884.step32.finite-complete-source-review.v1",status:"PASS_COMPLETE_FINAL_3884_SOURCE_INTERFACES_ONLY",
  check_count:rows.length,checks:rows,source:C.source,Owner_source:C.Owner_source,production_files:input.production_roster,
  complete_profiles:per,source_edit_count:edits,complete_historical_source_files:135,complete_historical_unique_blobs:100,
  complete_historical_source_unique_bytes:6281372,complete_reference_payload_files_planned:20,complete_reference_payload_bytes_planned:58095591,
  complete_workflow:wf.after_identity,workflow_steps:18,current_pins:228,historical_pins:135,
  planned_actual_populations:C.expected_populations,original_resources:C.original_resource_limits,
  actual_native_image:null,actual_application_counts:null,actual_reference_restoration:false,
  original_native_or_Torch_qualification_inherited:false,Python_executed:false,native_executed:false,Torch_executed:false,
  archive_decoded:false,workflow_dispatched:false,qualification:"SOURCE_ONLY_WAITING_FOR_NEW3884_ACTUAL_DOUBLE_COLD_AND_COMPLETE_APPLICATION_REPORTS"};
}