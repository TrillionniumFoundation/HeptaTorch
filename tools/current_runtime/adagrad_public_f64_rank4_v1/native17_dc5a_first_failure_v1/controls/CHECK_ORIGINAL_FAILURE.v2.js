function check(C,raw){
const need=C.need,q=JSON.parse(raw),roles={
"actual-native17-v1/result/REPORT.json":[2391385,"b0e7d049813d7abcac132ef5870f7a799192ffd19303f3095d4830ff5fd9a4e4","ef853885a5e9cf47bc31458a6a2d5efc37a6cea3"],
"actual-native17-v1/process/TERMINAL.json":[11920,"6ff5ddc927e2f30b8d5ec40f6b458b50c6315505700ac63ec438a1bbd908efe0","0d4a8c547acea2954f0c46f1a7af27dc215fe454"],
"actual-native17-v1/result/case-16.RESULT.json":[19451,"663729d3c0fbbde93931197fe9f428a110d61780cbd873d449024bab5af9a165","a050a9b86cd4dd0ee168de3ae13eb9633c2185db"]};
need(q.files.length===3,"three original roles");const text={},readback=[];
for(const r of q.files){
need(roles[r.path]&&!Object.hasOwn(text,r.path),"unique role");
const z=C.b64(r.data_base64),cp=C.pin(z);
need(Object.entries(r.compressed).every(([k,v])=>cp[k]===v),"compressed pin");
need(z.length>6&&(z[0]&15)===8&&(z[0]>>>4)<=7&&((z[0]<<8)+z[1])%31===0&&(z[1]&32)===0,"zlib header");
const d=C.inflate(z.subarray(2,z.length-4),r.original.bytes);
need(Math.ceil(d.consumed_bits/8)===z.length-6,"full DEFLATE EOF");
let a=1,b=0;for(const v of d.bytes){a=(a+v)%65521;b=(b+a)%65521;}
need((((b<<16)|a)>>>0)===(z[z.length-4]*16777216+z[z.length-3]*65536+z[z.length-2]*256+z[z.length-1])>>>0,"Adler32");
const p=C.pin(d.bytes),e=roles[r.path];
need(p.bytes===e[0]&&p.sha256===e[1]&&p.git_blob_sha===e[2]&&Object.entries(r.original).every(([k,v])=>p[k]===v),"fixed original pin");
text[r.path]=C.string(d.bytes);need(C.sha256(C.bytes(text[r.path]))===p.sha256,"exact UTF8 inverse");
readback.push({path:r.path,...p,compressed:cp,full_deflate_EOF:true,Adler32:true});}
const r=JSON.parse(text["actual-native17-v1/result/REPORT.json"]),t=JSON.parse(text["actual-native17-v1/process/TERMINAL.json"]),c=JSON.parse(text["actual-native17-v1/result/case-16.RESULT.json"]);
need(r.status==="FAIL_ACTUAL_NATIVE_ADAGRAD_F64_17"&&r.passed_cases===16&&r.completed_cases===17&&r.completed_stages===147,"original cohort FAIL");
need(r.cases.length===17&&r.cases.every((x,i)=>x.case===i&&(i<16?x.status==="PASS_ACTUAL_NATIVE_ADAGRAD_ALL9_FIXED_TORCH_STAGES"&&x.stages.length===9:x.status==="FAIL"&&x.stages.length===3)),"original all17 census");
const stages=r.cases.flatMap(x=>x.stages);need(stages.length===147&&stages.filter(x=>x.differences.length===0).length===146,"146 matched of147 recorded");
need(r.frames===10844&&r.public53_successes===144,"actual frames/public53");
need(t.status==="FAIL"&&t.exit_code===1&&t.retry_count===0&&t.passed_cases===16&&t.completed_stages===147,"actual terminal");
for(const k of ["child_reaped","cleanup_complete","all_owned_process_identities_gone","process_group_gone","stdout_EOF","stderr_EOF","whole_request_after_equal","whole_controls_after_equal","whole_worker_after_equal","whole_supervisor_after_equal"])need(t[k]===true,"terminal "+k);
need(t.timed_out===false&&Object.keys(t.remaining_owned_descendants).length===0&&t.supervisor_errors.length===0,"finite cleanup");
need(c.case===16&&c.status==="FAIL"&&c.phase==="first-step"&&c.failure.type==="AssertionError"&&c.stages[2].differences.length===14,"outer assertion and failed stage");
need(c.stages[2].differences.some(x=>x.path==="/operations/0/exception"&&x.actual.type==="NativeError"&&x.actual.message==="HIA request rejected with status 9: native object obligation inconsistency"&&x.expected===null),"scenario-captured status9");
need(c.default_dtype_restored_before_close===false&&c.native_exit_after_cleanup===-15&&c.remaining_direct_children.length===0,"original failed-case cleanup");
return {schema:"heptatorch.adagrad-f64.native17-original-failure-readback.v1",status:"PASS_READONLY_CUSTODY_OF_ACTUAL_FAILED_COHORT",originals:readback,actual_application_status:r.status,passed_cases:16,completed_cases:17,recorded_stages:147,strictly_matched_stages:146,planned_stages:153,frames:10844,public53_successes:144,failed_case:16,failed_stage:"first-step",scenario_captured_exception:"NativeError status9",outer_failure:"AssertionError comparing14 state/operation differences",terminal_exit_code:1,both_EOF:true,cleanup_complete:true,actual_child_CPU_seconds:t.actual_child_CPU_seconds,actual_wall_seconds:t.elapsed_seconds,original_limits:r.limits,original_uint64_JSON_lexemes_preserved:true,parsed_JSON_used_only_for_finite_status_and_role_checks:true,native_rerun:false,source_VM_executed:false,Torch_executed:false,full_raw_trace_custody:"pending separate complete capture"};
}
