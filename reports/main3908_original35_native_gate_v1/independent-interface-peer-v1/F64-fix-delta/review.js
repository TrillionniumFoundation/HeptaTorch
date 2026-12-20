function reviewOriginal35F64ProofFix(I,U,gitBlob){
 "use strict";
 const checks=[];function need(v,label){if(!v)throw Error("F64 independent exact-source repair: "+label);checks.push({label,pass:true});}
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const files=Object.fromEntries(I.complete_sources.map(x=>[x.name,x]));
 for(const row of [...I.complete_sources,I.complete_original_f64,I.complete_provider])need(U.identity(row.raw).bytes===row.pin.bytes&&U.identity(row.raw).sha256===row.pin.sha256&&gitBlob(row.raw)===row.pin.blob_sha,"whole immutable source "+(row.name||row.path));
 const input=JSON.parse(files["F64-fix-input.json"].raw),derived=JSON.parse(files["F64-fix-result.json"].raw),old=I.complete_original_f64.raw,current=files["F64-fixed.py"].raw;
 need(input.complete_before===old&&derived.complete_before===old,"author input and before image are complete original F64 source");
 need(derived.complete_after===current,"entire generated current source equals separately frozen Python file");
 const e=derived.complete_edits;
 need(e.length===1&&e[0].before==="report['source_proof'] == proof","one original complete proof equality expression only");
 const expected='json.dumps(report[\'source_proof\'], sort_keys=True, separators=(",", ":"), allow_nan=False) == json.dumps(proof, sort_keys=True, separators=(",", ":"), allow_nan=False)';
 need(e[0].after===expected,"both full values use identical existing Python canonical representation");
 const at=old.indexOf(e[0].before);
 need(at===8324&&old.indexOf(e[0].before,at+1)<0&&e[0].byte_offset===at&&e[0].character_offset===at,"only one exact ASCII coordinate");
 need(/^[\x00-\x7f]*$/.test(old)&&/^[\x00-\x7f]*$/.test(current),"source byte and character offsets agree");
 need(old.slice(0,at)+expected+old.slice(at+e[0].before.length)===current,"independent complete forward replacement");
 need(current.slice(0,at)+e[0].before+current.slice(at+expected.length)===old,"independent complete inverse restores whole original source");
 need(old.slice(0,at)===current.slice(0,at)&&old.slice(at+e[0].before.length)===current.slice(at+expected.length),"all source outside the single expression unchanged");
 need(U.identity(old).bytes===16350&&U.identity(current).bytes===16486&&derived.unchanged_prefix_bytes===8324&&derived.unchanged_suffix_bytes===7995,"exact original/current whole byte counts and untouched extents");
 const canon='def canonical(value):\n    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)\n';
 need(I.complete_provider.raw.includes(canon)&&I.complete_provider.raw.split(canon).length===2,"original complete provider defines exactly this canonical function once");
 need(input.complete_provider_canonical===canon&&derived.existing_canonical_definition===canon,"canonical definition bound to original provider rather than invented dependency");
 need(!expected.includes("_candidate")&&!expected.includes("float(")&&!expected.includes(".get("),"no nonexistent module, numeric coercion or missing-field default added");
 function definitions(body){const matches=[...body.matchAll(/^def ([A-Za-z0-9_]+)\(/gm)];return matches.map((m,i)=>({name:m[1],raw:body.slice(m.index,i+1<matches.length?matches[i+1].index:body.indexOf("\nif __name__",m.index))}));}
 const before=definitions(old),after=definitions(current);
 need(eq(before.map(x=>x.name),after.map(x=>x.name)),"complete original definition population and order unchanged");
 for(let n=0;n<before.length;n++)if(before[n].name!=="qualify")need(before[n].raw===after[n].raw,"entire original function unchanged "+before[n].name);
 need(after.find(x=>x.name==="qualify").raw.replace(expected,e[0].before)===before.find(x=>x.name==="qualify").raw,"whole qualification definition differs only at full proof representation boundary");
 for(const item of ["cases=1124, native_sessions=1175","len(tensor_plans) == 1124","all84_live_descriptor_words_checked=True","all8_live_owner_table_inventories_checked=True","strict_reference_qualified=True, original_eleven_provenance_checks_recomputed=True","process = custody.supervise(supervisor, argv, execution, 300, ROOT, inputs.bind)","fresh == saved","inputs.recheck()"]){need(current.includes(item),"original numerical/resource/Owner predicate retained "+item);}
 need(eq(input.complete_source_findings.ready,I.previous_finding_ready)&&eq(derived.complete_source_findings,input.complete_source_findings),"exact prior deterministic source finding remains bound, not claimed actual native failure");
 const reproduce=new Function("return ("+files["F64-fix-generator.js"].raw+");")()(input,U,gitBlob);
 const whole=JSON.stringify(reproduce,null,2)+"\n";
 need(whole===files["F64-fix-result.json"].raw,"complete author derivation replay byte for byte, including before/after and inverse");
 need(reproduce.whole_forward===true&&reproduce.whole_reverse===true&&reproduce.whole_second_forward===true,"all explicit complete directions retain original proof");
 need(reproduce.original_public_cases===1124&&reproduce.original_native_sessions===1175&&reproduce.original35_groups===35&&reproduce.original35_comparisons===16365,"strict original numerical populations unchanged");
 for(const key of ["original_numerical_and_resource_predicates_changed","physical_fields_removed","actual_native_failure_observed","Python_executed","native_executed","Torch_executed"])need(reproduce[key]===false,"source-only boundary "+key);
 need(I.actual_cpython_controls_pending===true&&I.final_activation_manifest_pending===true,"actual controls and new activated source manifest remain separate pending gates");
 return {schema:"heptatorch.original35.F64-source-fix.independent-review.v1",status:"PASS_SINGLE_COMPLETE_SOURCE_PROOF_BOUNDARY_SOURCE_ONLY",checks:checks.length,complete_checks:checks,complete_sources:I.complete_sources.map(({raw,...x})=>x),original_source:I.complete_original_f64.pin,provider_source:I.complete_provider.pin,complete_edit:e[0],complete_derivation:U.identity(whole),full_source_forward_and_reverse:true,untouched_functions:before.filter(x=>x.name!=="qualify").map(x=>x.name),source_findings:input.complete_source_findings,representation_reason:"The original published CLI returns tuple physical facts; the existing report JSON roundtrip makes them lists. The sole change compares both entire values with the provider's existing json.dumps settings. No keys, sequence entries, integer values, Owner facts, case predicates or resource limits are removed.",actual_python_executed:false,actual_native_failure_claimed:false,native_or_Torch_executed:false,old402_snapshot_modified:false,new_activation_manifest_review_pending:true,actual_CPython_boundary_controls_pending:true};
}