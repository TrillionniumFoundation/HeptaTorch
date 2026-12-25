async function reviewRetentionCandidate(IO,H){
 const DP={"path":"continuation/private_reference_process_identity_retention_v1/complete-derivation.json","blob_sha":"4256f022cbc3e64de78a645a29e213e391388705","bytes":28297,"sha256":"b9d7a8d3418f7adb651e41b3ef78e13d4bb4c7d3559e9c626172b1a53c44941f"},checks=[],files=[];
 function need(v,n){if(!v)throw Error("reference identity retention: "+n);checks.push(n);}
 function canonical(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return "["+v.map(canonical).join(",")+"]";return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";}
 function same(a,b,n){need(canonical(a)===canonical(b),n);}
 async function read(pin,role){const raw=await IO.read(pin);same(H.identity(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256},"whole3ID "+role);files.push({role,...pin});return raw;}
 const draw=await read(DP,"derivation"),D=JSON.parse(draw);
 need(D.schema==="heptatorch.private-reference.process-identity-retention-source-derivation.v1"&&D.status==="SOURCE_ONLY_NOT_ACTIVE_NOT_EXECUTED","explicit independent source candidate");
 const raw={before:await read(D.before,"original private_reference"),after:await read(D.after,"candidate private_reference")};
 const src={};for(const role of ["custody","caller_adapter","physical_writer","process_common"])src[role]=await read(D.original_data_and_writer[role],role);
 const observed=JSON.parse(await read(D.observed_failure_diagnostic,"sealed prior source/failure diagnostic"));
 need(observed.fixed_run.head===D.parent_commit&&observed.fixed_run.tree===D.parent_tree,"same exact observed source head");
 need(observed.steps54_55_56.mismatching_field_or_environment_key===null&&observed.step47.which_predicate_failed===null,"unknown mismatches are not guessed");
 need(D.literal_edits.length===1,"one whole literal group only");
 const edit=D.literal_edits[0];need(raw.before.split(edit.before).length===2,"unique original complete gate anchor");
 same(raw.before.replace(edit.before,edit.after),raw.after,"whole forward replacement exact");
 need(raw.after.split(edit.after).length===2,"unique complete successor anchor");
 same(raw.after.replace(edit.after,edit.before),raw.before,"whole inverse exact even though successor contains original pieces");
 same(H.utf8(D.inserted_complete_source).length,D.inserted_bytes,"complete insertion byte count");
 need(D.inserted_bytes===469&&D.full_file_delta_bytes===469,"only469B before original strict assertion");
 need(H.identity(raw.after).bytes-H.identity(raw.before).bytes===469,"entire file delta exact");
 const assert='    C.need(receipt["actual_process"]==actual and actual==dict(initial,environment=dict(initial["environment"],**ENVIRONMENT_UPDATES)),\n           "complete process identity and only explicit environment updates")\n';
 same(D.unchanged.original_strict_assertion,assert,"original assertion raw text");
 need(raw.before.split(assert).length===2&&raw.after.split(assert).length===2,"original complete condition and error text retained once");
 const at=raw.after.indexOf(D.inserted_complete_source);
 need(at>0&&raw.after.slice(at+D.inserted_bytes,at+D.inserted_bytes+assert.length)===assert,"write directly precedes exact original strict gate");
 need(raw.after.slice(0,at).endsWith("    actual=custody.actual_process(script)\n"),"all original values already computed");
 function def(s,n){const a=s.split("\n"),i=a.findIndex(x=>x.startsWith("def "+n+"("));need(i>=0,"complete def "+n);let j=i+1;while(j<a.length&&!/^(?:def |class |if __name__)/.test(a[j]))j++;return a.slice(i,j).join("\n");}
 same(raw.before.match(/^def\s+\w+/mg),["def begin","def finish","def read"],"original3 functions");
 same(raw.after.match(/^def\s+\w+/mg),raw.before.match(/^def\s+\w+/mg),"same3 functions no new entry point");
 for(const n of ["begin","finish","read"]){same(D.functions[n].before,def(raw.before,n),"entire declared before "+n);same(D.functions[n].after,def(raw.after,n),"entire declared after "+n);if(n!=="begin")same(def(raw.before,n),def(raw.after,n),"unchanged full function "+n);}
 for(const token of ["C.need(","custody.actual_process(","os.environ.update(","runpy.run_path(","custody.record_reference(","custody.capture_wheel_entities("])same(raw.before.split(token).length,raw.after.split(token).length,"unchanged call count "+token);
 need(raw.after.split("C.save(").length===raw.before.split("C.save(").length+1,"exactly one added existing save call");
 for(const token of ["os.environ","sys.","actual_process(","Path(","getenv(","read_bytes(","import "])need(!D.inserted_complete_source.includes(token),"no new sampling/import "+token);
 const expected='dict(initial,environment=dict(initial["environment"],**ENVIRONMENT_UPDATES))';
 need(assert.includes(expected)&&D.inserted_complete_source.includes("expected_process="+expected),"expected identity uses exact original expression");
 for(const line of ['initial_process=initial,','receipt_actual_process=receipt["actual_process"],','actual_process=actual,'])need(D.inserted_complete_source.includes(line),"reuse existing object "+line);
 same(Object.keys(D.record_contract.identity_values).sort(),["actual_process","expected_process","initial_process","receipt_actual_process"],"only four original identity values");
 same(D.record_contract.original_identity_fields,["schema","name","pid","ppid","argv","cwd","python","script","flags","python_runtime","platform","environment"],"original12 fields only");
 same(D.record_contract.original_file_identity_fields,["path","bytes","sha256","mode"],"original4 file identity fields");
 same(D.record_contract.original_flags,["isolated","no_site","no_user_site","ignore_environment","dont_write_bytecode","optimize"],"original6 flags only");
 need(D.record_contract.qualification_granted===false&&D.record_contract.actual_values_or_success_fixture_in_package===false,"record is observation only, no fabricated instance");
 need(D.record_contract.new_sampling===false&&D.record_contract.new_environment_getter===false&&D.record_contract.existing_environment_objects_only===true,"no collection scope expansion");
 same(D.record_contract.path_relative_to_original_output,"private-reference-custody/process-identity-observation.json","one separate pre-gate diagnostic file");
 need(raw.before.includes('C.save(folder/"binding.json",binding)')&&raw.after.includes('C.save(folder/"binding.json",binding)'),"existing successful binding writer remains after original gate");
 const of=D.original_data_and_writer.complete_original_functions;
 for(const [key,role,name]of [["actual_process","custody","actual_process"],["identity","custody","identity"],["record_reference","custody","record_reference"],["adapter_save","caller_adapter","save"],["adapter_write","caller_adapter","write"],["physical_encode","physical_writer","encode"],["physical_write_bytes","physical_writer","write_bytes"],["physical_whole","physical_writer","whole"]])same(of[key],def(src[role],name),"complete original writer/identity helper "+key);
 need(of.adapter_save.includes("return write(path,value)")&&of.adapter_write.includes("len(raw)<=1<<24")&&of.adapter_write.includes("return B.write_bytes(path,raw)"),"existing16MiB writer cap retained");
 for(const t of ["not path.exists()",'path.open("xb")',"stream.flush()","os.fsync(stream.fileno())",'need(whole(path)[0] == raw, "whole output readback")'])need(of.physical_write_bytes.includes(t),"original full-file persistence "+t);
 need(of.physical_whole.includes('final = path.lstat()')&&of.physical_whole.includes('getattr(after, key)')&&of.physical_whole.includes('getattr(final, key)'),"original whole bytes and all physical fields readback");
 for(const t of ["byte","fsync"])need(!D.inserted_complete_source.includes(t),"insertion does not replace original writer "+t);
 same(D.record_contract.maximum_member_bytes,16777216,"original member limit");
 for(const [key,v]of Object.entries(D.unchanged)){if(key!=="original_strict_assertion")need(v===true,"explicit unchanged boundary "+key);}
 for(const key of ["no_actual_receipt_body_read","environment_key_or_other_field_mismatch_unknown","no_historical_initial_or_second_actual_reconstruction","no_runtime_or_source_compile_claim","no_new_execution_path_or_workflow","no_future_transport_or_consumer_wiring_claim","no_qualification_transferred","writer_failure_is_fail_closed_before_original_assertion"])need(D.limitations[key]===true,"honest source-only boundary "+key);
 return {schema:"heptatorch.private-reference.process-identity-retention-source-review.v1",status:"PASS_FINITE_STATIC_SOURCE_DERIVATION_NOT_EXECUTED",candidate:D.after,derivation:DP,base:D.before,observed_diagnostic:D.observed_failure_diagnostic,complete_changed_function_before:D.functions.begin.before,complete_changed_function_after:D.functions.begin.after,findings:{one_inserted_bytes:469,whole_forward_and_inverse:true,original_assertion_byte_identical:true,original_finish_and_read_byte_identical:true,original3_functions_preserved:true,original_actual_process_sampling_count_unchanged:true,only_four_existing_objects_retained:true,original12_identity_fields_and4_file_fields_and6_flags:true,no_new_environment_read_or_secret_sampling:true,original16MiB_full_write_flush_fsync_readback:true,step47_and_all_population_and_supervision_inputs_unmodified:true,write_failure_remains_failure:true,no_fake_runtime_record:true},pending:["CPython compile/import and actual execution have not been performed","No caller manifest or workflow references the candidate","No console/export/consumer wiring or future diagnostic visibility is claimed","Actual original mismatching identity fields remain unknown","This does not repair a numerical result or grant qualification"],accounting:{checks:checks.length,whole_files:files.length,whole_bytes:files.reduce((s,p)=>s+p.bytes,0)},whole_inputs:files,checks};
}
