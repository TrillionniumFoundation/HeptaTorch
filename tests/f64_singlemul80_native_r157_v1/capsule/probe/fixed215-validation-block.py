need(receipt is not None and T.complete_receipt(receipt,command) and not result.get("actual_process_error"),
     "whole actual child completed without cleanup or error")
need(json.loads(T.read(directory/"runner.json"))==receipt
     and json.loads(T.read(directory/"request-intent.json"))==intent,"exact whole actual request and process")
for channel in ("stdout","stderr"):
    need(T.simple(T.identity(directory/("runner."+channel)))==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),
         "complete actual child streams")
need(T.read(directory/"runner.stderr")==b"","clean actual reference stderr")
provenance_raw=T.read(out/"actual-provenance/report.json");provenance=json.loads(provenance_raw)
data_raw=T.read(out/"actual-provenance/singlemul80-report.json");data=json.loads(data_raw)
actual=provenance["actual_process"]
need(provenance["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
     and actual["pid"]==receipt["pid"] and actual["argv"]==command and actual["cwd"]==str(repository)
     and actual["flags"]==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0)
     and actual["python"]==T.identity(prefix/pins["python"]["path"])
     and provenance["environment"]==pin(environment_raw) and provenance["audit"]==dict(process_attempts=0),
     "same original actual private Python and all11 predicates")
need(data["status"]=="OBSERVED_ALL80_ACTUAL_FIXED_TORCH_F64_MULTIPLICATION" and data["cases"]==80
     and data["actual_process"]["pid"]==receipt["pid"] and data["actual_process"]["argv"]==command
     and data["actual_process"]["cwd"]==str(repository) and data["actual_process"]["flags"]==actual["flags"]
     and data["original_eleven_report"]==pin(provenance_raw) and data["source_manifest"]==pin(source_raw)
     and data["audit"]==data["original_audit"]==dict(process_attempts=0)
     and data["rng_unchanged"] and data["all_inputs_unchanged"],
     "all actual80 belong to the same complete original-provenance child")
need(data["observed_successes"]==80 and data["observed_exceptions"]==0
     and data["actual_events"]==240 and data["actual_backward_calls"]==204
     and data["runtime_profile"]["torch_build_config"] and data["runtime_profile"]["cpu"],
     "all actual graph cases and math-runtime identity")
normalized_raw=T.read(out/"actual-provenance/native-reference.json");normalized=json.loads(normalized_raw)
cases_raw=T.read(HERE/"cases.json");cases=json.loads(cases_raw)
case_module=load(HERE/"cases.py","singlemul80_entire_original_literal_input_guards")
need(pin(normalized_raw)==data["native_reference"] and normalized["status"]=="PASS"
     and normalized["cases"]==len(normalized["rows"])==len(cases)==80 and normalized["failed"]==[]
     and normalized["events"]==240 and normalized["backwards"]==204
     and data["row_names"]==[r["name"] for r in cases]
     and cases==case_module.cases()
     and normalized["case_source"]==data["case_source"]==pin(cases_raw)
     and normalized["oracle_provenance"]==provenance["oracle_provenance"]
     and normalized["actual_process"]==data["actual_process"]
     and normalized["original_eleven_report"]==pin(provenance_raw)
     and normalized["application_driver"]==data["application_driver"]==pin(T.read(HERE/"driver.py"))
     and normalized["original_tensor_observer"]==data["original_tensor_observer"]==pin(T.read(HERE/"original-snapshot.py"))
     and normalized["source_manifest"]==pin(source_raw)
     and normalized["original_eleven_observe_unchanged"] is True
     and normalized["original_tensor_observer_functions_unchanged"] is True
     and normalized["original_f64_collector_only_operation_graph_name_and_action_seed_routing_changed"] is True
     and normalized["collector_derivation"]==data["collector_derivation"]==derivation
     and normalized["host_expected_numeric_values_computed"] is False,
     "complete source-bound multiplication observations in the same proven process")
for spec,row in zip(cases,normalized["rows"],strict=True):
    need(row["id"]==spec["id"] and row["input_sha256"]==case_module.digest(spec)
         and row["scope"]==spec["scope"] and row["calls"]==len(spec["actions"])
         and [e["action"] for e in row["results"]]==spec["actions"]
         and sum(e["status"]=="error" for e in row["results"])==spec["error_events"]
         and all(e["status"]==("error" if e["action"] in ("backward_saved_error","backward_freed_error") else "success") for e in row["results"])
         and row["actual_backward_calls"]==sum(x.startswith("backward_") for x in spec["actions"])
         and row["actual_mutation_calls"]==sum(x.startswith("mutate_") for x in spec["actions"])
         and row["held_seeds_before"]==row["held_seeds_after"]
         and row["actual_Torch_executed"] is True and row["native_executed"] is False
         and row["expected_gradient_values_versions_layouts_calculated_by_host"] is False,
         "whole actual multiplication case, original repeated backwards and literal lifetime")
T.unchanged(provenance["inputs"]);T.unchanged(inputs);T.unchanged(fixed_sources)
for name,wanted in data["inputs"].items():need(T.simple(T.identity(Path(name)))==wanted,"entire additional actual worker input")
result.update(status="PASS_COMPLETE_FIXED_TORCH80_F64_MULTIPLICATION_AND_FULL_CUSTODY",cases=80,
    process=receipt,request_intent=intent,actual_eleven_report=pin(provenance_raw),
    actual_singlemul80_report=pin(data_raw),actual_native_reference=pin(normalized_raw),environment=pin(environment_raw),source_manifest=pin(source_raw),
    private_files=17467,official_members=12567,
    before=T.identity(out/"complete-private-before.json"),after=T.identity(out/"complete-private-after.json"),
    entire_before_after_custody_equal=True,lock_released_before_join=True,
    fixed_sources=fixed_sources,inputs=inputs,all_inputs_unchanged=True,
    runtime_profile=data["runtime_profile"],
    actual_Torch_shape_or_dtype_exceptions=0,Torch_executed=True)
