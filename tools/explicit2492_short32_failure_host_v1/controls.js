async function runShort32FailureHostControls(transport, identity, codec, parseJSON, utf8,
  contractRaw, originalSources, currentSources, actualInputRaw, counterexampleRaw) {
  "use strict";
  const MiB=1048576,profile=transport.profiles.short32FailureV1,c=parseJSON(contractRaw).value;
  const positive=[],rejected=[],need=(v,m)=>{if(!v)throw Error(m);};
  const copy=v=>JSON.parse(JSON.stringify(v));
  function equal(a,b) {
    if(a===b)return true;
    if(a===null||b===null||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;
    const aa=Object.keys(a).sort(),bb=Object.keys(b).sort();
    return aa.length===bb.length&&aa.every((k,i)=>k===bb[i]&&equal(a[k],b[k]));
  }
  async function refuses(name,action,expectedMessage) {
    try {await action();}catch(e) {
      const message=String(e.message);
      need(!expectedMessage||message===expectedMessage,"the intended specific refusal: "+name);
      rejected.push({name,rejected:true,message});return;
    }
    throw Error("accepted invalid actual-profile control: "+name);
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

  for(const [member,pin]of Object.entries(c.source_pins))
    need(typeof originalSources[member]==="string"&&equal(identity(originalSources[member]),pin),
      "whole fixed original source supplied to actual-profile controls");
  for(const [path,pin]of Object.entries(c.receiver_inputs))
    need(typeof currentSources[path]==="string"&&equal(identity(currentSources[path]),pin),
      "whole fixed current source supplied to actual-profile controls");
  const capsule=parseJSON(actualInputRaw).value,independent=parseJSON(counterexampleRaw).value;
  const input=capsule.complete_actual_preparation_input;
  need(input.profile===profile.name&&input.contractRaw===contractRaw
    &&input.binding.run===50185816846&&input.binding.job===154770154369,
    "entire fixed actual original preparation input");
  const prepared=transport.receivePreparation(input);
  need(equal(identity(prepared.archive_receipt.raw),profile.archiveReceiptIdentity)
    &&prepared.manifest.census.files===92&&prepared.manifest.census.parts===112
    &&prepared.critical_files.length===5&&prepared.proof.actual_payload_bytes_received===false,
    "exact fixed original receipt and complete actual preparation scope");
  positive.push({name:"entire-fixed-actual-preparation-via-production-profile",
    log:identity(input.log),archive_receipt:identity(prepared.archive_receipt.raw),
    manifest:prepared.manifest.identity,files:92,parts:112,
    critical_files:prepared.critical_files.map(r=>({path:r.path,identity:r.proof.complete_identity})),
    whole_payload_received:false});
  positive.push({name:"complete-original-and-current-source-fixture-identities",
    original_files:Object.keys(c.source_pins).length,
    original_bytes:Object.values(c.source_pins).reduce((n,x)=>n+x.bytes,0),
    current_files:Object.keys(c.receiver_inputs).length});
  const fixedMessage="immutable actual original archive receipt identity in the complete payload plan";
  need(independent.not_an_observed_original_job_result===true
    &&independent.payload_bytes_not_received_or_recomputed===true,
    "independent rebinding counterexample remains synthetic and partial");
  await refuses("independent-peer-same-length-key-reorder-rebound-to-plan",
    ()=>transport.receivePreparation(independent.complete_mutated_input),fixedMessage);
  for(const [name,alter]of [
    ["wrong-run",x=>x.run.id++],["wrong-head",x=>x.run.head_sha="c".repeat(40)],
    ["wrong-attempt",x=>x.run.run_attempt++],["wrong-workflow",x=>x.run.path="other.yml"],
    ["unsupported-run-status",x=>x.run.status="waiting"],["failed-job",x=>x.job.conclusion="failure"],
    ["missing-job-id",x=>delete x.job.id],["wrong-job-name",x=>x.job.name="not-prepare"],
    ["missing-step",x=>x.job.steps.pop()],["duplicate-step-number",x=>x.job.steps[1].number=x.job.steps[0].number],
    ["wrong-step-order",x=>[x.job.steps[1],x.job.steps[2]]=[x.job.steps[2],x.job.steps[1]]],
    ["source-step-failed",x=>x.job.steps[2].conclusion="failure"],
    ["false-retry-choice",x=>x.artifact.name+="-retry"],
    ["expired-artifact",x=>x.artifact.expired=true],["wrong-artifact-run",x=>x.artifact.workflow_run.id++],
    ["wrong-artifact-head",x=>x.artifact.workflow_run.head_sha="c".repeat(40)],
    ["missing-artifact-id",x=>delete x.artifact.id],["wrong-ZIP-sha",x=>x.artifact.digest="sha256:"+"d".repeat(64)],
    ["over-original-ZIP-bound",x=>x.artifact.size_in_bytes=1024*MiB+1],
    ["wrong-contract",x=>x.contractRaw+="\n"]
  ]){const changed=copy(input);alter(changed);await refuses("actual-preparation-"+name,()=>transport.receivePreparation(changed));}
  const originalRows=transport.records(input.log),originalLines=input.log.split("\n");
  function withValues(values) {
    const locations=new Map(originalRows.map((r,i)=>[r.line-1,i])),lines=[];
    for(let i=0;i<originalLines.length;i++) {
      const index=locations.get(i);
      if(index===undefined){lines.push(originalLines[i]);continue;}
      const prefix=originalLines[i].slice(0,originalLines[i].indexOf("{"));
      if(index<values.length)lines.push(prefix+JSON.stringify(values[index]));
      if(index===originalRows.length-1)
        for(let j=originalRows.length;j<values.length;j++)lines.push(prefix+JSON.stringify(values[j]));
    }
    return {...copy(input),log:lines.join("\n")};
  }
  function values(){return originalRows.map(r=>copy(r.value));}
  async function mutate(name,alter) {
    const rows=values();alter(rows);
    await refuses(name,()=>transport.receivePreparation(withValues(rows)));
  }
  const receiptIndex=rows=>rows.findIndex(r=>r.original_member===profile.archiveReceiptMember);
  const criticalIndex=rows=>rows.findIndex(r=>r.original_member===c.prefix+c.critical_export_files[0]);
  await mutate("archive-receipt-stream-missing",rows=>rows.splice(receiptIndex(rows),1));
  await mutate("archive-receipt-duplicate-chunk",rows=>rows.splice(receiptIndex(rows),0,copy(rows[receiptIndex(rows)])));
  await mutate("archive-receipt-wrong-role",rows=>rows[receiptIndex(rows)].role="other");
  await mutate("archive-receipt-bad-status-not-filtered",rows=>rows[receiptIndex(rows)].status="FALSE_BINARY");
  await mutate("archive-receipt-before-source-check",rows=>rows.splice(1,0,rows.splice(receiptIndex(rows),1)[0]));
  await mutate("archive-receipt-after-first-critical",rows=>{
    const row=rows.splice(receiptIndex(rows),1)[0];rows.splice(criticalIndex(rows)+1,0,row);
  });
  await mutate("archive-receipt-after-plan",rows=>{
    const row=rows.splice(receiptIndex(rows),1)[0];rows.splice(rows.findIndex(r=>r.status===profile.preparationStatus),0,row);
  });
  await mutate("missing-critical-member",rows=>rows.splice(criticalIndex(rows),1));
  await mutate("duplicate-critical-chunk",rows=>rows.splice(criticalIndex(rows),0,copy(rows[criticalIndex(rows)])));
  await mutate("critical-record-bad-status-not-filtered",rows=>rows[criticalIndex(rows)].status="FALSE_BINARY");
  await mutate("unexpected-binary-member",rows=>rows.push({...copy(rows[receiptIndex(rows)]),original_member:"undeclared.bin"}));
  await mutate("source-input-path-omitted",rows=>delete rows[0].complete_fixed_inputs[Object.keys(profile.completeInputPins)[0]]);
  await mutate("source-input-sha-corrupted",rows=>rows[0].complete_fixed_inputs[Object.keys(profile.completeInputPins)[0]].identity.sha256="f".repeat(64));
  await mutate("source-physical-field-omitted",rows=>delete rows[0].complete_fixed_inputs[Object.keys(profile.completeInputPins)[0]].physical.st_ino);
  await mutate("source-physical-mode-is-symlink",rows=>rows[0].complete_fixed_inputs[Object.keys(profile.completeInputPins)[0]].physical.st_mode="41471");
  await mutate("source-check-original-definition-count-changed",rows=>rows[1].source.complete_original_definitions++);
  await mutate("original-failure-reclassified",rows=>rows.find(r=>r.status===profile.preparationStatus).original_failure_remains="success");
  await mutate("wrong-preparation-file-census",rows=>rows.find(r=>r.status===profile.preparationStatus).packet.files--);
  function replaceMember(rows,member,raw,role) {
    const indexes=rows.flatMap((r,i)=>r.original_member===member?[i]:[]);need(indexes.length>0,"one original member");
    const at=indexes[0];for(const i of indexes.slice().reverse())rows.splice(i,1);
    rows.splice(at,0,...chunkRows(utf8.encode(raw),member,role).map(r=>r.value));
  }
  function reboundReceipt(raw) {
    const plan=copy(prepared.manifest.value),receipt=plan.files.find(r=>r.path===profile.archiveReceiptMember);
    Object.assign(receipt,identity(raw));let offset=0;
    for(const f of plan.files){f.offset=offset;offset+=f.bytes;}
    plan.whole_payload.bytes=offset;
    need(Math.ceil(offset/MiB)===plan.parts.length,"negative metadata remains within the original part population");
    for(const part of plan.parts)part.bytes=Math.min(MiB,offset-part.offset);
    const planRaw=JSON.stringify(plan,null,2)+"\n",rows=values();
    replaceMember(rows,profile.archiveReceiptMember,raw,profile.archiveReceiptRole);
    replaceMember(rows,"payload-plan.json",planRaw,profile.manifestRole);
    rows.find(r=>r.status===profile.preparationStatus).packet={
      plan:identity(planRaw),whole_payload:plan.whole_payload,files:plan.files.length,parts:plan.parts.length};
    return withValues(rows);
  }
  const receipt=prepared.archive_receipt.value;
  for(const [name,alter]of [
    ["missing-original-field",v=>delete v.qualification],["extra-original-field",v=>v.unexpected=true],
    ["wrong-status",v=>v.status="PASS_OTHER_RECEIPT"],["wrong-member-count",v=>v.complete_members--],
    ["wrong-file-count",v=>v.complete_file_payload_identities--],["wrong-manifest",v=>v.manifest.sha256="d".repeat(64)],
    ["wrong-checksums",v=>v.checksums.sha256="d".repeat(64)],
    ["wrong-selected-native",v=>Object.values(v.selected_native_binaries)[0].archived.bytes++],
    ["invented-missing-native",v=>v.missing_selected_native_paths.pop()],["native-promoted",v=>v.native_executed=true],
    ["false-byte-verification",v=>v.all_declared_member_payloads_and_modes_verified=false],
    ["boolean-as-number",v=>v.files_extracted=0]
  ]){const changed=copy(receipt);alter(changed);
    await refuses("rebound-receipt-"+name,()=>transport.receivePreparation(reboundReceipt(JSON.stringify(changed,null,2)+"\n")),fixedMessage);}
  await refuses("rebound-receipt-same-value-compact-serialization",()=>transport.receivePreparation(
    reboundReceipt(JSON.stringify(receipt)+"\n")),fixedMessage);
  await refuses("rebound-receipt-extra-trailing-LF",()=>transport.receivePreparation(
    reboundReceipt(prepared.archive_receipt.raw+"\n")),fixedMessage);
  const profileBefore=JSON.stringify(profile);let mutationRefused=false;
  try{profile.archiveReceiptIdentity.sha256="f".repeat(64);}catch{mutationRefused=true;}
  need(mutationRefused&&JSON.stringify(profile)===profileBefore,"fixed receipt identity is deeply immutable");
  positive.push({name:"fixed-complete-receipt-identity-cannot-be-overridden",mutation_refused:true});
  return {schema:"heptatorch.explicit2492.short32-failure-host.actual-profile-controls.v1",
    status:"PASS_FIXED_ACTUAL_PREPARATION_CONTROLS_ONLY",
    complete_actual_input:identity(actualInputRaw),independent_counterexample:identity(counterexampleRaw),
    complete_original_source_files:Object.keys(c.source_pins).length,
    complete_original_source_bytes:Object.values(c.source_pins).reduce((n,x)=>n+x.bytes,0),
    positive,rejected,positive_count:positive.length,rejected_count:rejected.length,
    actual_complete_preparation_received:true,actual_parts_received:0,whole_payload_received:false,
    negative_inputs_are_synthetic_mutations:true,negative_whole_payload_bytes_not_received_or_recomputed:true,
    original_generic_fixture_replayed_against_strict_production_profile:false,
    original_generic_paths_not_replayed:["synthetic97-file6-part whole-stream assembly","synthetic part receiving",
      "cross-part complete-file extraction","nonzero-offset empty-file extraction","part provider duplicate/missing controls"],
    original_failure_reclassified:false,Python_executed:false,native_or_Torch_executed:false,
    application_qualified:false,public_qualification:"HOLD"};
}
