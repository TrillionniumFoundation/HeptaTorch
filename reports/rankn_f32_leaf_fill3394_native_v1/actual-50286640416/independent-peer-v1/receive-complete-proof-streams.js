function independentlyReceiveActual3394(input, identity, codec, parseLossless) {
 const need=(ok,label)=>{if(!ok)throw Error(label);}, equal=(a,b)=>canonical(a)===canonical(b);
 function canonical(v){if(Array.isArray(v))return "["+v.map(canonical).join(",")+"]";if(v&&typeof v==="object")return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";return JSON.stringify(v);}
 function parsed(raw){const r=parseLossless(raw);need(r.stats.exact_unsafe_integer_tokens===0&&r.stats.exact_nonfinite_number_tokens===0,"lossless metadata numbers");return r.value;}
 const logPin={bytes:2203863,sha256:"397007509c1bd5aafad21626ec609fad837e0beb638706355df1fec39d9a848f"};
 need(equal(identity(input.log),logPin),"complete immutable official log");
 const sourceNames=["result.json","literal-composition.json","original-source-gates.json","complete-input-identities.json","original65/manifest.json","packed62/manifest.json","packed62/partition.json","independent-source-check/build.json"];
 for(const phase of ["compose","original65","packed62","independent-source-check"])for(const name of ["process.json","stdout.bin","stderr.bin"])sourceNames.push("process-"+phase+"/"+name);
 const nativeNames=["run.json","admission/result.json","cold/result.json","custody/result.json"];
 for(const phase of ["source","toolchain","linker32","linker16","cold","custody"])for(const name of ["runner.json","runner.stdout","runner.stderr"])nativeNames.push("processes/"+phase+"/"+name);
 for(const phase of ["toolchain","linker32","linker16"])nativeNames.push(phase+"/build.json");
 for(const side of ["a","b"])for(const name of ["build.json","complete-native-argument-derivation.json"])nativeNames.push("cold/"+side+"/native/"+name);
 for(const side of ["a","b"])nativeNames.push("cold/"+side+"/source/partition.json");
 nativeNames.push(...sourceNames.map(x=>"admission/complete-source/"+x));
 need(sourceNames.length===20&&nativeNames.length===51,"original successful producer populations");
 const fields=["chunk_count","chunk_index","chunk_text_sha256","complete_identity","complete_zlib_EOF_and_byte_roundtrip","compressed_identity","encoded","encoding","original_member","role","status","text_offset"];
 const binaryKeys=fields.filter(x=>x!=="status");
 function records(raw,timestamps){
  const out=[],lines=raw.split("\n");
  for(let i=0;i<lines.length;i++){let s=lines[i].replace(/^\uFEFF/,"");if(timestamps)s=s.replace(/^\d{4}-\d\d-\d\dT\S+Z /,"");s=s.trim();
   if(s.startsWith("{")){const value=parsed(s);need(value&&typeof value==="object"&&!Array.isArray(value),"whole object log record");out.push({line:i+1,value});}
   else need(!s.includes('"COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"'),"binary marker must be a complete JSON record");
  }return out;
 }
 function receive(records,kinds,expectedExports){
  const byKind={};for(const kind of kinds)byKind[kind]={binary:[],exportRows:[]};
  for(const r of records){const v=r.value,isBinary=v.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"||binaryKeys.some(k=>Object.prototype.hasOwnProperty.call(v,k));
   if(isBinary){need(v.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK","unknown or malformed binary-like row refused");need(equal(Object.keys(v).sort(),fields),"exact complete chunk schema");
    const kind=kinds.find(k=>v.role==="current3394-complete-"+k+"-proof");need(kind!==undefined,"exact admitted proof role");
    need(v.original_member.startsWith("current3394-"+kind+"/"),"member and role agreement");byKind[kind].binary.push(r);
   }else for(const kind of kinds)if(v.status==="COMPLETE_CURRENT3394_"+kind.toUpperCase()+"_PROOF_EXPORT")byKind[kind].exportRows.push(r);
  }
  const decoded={},proofs={};
  for(const kind of kinds){
   const expected=kind==="source"?sourceNames:nativeNames,bucket=byKind[kind];need(bucket.exportRows.length===1,"one complete "+kind+" export record");
   const exported=bucket.exportRows[0].value;need(equal(exported,expectedExports[kind]),"whole original export record "+kind);
   need(Array.isArray(exported.streams)&&equal(exported.streams.map(x=>x.path),expected),"whole ordered "+kind+" source-derived member census");
   need(exported.Torch_executed===false&&(kind==="source"?exported.native_executed===false&&exported.public_qualification==="HOLD":exported.application_executed===false&&exported.qualification==="HOLD"),"original build-only scope "+kind);
   const files={},rows=[];let cursor=0,total=0;
   for(const e of exported.streams){
    need(equal(Object.keys(e).sort(),["chunks","compressed_identity","encoded_characters","identity","path"]),"exact exported stream schema");
    need(equal(Object.keys(e.identity).sort(),["bytes","sha256"])&&equal(Object.keys(e.compressed_identity).sort(),["bytes","sha256"]),"exact byte identity schemas");
    need(Number.isSafeInteger(e.identity.bytes)&&e.identity.bytes>=0&&e.identity.bytes<=1048576&&/^[0-9a-f]{64}$/.test(e.identity.sha256),"original raw1MiB bound "+e.path);
    need(Number.isSafeInteger(e.compressed_identity.bytes)&&e.compressed_identity.bytes>0&&e.compressed_identity.bytes<=4194304&&/^[0-9a-f]{64}$/.test(e.compressed_identity.sha256),"bounded complete compressed stream");
    need(Number.isSafeInteger(e.encoded_characters)&&e.encoded_characters===4*Math.ceil(e.compressed_identity.bytes/3)&&e.encoded_characters>0,"exact whole base64 extent");
    need(e.chunks===Math.ceil(e.encoded_characters/16384)&&e.chunks>0,"exact original chunk count");
    total+=e.encoded_characters;need(total<=4194304,"original aggregate4MiB encoded cap");
    const parts=[],lineNumbers=[];
    for(let n=0;n<e.chunks;n++){const r=bucket.binary[cursor++];need(r!==undefined,"missing whole chunk");const v=r.value;
     need(v.original_member==="current3394-"+kind+"/"+e.path&&v.role==="current3394-complete-"+kind+"-proof","strict global member order");
     need(v.chunk_index===n&&v.chunk_count===e.chunks&&v.text_offset===n*16384,"strict complete chunk order and no overlap");
     need(v.encoding==="base64-zlib"&&v.complete_zlib_EOF_and_byte_roundtrip===true&&equal(v.complete_identity,e.identity)&&equal(v.compressed_identity,e.compressed_identity),"whole codec metadata agreement");
     need(typeof v.encoded==="string"&&v.encoded.length===Math.min(16384,e.encoded_characters-n*16384)&&identity(v.encoded).sha256===v.chunk_text_sha256,"whole chunk text extent and SHA");
     need(r.line<bucket.exportRows[0].line,"all chunks before final export");parts.push(v.encoded);lineNumbers.push(r.line);
    }
    const compressed=codec.decodeBase64(parts.join(""));need(equal(identity(compressed),e.compressed_identity),"complete compressed identity");
    const rawBytes=codec.inflateZlib(compressed,e.identity.bytes);need(equal(identity(rawBytes),e.identity),"complete raw identity");
    const raw=codec.ascii(rawBytes);need(equal(identity(raw),e.identity),"complete strict ASCII UTF8 byte roundtrip");
    files[e.path]=raw;rows.push({path:e.path,...e.identity,expected_chunks:e.chunks,complete_zlib_EOF_verified:true,complete_roundtrip_verified:true});
   }
   need(cursor===bucket.binary.length,"no extra or duplicated binary chunks");need(total===exported.complete_encoded_characters,"complete encoded total agreement");
   decoded[kind]=files;proofs[kind]={members:rows,chunk_records:cursor,encoded_characters:total,raw_bytes:rows.reduce((n,x)=>n+x.bytes,0)};
  }return {decoded,proofs};
 }
 const originalRecords=records(input.log,true);
 const outer=receive(originalRecords,["source","native"],input.exports);
 const native=outer.decoded.native,source=outer.decoded.source;
 need(equal(Object.keys(input.publishedProofs).sort(),nativeNames.slice().sort()),"published complete native set");
 for(const name of nativeNames)need(native[name]===input.publishedProofs[name],"whole published file equality "+name);
 for(const name of sourceNames)need(source[name]===native["admission/complete-source/"+name],"source transported independently in native export "+name);
 const innerRecords=records(native["processes/source/runner.stdout"],false);
 const inner=receive(innerRecords,["source"],{source:input.exports.source});
 for(const name of sourceNames)need(inner.decoded.source[name]===source[name],"source supervisor stdout complete equality "+name);
 need(equal(outer.proofs.source.members,input.publishedDecodeProofs.source)&&equal(outer.proofs.native.members,input.publishedDecodeProofs.native),"entire original decode reports independently reproduced");
 return {decoded:outer.decoded,report:{schema:"heptatorch.current3394.native.independent-complete-log-reception.v1",status:"PASS_ALL51_NATIVE_AND20_SOURCE_COMPLETE_PROOF_STREAMS",log:logPin,original_JSON_records:originalRecords.length,original_binary_records:outer.proofs.source.chunk_records+outer.proofs.native.chunk_records,source:outer.proofs.source,native:outer.proofs.native,nested_source:inner.proofs.source,complete_published_proof_files_equal:true,unknown_binary_like_records_refused:true,ordered_complete_chunks_and_zlib_EOF:true,all_original_caps_preserved:{raw_member_bytes:1048576,encoded_characters_per_export:4194304,chunk_characters:16384},all20_source_streams_equal_in_three_full_transports:true,original_report_qualification:"HOLD",binary_artifact_ZIP_downloaded:false,raw_ELF_objects_independently_received:false,native_or_Python_or_Torch_rerun:false,full_pytorch_rewrite_complete:false}};
}