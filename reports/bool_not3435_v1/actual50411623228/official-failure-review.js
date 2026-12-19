function reviewBool25OfficialFailure(input, identity) {
 const need=(v,m)=>{if(!v)throw Error(m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const expected={
  run:{bytes:13740,sha256:"50b87a3c037e66c3bdca7b13b6e99c30de4b78bbb0e0967b537eca2b8cb27e13"},
  jobs:{bytes:6570,sha256:"5170088044cbe54e51db73b5ef3fd2827dc5492b585cb9e78ca63c3c974edc82"},
  artifacts:{bytes:1534,sha256:"971ca2c03ea3209bab214714b96ede21c59b715a5b02db241d28e65f51d2e146"},
  log:{bytes:2021476,sha256:"085fc519469a0b4868aaf18281d164514f140ca783620c80f59bde8cf24e0a40"},
  reference:{bytes:7706,sha256:"4c637ebc27844669e9325a97647e63c651cca61270f203d8e53399d32df45528"},
  adapter:{bytes:9444,sha256:"45fe214bddbbec1c2440b84ca21773fff72d380b7a5a574985fd645912fc7a86"}
 };
 for(const [key,want] of Object.entries(expected))need(same(identity(input[key]),want),"whole fixed "+key);
 const run=JSON.parse(input.run),jobs=JSON.parse(input.jobs),arts=JSON.parse(input.artifacts);
 need(run.id===50411623228&&run.head_sha==="3ae87b3da2f15b868b42129f029454540bf30716"&&run.run_attempt===1&&run.status==="completed"&&run.conclusion==="failure","exact official terminal run");
 need(jobs.total_count===1&&jobs.jobs.length===1,"whole one-job census");const job=jobs.jobs[0];
 need(job.id===155539228339&&job.run_id===run.id&&job.status==="completed"&&job.conclusion==="failure","exact terminal job");
 const step=n=>{const r=job.steps.filter(x=>x.number===n);need(r.length===1,"one step "+n);return r[0];};
 need(step(14).conclusion==="success"&&step(15).conclusion==="failure"&&step(20).conclusion==="success"&&step(21).conclusion==="success","actual cold build/application/archive/upload conclusions");
 need(arts.total_count===2&&arts.artifacts.length===2,"entire two artifacts");
 const app=arts.artifacts.find(x=>x.id===17281948887),build=arts.artifacts.find(x=>x.id===17281746169);
 need(app&&app.name==="hia-bool3435-not25-50411623228-1"&&app.size_in_bytes===689751208&&app.digest==="sha256:597052b3ee6e5ceaa5d17a66a1347b48b57ada9dc9f4d77c65fc0932b0d58d3b"&&!app.expired,"exact original application archive metadata");
 need(build&&build.name==="hia-bool3435-native-50411623228-1"&&build.size_in_bytes===134217038&&build.digest==="sha256:3d70b17be2ac7c7f15332ca274192ecf9ff2dbdc345fbc1eb63b94a00aa0b0f2"&&!build.expired,"exact original build archive metadata");
 const lines=input.log.split("\n").map((raw,i)=>({line:i+1,raw,text:raw.replace(/^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]+Z /,"").replace(/\u001b\[[0-9;]*m/g,"")}));
 const json=lines.flatMap(row=>{if(!row.text.startsWith("{"))return [];try{return [{...row,value:JSON.parse(row.text)}];}catch(_){return [];}});
 const ref=json.filter(x=>x.value.schema==="heptatorch.bool-not25.reference.v1"),a=json.filter(x=>x.value.schema==="heptatorch.bool-not25.application.v1");
 need(ref.length===1&&a.length===1,"one actual reference and controller summary");
 need(ref[0].value.status==="FAIL_ACTUAL_REFERENCE"&&ref[0].value.Torch_executed===true&&ref[0].value.native_executed===false&&ref[0].value.qualification==="HOLD","complete failed actual reference summary");
 need(a[0].value.status==="FAIL_BOUNDED_ACTUAL_APPLICATION"&&a[0].value.Torch_executed===true&&a[0].value.native_executed===false&&a[0].value.qualification==="HOLD","no native application executed");
 const reason='AssertionError: complete actual fixed Torch shape/strides/offset/raw physical/logical bytes: bool-input-before',failed=lines.filter(x=>x.text===reason);
 need(failed.length===1&&failed[0].line>ref[0].line&&failed[0].line<a[0].line,"one actual original capture failure");
 const traceback=lines.filter(x=>x.line>ref[0].line&&x.line<=failed[0].line);
 need(traceback.some(x=>x.text.includes('before = capture("bool_input", "bool-input-before", input_expected)'))&&traceback.some(x=>x.text.includes("torch_case.py")&&x.text.includes("line 67")),"exact first input capture");
 const adapterLines=input.adapter.split("\n");
 need(adapterLines[66]==='    before = capture("bool_input", "bool-input-before", input_expected)'&&adapterLines[67]==='    tensors["bool_output"] = torch.bitwise_not(tensors["bool_input"])',"failure precedes actual bitwise_not");
 const saved=input.reference.indexOf('        result["complete_or_partial_publication_lifecycle"] = getattr(adapter, "CURRENT_PUBLICATION_LIFECYCLE", None)'),dump=input.reference.indexOf('        G.dump(output / "report.json", result)',saved),printed=input.reference.indexOf('        print(json.dumps(',dump);
 need(saved>=0&&dump>saved&&printed>dump,"actual emitted final summary follows partial lifecycle dump");
 const outer=lines.filter(x=>x.text==="ValueError: complete successful exact original300-second reference child");
 need(outer.length===1&&outer[0].line>a[0].line,"controller preserves reference failure");
 return {schema:"heptatorch.bool3435.actual50411623228.official-failure-review.v1",status:"PASS_COMPLETE_OFFICIAL_FAILURE_IDENTIFICATION_ONLY",
 source_head:run.head_sha,run_id:run.id,job_id:job.id,run_attempt:run.run_attempt,actual_run_conclusion:run.conclusion,actual_job_conclusion:job.conclusion,
 complete_input_identities:expected,complete_actual_reference_summary:ref[0],complete_actual_application_summary:a[0],
 complete_original_reference_traceback:traceback,actual_controller_error:outer[0],failed_capture_label:"bool-input-before",
 actual_Torch_executed:true,actual_native_application_executed:false,Torch_bitwise_not_reached:false,
 observed_field_values:null,exact_failed_field_from_log_alone:null,reference_partial_dump_completed_before_actual_stdout:true,
 partial_reference_report_still_required_for_actual_tensor_values:true,source_hypothesis_not_substituted_for_values:true,
 complete_official_artifacts:[build,app],artifact_payloads_read_by_this_review:false,
 new_python_native_Torch_or_VM_execution:false,original_failure_and_expectations_unchanged:true};
}
