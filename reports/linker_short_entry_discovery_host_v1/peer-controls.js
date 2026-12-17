(function(){
function runShortHostPeerControls(receiverSource,kit) {
  const need=(v,m)=>{if(!v)throw Error(m);};
  const host=new Function(receiverSource+";return createShortEntryDiscoveryHost;")()(kit);
  const deps=JSON.parse(kit.dependenciesRaw);
  const {identity}=new Function(deps.identity.source)();
  const utf8=new Function("return "+kit.utf8Raw)()();
  const config=host.config;
  function zlibStored(bytes){
    const out=[0x78,0x01];let at=0;
    do{
      const n=Math.min(65535,bytes.length-at),final=at+n===bytes.length;
      out.push(final?1:0,n&255,n>>>8,(~n)&255,((~n)>>>8)&255);
      for(let i=0;i<n;i++)out.push(bytes[at+i]);
      at+=n;if(final)break;
    }while(true);
    let a=1,b=0;for(const v of bytes){a=(a+v)%65521;b=(b+a)%65521;}
    const adler=((b<<16)|a)>>>0;
    out.push(adler>>>24,(adler>>>16)&255,(adler>>>8)&255,adler&255);
    return Uint8Array.from(out);
  }
  function base64(bytes){
    const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    let out="";for(let i=0;i<bytes.length;i+=3){
      const n=(bytes[i]<<16)|((bytes[i+1]||0)<<8)|(bytes[i+2]||0);
      out+=alphabet[(n>>>18)&63]+alphabet[(n>>>12)&63]+(i+1<bytes.length?alphabet[(n>>>6)&63]:"=")+(i+2<bytes.length?alphabet[n&63]:"=");
    }return out;
  }
  const known=Object.create(null),records=[];
  for(let i=0;i<config.members.length;i++){
    const member=config.members[i];
    if(config.success_missing_members.includes(member)){
      records.push({status:"MISSING_COMPLETE_DISCOVERY_EVIDENCE",original_member:member,earlier_failure_conclusions_changed:false});continue;
    }
    const raw=utf8.encode(JSON.stringify({synthetic_transport_only:true,index:i,unicode:"帧é",padding:i===0?"abc".repeat(6000):""}));
    known[member]=raw;
    const zipped=zlibStored(raw),encoded=base64(zipped),count=Math.ceil(encoded.length/16384);
    for(let index=0;index<count;index++){
      const offset=index*16384,chunk=encoded.slice(offset,offset+16384);
      records.push({status:"COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK",original_member:member,
        role:config.role,complete_identity:identity(raw),compressed_identity:identity(zipped),
        encoding:"base64-zlib",chunk_index:index,chunk_count:count,text_offset:offset,
        chunk_text_sha256:identity(chunk).sha256,complete_zlib_EOF_and_byte_roundtrip:true,encoded:chunk});
    }
  }
  const log=rows=>"\ufeff"+rows.map(r=>"2026-12-16T00:00:00.0000000Z "+JSON.stringify(r)).join("\n")+"\n";
  const raw=log(records),observed=host.decode(raw);
  need(observed.proof.declared_members===72&&observed.proof.complete_received_members===71,"whole72/71 decoder census");
  need(observed.missing.length===1&&observed.missing[0]==="source-check/source-check-failure.json","sole expected missing source-failure member");
  let total=0;
  for(const [member,expected]of Object.entries(known)){
    const actual=observed.members[member].bytes;
    need(actual.length===expected.length&&actual.every((b,i)=>b===expected[i]),"every synthetic transport byte "+member);
    need(utf8.decode(actual)===utf8.decode(expected),"strict UTF-8 raw-byte roundtrip "+member);
    total+=actual.length;
  }
  need(total===observed.proof.complete_decoded_bytes,"complete71 decoded-byte sum");
  function refusal(name,body){let thrown=null;try{body();}catch(error){thrown=String(error.message||error);}need(thrown!==null,"required rejection "+name);return {name,rejected:true,message:thrown};}
  const controls=[];
  const last=config.members.at(-1);
  controls.push(refusal("omit-one-original-member",()=>host.decode(log(records.filter(r=>r.original_member!==last)))));
  const wrong=records.map(r=>({...r}));wrong.find(r=>r.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK").role="not-the-original-producer-role";
  controls.push(refusal("wrong-complete-producer-role",()=>host.decode(log(wrong))));
  need(raw.includes('"chunk_count":2'),"long first payload creates two16384 chunks");
  controls.push(refusal("actual-raw-decimal-count-2.0",()=>host.decode(raw.replace('"chunk_count":2','"chunk_count":2.0'))));
  controls.push(refusal("actual-raw-exponent-count-2e0",()=>host.decode(raw.replace('"chunk_count":2','"chunk_count":2e0'))));
  const r=config.receiving;
  const run={id:r.run,run_attempt:r.attempt,head_sha:r.head,path:r.workflow,workflow_id:r.workflow_id,
    head_branch:r.branch,event:r.event,repository:{full_name:config.repository},status:"completed",conclusion:"success"};
  const names=["Set up job",...config.workflow_steps,...config.checkout_post_steps,"Complete job"];
  const job={id:r.job,run_id:r.run,run_attempt:r.attempt,head_sha:r.head,name:r.job_name,
    head_branch:r.branch,status:"completed",conclusion:"success",
    steps:names.map((name,i)=>({name,number:i+1,status:"completed",conclusion:name===config.workflow_steps[12]?"skipped":"success"}))};
  const completed=host.completed(JSON.stringify(run),JSON.stringify({total_count:1,jobs:[job]}));
  need(completed.retried===false,"full synthetic successful primary-upload metadata");
  const swapped=JSON.parse(JSON.stringify(job)),post=names.indexOf(config.checkout_post_steps[0]);
  [swapped.steps[post].name,swapped.steps[post+1].name]=[swapped.steps[post+1].name,swapped.steps[post].name];
  const postControl=refusal("reversed-two-original-checkout-post-steps",()=>host.completed(JSON.stringify(run),JSON.stringify({total_count:1,jobs:[swapped]})));
  return {schema:"heptatorch.short-entry-discovery-host.peer-finite-controls.v1",
    status:"PASS_SYNTHETIC_TRANSPORT_CENSUS_AND_NEW_METADATA_CONTROLS",
    receiver:identity(receiverSource),kit:Object.fromEntries(Object.entries(kit).map(([k,v])=>[k,identity(v)])),
    complete_synthetic_log:identity(utf8.encode(raw)),transport:observed.proof,
    complete_member_identities:Object.fromEntries(Object.entries(known).map(([k,v])=>[k,identity(v)])),
    exact_all71_whole_bytes_equal:true,strict_UTF8_transport_roundtrip:true,
    malformed_decoder_controls:controls,metadata:{complete_step_count:names.length,checkout_posts:config.checkout_post_steps,post_order_control:postControl},
    scope:{synthetic:true,shared_codec_exhaustive_tests_repeated:false,actual_log_received:false,
      full_receive_executed:false,actual_ELF_received:false,native_or_Torch_executed:false,qualification_promoted:false}};
}
function runElapsedSourceTypeControl(receiverSource, kit) {
  const need=(v,m)=>{if(!v)throw Error(m);};
  const parse=new Function(kit.strictJsonRaw)();
  const begin=receiverSource.indexOf("  function finiteNonnegative(value) {");
  const end=receiverSource.indexOf("  function metadata(",begin);
  need(begin>=0&&end>begin,"complete exact receiver field predicate");
  const body=receiverSource.slice(begin,end);
  const predicate=new Function(body+";return finiteNonnegative;")();
  const decimal=parse("1.25").value;
  const object=parse('{"exact_decimal":"1.25"}').value;
  need(Object.getPrototypeOf(decimal)===Object.prototype&&Object.getPrototypeOf(object)===null,
    "actual fixed parser distinguishes generated numeric marker from original JSON object");
  need(predicate(decimal)===true&&predicate(object)===false,
    "real elapsed decimal accepted and original object refused");
  return {schema:"heptatorch.short-entry-discovery-host.peer-elapsed-source-type.v1",
    status:"PASS_NUMERIC_MARKER_ORIGIN_AND_ORIGINAL_OBJECT_REFUSAL",
    complete_predicate:body,
    real_decimal:{raw:"1.25",generated_plain_object_marker:true,accepted:true},
    original_object:{raw:'{"exact_decimal":"1.25"}',original_null_prototype:true,accepted:false},
    original_producer_requirement:'type(row["elapsed_seconds"]) in (int,float) and math.isfinite(row["elapsed_seconds"]) and row["elapsed_seconds"]>=0',
    scope:"Complete raw JSON parser and complete source predicate; no whole receive, actual log or native execution."};
}
return Object.freeze({runTransportAndMetadata:runShortHostPeerControls,runElapsedSourceTypeControl});
})()
