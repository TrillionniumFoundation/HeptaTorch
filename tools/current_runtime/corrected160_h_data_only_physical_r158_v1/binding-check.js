return function verify(packetRaw, requestRaw, originalModules, originalRuntimeRaw, originalArchiveRaw, originalAdmissionRaw, hash) {
 const checks=[];
 function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
 function same(a,b){if(a===b)return true;if(typeof a!==typeof b||a===null||b===null)return false;if(Array.isArray(a)||Array.isArray(b)){return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>same(x,b[i]));}if(typeof a==="object"){const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return same(ak,bk)&&ak.every(k=>same(a[k],b[k]));}return false;}
 const p=JSON.parse(packetRaw),q=JSON.parse(requestRaw),root="/data/heptatorch-owner-corrected160-physical-r158-v1",base=root+"/source",work=root+"/work";
 need(p.schema==="heptatorch.corrected160.complete-data-only-physical-capsule.r158.v1"&&p.root===root,"exact new isolated data-only capsule schema and root");
 need(Object.keys(p.files).length===19,"all nineteen complete source/config files");
 for(const[name,row]of Object.entries(p.files)){
  need(name&&!name.startsWith("/")&&!name.split("/").some(x=>["",".",".."].includes(x)),"canonical source path "+name);
  need(typeof row.text==="string"&&same(hash.pin(row.text),{bytes:row.bytes,sha256:row.sha256}),"complete original source bytes "+name);
 }
 const c=JSON.parse(p.files["controller-config.json"].text),r=JSON.parse(p.files["reader-config.json"].text),old=JSON.parse(originalRuntimeRaw),a=JSON.parse(originalArchiveRaw),ad=JSON.parse(originalAdmissionRaw);
 need(same(hash.pin(p.files["controller-config.json"].text),p.controller_config_pin),"whole exact controller config pin");
 need(c.root===root&&c.schema==="heptatorch.corrected160.frozen-data-only-physical-controller.r158.v1","exact isolated controller config");
 const expectedFrozen=Object.fromEntries(Object.entries(p.files).filter(([n])=>n!=="controller-config.json").map(([n,row])=>[n,{bytes:row.bytes,sha256:row.sha256}]));
 need(same(c.frozen_files,expectedFrozen),"entire nonrecursive eighteen-file closure");
 const modules=Object.fromEntries(originalModules.filter(x=>!x.name.startsWith("original_")).map(x=>[x.name,{bytes:x.bytes,sha256:x.sha256}]));
 need(Object.keys(modules).length===8&&same(r.code,modules),"all eight original module pins unchanged");
 for(const[n,row]of Object.entries(modules)){
  need(same(hash.pin(p.files["reader/"+n].text),row)&&same(ad.input_pins["reader/"+n],row),"whole actual source-admitted reader unchanged "+n);
 }
 need(ad.status==="PASS_CORRECTED160_COMPLETE_PHYSICAL_READER_SOURCE_ADMISSION"&&ad.physical_data_join_executed===false,"actual source-only admission kept separate from future data result");
 need(p.files["basis/runtime-config.json"].text===originalRuntimeRaw&&p.files["basis/archive-report.json"].text===originalArchiveRaw&&p.files["basis/reader-source-admission.json"].text===originalAdmissionRaw,"all complete fixed original binding bases preserved");
 need(c.reference_root===old.reference_root&&same(c.reference_files,old.reference_files)&&Object.keys(c.reference_files).length===11,"all eleven actual original reference paths/pins");
 need(c.runtime_config.path===a.original_root+"/probe/runtime-config.json"&&same(c.runtime_config.pin,hash.pin(originalRuntimeRaw)),"actual runtime-config path from original complete capsule");
 need(c.outer.path===a.original_root+"/report.json"&&same(c.outer.pin,a.outer)&&same(hash.pin(p.files["basis/runtime-outer.json"].text),a.outer),"whole original durable outer report identity");
 need(c.archive.path===a.output_root+"/complete-runtime.tar.gz"&&same(c.archive.pin,a.archive)&&same(c.raw_tar,a.uncompressed_tar)&&same(c.compressed_reports,a.compressed_reports),"whole completed archive, gzip and raw reports bound exactly");
 need(r.artifacts===work+"/artifacts"&&r.output===work+"/physical-readback"&&r.reports===work+"/reports","full original reader directed to private restored outputs");
 const expectedInputs={
 original_protocol:{path:base+"/basis/original_protocol.py",pin:hash.pin(p.files["basis/original_protocol.py"].text)},
 original_refusal_engine:{path:base+"/basis/original_refusal_engine.py",pin:hash.pin(p.files["basis/original_refusal_engine.py"].text)},
 manifest:{path:work+"/reports/manifest.json",pin:a.manifest},archive:c.archive,
 native:{path:work+"/reports/native.json",pin:a.compressed_reports.native.raw},
 pure:{path:work+"/reports/pure.json",pin:a.compressed_reports.pure.raw},
 reference:{path:old.reference_root+"/actual/actual-provenance/native-reference.json",pin:old.reference_files["actual/actual-provenance/native-reference.json"]},
 cases:{path:base+"/basis/cases.json",pin:hash.pin(p.files["basis/cases.json"].text)},
 outer:c.outer,
 custody:{path:old.reference_root+"/actual/complete-private-before.json",pin:old.reference_files["actual/complete-private-before.json"]}
 };
 need(same(r.inputs,expectedInputs),"all ten complete reader inputs derived from actual original pins");
 need(q.stdin===packetRaw&&hash.pin(q.stdin).bytes<=1048576,"one complete source capsule within exact stdin limit");
 need(q.host==="desktop"&&q.executable==="/usr/bin/python3.12"&&q.cwd==="/data"&&q.idempotency_key==="heptatorch-owner-corrected160-physical-r158-v1","one exact isolated data-only executable request");
 need(q.args.length===5&&same(q.args.slice(0,4),["-I","-S","-B","-c"])&&q.args[4].includes('EXPECTED_PACKET_BYTES = '+hash.pin(packetRaw).bytes)&&q.args[4].includes('EXPECTED_PACKET_SHA256 = "'+hash.pin(packetRaw).sha256+'"')&&q.args[4].includes('CONFIG_SHA256 = "'+p.controller_config_pin.sha256+'"'),"full bootstrap binds complete packet and execution config");
 need(q.cpu_quota_percent===100&&q.memory_max_bytes===3221225472&&q.nice===10&&q.timeout_seconds===3600,"explicit bounded data-only resource request");
 need(p.scope.original_runtime_job==="1a28a90fd62-774e-624e"&&p.scope.original_archive_job==="1a28aacdbb8-774e-639f"&&p.scope.execution_status==="NOT_STARTED"&&p.scope.native_or_Torch_or_original_observer_restarted===false&&p.scope.interior_frame_family_invariance_claimed===false,"original jobs preserved and actual data qualification remains pending");
 return {status:"PASS_COMPLETE_V8_CAPSULE_AND_REQUEST_BINDING_ONLY",checks,check_count:checks.length,complete_source_files:19,unchanged_original_reader_modules:8,reference_bindings:11,reader_input_bindings:10,packet:hash.pin(packetRaw),request:hash.pin(requestRaw),controller:hash.pin(p.files["controller.py"].text),python_compilation_executed:false,physical_reader_executed:false,source_module_or_native_or_Torch_executed:false,scope:"Complete immutable metadata/source binding only; Python AST compilation and actual physical join are still pending."};
};