return async function reviewPrivateReferenceRetentionSource33(IO,H) {
const PINS={"ready":{"path":"continuation/private_reference_process_identity_retention_v1/READY.json","blob_sha":"7f4049ee7c718f83fd340798395cd8dc4803341c","bytes":13363,"sha256":"46c21f982f35982cbc9905097fb239e9415f6093a79d0ae03d2f7907db0e30ba"},"program":{"path":"continuation/private_reference_process_identity_retention_v1/private_reference.py","blob_sha":"876fb3c37dd96262ab8f05fb7162e05f8fcaf639","bytes":7329,"sha256":"542ed7744e03fb5c5bbb6d633ed3f3b8270da7cdf1bf4b737f94cc1cdb571013"},"D":{"path":"continuation/private_reference_process_identity_retention_v1/complete-derivation.json","blob_sha":"4256f022cbc3e64de78a645a29e213e391388705","bytes":28297,"sha256":"b9d7a8d3418f7adb651e41b3ef78e13d4bb4c7d3559e9c626172b1a53c44941f"},"before":{"path":"tests/main3908_cumsum_autograd_f32_v1/public/private_reference.py","blob_sha":"ff5f4eb33a672b33b258a35b85bdfbe6e60b8b66","bytes":6860,"sha256":"de03220a969f9799c41465351dc82be5ef52253813f64266a8546a6b876d2f62"},"custody":{"path":"tests/pinned_reference_custody.py","blob_sha":"bd8f02a22ebee134580e87781352fe9f00a06598","bytes":52536,"sha256":"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"},"adapter":{"path":"tests/public_tensor_f64_sub_v1/common.py","blob_sha":"a2f580ce7d3aa6c8fa4739ecbbf331f3bea39a37","bytes":23631,"sha256":"08a94a676705323e0ccd901251064f92a14a384c6f02db520dc36322ec7fc69b"},"writer":{"path":"tests/public_tensor_training_main3908_v1/common.py","blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"},"process_common":{"path":"tests/main3908_cumsum_autograd_f32_v1/forward224/common.py","blob_sha":"436d7e91f68eba887a4d08d98d54336997254819","bytes":9931,"sha256":"369c4d1b6572d980123e26a0ce728c8de08d1b523f7aaddf93a3feda6791fc7d"},"public_common":{"path":"tests/main3908_cumsum_autograd_f32_v1/public/common.py","blob_sha":"265d27ff3a505cae63a8c4130ad23fbbbf604400","bytes":5756,"sha256":"fa3429d63de54dfae1cb232a271c6a1bdd755a0c2bbb6cd63f2a8764dde653f6"},"diagnostic":{"path":"continuation/actual_collector_terminal_recovery_v1/actual-original-combined-failures-v1/process-identity-diagnostic-v1/process-identity-diagnostic.json","blob_sha":"fa390da821cb6a0c590d0cf44f132806ddc981b5","bytes":58552,"sha256":"3dcb9e5e4153b981a331618168aa2be08a56f26c1b7dac108d8c8b849d5be920"},"worker54":{"path":"tests/public_tensor_f64_sub_v1/worker.py","blob_sha":"b3aa211d72e06f768e9d5ceffa43a22c3e44d302","bytes":8763,"sha256":"322370b76631528c4706e6bd0376c90a9e6388938c6842882ee69b0eca216882"},"worker55":{"path":"tests/public_tensor_f64_sub_one_sided_v1/worker.py","blob_sha":"83e08f4c38ae152796b8d0e867d0a3fedce07274","bytes":8773,"sha256":"bf46d8c15d6080f91fdc56b498188d28a7fff7c319d30b498a8c8e2ec61d012b"},"worker56":{"path":"tests/public_tensor_mse_binary_queue_v1/worker.py","blob_sha":"8e4c322930ace283f1a0c2d7e6e34049b0f3bc41","bytes":9696,"sha256":"09960d3f55e280adcaf89fa8b3452611e0713e9fea289661d28a3457ec0b7285"},"adapter55":{"path":"tests/public_tensor_f64_sub_one_sided_v1/common.py","blob_sha":"5c18fdd2fa585642ccce7757545cd98acbd1161d","bytes":18541,"sha256":"c9a7533b51bbb5e847a5226be2b53dd6327f24cf816c7276c93e031a75575262"},"adapter56":{"path":"tests/public_tensor_mse_binary_queue_v1/common.py","blob_sha":"6c777741d2e7ccc4f642fde33ed640b466a753f6","bytes":19732,"sha256":"3c9be5ae36dad58c5ced6b7da0f9a8c61e6615a77ab0a15b0de8066153b3e2d3"}};
const raw={},facts=[],checks=[];
function ok(v,m){if(!v)throw Error(m);checks.push(m);}
function identity(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
const stable=v=>Array.isArray(v)?v.map(stable):(v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])])):v);
const same=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
for(const [role,pin]of Object.entries(PINS)){
 const value=await IO.read(pin),s=typeof value==="string"?value:value.raw;
 ok(typeof s==="string"&&same(H.identity(s),identity(pin)),"whole source three identities: "+role);
 raw[role]=s;facts.push({role,...pin});
}
function fn(s,name){
 const start=s.indexOf("def "+name+"(");
 ok(start>=0&&(start===0||s[start-1]==="\n"),"full top-level function present: "+name);
 const tail=s.slice(start),lines=tail.split("\n");let n=lines[0].length+1;
 for(let j=1;j<lines.length;j++){
   if(lines[j]&&!/^[ \t#]/.test(lines[j]))break;
   n+=lines[j].length+1;
 }
 return tail.slice(0,n).trimEnd()+"\n";
}
const R=JSON.parse(raw.ready),D=JSON.parse(raw.D),diagnostic=JSON.parse(raw.diagnostic);
ok(same(R.before,PINS.before)&&same(R.after,PINS.program)&&same(R.derivation,PINS.D),"READY binds the exact complete before/after/derivation");
ok(same(D.before,PINS.before)&&same(D.after,PINS.program),"derivation binds exact complete source files");
ok(D.literal_edits.length===1,"only one complete literal group");
const e=D.literal_edits[0],insert=D.inserted_complete_source;
ok(raw.before.split(e.before).length===2,"unique complete original literal");
ok(raw.program.split(e.after).length===2,"unique complete successor literal");
ok(raw.before.replace(e.before,e.after)===raw.program,"whole-file forward derivation is exact");
ok(raw.program.replace(e.after,e.before)===raw.before,"whole-file inverse derivation is exact");
ok(raw.program.split(insert).length===2&&raw.program.replace(insert,"")===raw.before,"removing the sole insertion restores every original byte");
ok(H.utf8(insert).length===469&&PINS.program.bytes-PINS.before.bytes===469&&D.inserted_bytes===469,"sole insertion is exactly 469 UTF8 bytes");
ok(same([...raw.before.matchAll(/^def ([^\s(]+)/gm)].map(x=>x[1]),["begin","finish","read"]),"original contains only the three named top-level functions");
ok(same([...raw.program.matchAll(/^def ([^\s(]+)/gm)].map(x=>x[1]),["begin","finish","read"]),"successor adds no function or alternate execution entry");
const functionFacts=[];
for(const name of ["begin","finish","read"]){
 const b=fn(raw.before,name),a=fn(raw.program,name);
 ok(b===D.functions[name].before.trimEnd()+"\n"&&a===D.functions[name].after.trimEnd()+"\n","full declared function bodies match actual source: "+name);
 if(name!=="begin")ok(b===a,"unchanged complete original function: "+name);
 else ok(a.replace(insert,"")===b,"begin changes only the 469-byte save");
 functionFacts.push({name,before:H.identity(b),after:H.identity(a),unchanged:b===a});
}
const guard='    C.need(receipt["actual_process"]==actual and actual==dict(initial,environment=dict(initial["environment"],**ENVIRONMENT_UPDATES)),\n           "complete process identity and only explicit environment updates")\n';
ok(D.unchanged.original_strict_assertion===guard,"complete original two-conjunct strict assertion is exactly declared");
ok(raw.before.split(guard).length===2&&raw.program.split(guard).length===2,"original strict assertion occurs exactly once in each whole source");
const savePos=raw.program.indexOf(insert),actualPos=raw.program.indexOf("    actual=custody.actual_process(script)\n",raw.program.indexOf("def begin(")),guardPos=raw.program.indexOf(guard);
ok(actualPos>=0&&actualPos<savePos&&guardPos===savePos+insert.length,"save follows the unchanged second sample and immediately precedes the unchanged strict gate");
const pairs={
initial_process:"initial",
receipt_actual_process:'receipt["actual_process"]',
actual_process:"actual",
expected_process:'dict(initial,environment=dict(initial["environment"],**ENVIRONMENT_UPDATES))'
};
ok(same(D.record_contract.identity_values,pairs),"record contract preserves the four exact existing expressions");
for(const [k,v]of Object.entries(pairs))ok(insert.includes(k+"="+v),"no field filtering in retained object: "+k);
ok(insert.includes("qualification_granted=False"),"new observation grants no qualification");
for(const token of ["os.environ","getenv(","actual_process(","getpid(","getppid(","sys.flags","sys.orig_argv","time.","subprocess","Popen","except","try:"]){
 ok(!insert.includes(token),"insertion has no new sampling/process/control construct: "+token);
}
const bbegin=fn(raw.before,"begin"),abegin=fn(raw.program,"begin");
ok((bbegin.match(/custody\.actual_process\(script\)/g)||[]).length===2&&(abegin.match(/custody\.actual_process\(script\)/g)||[]).length===2,"same two begin process samples; no added sample");
ok(bbegin.slice(0,bbegin.indexOf("    actual=custody.actual_process(script)\n"))===abegin.slice(0,abegin.indexOf("    actual=custody.actual_process(script)\n")),"all initialization, environment updates, original provenance and reference receipt work remains exact");
ok(raw.before.slice(0,raw.before.indexOf("def begin("))===raw.program.slice(0,raw.program.indexOf("def begin(")),"all imports and ENVIRONMENT_UPDATES remain byte-identical");
const witness=D.original_data_and_writer.complete_original_functions;
for(const [key,role,name]of [
["actual_process","custody","actual_process"],["identity","custody","identity"],["record_reference","custody","record_reference"],
["adapter_save","adapter","save"],["adapter_write","adapter","write"],["physical_encode","writer","encode"],
["physical_write_bytes","writer","write_bytes"],["physical_whole","writer","whole"]]){
 ok(fn(raw[role],name)===witness[key].trimEnd()+"\n","complete original function witness: "+key);
}
const sample=fn(raw.custody,"actual_process");
const identityFields=["schema","name","pid","ppid","argv","cwd","python","script","flags","python_runtime","platform","environment"];
ok(same(D.record_contract.original_identity_fields,identityFields),"all twelve original top-level process identity fields are retained");
for(const field of identityFields)ok(new RegExp("\\b"+field+"\\s*=").test(sample),"original actual_process creates field "+field);
ok(same(D.record_contract.original_file_identity_fields,["path","bytes","sha256","mode"]),"original complete interpreter/script file identity shape retained");
ok(same(D.record_contract.original_flags,["isolated","no_site","no_user_site","ignore_environment","dont_write_bytecode","optimize"]),"all original six flags retained");
const save=fn(raw.adapter,"save"),write=fn(raw.adapter,"write"),writer=fn(raw.writer,"write_bytes"),whole=fn(raw.writer,"whole"),encoder=fn(raw.writer,"encode");
ok(save==='def save(path,value):\n    return write(path,value)\n',"C.save forwards the entire object without projection");
ok(write.includes("raw=encode(value)")&&write.includes("need(len(raw)<=1<<24")&&write.includes("return B.write_bytes(path,raw)"),"original C.write enforces the complete 16MiB member cap and original physical writer");
ok(encoder.includes("json.dumps(value, sort_keys=True, indent=2, allow_nan=False)")&&encoder.includes('.encode("utf-8")'),"original full JSON UTF8 encoding with no value normalization");
for(const token of ['not path.exists()','path.open("xb")','stream.write(raw)','stream.flush()','os.fsync(stream.fileno())','whole(path)[0] == raw','return whole(path)[1]'])ok(writer.includes(token),"complete existing write guarantee: "+token);
for(const token of ["path.resolve(strict=True) == path","stat.S_ISREG(before.st_mode)","os.fstat(stream.fileno())","raw = stream.read()","after = os.fstat(stream.fileno())","final = path.lstat()","len(raw) == before.st_size","for key in FIELDS"])ok(whole.includes(token),"complete existing physical read guarantee: "+token);
ok(raw.writer.includes('FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")'),"same original seven physical fields");
const adapterChecks=[];
for(const [step,role]of [[54,"adapter"],[55,"adapter55"],[56,"adapter56"]]){
 const a=raw[role],w=raw["worker"+step],module=fn(a,"module");
 ok(fn(a,"save")===save&&fn(a,"write")===write,"same complete save/write implementation for original step "+step);
 ok(a.includes('BASE_PATH="'+PINS.writer.path+'"')&&a.includes('"bytes":'+PINS.writer.bytes)&&a.includes('"sha256":"'+PINS.writer.sha256+'"'),"original step "+step+" pins the actual physical writer");
 ok(a.includes('B=boot(BASE_PATH,BASE_PIN,')&&a.includes("B.need,B.identity,B.encode,B.decode,B.whole"),"original step "+step+" obtains the full writer interface from B");
 ok(module.includes('sys.modules["common"]=sys.modules[__name__]')&&module.includes('return env["inputs"].module(requested_path,pins[role],name)')&&module.includes("finally:")&&module.includes('sys.modules["common"]=prior'),"original step "+step+" explicitly binds and restores the active C adapter while importing the private module");
 ok(w.includes('sys.path.insert(0,str(HERE))\nimport common as C')&&w.includes('reference=modules["private_reference"].begin(env,out,Path(__file__))'),"actual original worker "+step+" enters the private reference with its own fixed adapter");
 adapterChecks.push({step,adapter:PINS[role],worker:PINS["worker"+step],complete_save:H.identity(save),complete_write:H.identity(write),private_module_binding:H.identity(module)});
}
ok(raw.public_common.includes("F.need,F.identity,F.canonical,F.decode,F.write,F.save"),"original public-cumsum common has a distinct forward alias; it is not substituted for the selected workers' fixed adapter");
ok(diagnostic.steps54_55_56.receipt_equals_second_actual===null&&diagnostic.steps54_55_56.second_actual_equals_expected===null&&diagnostic.steps54_55_56.mismatching_field_or_environment_key===null,"fixed diagnostic has no known conjunct or identity-field difference");
ok(D.limitations.environment_key_or_other_field_mismatch_unknown===true,"candidate explicitly retains unknown actual mismatch");
ok(R.pending.caller_manifest_binding===true&&R.pending.evidence_visibility_and_reader_binding===true&&R.pending.actual_execution===true,"caller propagation, complete evidence exposure and actual execution remain pending");
ok(R.existing_execution_paths_modified.length===0&&R.workflow_files_created.length===0&&R.runtime_samples_created.length===0&&R.original_case_populations_changed.length===0,"component declares no active execution path, workflow, sample or population change");
return {
 schema:"heptatorch.private-reference.identity-retention.source33-peer.v1",
 status:"NO_DEFINITE_BLOCKER_IN_THE_REVIEWED_SOURCE_AND_WRITER_INTERFACE",
 reviewed_ready:PINS.ready,reviewed_derivation:PINS.D,before:PINS.before,after:PINS.program,
 whole_source_inputs:facts,whole_source_count:facts.length,whole_source_bytes:facts.reduce((s,x)=>s+x.bytes,0),
 exact_source_delta:{bytes:469,single_complete_literal_forward:true,single_complete_literal_inverse:true,all_other_bytes_unchanged:true},
 functions:functionFacts,strict_two_conjunct_assertion:guard,retained_four_expressions:pairs,
 retained_object_fields:identityFields,original_writer_chain:adapterChecks,writer:PINS.writer,
 findings:[
 "The insertion serializes four existing identity objects before the same original assertion. It neither computes a replacement actual state nor removes fields.",
 "The original two identity samples in begin, original receipt-producing sample in record_reference, all imports/flags/environment updates, finish and stopped reader remain unchanged.",
 "The three selected original workers explicitly bind the fixed active adapter during private-module import. Their complete save/write functions retain the same 16MiB cap and exclusive/fsync/full-stable-readback writer.",
 "A save failure remains a failure before the original gate. No exception is caught or converted to success by this component.",
 "The component remains unwired: future explicit caller/input/evidence-emitter/reader propagation is required. No actual receipt, field difference, environment key cause, new runtime success, or underlying cause repair is claimed."
 ],
 boundaries:{actual_CPython:false,native:false,new_cases:false,new_environment_sampling:false,new_protocol_or_memory_tests:false,Actions_log_or_artifact_access:false,refs_written:false,actual_mismatch_identified:false,qualification_transferred:false,full_legacy_workflow_reviewed:false,original_traceback_rederived_from_terminal:false},
 checks_complete:checks,check_count:checks.length
};
};
