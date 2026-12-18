async function runShort32FailureHostControls(transport, identity, codec, parseJSON, utf8, contractRaw, originalSources, currentSources) {
  "use strict";
  const MiB = 1048576, profile = transport.profiles.short32FailureV1, c = parseJSON(contractRaw).value;
  const positive = [], rejected = [];
  const need = (value, label) => { if (!value) throw Error(label); };
  const copy = value => JSON.parse(JSON.stringify(value));
  function equal(a,b) {
    if(a===b)return true;
    if(a===null||b===null||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;
    const aa=Object.keys(a).sort(),bb=Object.keys(b).sort();
    return aa.length===bb.length&&aa.every((k,i)=>k===bb[i]&&equal(a[k],b[k]));
  }
  async function refuses(name, action) {
    try { await action(); } catch (error) {
      rejected.push({name,rejected:true,message:String(error.message)});return;
    }
    throw Error("accepted invalid finite control: "+name);
  }
  function stored(raw){
    const blocks=Math.max(1,Math.ceil(raw.length/65535)),bytes=new Uint8Array(2+blocks*5+raw.length+4);
    bytes[0]=0x78;bytes[1]=0x01;let at=2,cursor=0,a=1,b=0;
    for(let i=0;i<blocks;i++){
      const count=Math.min(65535,raw.length-cursor),last=i===blocks-1;
      bytes[at++]=last?1:0;bytes[at++]=count&255;bytes[at++]=count>>>8;
      const inverse=(~count)&65535;bytes[at++]=inverse&255;bytes[at++]=inverse>>>8;
      bytes.set(raw.subarray(cursor,cursor+count),at);at+=count;cursor+=count;
    }
    for(const x of raw){a=(a+x)%65521;b=(b+a)%65521;}
    const adler=((b<<16)|a)>>>0;
    for(let i=3;i>=0;i--)bytes[at++]=(adler>>>(i*8))&255;
    need(at===bytes.length&&cursor===raw.length,"complete synthetic stored zlib EOF");
    return bytes;
  }
  function base64(bytes){
    const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    let text="";
    for(let i=0;i<bytes.length;i+=3){
      const a=bytes[i],b=bytes[i+1],c=bytes[i+2],word=(a<<16)|((b||0)<<8)|(c||0);
      text+=alphabet[word>>>18]+alphabet[(word>>>12)&63]+(i+1<bytes.length?alphabet[(word>>>6)&63]:"=")+(i+2<bytes.length?alphabet[word&63]:"=");
    }
    return text;
  }
  function chunkRows(raw,member,role,extra={}){
    const compressed=stored(raw),encoded=base64(compressed),count=Math.ceil(encoded.length/16384),rows=[];
    const wholeIdentity=identity(raw),compressedIdentity=identity(compressed);
    for(let i=0;i<count;i++){
      const text=encoded.slice(i*16384,(i+1)*16384);
      rows.push({line:i+1,value:{status:"COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK",original_member:member,role,
        complete_identity:wholeIdentity,compressed_identity:compressedIdentity,encoding:"base64-zlib",
        chunk_index:i,chunk_count:count,text_offset:i*16384,encoded:text,
        chunk_text_sha256:identity(text).sha256,complete_zlib_EOF_and_byte_roundtrip:true,...extra}});
    }
    return rows;
  }
  const data = new Map();
  function put(path,raw) {
    const bytes = typeof raw === "string" ? utf8.encode(raw) : raw;
    need(bytes instanceof Uint8Array && !data.has(path),"one complete finite fixture path");
    data.set(path,bytes);
  }
  const required = ["source-contract.json","reader-source.py","source-edits.json","source-proof.json",
    "complete-source-inputs.json","original-manifest.json","original-SHA256SUMS",
    "original-native-member-readback.json","complete-archive-readback.json",
    "complete-original-diagnostics.json","recovery-result.json",
    "official-before-run.json","official-before-jobs.json","official-before-artifact.json",
    "official-after-run.json","official-after-jobs.json","official-after-artifact.json"];
  const root = "tools/explicit2492_short32_failure_recovery_v1/";
  for(const [path,pin]of Object.entries(c.source_pins)) {
    const raw = originalSources[path];
    need(typeof raw==="string"&&equal(identity(raw),pin),"entire fixed original control-source bytes");
    put("complete-members/"+path,raw);
  }
  for(const [path,pin]of Object.entries(c.receiver_inputs)) {
    const raw = currentSources[path];
    need(typeof raw==="string"&&equal(identity(raw),pin),"entire fixed current control-source bytes");
    put("current-source/"+path,raw);
  }
  put("source-contract.json",contractRaw);
  put("reader-source.py",currentSources[root+"recover.py"]);
  put("source-edits.json",currentSources[root+"source-edits.json"]);
  for(const path of [...required,...c.required_members.map(p=>"complete-members/"+p)])
    if(!data.has(path))put(path,"SYNTHETIC TRANSPORT CONTROL ONLY: "+path+"\n");
  const edge = new Uint8Array(MiB+37);
  for(let i=0;i<edge.length;i++)edge[i]=(i*17+31)&255;
  put("!cross-part.bin",edge);
  put("!empty-after-cross-part.bin",new Uint8Array(0));
  put("nested/readback.json",'{"preserved_nested_basename":true}\n');
  put("nested/payload-plan.json",'{"preserved_nested_plan_basename":true}\n');
  put("zz-strict-text.json",'{"unicode":"\u03bb\u6d4b\u8bd5","integer":1}\n');
  const files = [];let total = 0;
  for(const [path,raw]of [...data].sort(([a],[b])=>a<b?-1:a>b?1:0)) {
    files.push({path,offset:total,...identity(raw)});total+=raw.length;
  }
  const bytes = new Uint8Array(total);
  for(const file of files)bytes.set(data.get(file.path),file.offset);
  const parts=[];
  for(let offset=0;offset<bytes.length;offset+=MiB)
    parts.push({index:parts.length,offset,...identity(bytes.subarray(offset,Math.min(bytes.length,offset+MiB)))});
  const plan = {schema:profile.manifestSchema,original_run:c.run_id,original_job:c.job_id,
    original_head:c.run_head,original_ZIP:c.zip,original_TAR:c.tar,original_member_count:c.members,
    part_bytes:MiB,payload_member:c.payload.member,whole_payload:identity(bytes),files,parts,
    all_original_selected_bytes_retained:true,archived_code_executed:false,new_native_or_Torch_execution:false,
    original_failure_remains:"failure",public_qualification:"HOLD"};
  const manifestRaw=JSON.stringify(plan,null,2)+"\n",manifestIdentity=identity(manifestRaw);
  const binding={run:71000001,attempt:1,head:"a".repeat(40)};
  const officialRun={id:binding.run,run_attempt:1,head_sha:binding.head,path:profile.workflow,
    status:"queued",conclusion:null};
  function job(phase,index,retry=false) {
    const names=phase==="prepare"?profile.prepareStepNames:profile.partStepNames;
    const uploads=phase==="prepare"?profile.prepareUploadNames:profile.partUploadNames;
    return {id:phase==="prepare"?81000001:81000100+index,run_id:binding.run,run_attempt:1,
      head_sha:binding.head,status:"completed",conclusion:"success",
      name:phase==="prepare"?profile.prepareJob:"synthetic actual matrix name ["+index+"]",
      steps:names.map((name,i)=>({name,number:2*i+1,status:"completed",
        conclusion:name===uploads[0]?(retry?"failure":"success"):name===uploads[1]?(retry?"success":"skipped"):"success"}))};
  }
  function artifact(phase,index,retry=false) {
    const prefix=phase==="prepare"?profile.artifactPreparePrefix:profile.artifactPartPrefix;
    return {id:phase==="prepare"?91000001:91000100+index,name:prefix+"-"+binding.run+"-1"
      +(phase==="part"?"-"+index:"")+(retry?"-retry":""),expired:false,
      size_in_bytes:12345,digest:"sha256:"+"b".repeat(64),
      workflow_run:{id:binding.run,head_sha:binding.head}};
  }
  const sourcePin={status:profile.pinStatus,complete_fixed_inputs:Object.fromEntries(
    Object.entries(profile.completeInputPins).map(([path,pin],i)=>[path,{identity:pin,physical:{
      st_dev:"1",st_ino:String(100+i),st_mode:"33060",st_size:String(pin.bytes),
      st_mtime_ns:"1",st_ctime_ns:"1",st_nlink:"1"}}])),
    workflow:profile.completeProductionPins[profile.workflow],
    workflow_ledger:profile.completeProductionPins[root+"workflow-edits.json"],
    complete_workflow_forward_and_two_inverses:true,Python_source_compilation_only:true,
    new_native_or_Torch_execution:false,original_failure_remains:"failure",public_qualification:"HOLD"};
  const sourceCheck={status:profile.sourceCheckStatus,source:profile.expectedSourceProof,
    new_native_or_Torch_execution:false,original_failure_remains:"failure",public_qualification:"HOLD"};
  function log(values) {
    return values.map((value,index)=>(index===0||index===4?"\uFEFF":"")
      +"2027-01-01T00:00:00.0000000Z "+JSON.stringify(value)).join("\n")+"\n";
  }
  function prepareValues(retry=false) {
    const rows=[copy(sourcePin),copy(sourceCheck)];
    for(const name of c.critical_export_files) {
      const member=c.prefix+name;
      rows.push(...chunkRows(data.get("complete-members/"+member),member,profile.criticalRole).map(r=>r.value));
    }
    rows.push(...chunkRows(utf8.encode(manifestRaw),"payload-plan.json",profile.manifestRole).map(r=>r.value));
    rows.push({status:profile.preparationStatus,original_run:c.run_id,original_failure_remains:"failure",
      whole_ZIP:c.zip,whole_TAR:c.tar,complete_members:c.members,
      packet:{plan:manifestIdentity,whole_payload:plan.whole_payload,files:files.length,parts:parts.length},
      new_native_or_compiler_execution:false,qualification_promoted:false,public_qualification:"HOLD"});
    const a=artifact("prepare",undefined,retry);
    rows.push({status:profile.preparationUploadStatus,artifact_id:a.id,artifact_name:a.name,
      bytes:a.size_in_bytes,sha256:a.digest.slice(7),recovery_step_outcome:"success",
      original_failure_remains:"failure",native_qualification_claimed:false});
    return rows;
  }
  function preparation(retry=false) {
    return {profile:profile.name,contractRaw,run:copy(officialRun),job:job("prepare",undefined,retry),
      artifact:artifact("prepare",undefined,retry),binding:{...binding,job:81000001},log:log(prepareValues(retry))};
  }
  const prep=preparation(),prepared=transport.receivePreparation(prep);
  need(prepared.manifest.raw===manifestRaw&&prepared.manifest.census.files===files.length
    &&prepared.critical_files.length===5&&prepared.proof.actual_payload_bytes_received===false,
    "full synthetic preparation retains exact flat plan and all five critical streams without whole-payload claim");
  positive.push({name:"exact-primary-preparation-with-queued-aggregate-and-two-carrier-BOMs",
    manifest:manifestIdentity,whole:plan.whole_payload,files:files.length,parts:parts.length,
    critical_files:prepared.critical_files.map(row=>({path:row.path,identity:row.proof.complete_identity}))});
  const retry=transport.receivePreparation(preparation(true));
  need(retry.proof.artifact.successful_upload==="retry","actual retry branch is retained");
  positive.push({name:"exact-retry-preparation-branch",artifact:retry.proof.artifact});
  function partInput(index,retry=false) {
    const p=parts[index],a=artifact("part",index,retry),j=job("part",index,retry);
    const rows=[copy(sourcePin),copy(sourceCheck)];
    rows.push(...chunkRows(bytes.subarray(p.offset,p.offset+p.bytes),plan.payload_member,profile.partRole,{
      part_index:index,part_offset:p.offset,whole_payload:plan.whole_payload,plan_identity:manifestIdentity,
      preparation_run:binding.run,preparation_attempt:1,preparation_head:binding.head,
      preparation_artifact:91000001,original_run:c.run_id,original_job:c.job_id,original_head:c.run_head
    }).map(r=>r.value));
    rows.push({status:profile.partStatus,part:p,plan:manifestIdentity,whole_payload:plan.whole_payload,
      original_failure_remains:"failure",native_executed:false,Torch_executed:false,public_qualification:"HOLD"});
    rows.push({status:profile.partUploadStatus,artifact_id:a.id,sha256:a.digest.slice(7),
      original_failure_remains:"failure",native_qualification_claimed:false});
    return {profile:profile.name,contractRaw,run:copy(officialRun),job:j,artifact:a,
      binding:{...binding,job:j.id,jobName:j.name},index,manifestRaw,preparation:prep,log:log(rows)};
  }
  const part0=transport.receivePart(partInput(0));
  need(equal(part0.proof.part,{bytes:parts[0].bytes,sha256:parts[0].sha256})
    &&part0.proof.decoded.complete_original_chunk_fields_verified,"complete exact23-field original part");
  positive.push({name:"complete-oneMiB-original-part-with-all23fields",identity:part0.proof.part,
    decoded:part0.proof.decoded,original_log:part0.proof.log});
  const argumentsBase={profile:profile.name,contractRaw,binding,manifestRaw,preparation:prep,getPart:async i=>partInput(i)};
  const extracted=[];
  const assembled=await transport.assembleStream({...argumentsBase,extractPaths:files.map(f=>f.path),
    onFile:async row=>{const original=data.get(row.proof.path);need(row.hex===transport.toHex(original),
      "every complete original synthetic file byte delivered unchanged");extracted.push(row.proof.path);}});
  need(assembled.whole_payload_received===true&&equal(assembled.whole,plan.whole_payload)
    &&assembled.complete_files.length===files.length&&extracted.length===files.length,
    "all complete parts/files and global EOF authenticated before overall success");
  positive.push({name:"entire-flat-stream-all-files-and-parts-with-cross-part-and-empty-file",
    whole:assembled.whole,manifest:assembled.manifest,files:files.length,parts:parts.length,
    complete_original_source_bytes:Object.values(c.source_pins).reduce((n,p)=>n+p.bytes,0),
    complete_source_files:Object.keys(c.source_pins).length,whole_payload_received:true});
  const cross=await transport.readCompleteFile({...argumentsBase,path:"!cross-part.bin"});
  need(cross.hex===transport.toHex(edge)&&cross.proof.complete_covering_parts.length===2
    &&cross.proof.whole_payload_received===false,"exact complete crossing-file scope");
  const empty=await transport.readCompleteFile({...argumentsBase,path:"!empty-after-cross-part.bin"});
  need(empty.hex===""&&empty.proof.complete_covering_parts.length===0
    &&empty.proof.whole_payload_received===false,"empty file still binds original successful preparation");
  positive.push({name:"complete-file-and-nonzero-offset-empty-file",cross:cross.proof.identity,
    empty:empty.proof.identity,whole_payload_received:false});
  for(const [name,alter]of [
    ["preparation-wrong-run",x=>x.run.id++],["preparation-wrong-head",x=>x.run.head_sha="c".repeat(40)],
    ["preparation-wrong-attempt",x=>x.run.run_attempt++],["preparation-wrong-workflow",x=>x.run.path="other.yml"],
    ["preparation-unsupported-status",x=>x.run.status="waiting"],["preparation-failed-job",x=>x.job.conclusion="failure"],
    ["preparation-missing-job-id",x=>delete x.job.id],["preparation-wrong-job-name",x=>x.job.name="not-prepare"],
    ["preparation-missing-step",x=>x.job.steps.pop()],["preparation-duplicate-step-number",x=>x.job.steps[1].number=x.job.steps[0].number],
    ["preparation-wrong-step-order",x=>[x.job.steps[1],x.job.steps[2]]=[x.job.steps[2],x.job.steps[1]]],
    ["preparation-source-step-failed",x=>x.job.steps[2].conclusion="failure"],
    ["preparation-false-retry-choice",x=>x.artifact.name+="-retry"],
    ["preparation-expired-artifact",x=>x.artifact.expired=true],["preparation-wrong-artifact-run",x=>x.artifact.workflow_run.id++],
    ["preparation-wrong-artifact-head",x=>x.artifact.workflow_run.head_sha="c".repeat(40)],
    ["preparation-missing-artifact-id",x=>delete x.artifact.id],["preparation-wrong-ZIP-sha",x=>x.artifact.digest="sha256:"+"d".repeat(64)],
    ["preparation-over-original-ZIP-bound",x=>x.artifact.size_in_bytes=1024*MiB+1],
    ["preparation-wrong-contract",x=>x.contractRaw+="\n"]
  ]) { const input=copy(prep);alter(input);await refuses(name,()=>transport.receivePreparation(input)); }
  const completed=copy(prep);completed.run.status="completed";completed.run.conclusion="failure";
  const completedResult=transport.receivePreparation(completed);
  need(completedResult.proof.official.overall_run_conclusion==="failure",
    "one successful actual job does not reclassify a different failed aggregate job");
  positive.push({name:"successful-prepare-in-overall-failed-run-retains-aggregate-failure",
    overall:completedResult.proof.official.overall_run_conclusion});
  function mutatePreparation(name,alter) {
    return refuses(name,()=>{const values=prepareValues();alter(values);
      return transport.receivePreparation({...prep,log:log(values)});});
  }
  await mutatePreparation("missing-critical-member",rows=>{
    const member=c.prefix+c.critical_export_files[0];
    for(let i=rows.length-1;i>=0;i--)if(rows[i].original_member===member)rows.splice(i,1);
  });
  await mutatePreparation("duplicate-critical-chunk",rows=>rows.splice(3,0,copy(rows[2])));
  await mutatePreparation("critical-record-bad-status-not-filtered",rows=>rows[2].status="FALSE_BINARY_STATUS");
  await mutatePreparation("unexpected-binary-member",rows=>rows.push({...copy(rows[2]),original_member:"undeclared.bin"}));
  await mutatePreparation("source-input-path-omitted",rows=>delete rows[0].complete_fixed_inputs[Object.keys(profile.completeInputPins)[0]]);
  await mutatePreparation("source-input-sha-corrupted",rows=>rows[0].complete_fixed_inputs[Object.keys(profile.completeInputPins)[0]].identity.sha256="f".repeat(64));
  await mutatePreparation("source-physical-field-omitted",rows=>delete rows[0].complete_fixed_inputs[Object.keys(profile.completeInputPins)[0]].physical.st_ino);
  await mutatePreparation("source-physical-mode-is-symlink",rows=>rows[0].complete_fixed_inputs[Object.keys(profile.completeInputPins)[0]].physical.st_mode="41471");
  await mutatePreparation("source-check-original-definition-count-changed",rows=>rows[1].source.complete_original_definitions++);
  await mutatePreparation("original-failure-reclassified",rows=>rows.find(r=>r.status===profile.preparationStatus).original_failure_remains="success");
  await mutatePreparation("wrong-preparation-file-census",rows=>rows.find(r=>r.status===profile.preparationStatus).packet.files--);
  await refuses("duplicate-original-JSON-key",()=>transport.receivePreparation({...prep,
    log:prep.log.replace('"status":"'+profile.pinStatus+'"','"status":"'+profile.pinStatus+'","status":"'+profile.pinStatus+'"')}));
  await refuses("decimal-token-does-not-become-original-integer",()=>transport.receivePreparation({...prep,
    log:prep.log.replace('"complete_members":'+c.members,'"complete_members":'+c.members+'.0')}));
  const codecRows=chunkRows(bytes.subarray(0,MiB),plan.payload_member,profile.partRole,{
    part_index:0,part_offset:0,whole_payload:plan.whole_payload,plan_identity:manifestIdentity,
    preparation_run:binding.run,preparation_attempt:1,preparation_head:binding.head,
    preparation_artifact:91000001,original_run:c.run_id,original_job:c.job_id,original_head:c.run_head
  });
  for(const [name,alter]of [
    ["missing-chunk",x=>x.pop()],["duplicate-chunk",x=>x.push(copy(x[0]))],
    ["reordered-chunks",x=>[x[0],x[1]]=[x[1],x[0]]],["wrong-text-offset",x=>x[1].value.text_offset++],
    ["wrong-chunk-text-sha",x=>x[0].value.chunk_text_sha256="e".repeat(64)],
    ["missing-chunk-text-sha",x=>delete x[0].value.chunk_text_sha256],
    ["false-roundtrip",x=>x[0].value.complete_zlib_EOF_and_byte_roundtrip=false],
    ["missing-part-metadata",x=>delete x[0].value.preparation_artifact],
    ["extra-part-field",x=>x[0].value.bundle_count=1],
    ["wrong-role",x=>x[0].value.role="other"],["wrong-raw-sha",x=>x.forEach(r=>r.value.complete_identity.sha256="e".repeat(64))],
    ["wrong-compressed-sha",x=>x.forEach(r=>r.value.compressed_identity.sha256="f".repeat(64))]
  ]){const rows=copy(codecRows);alter(rows);await refuses("codec-"+name,()=>transport.decodeChunks(rows,
      plan.payload_member,profile.partRole,{bytes:parts[0].bytes,sha256:parts[0].sha256},profile));}
  function mutatePart(name,alter) {
    return refuses(name,()=>{const input=partInput(0);const values=transport.records(input.log).map(r=>r.value);
      alter(values,input);input.log=log(values);return transport.receivePart(input);});
  }
  await mutatePart("part-wrong-index-metadata",rows=>rows[2].part_index++);
  await mutatePart("part-wrong-offset-metadata",rows=>rows[2].part_offset++);
  await mutatePart("part-wrong-preparation-artifact",rows=>rows[2].preparation_artifact++);
  await mutatePart("part-wrong-preparation-head",rows=>rows[2].preparation_head="d".repeat(40));
  await mutatePart("part-wrong-original-job",rows=>rows[2].original_job++);
  await mutatePart("part-wrong-plan-sha",rows=>rows[2].plan_identity.sha256="d".repeat(64));
  await mutatePart("part-wrong-whole-payload",rows=>rows[2].whole_payload.sha256="d".repeat(64));
  await mutatePart("part-missing-official-job-id",(_,input)=>delete input.job.id);
  await mutatePart("part-missing-explicit-job-name",(_,input)=>delete input.binding.jobName);
  await mutatePart("part-explicit-name-does-not-match-official",(_,input)=>input.binding.jobName+="x");
  await mutatePart("part-failed-job",(_,input)=>input.job.conclusion="failure");
  await mutatePart("part-wrong-receiving-head",(_,input)=>input.run.head_sha="d".repeat(40));
  await mutatePart("part-wrong-artifact-id",(_,input)=>input.artifact.id++);
  await mutatePart("part-wrong-artifact-name",(_,input)=>input.artifact.name+="-retry");
  await mutatePart("part-no-original-preparation",(_,input)=>delete input.preparation);
  await mutatePart("part-wrong-manifestRaw",(_,input)=>input.manifestRaw+="\n");
  await mutatePart("part-preparation-wrong-run",(_,input)=>input.preparation={...prep,binding:{...binding,run:binding.run+1}});
  await refuses("cached-receipt-cannot-replace-original-input",()=>transport.readCompleteFile({
    ...argumentsBase,path:"!cross-part.bin",getPart:async()=>part0}));
  await refuses("whole-part-provider-missing-interval",()=>transport.assembleStream({
    ...argumentsBase,getPart:async i=>i===1?null:partInput(i)}));
  await refuses("whole-join-duplicate-actual-job",()=>transport.assembleStream({...argumentsBase,getPart:async i=>{
    const input=partInput(i);input.job.id=81000100;input.binding.job=81000100;return input;
  }}));
  await refuses("whole-join-duplicate-actual-artifact",()=>transport.assembleStream({...argumentsBase,getPart:async i=>{
    const input=partInput(i);input.artifact.id=91000100;
    const values=transport.records(input.log).map(r=>r.value);
    values.at(-1).artifact_id=91000100;input.log=log(values);return input;
  }}));
  await refuses("empty-file-wrong-preparation-run",()=>transport.readCompleteFile({...argumentsBase,
    path:"!empty-after-cross-part.bin",preparation:{...prep,binding:{...binding,run:binding.run+1}}}));
  for(const [name,alter]of [
    ["missing-required-file",x=>x.files=x.files.filter(f=>f.path!=="source-proof.json")],
    ["duplicate-file-path",x=>x.files[1].path=x.files[0].path],
    ["unsorted-relative-text-files",x=>[x.files[0],x.files[1]]=[x.files[1],x.files[0]]],
    ["file-gap",x=>x.files[1].offset++],["file-overlap",x=>x.files[1].offset--],
    ["root-payload-plan-collision",x=>x.files[0].path="payload-plan.json"],
    ["root-payload-member-collision",x=>x.files[0].path=plan.payload_member],
    ["absolute-path",x=>x.files[0].path="/outside"],["parent-traversal",x=>x.files[0].path="../outside"],
    ["missing-part",x=>x.parts.pop()],["duplicate-part-index",x=>x.parts[1].index=0],
    ["part-gap",x=>x.parts[1].offset++],["empty-nonfinal-part",x=>x.parts[0].bytes=0],
    ["extra-plan-field",x=>x.extra=true],["wrong-original-run",x=>x.original_run++],
    ["wrong-original-ZIP",x=>x.original_ZIP.sha256="0".repeat(64)],
    ["wrong-fixed-source-identity",x=>x.files.find(f=>f.path==="reader-source.py").sha256="0".repeat(64)],
    ["false-original-retention",x=>x.all_original_selected_bytes_retained=false]
  ]){const candidate=copy(plan);alter(candidate);await refuses("manifest-"+name,()=>transport.validateManifest({
      profile:profile.name,contractRaw,manifestRaw:JSON.stringify(candidate)}));}
  const profileBefore=JSON.stringify(profile);let mutationRefused=false;
  try{profile.completeInputPins[Object.keys(profile.completeInputPins)[0]].sha256="f".repeat(64);}catch{mutationRefused=true;}
  need(mutationRefused&&JSON.stringify(profile)===profileBefore,"all nested source pins are deeply frozen");
  positive.push({name:"deep-profile-and-all-source-pins-immutable",mutation_refused:true});
  return {schema:"heptatorch.explicit2492.short32-failure-host.controls.v1",
    status:"PASS_COMPLETE_HOSTED_TRANSPORT_FINITE_CONTROLS_ONLY",
    synthetic_metadata_and_payload:true,complete_original_source_files:Object.keys(c.source_pins).length,
    complete_original_source_bytes:Object.values(c.source_pins).reduce((n,p)=>n+p.bytes,0),
    synthetic_payload:plan.whole_payload,synthetic_files:files.length,synthetic_parts:parts.length,
    positive,rejected,positive_count:positive.length,rejected_count:rejected.length,
    original_actual_archive_received:false,actual_receiving_job_observed:false,
    original_failure_reclassified:false,Python_executed:false,native_or_Torch_executed:false,
    application_qualified:false,public_qualification:"HOLD"};
}
