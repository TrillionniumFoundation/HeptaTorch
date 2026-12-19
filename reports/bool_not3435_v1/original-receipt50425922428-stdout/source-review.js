function reviewBool25OriginalDiagnosticStdoutHost(input, U) {
  const checks=[];const need=(ok,name)=>{if(!ok)throw Error("Bool diagnostic stdout source review: "+name);checks.push(name);};
  const factory=new Function(input.host_code+"\nreturn createBool25OriginalReceiptStdoutHost;")();
  const parse=new Function(input.host_code+"\nreturn parseBoolReceiptDiagnosticJSON;")();
  const host=factory(input.source_input,U);
  need(host.source_admission.status==="PASS_FIXED_SOURCE_INTERFACES_ONLY","actual complete source admission returned");
  need(host.source_admission.complete_source_facts.length===12,"all eleven producer files and corrected workflow");
  need(host.source_admission.actual_diagnostic_received===false,"source admission makes no actual claim");
  need(host.source_admission.receipt_run_id===50425922428&&host.source_admission.receipt_job_id===155587349216&&host.source_admission.receipt_attempt===1,"officially discovered successor identity");
  const ns="tools/bool_not25_actual50411623228_receipt_v1/",s=input.source_input.complete_sources;
  const receive=s[ns+"receive.py"],diagnose=s[ns+"diagnose.py"],contract=JSON.parse(s[ns+"contract.json"]),wf=JSON.parse(s[".github/workflows/hia-bool25-original-archives-receipt.yml"]);
  const exactDonors=[
    'json.dumps(value, sort_keys=True, indent=2,',
    'allow_nan=False) + "\\n").encode("utf-8"))',
    'diagnostic_pin = save(target / "complete-original-diagnostic.json", diagnostic)',
    'schema="heptatorch.bool25.original-archive.diagnostic-stdout.v1"',
    'sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")',
    'need(len(encoded) <= contract["limits"]["maximum_diagnostic_stdout_bytes"],',
    'print(encoded.decode("utf-8"), flush=True)',
    'result["complete_original_diagnostic"] = diagnostic',
    'schema="heptatorch.bool25.original-archives.receipt-stdout.v1"',
    'original_failure_reclassified=False, qualification="HOLD")'
  ];
  for(const text of exactDonors)need(receive.includes(text),"complete producer interface: "+text);
  for(const text of [
    'TENSOR_FIELDS = ("dtype", "element_size", "shape", "strides", "numel", "storage_bytes",',
    'predicate_order = ("shape", "strides", "storage_offset_elements", "storage_bytes_hex", "logical_bytes_hex")',
    'for ordinal in range(6):',
    'coordinates.append(dict(ordinal=ordinal, indices=indices, physical_byte_offset=offset,',
    'complete_original_first_observation=observation',
    'complete_original_three_stage_constructor=constructor',
    'complete_original_partial_lifecycle=lifecycle',
    'original_fixture_changed=False, original_expected_values_changed=False',
    'original_failure_reclassified=False, runtime_qualified=False, qualification="HOLD")'
  ])need(diagnose.includes(text),"complete diagnostic source interface: "+text);
  need(contract.limits.maximum_diagnostic_stdout_bytes===1048576,"one MiB complete stdout envelope bound unchanged");
  need(contract.artifacts.application.known_zip_member_pins["manifest.json"].bytes===30013776,"full thirty MB original manifest pin");
  need(wf.jobs.receive.env===undefined&&wf.jobs.receive.steps.length===4,"corrected whole workflow four-step layout");
  need(wf.jobs.receive.steps[3].if==="always()","complete output preservation remains unconditional");
  need(wf.jobs.receive.steps[3].with["if-no-files-found"]==="error","missing evidence remains failure");
  const lexical_results=[];
  for(const row of input.lexical_examples){
    const parsed=parse(row.raw),pretty=parsed.pretty(parsed.tree)+"\n";
    need(pretty===row.pretty,"literal-only precision-preserving formatting example "+lexical_results.length);
    lexical_results.push({input:row.raw,complete_output:pretty,input_identity:U.identity(row.raw),output_identity:U.identity(pretty),scope:"JSON formatting only; not fabricated actual diagnostic"});
  }
  const malformed=[];
  for(const raw of ['{"a":1,"a":2}','{"a":1} trailing','{"a":NaN}']){
    let error=null;try{parse(raw);}catch(e){error=String(e);}
    need(error!==null,"literal malformed JSON rejected");malformed.push({raw,error});
  }
  const refusals=[];
  for(const [path,change] of [[ns+"receive.py","append"],[".github/workflows/hia-bool25-original-archives-receipt.yml","append"],[ns+"source-lock.json","delete"]]){
    const altered={complete_sources:{...s}};if(change==="delete")delete altered.complete_sources[path];else altered.complete_sources[path]+="\n";
    let error=null;try{factory(altered,U);}catch(e){error=String(e);}
    need(error!==null,"wrong whole source rejected: "+path);refusals.push({path,change,error});
  }
  need(input.host_code.includes('host_received_original_ZIP_payloads:false')&&input.host_code.includes('host_received_full_reference_and_application_reports:false'),"host explicitly limits actual received population");
  need(input.host_code.includes('real terminal receipt run required'),"queued discovery cannot be consumed as terminal evidence");
  need(input.host_code.includes('actual_workflow_conclusion:r.conclusion')&&input.host_code.includes('NO_COMPLETE_ORIGINAL_DIAGNOSTIC_IN_OFFICIAL_LOG'),"actual workflow failure and missing diagnostic are preserved");
  need(input.host_code.includes('new Set(arts.artifacts.map(x=>x.id))')&&input.host_code.includes('complete_official_artifacts:parsed.artifacts'),"whole original artifact list retained");
  need(input.host_code.includes('Object.values(d.original_reports).every(pin)')&&input.host_code.includes('complete_original_five_predicates_in_evaluation_order,predicates'),"whole original pins and all original predicates independently bound");
  need(input.host_code.includes('raw_numeric_and_string_tokens_preserved_in_diagnostic_raw:true'),"full raw canonical diagnostic preserves exact large integers and float notation");
  return {schema:"heptatorch.bool25.original-diagnostic-stdout.source-review.v1",status:"PASS_COMPLETE_SOURCE_AND_JSON_FORMATTING_ONLY",
    complete_host:U.identity(input.host_code),complete_source_admission:host.source_admission,
    checks,check_count:checks.length,complete_lexical_examples:lexical_results,complete_literal_parser_refusals:malformed,complete_source_refusals:refusals,
    actual_receive_called:false,actual_archive_received:false,actual_failure_fields_known:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
