function reviewOriginal35F64ProofBoundary(input,U,gitBlob){
 "use strict";const checks=[],rows=[],source={};
 const stable=v=>Array.isArray(v)?v.map(stable):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])])):v;
 const eq=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
 function need(ok,label,observed){checks.push({label,passed:!!ok,observed});if(!ok){const e=new Error("F64 complete-proof boundary source review: "+label);e.complete_failure={checks,rows};throw e;}}
 need(input.schema==="heptatorch.original35.F64-full-proof-JSON-boundary-source-input.v1","exact source input schema",input.schema);
 for(const row of input.complete_sources){const pin={blob_sha:gitBlob(row.raw),...U.identity(row.raw)};need(typeof row.raw==="string"&&!Object.prototype.hasOwnProperty.call(source,row.path)&&eq(pin,row.pin),"entire immutable source "+row.path,pin);source[row.path]=row.raw;rows.push({path:row.path,...pin});}
 need(rows.length===8,"all eight complete source closures",rows.length);
 const prefix="tests/main3908_original35_candidate_v1/",qualifier=source[prefix+"f64_view.py"],P=JSON.parse(source[prefix+"coordinator-contract.json"]),profile=JSON.parse(source["tools/current_runtime/main3908_original35_qualification_v1/profile.json"]),provider=source["tools/current_runtime/main3908_original35_qualification_v1/candidate.py"],cli=source["tools/runtime_cli/current.py"],alias=source["tests/numeric_predicates/native.py"],dump=source["tests/half_logical/native.py"],outer=source[prefix+"qualify.py"];
 for(const row of rows.filter(x=>x.path!==prefix+"coordinator-contract.json"))need(eq(P.package_files[row.path]||P.original_files[row.path],{blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256}),"full original402 manifest binds source "+row.path,{blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256});
 need(eq(profile.public_provider,{path:"tools/runtime_cli/current.py",blob_sha:gitBlob(cli),...U.identity(cli)}),"provider actually selects the reviewed whole current.py",profile.public_provider);
 const one=(s,text,label)=>{const at=s.indexOf(text);need(at>=0&&s.indexOf(text,at+text.length)<0,label,{character_offset:at,exact_text:text});return at;};
 function fn(s,name,next,indent=""){const begin=s.indexOf("\n"+indent+"def "+name+"("),end=next?s.indexOf("\n"+indent+"def "+next+"(",begin+1):s.length;need(begin>=0&&end>begin,"complete actual function "+name,{begin,end});return s.slice(begin,end);}
 const readFile=fn(cli,"read_file","relative"),verify=fn(cli,"verify_completed","write_result");
 one(readFile,'return tuple(getattr(info, key) for key in STAT_FIELDS)',"actual seven-field physical state is a Python tuple");
 one(readFile,'return raw, {"identity": identity(raw), "physical": state(before)}',"complete tuple is returned in actual file fact");
 one(verify,'a, af = read_file(relative(root / "cold/a/native", row["path"]), row["identity"])',"current verifier gets full A physical fact");
 one(verify,'b, bf = read_file(relative(root / "cold/b/native", row["path"]), row["identity"])',"current verifier gets full B physical fact");
 one(verify,'image_facts = {"a": af, "b": bf}',"both actual image facts preserved without conversion");
 one(verify,'"image_physical_facts": image_facts',"public proof exposes actual physical tuples");
 one(provider,'public_proof = self.public.verify_completed(self.plan)',"candidate builds actual unchanged public proof");
 one(provider,'"complete_original_public_build_readback": public_proof',"candidate embeds complete public proof without representation conversion");
 one(qualifier,'built = candidate.admit_build(build, build_sha)',"F64 profile actually calls the reviewed candidate");
 one(qualifier,"return built, dict(candidate_profile='main3908', complete_candidate_build=candidate.proof,","F64 complete source proof embeds candidate proof");
 one(qualifier,"from numeric_predicates.native import dump","actual F64 output selects original dump alias");
 one(alias,"from half_logical.native import Live, Replay, Memory, load_wire, dump, Observer as TransportObserver","alias selects exact original Half dump");
 one(dump,"stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\\n')","actual original dump serializes complete tuple-containing JSON");
 one(qualifier,"report.update(source_sha256=built['source_sha256'], native_sha256=built['native_sha256'], source_proof=proof)","actual F64 observer records complete fresh source proof");
 one(qualifier,"dump(output / 'report.json', report)","whole F64 report is written through JSON dump");
 const pure=fn(qualifier,"qualify","main");
 one(pure,"built, proof = profile(repository, build, build_sha, inputs, candidate_context)","F64 pure reader reconstructs fresh tuple-bearing proof");
 const compare="and report['actual_build_sha256'] == build_sha and report['source_proof'] == proof";
 const at=one(pure,compare,"unique original complete proof comparison is direct Python equality");
 one(outer,"report=json.loads(report_raw)","outer coordinator reads the original serialized F64 report as JSON");
 one(outer,"proof=runner.qualify(report,ROOT,build,build_sha,directory,StrictInputs(inputs),inputs.candidate_context)","outer coordinator calls the exact pure F64 reader");
 one(outer,"view_binding,view_evidence=public_f64_view_binding(args.f64_view_directory,build,build_sha,inputs)","strict F64 physical binding is mandatory before group execution");
 need(P.separate_F64_view_comparisons===1124&&P.separate_F64_view_native_sessions===1175,"fixed F64 numerical populations retained",{cases:P.separate_F64_view_comparisons,sessions:P.separate_F64_view_native_sessions});
 need(P.original_groups.length===35&&P.original_comparison_total===16365,"all35 original numerical obligations retained",{groups:P.original_groups.length,cases:P.original_comparison_total});
 for(const text of [
  "report['failures'] == []",
  "report['native_executed'] is True and report['Torch_executed'] is True",
  "report['strict_reference_qualified'] is True and report['host_expected_values_computed'] is False",
  "report['original_case_sha256'] == ORIGINAL_CASE_SHA256",
  "report['original_case_input_sha256'] == CASE_INPUT_SHA256",
  "report['original188_case_sha256'] == CASE_SHA256",
  "fresh = execute_plan(build, output, plan, wire, inputs, True)",
  "require(fresh == saved, 'every original predicate reapplied to complete raw frames and owners: ' + plan[0])",
  "compatible_tensor_cases=1124",
  "original_eleven_provenance_checks_recomputed=True"
 ])one(pure,text,"unaffected full original F64 predicate: "+text);
 return {schema:"heptatorch.original35.F64-complete-proof-JSON-boundary-independent-finding.v1",status:"CONFIRMED_DETERMINISTIC_SOURCE_TYPE_BOUNDARY_BLOCKER",complete_source_read_roster:rows,check_count:checks.length,checks,
  exact_affected_path:prefix+"f64_view.py",exact_function:"qualify(report, repository, build, build_sha, output, inputs, candidate_context)",exact_unique_comparison:compare,full_comparison_character_offset:qualifier.indexOf(compare),
  exact_nested_path:["source_proof","complete_candidate_build","complete_original_public_build_readback","image_physical_facts","a|b","physical"],
  source_reasoning:["The fixed actual read_file returns seven physical integers as a Python tuple.","verify_completed and Candidate.proof retain those tuples in complete public build readback.","F64 profile embeds that complete candidate proof into source_proof.","The real dump uses json.dumps, which represents tuples as JSON arrays; json.loads restores lists.","The pure F64 reader independently rebuilds tuples then directly compares the complete proof to the decoded report. The tuple/list leaf mismatch makes the full equality false even when every value agrees."],
  minimal_correction_boundary:"Compare the two complete source_proof values using the existing exact JSON canonical representation, preserving every key, every integer, array order, identity and all other original predicates. Record the complete original/new file inverse and updated activation manifest. Do not discard physical fields or accept two alternative report values.",
  observed_scope:{SOURCE_only:true,actual_F64_native_failure_observed:false,CPython_executed:false,native_executed:false,Torch_executed:false,archive_decoded:false,original_job_log_read:false,production_mutated:false,refs_mutated:false},
  original_numerical_obligations:{F64_comparisons:1124,F64_native_sessions:1175,original_groups:35,original_group_comparisons:16365,changed_case_objects:0,changed_numeric_predicates:0}};
}
