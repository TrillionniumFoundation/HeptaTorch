function reviewMain3908PerformanceInterfaces(input,assembled,U){
  const checks=[], facts={};
  function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Object.assign(new Error(label),{complete_checks:checks});}
  function stable(v){if(Array.isArray(v))return v.map(stable);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])]));return v;}
  const same=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
  const id=s=>U.identity(s);
  const ns="tools/current_runtime/main3908_performance_v1";
  const path=".github/workflows/hia-main3908-same-host-performance.yml";
  const files=assembled.complete_files, C=JSON.parse(files[ns+"/contract.json"]);
  const M=files[ns+"/metrics.py"], R=files[ns+"/run.py"], A=files[ns+"/archive.py"], S=files[ns+"/check_source.py"], W=files[path], D=files[ns+"/README.md"];
  function contains(raw,needle,label){need(raw.includes(needle),label);}
  function fn(raw,name){
    const lines=raw.split("\n"); const matches=lines.map((x,i)=>x.startsWith("def "+name+"(")?i:-1).filter(i=>i>=0);
    need(matches.length===1,"one entire top-level Python definition "+name);
    const from=matches[0];let end=lines.findIndex((x,i)=>i>from&&/^(def |class |if __name__)/.test(x));if(end<0)end=lines.length;
    return lines.slice(from,end).join("\n");
  }
  const original=input.complete_original_component_sources;
  need(Object.keys(files).length===7,"exact seven new production files");
  need(assembled.existing_production_files_modified.length===0,"no existing production source changed");
  for(const [p,raw]of Object.entries(files))need(same(id(raw),assembled.complete_file_identities[p]),"whole generated identity "+p);
  for(const [leaf,pin]of Object.entries(C.local_inputs))need(same(id(files[ns+"/"+leaf]),pin),"whole local consumer pin "+leaf);
  need(Object.keys(C.local_inputs).length===5,"all authored local inputs pinned");
  need(Object.keys(C.repository_inputs).length===151,"complete original small-source population151");
  for(const [p,pin]of Object.entries(C.repository_inputs)){
    need(typeof p==="string"&&!p.startsWith("/")&&!p.split("/").includes("..")&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[a-f0-9]{64}$/.test(pin.sha256),"canonical exact original source row "+p);
  }
  need(Object.keys(original).length===24,"all24 complete original interface sources supplied");
  for(const [key,row]of Object.entries(original)){
    need(same(id(row.complete_source),row.identity),"complete original source bytes "+key);
    need(same(row.identity,C.repository_inputs[row.path]),"whole original source bound to production contract "+key);
    need(/^[a-f0-9]{40}$/.test(row.original_blob)&&/^[a-f0-9]{40}$/.test(row.publication),"immutable original locator "+key);
  }
  const parents={};
  for(const name of ["main3884","main3908"]){
    const nativeRaw=input.complete_native_contracts[name],appRaw=input.complete_application_contracts[name];
    const native=JSON.parse(nativeRaw),app=JSON.parse(appRaw),v=C.variants[name]; parents[name]={native,app};
    need(same(id(nativeRaw),v.native_contract)&&same(id(appRaw),v.application_contract),"whole two original component contracts "+name);
    need(same(native.candidate,v.source)&&same(app.source,v.source),"same full source on original native/application "+name);
    for(const key of ["compiler","linker","Owner_source","limits","source_partition_limits"]){
      need(same(native[key],C[key==="limits"?"native_limits":key]),"complete unchanged "+name+" "+key);
    }
    need(same(app.Owner_source,C.Owner_source)&&same(app.original_resource_limits,C.application_resource_limits),"original application Owner and resource budgets "+name);
    need(same(app.combined_expected_populations.both_images,C.expected_populations),"all original48 two-image populations "+name);
    need(same(app.native_producer.contract,v.native_contract),"application/native exact contract link "+name);
    need(native.baseline_commit===C.baseline_commit&&native.upstream_commit===C.upstream_commit,"same full fixed compiler sources "+name);
    need(native.functions===v.functions&&native.units===v.units&&2*(v.units+1)===v.actual_build_children_expected&&v.actual_fresh_linker_children_expected===8,"full functions/units/children "+name);
    for(const [p,pin]of Object.entries(native.local_inputs))need(same(C.repository_inputs[v.native_namespace+"/"+p],pin),"original native local input "+name+"/"+p);
    for(const [p,pin]of Object.entries(app.local_inputs))need(same(C.repository_inputs[v.application_namespace+"/"+p],pin),"original application local input "+name+"/"+p);
    need(same(C.repository_inputs[v.native_namespace+"/contract.json"],id(nativeRaw))&&same(C.repository_inputs[v.application_namespace+"/contract.json"],id(appRaw)),"all whole original contract pins in repository map "+name);
    need(same(C.repository_inputs[v.original_component_workflow],id(input.complete_original_workflows[name])),"original workflow remains pinned component source "+name);
  }
  for(const p of C.shared_fixture_paths){
    need(same(parents.main3884.app.local_inputs[p],parents.main3908.app.local_inputs[p]),"whole original fixture identity shared "+p);
    contains(fn(R,"bind_variants"),'inputs.read(left["app_root"] / path) == inputs.read(right["app_root"] / path)',"actual whole fixture-byte comparison retained "+p);
  }
  need(same(C.expected_populations,{cases:96,cycles:768,snapshots:18880,fields:226560,frames:75968}),"explicit original48 per-variant two-image population");
  need(C.variants.main3884.original_global_source_prediction.accepted===false&&C.variants.main3884.original_global_source_prediction.external_calls===40265,"parent strict source gate refusal retained");
  need(C.variants.main3908.original_global_source_prediction.accepted===true&&C.variants.main3908.original_global_source_prediction.external_calls===32732,"candidate source gate remains strict32732");
  need(C.native_limits.objects===64&&C.native_limits.stack_bytes===8388608&&C.native_limits.stack_reserve_bytes===4096&&C.native_limits.image_bytes===16777216,"original stack/object/image bounds unchanged");
  need(C.native_limits.link_bytes===33554432&&C.source_partition_limits.link_bytes===8388608,"separate original link and partition limits not conflated");
  need(C.execution_enabled===false&&C.required_current_behavior_qualification===null&&C.performance_measured===false&&C.native_executed===false&&C.application_executed===false,"current profile is disabled source-only");
  need(C.observed_current_behavior_pending_complete_host_receipt.activation_allowed_from_this_row===false&&C.observed_current_behavior_pending_complete_host_receipt.complete_host_qualification_received===false,"official successful summary cannot activate measurement");
  need(same(C.sampling,{samples_per_variant:1,warmup_runs:0,build_order:["main3884","main3908"],application_order:["main3908","main3884"]}),"exact bounded fixed sampling and opposite orders");
  const activate=fn(R,"activation");
  for(const text of ['contract["execution_enabled"] is True','row["publication"]','row["identity"]','q["complete_original_report_bytes_received"] is True','q["all_original_numeric_and_resource_predicates_passed"] is True','q["official_success_alone_used"] is False','{"original_application_report", "host_input",','"host_program", "host_result"','body = inputs.read(C.relative(ROOT, item["path"]), item["identity"])']){
    contains(activate,text,"actual prerequisite source guard "+text);
  }
  need(activate.indexOf('contract["execution_enabled"] is True')<activate.indexOf("raw = inputs.read"),"disabled refusal before any receipt or process");
  for(const p of ['actual["actual_total_native_case_processes"] == 96','actual["actual_cycles"] == 768','actual["actual_snapshots"] == 18880','actual["actual_public_fields"] == 226560','actual["actual_frames"] == 75968'])contains(activate,p,"whole actual prerequisite count "+p);
  const execute=fn(R,"execute"),application=fn(R,"run_application"),verify=fn(R,"verify_application"),cold=fn(R,"verify_cold");
  need(!/subprocess|os\.system|os\.environ\s*\[.*?\]\s*=/.test(R),"new outer driver delegates original processes without replacement environment or free shell");
  const originalPhase='NORMAL = ("source", "linker-source", "toolchain", "streamed-a", "streamed-b", "linker-bind", "cold")';
  for(const k of ["parent_run","current_run"]){
    const src=original[k].complete_source;
    contains(src,originalPhase,"same complete original phase order "+k);
    contains(fn(src,"execute"),"def execute(phase, root, base, upstream, contract):","actual five-argument original execute API "+k);
    contains(src,'receipt = supervisor.execute(argv, directory, timeout, cwd=base)',"original supervised child path "+k);
    contains(src,'old.check_receipt(receipt, directory)',"complete unchanged original child acceptance "+k);
    contains(src,'contract["outer_phase_timeout_seconds"]',"unchanged outer child limit "+k);
    contains(src,'timeout == 1800',"original1800-second outer bound "+k);
  }
  contains(R,originalPhase,"same exact outer seven phases");
  for(const k of ["parent_app_controller","current_app_controller"]){
    const src=original[k].complete_source;
    contains(src,"def main():","original zero-argument application main "+k);
    contains(src,'("producer-root","gate-root","base","upstream","historical-root","output")',"all original application CLI roots "+k);
    contains(src,'G.need(set(outer)==set(c["context_keys"])',"complete original real context "+k);
    contains(src,'output==gate/"applications/step16x2"',"actual original application directory "+k);
    contains(src,'original.check_receipt(receipt,directory)',"original application supervisor check "+k);
    contains(src,'report["original_adam16"]=extension',"whole original16 extension retained "+k);
    contains(src,'totals==c["combined_expected_populations"]["both_images"]',"original48 complete original count predicate "+k);
  }
  for(const flag of ["producer-root","gate-root","base","upstream","historical-root","output","contract-sha256"])contains(application,'"--'+flag+'"',"delegated original CLI "+flag);
  contains(application,'return variant["application"].main()',"same-process original application entry");
  contains(application,"finally:\n        sys.argv = previous","original argv restored even on failure");
  contains(execute,'variant["run"].execute(phase, target, base, upstream, variant["native"])',"original prep API invocation");
  contains(execute,'variant["run"].execute("cold", target, base, upstream, variant["native"])',"original cold API invocation");
  contains(execute,'variant["run"].execute("custody", target, base, upstream, variant["native"])',"original final custody API invocation");
  need(execute.indexOf('for phase in NORMAL[:-1]')<execute.indexOf('row = observe(metrics, name, "double-cold"')&&execute.indexOf('row = observe(metrics, name, "double-cold"')<execute.indexOf('row = observe(metrics, name, "original48-application"')&&execute.indexOf('row = observe(metrics, name, "original48-application"')<execute.indexOf('variant["run"].execute("custody"'),"all original prep before timed cold, app after cold, custody after attempted apps");
  contains(execute,'inputs.raw[left] == inputs.raw[right]',"entire independently built tools compared before timing");
  contains(execute,'complete_actual_observer_interpreter',"complete actual interpreter captured and physically rechecked");
  contains(execute,'complete_original_component_workflows',"pinned component workflow provenance separately retained");
  contains(execute,'actual_performance_workflow',"actual executing workflow separately captured");
  contains(execute,'report["complete_unchanged_bound_inputs"] = inputs.finish()',"whole original bound inputs reread at end");
  contains(execute,'not report["cleanup_failures"]',"cleanup or custody failures prevent final success");
  for(const text of ['cold["functions"] == variant["native"]["functions"]','cold["units_per_cold"] == units','cold["application_compiler_linker_children"] == 2 * (units + 1)','cold["separately_recorded_fresh_linker_children"] == 8','len(cold["complete_compared_files"]) == 4 + 2 * units','build["limits"] == variant["native"]["limits"]','cold["actual_ELF_relocation_rows_per_cold"] == 32732','cold["unchanged_strict_global_relocation_limit"] == 32768','cold["native"] == required_image','inputs.raw[images["a"]["path"]] == inputs.raw[images["b"]["path"]]','["st_dev"]','["st_ino"]'])contains(cold,text,"complete cold actual field binding "+text);
  for(const text of ['actual["all_inputs_unchanged"] is True','actual["historical_reference_reexecuted"] is False','actual["Torch_executed"] is False','actual["old_image_qualification_inherited"] is False','values == tuple(expected[key] for key in COUNT_KEYS)','actual["images"][side]["identity"] == cold["native"]','complete_original_application_phase_rows=actual["phases"]','complete_original_profile_receipts=actual["profiles"]','complete_original_adam16_extension=actual["original_adam16"]'])contains(verify,text,"whole original application result binding "+text);
  const observed=fn(R,"observe");
  need(observed.indexOf('row["raw_before"] = metrics.snapshot()')<observed.indexOf("value = action()")&&observed.indexOf("value = action()")<observed.indexOf('row["raw_after"] = metrics.snapshot()')&&observed.indexOf('row["raw_after"] = metrics.snapshot()')<observed.indexOf('row["verification"] = verify(value)'),"timing surrounds unchanged action, complete extra verification outside interval");
  contains(observed,'row["complete_failure"] = traceback.format_exc()',"primary action exception retained");
  contains(observed,'row["measurement_failure"] = traceback.format_exc()',"counter/host failure separately retained");
  contains(observed,'row["verification_failure"] = traceback.format_exc()',"complete functional failure separately retained");
  contains(observed,'if row["action_returned"] and row["measurement_failure"] is None:',"verification requires actual successful return and counters");
  need(observed.indexOf('row["verification"] = verify(value)')<observed.indexOf('row["accepted"] = True'),"no returned pipeline accepted before complete original verification");
  const snap=fn(M,"snapshot"),delta=fn(M,"delta"),pair=fn(M,"describe_pair");
  for(const t of ["time.monotonic_ns()","usage(resource.RUSAGE_SELF)","usage(resource.RUSAGE_CHILDREN)","monotonic_ns=str(wall)","threading.active_count() == 1"])contains(snap,t,"actual OS measurement endpoint "+t);
  for(const t of ['str(int(point["monotonic_ns"])) == point["monotonic_ns"]','int(after["monotonic_ns"]) - int(before["monotonic_ns"])','0 <= left <= right','wall_nanoseconds=str(elapsed)','"maxrss_before"','"maxrss_after"','not a per-sample peak or delta'])contains(delta,t,"exact endpoint/counter semantics "+t);
  for(const t of ['baseline["accepted"] is True and candidate["accepted"] is True','None if left == 0 else right/left','fixed_order_is_a_possible_confounder=True','statistical_significance_assessed=False','faster_conclusion=False','isolated_HIA_call_cost_measured=False'])contains(pair,t,"bounded descriptive comparison "+t);
  const docs=input.complete_CPython_resource_documentation;
  need(same(id(docs.complete_source),docs.identity)&&docs.ref==="v3.12.3","complete fixed CPython primary resource documentation");
  contains(docs.complete_source,"sum of resources used by all threads","actual RUSAGE_SELF scope supported by whole original docs");
  contains(docs.complete_source,"terminated and waited for","actual RUSAGE_CHILDREN scope supported by whole original docs");
  need(!original.supervisor.complete_source.includes("getrusage"),"original child wall receipts not misrepresented as per-child CPU");
  contains(original.supervisor.complete_source,"elapsed_seconds=time.monotonic() - started","original per-process wall observations preserved");
  contains(original.supervisor.complete_source,"env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'}","unchanged original restricted child environment");
  // Pure independent arithmetic checks only. These are not executions of Python or the candidate.
  const clockA=9007199254740993000n,clockB=9007199254865993000n;
  need(clockB-clockA===125000000n&&Number(clockB-clockA)/1e9===0.125,"independent exact large-clock protocol arithmetic");
  need((1.25-1)+(2.125-2)===0.375&&(2.5-2)+(3.25-3)===0.75&&0.375+0.75===1.125,"independent own/waited-child protocol arithmetic");
  for(const t of ['"negative wall duration"','"numeric clock instead of exact decimal string"','"noncanonical decimal clock"','"nonfinite CPU counter"','"decreasing own CPU counter"','"decreasing waited-child CPU counter"','"negative resource count"','"different observer process"','"concurrent measurement thread"','"missing raw resource field"'])contains(S,t,"planned direct Python refusal "+t);
  for(const t of ['"CONTROL_PRIMARY_ACTION_FAILURE"','"CONTROL_AFTER_COUNTER_FAILURE"','"CONTROL_FULL_ORIGINAL_PREDICATE_FAILURE"','R.observe(fake,','R.activation(NoRead(), disabled)','R.activation(NoRead(), missing)','first, second = M.snapshot(), M.snapshot()'])contains(S,t,"planned actual candidate-function protocol test "+t);
  need(C.expected_finite_CPython_protocol_controls===23&&assembled.actual_CPython_controls_executed===false,"23 CPython protocol controls planned but not falsely reported as executed");
  const archive=fn(A,"main"),window=original.window_archive.complete_source;
  contains(archive,'component.main()',"entire existing window exporter called, no replacement codec");
  contains(archive,'native["sha256"]',"native archive whole311c contract supplied separately");
  contains(archive,'original["transport_contract"]["sha256"]',"whole transport contract supplied separately");
  contains(archive,'sys.argv = previous',"archive argv always restored");
  contains(archive,'archive["independent_every_payload_readback"] is True',"complete payload physical readback required");
  contains(archive,'rows[0]["physical"] == physical["stat"]',"actual original archive physical shape matched");
  contains(window,'roster.append(dict(path=name, identity=identity(raw), mode=fact["mode"], physical=fact["stat"]))',"whole original archive physical producer shape");
  contains(window,'names = files_below(root)',"whole actual attempted evidence tree retained");
  need(C.archive_component.window_encoded_character_cap===4194304&&C.archive_component.whole_file_bytes===16777216&&C.archive_component.whole_selected_bytes===67108864&&C.archive_component.raw_stream_bytes===1048576&&C.archive_component.raw_part_bytes===900000,"all original archive and window numeric limits unchanged");
  need(C.archive_component.old_global_cap_changed===false&&C.archive_component.old_global_cap_refusal_reclassified===false,"old global inline refusals preserved");
  contains(archive,'qualification="TRANSPORT_ONLY"',"archive does not promote runtime or performance");
  need(W.includes('  measurement:\n    needs: "source"\n    if: "false"')&&!W.includes('if: "true"'),"measurement job inactive after source-only job");
  const wb=W.split("  measurement:\n");need(wb.length===2,"exact two explicit jobs");
  const sourceSteps=wb[0].split("\n      -\n").slice(1),measurementSteps=wb[1].split("\n      -\n").slice(1);
  need(sourceSteps.length===3&&measurementSteps.length===10,"exact three source steps and ten inactive measurement steps");
  const originalSteps=input.complete_original_workflows.main3908.split("\n      -\n");
  need(originalSteps.length===19,"complete original18-step workflow is immutable input");
  for(let n=1;n<=3;n++)need(measurementSteps[n]===originalSteps[n+1],"whole original dependency checkout "+n);
  const contractSHA=id(files[ns+"/contract.json"]).sha256;
  need(W.split(contractSHA).length-1===6,"all six complete workflow contract pins match including archive");
  contains(measurementSteps[5],'ulimit -s 8192',"original native stack limit in measured process");
  contains(measurementSteps[6],'if: "always()"',"complete archive always attempted");
  for(const flag of ["base","upstream","historical-root","output","contract-sha256"])contains(measurementSteps[5],"--"+flag,"all measurement CLI fields "+flag);
  for(const flag of ["base","root","output","contract-sha256"])contains(measurementSteps[6],"--"+flag,"all archive CLI fields "+flag);
  for(const n of [7,8]){
    contains(measurementSteps[n],'${{ runner.temp }}/hia-main3908-performance-artifact/',"whole archive upload "+n);
    contains(measurementSteps[n],'${{ runner.temp }}/hia-main3908-performance/',"raw attempted evidence fallback upload "+n);
    contains(measurementSteps[n],'${{ runner.temp }}/hia-main3908-performance-before/',"source-preflight failure evidence upload "+n);
    contains(measurementSteps[n],'include-hidden-files: true',"complete hidden output retained "+n);
  }
  contains(measurementSteps[8],"steps.upload.outcome == 'failure'","one original upload retry condition preserved");
  contains(measurementSteps[9],'earlier_failure_conclusions_changed":False',"artifact finalizer never changes earlier failure");
  for(const raw of [sourceSteps[0],measurementSteps[0]]){
    contains(raw,'          # COMPLETE_ACTUAL_BEHAVIOR_RECEIPT_PATHS_PENDING',"future actual prerequisite paths remain explicit pending");
    need(!raw.includes("            # COMPLETE_ACTUAL"),"pending comment is not a literal sparse checkout path");
    for(const namespace of Object.values(C.variants).flatMap(v=>[v.native_namespace,v.application_namespace]))contains(raw,namespace,"complete source checkout namespace "+namespace);
  }
  for(const p of Object.keys(parents.main3884.native.repository_inputs).concat(Object.keys(parents.main3908.native.repository_inputs))){
    const dir=p.startsWith(".github/")?".github/workflows":p.split("/").slice(0,3).join("/");
    contains(measurementSteps[0],"\n            "+dir+"\n","every full original runtime repository input checkout "+dir);
  }
  for(const t of ["disabled performance profile","does not build or execute a native image","waited","raw","one","warmup"])need(D.toLowerCase().includes(t.toLowerCase()),"explicit documented boundary "+t);
  facts.actual_CPython_controls_executed=false;facts.native_executed=false;facts.application_executed=false;facts.performance_measured=false;
  facts.complete_sources=Object.fromEntries(Object.entries(files).map(([p,s])=>[p,id(s)]));
  facts.original_component_sources=Object.fromEntries(Object.entries(original).map(([k,v])=>[k,{path:v.path,identity:v.identity,blob:v.original_blob,publication:v.publication}]));
  facts.original_contracts=Object.fromEntries(Object.keys(parents).map(k=>[k,{native:id(input.complete_native_contracts[k]),application:id(input.complete_application_contracts[k])}]));
  facts.complete_original_protocol_functions={
    performance_activation:id(activate),performance_observe:id(observed),
    performance_execute:id(execute),counter_delta:id(delta),counter_pair:id(pair),
    original_parent_execute:id(fn(original.parent_run.complete_source,"execute")),
    original_current_execute:id(fn(original.current_run.complete_source,"execute")),
    original_parent_application:id(fn(original.parent_app_controller.complete_source,"main")),
    original_current_application:id(fn(original.current_app_controller.complete_source,"main"))
  };
  facts.scope={same_fixed_compiler:true,same_Owner:true,original_numeric_and_resource_gates_unchanged:true,
    complete_TAR_required:true,full_actual_qualification_required_before_activation:true,
    one_sample_fixed_order_has_confounders:true,individual_HIA_or_compiler_CPU_not_measured:true};
  return {schema:"heptatorch.main3908.performance-finite-source-interface-review.v1",
    status:"PASS_FINITE_SOURCE_INTERFACES_ONLY",qualification:"HOLD_ACTUAL_ORIGINAL48_RECEIPT_AND_PERFORMANCE_EXECUTION",
    facts,check_count:checks.length,complete_checks:checks};
}