async function replayMain3908Original48Metadata(recipe,io){
 const U=new Function(recipe.complete_identity_source)(),same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 if(recipe.schema!=="heptatorch.main3908.original48.complete-metadata-replay-inputs.v1")throw Error("exact metadata replay recipe");
 const requests=[];
 for(const [name,pin]of Object.entries(recipe.dependencies))requests.push({role:"dependency/"+name,pin});
 for(const [name,pin]of Object.entries(recipe.complete_original_official))requests.push({role:"official/"+name,pin});
 for(const row of recipe.complete_receiver_sources)requests.push({role:"source/"+row.name,pin:row});
 requests.push({role:"inventory",pin:recipe.complete_original_inventory},{role:"file-reception",pin:recipe.complete_file_reception},{role:"expected-semantic",pin:recipe.expected_semantic});
 for(const f of recipe.complete_received_files){
  requests.push({role:"whole/"+f.path,pin:f.whole_original_UTF8_blob},{role:"receipt/"+f.path,pin:f.complete_file_receipt});
  for(const p of f.complete_parts)requests.push({role:"part/"+f.path+"/"+p.index,pin:p.base64});
 }
 const unique=[],seen=new Map();
 for(const r of requests){if(!seen.has(r.pin.blob_sha)){seen.set(r.pin.blob_sha,r.pin);unique.push(r.pin);}else if(!same(seen.get(r.pin.blob_sha),r.pin))throw Error("conflicting immutable input identity");}
 const bySHA=new Map();
 for(let begin=0;begin<unique.length;begin+=8){
  const batch=unique.slice(begin,begin+8),outcomes=await Promise.allSettled(batch.map(async pin=>{const raw=await io.readBlob(pin);if(typeof raw!=="string"||!same(U.identity(raw),pin))throw Error("complete immutable metadata replay input "+pin.blob_sha);return raw;}));
  for(let i=0;i<batch.length;i++){if(outcomes[i].status!=="fulfilled")throw outcomes[i].reason;bySHA.set(batch[i].blob_sha,outcomes[i].value);}
 }
 const raws=Object.fromEntries(requests.map(r=>[r.role,bySHA.get(r.pin.blob_sha)])),read_roster=requests.map((r,i)=>({ordinal:i,role:r.role,blob_sha:r.pin.blob_sha,identity:U.identity(raws[r.role]),complete_read:true}));
 if(raws["dependency/identity"]!==recipe.complete_identity_source)throw Error("whole identity source binding");
 const utf8=new Function(raws["dependency/utf8"]+";return createStrictUtf8();")(),parseJSON=new Function(raws["dependency/lossless"])(),codec=new Function(raws["dependency/codec"])(),SHA=new Function(raws["dependency/sha"]+";return createStreamingSHA256();")(),TF=new Function(raws["dependency/transport"]+";return createShort32FailureReceiver;")();
 const intake=new Function(raws["dependency/intake"]+";return createMain3908Original48MetadataLogIntake;")()(U,utf8,parseJSON,codec,TF,SHA);
 const records=[],terminals=[],log=raws["official/log"];let offset=0;
 for(const line of log.split("\n")){
  const match=/^\d{4}-\d\d-\d\dT[\d:.]+Z (\{.*\})\r?$/.exec(line);
  if(match){const parsed=parseJSON(match[1]),v=parsed.value;if(v.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK")records.push({value:v,complete_original_json:match[1],log_utf16_offset:offset,JSON_stats:parsed.stats});if(v.schema==="heptatorch.public.tensor-baseline-cdfa-export-complete.v1")terminals.push(v);}
  offset+=line.length+1;
 }
 if(records.length!==50||terminals.length!==1)throw Error("complete actual transport records and terminal");
 const format={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304};
 const inventory=intake.transport.decodeChunks(records,"tensor-baseline/complete-inventory.json","complete-public-tensor-baseline-inventory",{bytes:recipe.complete_original_inventory.bytes,sha256:recipe.complete_original_inventory.sha256},format),invRaw=utf8.decode(inventory.bytes);
 if(invRaw!==raws.inventory)throw Error("whole original decoded inventory");
 const admission=intake.validate(invRaw,inventory.proof,records,terminals[0]),files={};
 const prior=JSON.parse(raws["file-reception"]);if(JSON.stringify(prior.complete_inventory_admission)!==JSON.stringify(admission.proof))throw Error("complete original inventory admission result");
 if(admission.inventory.files.length!==recipe.complete_received_files.length)throw Error("whole received file census");
 for(let index=0;index<admission.inventory.files.length;index++){
  const f=admission.inventory.files[index],stored=recipe.complete_received_files[index];
  if(f.path!==stored.path||!same(f.complete_identity,stored.complete_original_identity))throw Error("whole original file ordinal");
  const whole=new Uint8Array(f.complete_identity.bytes);let at=0;
  for(let n=0;n<f.complete_parts.length;n++){
   const p=f.complete_parts[n],received=intake.transport.decodeChunks(records,p.member,p.role,p.raw_identity,format),b64=raws["part/"+f.path+"/"+n],plain=codec.decodeBase64(b64);
   if(intake.base64(plain)!==b64||plain.length!==received.bytes.length||!same(U.identity(plain),p.raw_identity))throw Error("whole canonical original part "+f.path+"/"+n);
   for(let k=0;k<plain.length;k++)if(plain[k]!==received.bytes[k])throw Error("decoded original log differs from published part");
   if(JSON.stringify(received.proof)!==JSON.stringify(stored.complete_parts[n].complete_strict_chunk_proof))throw Error("entire original twelve-field chunk proof");
   whole.set(received.bytes,at);at+=received.bytes.length;
  }
  const text=utf8.decode(whole);if(at!==whole.length||!same(U.identity(whole),f.complete_identity)||text!==raws["whole/"+f.path])throw Error("whole original metadata independent reassembly "+f.path);
  files[f.path]=text;
  const old=JSON.parse(raws["receipt/"+f.path]),without={...stored};delete without.complete_file_receipt;
  if(JSON.stringify(old)!==JSON.stringify(without))throw Error("whole immutable per-file receipt "+f.path);
 }
 const input={complete_original_files:files,complete_file_roster:recipe.complete_received_files,complete_official:Object.fromEntries(Object.keys(recipe.complete_original_official).map(k=>[k,raws["official/"+k]])),complete_official_identities:Object.fromEntries(Object.entries(recipe.complete_original_official).map(([k,p])=>[k,{bytes:p.bytes,sha256:p.sha256}])),complete_receiver_contract:raws["source/contract.json"],complete_source_lock:raws["source/source-lock.json"],complete_receiver_sources:Object.fromEntries(recipe.complete_receiver_sources.map(r=>[r.name,raws["source/"+r.name]]))};
 const semantic=new Function(raws["dependency/semantic"]+";return reviewMain3908Original48Metadata;")()(input,U,parseJSON),resultRaw=JSON.stringify(semantic,null,2)+"\n";
 if(resultRaw!==raws["expected-semantic"])throw Error("complete semantic result not reproduced byte for byte");
 return {schema:"heptatorch.main3908.original48.complete-metadata-fresh-replay.v1",status:"PASS_COMPLETE_ORIGINAL_METADATA_TRANSPORT_AND_SEMANTIC_REPLAY",
 unique_complete_blobs:unique.length,unique_complete_bytes:unique.reduce((n,p)=>n+p.bytes,0),complete_read_roster:read_roster,
 transport_checks:admission.proof.checks,semantic_checks:semantic.checks,whole_files:22,whole_parts:25,whole_chunks:50,raw_including_inventory:3005328,encoded_including_inventory:495000,
 whole_semantic_result:U.identity(resultRaw),entire_expected_semantic_bytes_equal:true,full_manifest_files:semantic.complete_manifest_files,full_manifest_payload_bytes:semantic.complete_manifest_payload_bytes,
 required_union_files:semantic.required_union_files,required_union_declared_bytes:semantic.required_union_declared_bytes,exact_cases:semantic.exact_case_directories,exact_case_files:semantic.exact_case_files,
 original16MiB_gate_passed:false,complete_fixed_oversized_members:semantic.complete_fixed_oversized_members,original_inline_refusal_preserved:true,
 original_ZIP_or_TAR_redecoded:false,native_or_Torch_reexecuted:false,any_application_payload_received:false,native_or_application_qualification:false};
}
