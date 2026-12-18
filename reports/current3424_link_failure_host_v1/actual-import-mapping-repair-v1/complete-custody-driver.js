async function receiveAndPreserveCompleteCurrent3424ELF(input,io,identity){
 function need(ok,message){if(!ok)throw Error("actual strict152 custody: "+message);}
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(same(identity(input.complete_host_receiver),{bytes:66457,sha256:"8ca27ecbf9b49576652de88a1853aa9173c2000161e1ee98864b4b44c9c9f53e"}),"unchanged complete actual receiver");
 const host=new Function("return ("+input.complete_host_receiver+")")()(identity);
 const admitted=host.admitSources(input.complete_sources);
 const received=host.receive(admitted,{expected_head:"ad357cec2b4a175bd3b5c17a06862f30879b32a1",complete_official:input.complete_original_receiving_official,complete_job_log:input.complete_original_receiving_log});
 const codec=new Function(JSON.parse(input.complete_sources["tools/whole_payload_host_v2/dependencies.json"]).codec.source)();
 const utf8=new Function("return ("+input.complete_sources["tools/complete_original_job_logs_host_v1/utf8.js"]+")")()();
 async function blob(name,raw){
  const pin=identity(raw),sha=await io.writeBlob(raw),back=await io.readBlob(sha);
  need(back===raw&&same(identity(back),pin),"whole remote text "+name);
  return{name,blob:sha,...pin,whole_remote_readback_equal:true};
 }
 async function textFile(name,text){
  const bytes=utf8.encode(text),pin=identity(bytes),parts=[];let start=0;
  if(!bytes.length){const row=await blob(name+".part-000","");parts.push({...row,ordinal:0,byte_start:0,byte_end:0});}
  while(start<bytes.length){
   let end=Math.min(start+1000000,bytes.length);if(end<bytes.length)while(end>start&&(bytes[end]&192)===128)end--;
   need(end>start,"whole UTF8 boundary");const part=utf8.decode(bytes.subarray(start,end));
   const row=await blob(name+".part-"+String(parts.length).padStart(3,"0"),part);
   parts.push({...row,ordinal:parts.length,byte_start:start,byte_end:end});start=end;
  }
  return{complete_identity:pin,complete_parts:parts,part_join:"concatenate exact UTF8 bytes in ordinal order with no separator",whole_remote_bytes_equal:true};
 }
 function base64(bytes){
  const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",out=[];
  for(let start=0;start<bytes.length;start+=49152){
   const end=Math.min(start+49152,bytes.length);let part="";
   for(let i=start;i<end;i+=3){const a=bytes[i],b=i+1<end?bytes[i+1]:0,c=i+2<end?bytes[i+2]:0,n=(a<<16)|(b<<8)|c;part+=alphabet[(n>>>18)&63]+alphabet[(n>>>12)&63]+(i+1<end?alphabet[(n>>>6)&63]:"=")+(i+2<end?alphabet[n&63]:"=");}
   out.push(part);
  }
  return out.join("");
 }
 const reportRaw=JSON.stringify(received.report,null,2)+"\n";
 const report=await textFile("complete-actual-strict152-receipt.json",reportRaw);
 if(io.progress)io.progress({stage:"complete-strict152-receipt-frozen",report,received_streams:Object.keys(received.complete_received_bytes).length});
 const entries=Object.entries(received.complete_received_bytes),rows=[];let total=0;
 need(entries.length===152,"all actual original streams");
 for(let ordinal=0;ordinal<entries.length;ordinal++){
  const[member,bytes]=entries[ordinal],rawPin=identity(bytes);let text,encoding;
  if(Object.prototype.hasOwnProperty.call(received.complete_received_JSON_texts,member)){text=received.complete_received_JSON_texts[member];encoding="utf-8";need(same(identity(text),rawPin),"complete JSON bytes "+member);}
  else{text=base64(bytes);encoding="base64";need(same(identity(codec.decodeBase64(text)),rawPin),"complete binary encoding roundtrip "+member);}
  const stored=await textFile(member, text);
  rows.push({ordinal,member,original_identity:rawPin,stored_text_encoding:encoding,stored_text:stored});
  total+=bytes.length;
  if(io.progress)io.progress({stage:"actual-original-stream-frozen",ordinal,member,identity:rawPin,stored_text:stored,total_original_bytes:total});
  delete received.complete_received_bytes[member];delete received.complete_received_JSON_texts[member];entries[ordinal]=[member,null];
 }
 need(total===received.report.complete_received_bytes,"entire strict receipt byte population preserved");
 const custody={schema:"heptatorch.current3424.actual-strict152-remote-custody.v1",status:"PASS_ALL_ACTUAL_STRICT152_OUTPUTS_COMPLETE_REMOTE_READBACK",complete_actual_host_receipt:report,complete_actual_host_receiver:identity(input.complete_host_receiver),complete_source_input_identities:Object.fromEntries(Object.entries(input.complete_sources).map(([k,v])=>[k,identity(v)])),complete_original_receiving_official_identities:Object.fromEntries(Object.entries(input.complete_original_receiving_official).map(([k,v])=>[k,identity(v)])),complete_original_receiving_log:identity(input.complete_original_receiving_log),recovery_custody:input.recovery_custody,complete_streams:rows,stored_stream_count:rows.length,complete_original_bytes:total,storage_ordinal_is_decoded_map_order_not_original_transport_order:true,complete_original_transport_order_verified_by_unchanged_strict_receiver:true,whole_original_ZIP_received_by_host:false,whole_original_TAR_received_by_host:false,all_2628_raw_payloads_received_by_host:false,first_native_linker_refusal_proven:false,original_failure_preserved:true,compiler_reexecuted:false,linker_reexecuted:false,native_reexecuted:false,Torch_reexecuted:false,qualification:"HOLD"};
 const custodyRaw=JSON.stringify(custody,null,2)+"\n",custodyLocator=await blob("complete-remote-custody.json",custodyRaw);
 return{custody,complete_custody: custodyLocator,complete_actual_host_report:received.report};
}
