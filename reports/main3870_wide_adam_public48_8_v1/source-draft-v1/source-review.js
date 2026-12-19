function reviewWide3870ApplicationSource(input,production,wf,U){
 const id=typeof U==="function"?U:U.identity,checks=[];const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function check(ok,label,detail){if(!ok)throw Error(label);checks.push({label,...(detail===undefined?{}:{detail})});}
 const files=production.files,c=production.contract,native=JSON.parse(input.native_contract);
 check(Object.keys(files).length===36,"exact36 complete independent application files");
 check(c.execution_enabled===false&&c.source_preflight_actual_receipt===null&&c.current_runtime_image===null&&c.current_runtime_ELF===null&&c.current_runtime_stack===null,"new3870 actual gates remain pending");
 check(same(c.source,input.source)&&c.source.bytes===12638503&&c.source.sha256==="a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d","exact new source without old image transfer");
 check(same(c.Owner_source,native.Owner_source)&&c.Owner_source.bytes===26483&&native.Owner_imports===21,"complete new Owner source and import count");
 check(same(c.native_producer.contract,id(input.native_contract))&&c.native_producer.namespace===native.namespace,"complete actual producer contract identity");
 check(c.workflow_path===native.workflow_path&&c.workflow_path===wf.workflow_path,"same native contract and actual workflow path");
 check(same(c.native_original_limits,native.limits)&&same(c.source_partition_limits,native.source_partition_limits)&&same(c.source_packing_limits,native.source_packing_limits),"all original source/native limits preserved");
 check(c.original_global_source_prediction.accepted===false&&c.original_global_source_prediction.external_calls===39504&&c.original_global_source_prediction.threshold===32768,"old strict global source prediction stays false");
 for(const[name,pin]of Object.entries(c.local_inputs))check(typeof files[name]==="string"&&same(id(files[name]),pin),"whole local source "+name,pin);
 check(Object.keys(c.local_inputs).length===35&&!c.local_inputs["contract.json"],"complete noncircular local contract population");
 check(files["contract.json"]===JSON.stringify(c,null,2)+"\n","entire generated contract raw identity");
 const common=id(files["common.py"]);
 for(const name of ["reference.py","build_admission.py","run_native.py","controller.py","check_source.py"]){
  check(files[name].includes(common.sha256),"complete common pin "+name);
  check(files[name].includes('dont_inherit=True,optimize=0')&&files[name].includes('path.read_bytes()==raw'),"whole imported helper unchanged "+name);
 }
 check(files["observe_resource.py"].includes(common.sha256)&&files["observe_resource.py"].includes("bytes="+common.bytes),"resource wrapper common pin");
 check(files["basis-resource.py"]===input.resource&&files["basis-supervisor.py"]===input.supervisor,"whole original resource and process modules unchanged");
 check(files["archive_reader.py"]===input.archive_reader,"whole original archive reader unchanged");
 const provenance=JSON.parse(files["source-provenance.json"]);
 check(same(provenance.profile_input,input.profile_input)&&provenance.profile_generator===input.profile_generator,"complete original profile source inputs preserved");
 check(provenance.complete_original_resource===input.resource&&provenance.complete_original_supervisor===input.supervisor,"complete resource origins retained");
 const profile=provenance.profile_generation;
 for(const[name,raw]of Object.entries(profile.files))check(files[name]===raw,"complete generated original profile "+name,id(raw));
 function inverseWhole(row){
  let current=row.complete_original;
  check(same(id(current),row.original),"whole edit input "+row.path);
  for(const e of row.edits){
   check(same(id(current),e.before_source)&&current.split(e.before).length-1===e.count,"source edit before "+row.path+" "+e.before);
   let coord=current;for(const at of [...e.before_offsets].reverse()){check(coord.slice(at,at+e.before.length)===e.before,"positive coordinate "+row.path);coord=coord.slice(0,at)+e.after+coord.slice(at+e.before.length);}
   const next=current.split(e.before).join(e.after);
   check(coord===next&&same(id(next),e.after_source),"whole positive source "+row.path);
   let inverse=next;for(const at of [...e.after_offsets].reverse()){check(inverse.slice(at,at+e.after.length)===e.after,"inverse coordinate "+row.path);inverse=inverse.slice(0,at)+e.before+inverse.slice(at+e.after.length);}
   check(inverse===current&&next.split(e.after).join(e.before)===current,"both complete source inverses "+row.path);
   current=next;
  }
  check(current===row.complete_current&&same(id(current),row.current),"complete source derivation result "+row.path);
 }
 for(const row of profile.complete_derivations)inverseWhole(row);
 check(profile.complete_derivations.map(x=>x.edits.length).join(",")==="2,1,1,11","four exact source derivations and original16changes");
 function defs(raw){const rows=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)],result={};for(let i=0;i<rows.length;i++){const begin=rows[i].index,end=i+1<rows.length?rows[i+1].index:raw.indexOf("\nif __name__",begin);result[rows[i][1]]=raw.slice(begin,end<0?raw.length:end).trimEnd();}return result;}
 const nativeDefs=defs(input.profile_input.native);
 for(const name of ["public48","wide8"]){
  const code=files[name+"/native.py"];check(same(defs(code),nativeDefs),"all original observer functions and old main intact "+name);
  check(code.includes("NATIVE=None")&&!code.includes("'b795bfe99ec44a177824dddde1f26b9a8974e79d1c9c16c852bd35e546781bbf'"),"old image identity removed and direct old main closed "+name);
  check(files[name+"/cases.json"]===input.profile_input.profiles[name].cases,"exact whole original case JSON "+name);
  const plan=JSON.parse(files[name+"/cases.json"]),p=c.profiles[name];
  check(plan.cases.length===p.case_count&&plan.expected_case_count===p.case_count,"complete case population "+name);
  check(plan.expected_cycle_count===p.cycle_count&&plan.cases.reduce((s,x)=>s+x.cycles.length,0)===p.cycle_count,"all original cycle objects "+name);
  check(plan.expected_snapshot_count===p.snapshot_count&&plan.cases.reduce((s,x)=>s+x.expected_snapshot_count,0)===p.snapshot_count,"all original snapshot counts "+name);
  check(same(plan.comparison,c.comparison)&&plan.comparison.f32_tolerance===0&&plan.comparison.f64_tolerance===0&&plan.comparison.signed_zero_exact===true,"exact unchanged numeric policy "+name);
  check(same(plan.native_tensor_fields,c.public_fields)&&same(plan.original_tensor_fields,c.archived_reference_fields)&&c.public_fields.length===12&&c.archived_reference_fields.length===14,"all original public/reference fields "+name);
  const lock=JSON.parse(files[name+"/source-lock.json"]);check(lock.files.length===5,"full original profile lock "+name);
  for(const row of lock.files)check(same(id(files[name+"/"+row.path]),{bytes:row.bytes,sha256:row.sha256}),"full profile lock pin "+name+"/"+row.path);
  const compare=files[name+"/compare_component.py"];for(const str of ["C.decode_saved_frames(requests,responses,ledger,terminal['pid'])","C.SavedAdamDefaultReader(frames,nrow,declared).run()","type(actual[key]) is not type(expected[key]) or actual[key]!=expected[key]","C.AUDIT==dict(process_attempts=0,Torch_import_attempts=0)","original14_qualified=False"])check(compare.includes(str),"original complete pure comparison clause "+name+" "+str);
 }
 check(files["wide8/public_wire.py"]===input.profile_input.wire&&files["wide8/reader.py"]===input.profile_input.reader&&files["wide8/compare_component.py"]===input.profile_input.compare,"original entire wide8 wire/reader/comparator unchanged");
 check(files["public48/public_wire.py"]===input.profile_input.wire.replace("HTOPT065","HTOPT066")&&files["public48/reader.py"]===input.profile_input.reader.replace("HTOPT065","HTOPT066"),"only public48 protocol marker changed");
 const wrapper=input.resource_wrapper_derivation;let staged=wrapper.before;
 for(const e of wrapper.edits){check(staged.split(e.before).length===2,"resource edit unique");const next=staged.replace(e.before,e.after);check(next.replace(e.after,e.before)===staged,"whole resource edit inverse");staged=next;}
 check(staged===wrapper.after&&staged===files["observe_resource.py"],"whole exact original resource wrapper derivation");
 const oldDefs=defs(wrapper.before),newDefs=defs(wrapper.after);
 check(same(Object.keys(oldDefs),Object.keys(newDefs))&&Object.keys(oldDefs).filter(k=>oldDefs[k]!==newDefs[k]).join(",")==="main","only resource wrapper main changed; four helpers original");
 for(const literal of ["startup_disk_bytes':8589934592","disk_reserve_bytes':2147483648","startup_memory_bytes':3221225472","memory_reserve_bytes':2147483648","group_output_cap_bytes':4294967296","stop_before_group_bytes':3758096384","timeout_seconds':3600"])check(staged.includes(literal),"original resource boundary "+literal);
 check(staged.includes("terminal=P.execute(argv,a.output/\"control\",1200")&&staged.includes('terminal["timeout_seconds"]==1200'),"actual original1200 child bound retained");
 for(const str of ['terminal["stdout_EOF"]','terminal["stderr_EOF"]','terminal["stderr_bytes"]==0','not any(terminal.get(k) for k in BAD)','P.violation(final,LIMITS) is None','original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged'])check(staged.includes(str),"original resource terminal gate "+str);
 const binding=files["build_admission.py"];
 for(const str of ['old.check_receipt(row["process_receipt"]','S.bind(root/"admission",base,c)','L.rebind(root,base,upstream,c)','K.check_native_arguments(output,builds[side],c)','old.check_native(output,c)','complete_compared_files','len(compared)==130','sum(len(r["processes"]) for r in builds.values())==128','source/\"units/owners.hepta\"','output/\"owners.hepta\"','prepared/partition/units/owners.hepta','prepared/independent-check-only/owners.hepta'])check(binding.includes(str),"whole current native admission interface "+str);
 check(!binding.includes('prepared/source/owners.hepta'),"unproduced draft Owner path absent");
 check(binding.includes('len(R.NORMAL)==7')&&binding.includes('row["argv"]==row["process_receipt"]["argv"]==argv')&&binding.includes('row["cwd"]==str(base)')&&binding.includes('row["timeout_seconds"]==1800'),"all actual seven original stage invocations");
 check(binding.includes('cold["application_executed"] is False')&&binding.includes('cold["runtime_qualified"] is False'),"original bounded successful cold report false flags preserved");
 const reference=files["reference.py"];
 for(const str of ['original.publication(','original.restore_encoded(','expected_archive=fixed["archive"]','receipt["verified_files"]==1630','receipt["verified_file_bytes"]==263679133','receipt["all_complete_members_and_modes_verified"] is True','original_tensor_fields','complete_original_reference_metadata={key:value for key,value in ref.items() if key!="rows"}','before_after=inputs.finish()'])check(reference.includes(str),"full historical restoration "+str);
 check(reference.includes('archived_code_executed=False')&&reference.includes('full_current_private_custody=False')&&reference.includes('Torch_executed=False'),"historical-only custody scope retained");
 const publication=JSON.parse(input.publication),transport=JSON.parse(input.transport),fixed=c.historical_reference;
 check(same(fixed.publication,id(input.publication))&&same(fixed.transport,id(input.transport))&&same(fixed.archive,publication.archive)&&same(fixed.index,publication.archive_index),"whole fixed historical metadata identities");
 check(Object.keys(fixed.complete_fixed_files).length===82&&Object.keys(publication.files).length===81,"all82 fixed checkout members");
 let offset=0;for(const row of transport.parts){check(row.offset===offset,"complete contiguous original reference part "+row.path);check(same(row.encoded,fixed.complete_fixed_files[row.path]),"whole encoded reference part "+row.path);offset+=row.decoded.bytes;}
 check(transport.parts.length===76&&offset===fixed.archive.bytes,"whole original76part XZ");
 for(const name of ["public48","wide8"])check(same(c.profiles[name].reference,JSON.parse(input.consumer_candidate).references[name]),"entire original reference pin "+name);
 const observer=files["run_native.py"];
 check(observer.includes('row=N.observe(binary,folder,case)')&&observer.includes('for index,case in enumerate(plan["cases"]):'),"actual original observer called once for every complete case");
 check(observer.includes('G.need(N.SOURCE==G.SOURCE and N.NATIVE is None')&&observer.includes('binary=Path(image["path"])'),"only complete dynamically admitted current image used");
 check(observer.includes('same_raw==image_raw and same_fact==image_fact'),"whole current image immutable after every case");
 check(observer.includes('status="FAIL_PUBLIC_NATIVE"')&&observer.includes('cases=None,cycles=None,snapshots=None,frames=None'),"failed aggregate cannot substitute plan counts");
 const controller=files["controller.py"];
 for(const str of ['for side in ("a","b")','for profile in ("public48","wide8")','result["complete_failure"]=traceback.format_exc()','P.execute(argv,directory,1800,cwd=producer)','original.check_receipt(receipt,directory)','initial_binding.pop("outer_context_input")','final_binding==initial_binding','actual_counts={k:q[k] for k in ("cases","cycles","snapshots","fields","frames")}'])check(controller.includes(str),"independent actual applications and terminal rebind "+str);
 check(controller.includes('base==producer/".toolchain/object-stream-baseline"')&&controller.includes('upstream==producer/".toolchain/hepta"')&&controller.includes('historical==producer/".toolchain/wide3870-historical-reference"'),"actual original nested checkout paths accepted exactly");
 check(controller.includes('output==gate/"applications/wide48-8"')&&controller.includes('all_inputs_unchanged=True'),"complete application subtree included in original archive with source custody");
 check(same(c.expected_populations.both_images,{cases:112,cycles:896,snapshots:21728,fields:260736,frames:87576}),"both complete declared populations");
 check(c.original_Adam16_gate_unchanged===true&&c.old_Adam16_result_inherited===false&&c.option_domain_426.current_runtime_executed===false,"old Adam16 and426 source/native domains not conflated");
 const diffs=JSON.parse(files["boundaries/four-platform-ULP-differences.json"]);
 check(same(diffs.map(x=>x.index),[687,1042,1390,2551]),"all four old exact indices");
 for(const d of diffs){const delta=BigInt("0x"+d.native_hex)-BigInt("0x"+d.platform_hex);check(delta===1n||delta===-1n,"entire original one-ULP difference "+d.index);}
 check(files["boundaries/option-fixture.json"]===input.boundary_files["boundaries/option-fixture.json"],"whole426 u64 JSON tokens preserved without JS numeric roundtrip");
 for(const name of ["check_source.py","reference.py","build_admission.py","observe_resource.py","run_native.py","controller.py"])check(files[name].includes("except BaseException")&&files[name].includes("report.json"),"full failure preservation "+name);
 check(wf.step_count===18&&wf.current_pins===201&&wf.historical_pins===82&&wf.execution_enabled===false,"complete inactive18-step source/native/application workflow");
 const oldSteps=wf.complete_original.split("      -\n").slice(1),newSteps=wf.workflow.split("      -\n").slice(1);
 for(let i=1;i<15;i++)if(i!==3)check(oldSteps[i]===newSteps[wf.old_to_new_steps[i]],"entire original unchanged workflow step "+i);
 for(const[name,pin]of Object.entries(wf.complete_pins)){const prefix=c.namespace+"/";if(name.startsWith(prefix))check(same(pin,id(files[name.slice(prefix.length)])),"actual complete workflow app pin "+name);}
 check(wf.complete_application_step.includes(id(files["contract.json"]).sha256)&&wf.complete_historical_input_program.includes(id(files["contract.json"]).sha256),"both exact app contract CLI/input pins");
 check(wf.workflow.includes("    if: false\n")&&!/^    env:\r?$/m.test(wf.workflow),"inactive job and valid exact environment scope");
 check(wf.workflow.includes('id: "wide48_wide8"')&&wf.workflow.indexOf('id: "wide48_wide8"')<wf.workflow.indexOf('id: "custody"'),"all application attempts precede original always custody");
 check(!wf.complete_application_step.includes("continue-on-error"),"application failure remains original failed job");
 let inverse=wf.workflow;
 for(const e of [...wf.complete_edits].reverse()){
  for(const at of [...e.after_offsets].reverse()){check(inverse.slice(at,at+e.after.length)===e.after,"whole workflow inverse coordinate "+e.name);inverse=inverse.slice(0,at)+e.before+inverse.slice(at+e.after.length);}
 }
 check(inverse===wf.complete_original,"complete old fifteen-step workflow restored");
 return{schema:"heptatorch.wide3870.application-complete-source-review.v1",status:"PASS_COMPLETE_INACTIVE_APPLICATION_SOURCE_AND_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,
 complete_production_roster:Object.entries(files).map(([path,raw])=>({path,...id(raw)})),workflow:wf.workflow_identity,
 original_48_case_source:id(files["public48/cases.json"]),original_8_case_source:id(files["wide8/cases.json"]),
 exact_original_observer_functions_retained:true,full_426_raw_tokens_preserved:true,all_four_prior_ULP_differences_preserved:true,
 all_original_resource_and_native_budgets_preserved:true,original_Adam16_unchanged:true,
 archive_downloaded:false,reference_originals_received:false,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,
 actual_runtime_image:null,execution_enabled:false,qualification:"HOLD"};
}