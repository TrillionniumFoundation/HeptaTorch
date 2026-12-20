function deriveOriginal35F64ProofComparison(input,U,gitBlob) {
  "use strict";
  const need=(ok,message)=>{if(!ok)throw Error("F64 complete proof boundary: "+message);};
  const expected={blob_sha:"be9095b5c6947a50614a95ef8daeaa5cbef79f07",bytes:16350,sha256:"64e9142b8780a365f3ef788a6d1bf528df928095966fd47094333f2ab80bd862"};
  const path="tests/main3908_original35_candidate_v1/f64_view.py";
  const identity=raw=>({blob_sha:gitBlob(raw),...U.identity(raw)});
  need(typeof input.complete_before==="string" && /^[\x00-\x7f]*$/.test(input.complete_before),"entire ASCII parent");
  need(JSON.stringify(identity(input.complete_before))===JSON.stringify(expected),"whole immutable published beforeimage");
  const before="report['source_proof'] == proof";
  const after="json.dumps(report['source_proof'], sort_keys=True, separators=(\",\", \":\"), allow_nan=False) == json.dumps(proof, sort_keys=True, separators=(\",\", \":\"), allow_nan=False)";
  const at=input.complete_before.indexOf(before);
  need(at>=0 && input.complete_before.indexOf(before,at+before.length)<0,"one complete actual equality expression");
  const qualify=input.complete_before.indexOf("def qualify(report, repository, build, build_sha, output, inputs, candidate_context):");
  const next=input.complete_before.indexOf("\ndef main():",qualify);
  need(qualify>=0 && qualify<at && at<next,"only the original qualify definition");
  const current=input.complete_before.slice(0,at)+after+input.complete_before.slice(at+before.length);
  const restored=current.slice(0,at)+before+current.slice(at+after.length);
  need(restored===input.complete_before,"whole first reverse");
  const second=restored.slice(0,at)+after+restored.slice(at+before.length);
  need(second===current,"whole second forward");
  need(current.slice(0,at)===input.complete_before.slice(0,at) &&
       current.slice(at+after.length)===input.complete_before.slice(at+before.length),
       "all bytes outside the one complete proof expression remain identical");
  need(input.complete_provider_canonical==="def canonical(value):\n    return json.dumps(value, sort_keys=True, separators=(\",\", \":\"), allow_nan=False)\n",
       "identical existing provider canonical representation; no import or new module execution");
  return {schema:"heptatorch.main3908.original35.F64-complete-proof-comparison-derivation.v1",
    status:"SOURCE_ONLY_COMPLETE_PROOF_JSON_BOUNDARY_REPAIR",
    path,original:expected,current:identity(current),complete_before:input.complete_before,
    complete_after:current,complete_edits:[{label:"canonicalize both complete source proofs at their existing JSON boundary",
      character_offset:at,byte_offset:at,before,after,complete_input:U.identity(input.complete_before),
      complete_output:U.identity(current)}],
    whole_forward:true,whole_reverse:true,whole_second_forward:true,
    unchanged_prefix_bytes:at,unchanged_suffix_bytes:input.complete_before.length-at-before.length,
    existing_canonical_definition:input.complete_provider_canonical,
    complete_source_findings:input.complete_source_findings,
    original_public_cases:1124,original_native_sessions:1175,original35_groups:35,original35_comparisons:16365,
    original_numerical_and_resource_predicates_changed:false,physical_fields_removed:false,
    actual_native_failure_observed:false,Python_executed:false,native_executed:false,Torch_executed:false};
}