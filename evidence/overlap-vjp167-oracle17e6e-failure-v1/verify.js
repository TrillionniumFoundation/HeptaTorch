(function verify(I,U) {
"use strict";
const need=(v,m)=>{if(!v)throw Error(m);};
const same=(a,b,m)=>need(U.canon(a)===U.canon(b),m);
const exact=v=>typeof v==="string"&&v.startsWith("__exact_integer__")?v.slice(17):String(v);
const pin=(text,row,label)=>{
  const got=U.pin(text);
  for(const k of ["bytes","sha256","git_blob_sha1"]) need(got[k]===row[k],label+" "+k);
  return got;
};
const raw=(sdk,label)=>{
  need(sdk&&sdk.isError===false,label+" positive SDK");
  const parts=sdk.content.filter(x=>x.type==="text");
  need(parts.length===1,label+" original text");return parts[0].text;
};
const value=(sdk,label)=>U.lossless(raw(sdk,label));
const error=(sdk,label)=>{
  need(sdk&&sdk.isError===true,label+" actual error");
  return sdk.content.filter(x=>x.type==="text").map(x=>x.text).join("\n");
};
const job="1a273fc795e-10ced-17e6e";
need(I.job_id===job&&I.Session_timeout_seconds===120,"job and original Session120");
need(U.sha256(U.utf8(U.canon(I.frozen_request)))===
 "6edcc188217c9b1fbdb32dd39b51f83e5c595f335d27349fbb4b9451e6633377","exact original request");
same(I.original_first.exact_request,I.frozen_request,"FIRST frozen request");
pin(I.original_H.text,I.original_H,"six-field authority");
const H=U.lossless(I.original_H.text);
same(Object.keys(H).sort(),["schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"].sort(),"six authority fields");
need(H.schema==="heptatorch.original-H-authority.v1"&&H.job_id===job,"authority schema/job");
same(H.request,I.frozen_request,"authority request");
need(H.launch_raw===raw(I.original_first.original_FIRST,"FIRST"),"FIRST exact string");
need(H.terminal_raw===raw(I.original_status.response,"terminal"),"terminal exact string");
same(H.output_pages_raw,[raw(I.original_page.response,"page")],"ordered original page string");
const launch=U.lossless(H.launch_raw),terminal=U.lossless(H.terminal_raw);
need(launch.reused===false&&launch.job.id===job&&launch.job.launch_state==="launched","unique FIRST");
need(exact(launch.job.request_fingerprint)==="12399516494401642407","lossless uint64 fingerprint");
for(const k of ["host","executable","args","cwd","idempotency_key"])same(launch.job[k],H.request[k],"FIRST "+k);
same(launch.job.env_keys.slice().sort(),Object.keys(H.request.env).sort(),"five explicit env keys");
need(terminal.job_id===job&&terminal.state==="failed"&&terminal.exit_code===1,"FAILED1 retained");
need(terminal.automatic_retry===false&&terminal.cancelled===false&&terminal.timed_out===false,"no retry/cancel/timeout");
need(terminal.output_complete===true&&terminal.output_durable===true&&terminal.terminal_publication_confirmed===true,"durable terminal");
const streams={stdout:"",stderr:""},eofs={stdout:false,stderr:false};
for(const encoded of H.output_pages_raw){
  const page=U.lossless(encoded);need(page.job_id===job,"page job");
  for(const c of ["stdout","stderr"]){
    const row=page[c],before=U.utf8(streams[c]).length,total=terminal.log_bytes[c].stored;
    need(row.offset===before&&row.size===total,"page offset and whole stream total "+c);
    const bytes=U.utf8(row.text),hex=bytes.map(x=>x.toString(16).padStart(2,"0")).join("");
    need(row.bytes_hex===hex&&row.next_offset===before+bytes.length&&row.next_offset<=total,"complete text/hex/next "+c);
    need(row.eof===(row.next_offset===total)&&(!eofs[c]||!bytes.length),"exact EOF "+c);
    streams[c]+=row.text;eofs[c]=row.eof;
  }
}
for(const c of ["stdout","stderr"]){
  const n=U.utf8(streams[c]).length;need(eofs[c]&&n===(c==="stdout"?400:2137),"whole original stream "+c);
  same(terminal.log_bytes[c],{seen:n,stored:n},"whole log bytes "+c);
  need(terminal.log_synced[c]===true&&terminal.log_truncated[c]===false&&terminal.log_errors[c]===null,"durability "+c);
}
const read=value(I.small_reads.response,"eight original reads");
need(read.atomic_snapshot===false&&read.encoding==="utf-8"&&read.files.length===8,"original non-atomic reads");
need(I.files.length===8&&I.original_infos.length===8,"eight bodies/infos");
const fileMap={};
for(let i=0;i<8;i++){
 const f=I.files[i],r=read.files[i];pin(f.text,f,"body "+i);
 for(const k of ["path","size","sha256","version","eof","text"])same(f[k],r[k],"read "+i+" "+k);
 need(f.eof===true&&f.bytes===f.size,"whole read "+i);
 let rec=I.original_infos[i];
 if(i===1){
   need(error(rec.response,"preserved original info").includes("failed with 255"),"SSH255 retained");
   same(rec.request,I.provenance_reconcile.request,"same-path reconciliation");rec=I.provenance_reconcile;
 }
 const info=value(rec.response,"independent info "+i);
 need(rec.request.host==="ai395"&&rec.request.path===f.path,"info request "+i);
 same([info.path,info.size,info.sha256,info.version],[f.path,f.bytes,f.sha256,f.version],"whole identity/version "+i);
 need(info.mode===384&&info.metadata.mode===384&&info.metadata.link_count===1,"0600 singlelink "+i);
 const version=info.version.split(":");
 need(version.length===5&&version.every(x=>/^\d+$/.test(x))&&version[2]===String(f.bytes),"exact decimal version "+i);
 need(!fileMap[f.path],"unique output");fileMap[f.path]=f;
}

const contractFile=I.frozen_producer_and_contract.find(x=>x.name==="reference-contract.json");
const producer=I.frozen_producer_and_contract.find(x=>x.name==="reference.py");
pin(contractFile.text,contractFile,"frozen contract");pin(producer.text,producer,"frozen producer");
need(contractFile.sha256==="54cec49c51e6396f14ee48ba813b1665d86cdf8dafc1b8bdef3a506c56a0c089","unchanged contract");
need(producer.sha256==="0f59afeeb241d7a2cf5de4ccf87310082d2775a49b81293943a57797fa226a81","unchanged producer");
const C=U.lossless(contractFile.text),O=C.paths.oracle_output,Q=C.paths.package;
const body=name=>{need(fileMap[O+"/"+name],"required body "+name);return fileMap[O+"/"+name].text;};
const failure=U.lossless(body("failure.json"));
need(failure.schema==="heptatorch.overlap-vjp167.reference-failure.v1"&&failure.type==="FileNotFoundError","failure schema/type");
const missing=C.repository+"/build/pytorch-reference-installed/torch/_C/_VariableFunctions.pyi";
need(failure.message==="[Errno 2] No such file or directory: '"+missing+"'","exact installed mirror absence");
need(failure.custody_finish_error===null&&failure.partial_outputs_preserved===true&&failure.no_retry_key_created===true,"original failure flags");
need(failure.native_executed===false&&failure.HIA_executed===false,"non-native failure");
const prefix="Traceback (most recent call last):\n";
need(failure.traceback.startsWith(prefix)&&streams.stderr.endsWith(failure.traceback.slice(prefix.length)),"stored traceback equals original stderr suffix");
need(streams.stderr.includes("line 162, in <module>")&&streams.stderr.includes("line 107, in main"),"original traceback frames");
need(body("process-progress.jsonl")===streams.stdout,"physical progress equals whole stdout");
const progress=body("process-progress.jsonl").trimEnd().split("\n").map(U.lossless);
same(progress.map(x=>x.stage),["eleven-original-provenance-checks-passed","before-installed-wheel-capture"],"two actual progress stages");
const provenance=U.lossless(body("oracle-provenance.json"));
need(provenance.status==="PASS"&&Object.keys(provenance.checks).length===11&&Object.values(provenance.checks).every(x=>x===true),"eleven provenance predicates");
const refInputs=U.lossless(body("reference-capsule/reference-inputs.json"));
need(Object.keys(refInputs.inputs).length===15&&refInputs.original_eleven_checks_recomputed===true&&refInputs.metadata_error===null,"fifteen original core input descriptions");
same(refInputs.checks,provenance.checks,"original checks consistent");
same(refInputs.original_provenance,provenance,"complete original provenance repeated");
same(refInputs.actual_process.argv,[H.request.executable,...H.request.args],"actual original argv");
need(refInputs.actual_process.cwd===H.request.cwd&&refInputs.actual_process.pid===3922875&&progress.every(x=>x.pid===3922875),"same actual process");
for(const [name,v]of Object.entries(H.request.env))need(refInputs.actual_process.environment[name]===v,"actual env "+name);
need(refInputs.actual_process.environment.HEPTA_RUNTIME_JOB_ID===job,"actual process job");
for(const c of ["stdout","stderr"]){
 const f=fileMap[O+"/reference-capsule/torch-import."+c];
 same(refInputs.import_streams[c],{bytes:f.bytes,sha256:f.sha256},"import stream "+c);need(f.bytes===0,"empty import stream");
}

const admission=U.lossless(body("source-admission.json")),activation=U.lossless(I.frozen_activation.text);
pin(I.frozen_activation.text,I.frozen_activation,"frozen SOURCE activation");
same(admission.activation,U.pin(I.frozen_activation.text),"whole activation in admission");
need(admission.source_job_id==="1a2736b5a84-10ced-1719f","original SOURCE identity");
const manifest=U.lossless(body("source-input-manifest.json")),expected={};
for(const [name,p]of Object.entries(C.local_inputs))expected[Q+"/"+name]=p;
expected[Q+"/reference-contract.json"]={...U.pin(contractFile.text),mode:384};
for(const [path,p]of Object.entries(C.external_sources))expected[path]=p;
for(const p of Object.values(C.custody.fixed_runtime_inputs))expected[p.path]=p;
expected[C.paths.activation]={...U.pin(I.frozen_activation.text),mode:384};
need(Object.keys(admission.physical).length===6,"six original SOURCE bindings");
for(const [name,row]of Object.entries(admission.physical)){
 for(const k of ["path","bytes","sha256","git_blob_sha1"])same(row[k],activation[name][k],"source binding "+name+" "+k);
 need(row.mode===384&&row.nlink===1,"source binding mode/link");
 need(/^\d+$/.test(exact(row.mtime_ns))&&/^\d+$/.test(exact(row.ctime_ns)),"lossless source timestamps");
 expected[row.path]=row;
}
same(Object.keys(manifest).sort(),Object.keys(expected).sort(),"whole67 declared source manifest");
need(Object.keys(manifest).length===67,"all67 rows");
for(const [path,row]of Object.entries(manifest)){
 same(Object.keys(row).sort(),["bytes","mode","sha256","snapshot"].sort(),"captured row schema");
 for(const k of ["bytes","mode","sha256"])same(row[k],expected[path][k],"input "+path+" "+k);
 need(row.snapshot==="source-inputs/"+row.sha256+".bin","snapshot label "+path);
}
for(const [name,row]of Object.entries(refInputs.inputs)){
 const p=C.custody.fixed_runtime_inputs[name];
 for(const k of ["path","bytes","sha256","mode"])same(row[k],p[k],"runtime input "+name+" "+k);
}

for(const [label,rec]of [["observations",I.observations_probe],["report",I.report_probe]]){
 const filename=label==="observations"?"observations.jsonl":"report.json";
 need(rec.request.host==="ai395"&&rec.request.path===O+"/"+filename,"absent output request "+label);
 const t=error(rec.response,label+" absence");
 need(t.includes("failed with 1\n")&&t.includes("FileNotFoundError: [Errno 2]")&&t.includes("'"+filename+"'")&&!t.includes("failed with 255"),"positive ENOENT "+label);
}
const call=producer.text.indexOf("torch=strict.start_oracle(state,output)");
const measure=producer.text.indexOf("records=[];snapshots=0;obs=output/'observations.jsonl'");
need(call>=0&&measure>call,"measurement is after successful custody start");
const custody=I.shared_framework.find(x=>x.path.endsWith("/pinned_reference_custody.py"));
pin(custody.text,custody,"whole original custody");
need(custody.sha256==="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e","unchanged custody");
need(custody.text.includes("saved,snapshot=stable_bytes(repo/INSTALLED_PATH/name)")&&custody.text.includes("INSTALLED_PATH='build/pytorch-reference-installed'"),"separate required physical installed mirror");
return {
 schema:"scope-overlap167-fixed48-oracle17e6e-failure-verification-v192",
 status:"PASS_VERIFICATION_OF_ORIGINAL_FAILED_REFERENCE",
 original_job:job,original_result:"FAILED",exit_code:1,stdout_bytes:400,stderr_bytes:2137,
 request_canonical_sha256:U.sha256(U.utf8(U.canon(H.request))),
 original_request_fingerprint_decimal:exact(launch.job.request_fingerprint),
 physical_output_bodies:8,independent_positive_infos:8,preserved_SSH255_errors:1,
 explicit_output_ENOENT:["observations.jsonl","report.json"],
 original_provenance_predicates:11,original_core_input_descriptions:15,original_source_manifest_rows:67,
 actual_recipe_measurements:0,implementation_domain_labels_are_not_results:true,
 torch_import_occurred:true,complete_installed_before_after_custody:false,
 separate_shared_installed_mirror_missing:missing,
 no_HIA_native_or_compiler:true,no_retry:true,no_environment_repair:true,
 copied_source_input_binaries_not_separately_transported:true,
 source_manifest_is_original_full_text:true,
 directory_listing_not_a_complete_physical_census:true,
 original_H:U.pin(I.original_H.text),
 physical:I.files.map(f=>({path:f.path,...U.pin(f.text),version:f.version,mode:384,nlink:1}))
};
})
