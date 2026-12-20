function runExpSourceReceiverNonNativeControlsV3(factory,U,T,Codec,J,G,actualProfile){
"use strict";
const checks=[],cases=[],authorization="ROOT_RECEIVE_COMPLETE_EXP_SOURCE_REPORTS_ONCE_V1",alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
const need=(v,label)=>{if(!v)throw Error("Exp receipt SOURCE controls: "+label);checks.push(label);};
const sorted=v=>Array.isArray(v)?v.map(sorted):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])])):v;
const pretty=v=>JSON.stringify(sorted(v),null,2)+"\n",compact=v=>JSON.stringify(sorted(v));
const pin=raw=>({blob_sha:G(raw),...U.identity(raw)});
function base64(bytes){let s="";for(let at=0;at<bytes.length;at+=3){const a=bytes[at],b=bytes[at+1]??0,c=bytes[at+2]??0;s+=alphabet[a>>2]+alphabet[((a&3)<<4)|(b>>4)]+(at+1<bytes.length?alphabet[((b&15)<<2)|(c>>6)]:"=")+(at+2<bytes.length?alphabet[c&63]:"=");}return s;}
function zlibStored(raw){const b=T.encode(raw);need(b.length<65536,"small explicit fixture block");const r=new Uint8Array(b.length+11);r.set([0x78,0x01,0x01,b.length&255,b.length>>8,(~b.length)&255,((~b.length)>>8)&255]);r.set(b,7);let a=1,c=0;for(const v of b){a=(a+v)%65521;c=(c+a)%65521;}const checksum=((c<<16)|a)>>>0;r.set([checksum>>>24,(checksum>>>16)&255,(checksum>>>8)&255,checksum&255],7+b.length);return r;}
function fixture(edit){
 const rows=[],chunks=[];for(let i=0;i<17;i++){let raw=pretty({fixture:"EXPLICIT_NON_NATIVE",ordinal:i});if(edit?.duplicateBody&&i===0)raw='{"x":1,"x":2}\n';const compressed=zlibStored(raw);if(edit?.badAdler&&i===0)compressed[compressed.length-1]^=1;const encoded=base64(compressed),identity=U.identity(raw);rows.push({path:actualProfile.expected_files[i].path,identity,physical:{st_dev:"FIXTURE",st_ino:String(i),st_mtime_ns:"0",st_size:String(identity.bytes)},parts:[{index:0,start:0,end:identity.bytes,identity,compressed_identity:{bytes:compressed.length,sha256:U.digest(compressed)},encoded_characters:encoded.length,chunk_count:1}]});chunks.push({schema:"heptatorch.main3908.exp.source-preflight.complete-chunk.v1",path:rows[i].path,part:0,index:0,count:1,encoding:"base64-zlib",data:encoded});}
 const manifest={schema:"heptatorch.main3908.exp.source-preflight.complete-export.v1",status:"COMPLETE_MAIN3908_EXP_SOURCE_PREFLIGHT_REPORT_EXPORT",files:rows,limits:actualProfile.limits,missing:["prepared/failure.json"],total_report_bytes:rows.reduce((n,r)=>n+r.identity.bytes,0),total_encoded_characters:chunks.reduce((n,c)=>n+c.data.length,0),result_exists:true,native_executed:false};
 if(edit?.badDecodedPin)manifest.files[0].parts[0].identity={...manifest.files[0].identity,sha256:"0".repeat(64)};
 if(edit?.overflow)manifest.total_report_bytes=33554433;
 if(edit?.oversizeChunk)chunks[0].data+="A".repeat(16384);
 if(edit?.missingChunk)chunks.splice(16,1);
 if(edit?.swappedChunk)[chunks[0],chunks[1]]=[chunks[1],chunks[0]];
 if(edit?.extraChunk)chunks.push({...chunks[0]});
 const mraw=pretty(manifest),eof={status:"COMPLETE_MAIN3908_EXP_SOURCE_PREFLIGHT_EXPORT_EOF",manifest:U.identity(mraw),files:17,all_exported_bytes_unchanged:true};if(edit?.wrongEOF)eof.manifest.sha256="0".repeat(64);
 const lines=[manifest,...(edit?.duplicateManifest?[manifest]:[]),...chunks,eof],logLines=lines.map((x,i)=>(i===3&&(edit?.bom||edit?.undeclaredBOM||edit?.doubleBOM)?(edit?.doubleBOM?"\uFEFF\uFEFF":"\uFEFF"):"")+"2000-01-01T00:00:00.0000000Z "+compact(x));if(edit?.headerBOM||edit?.invalidHeaderBOM)logLines.unshift(edit?.invalidHeaderBOM?"\uFEFFMISSING_ORIGINAL_TIMESTAMP":"\uFEFF2000-01-01T00:00:00.0000000Z EXPLICIT_NON_NATIVE original header");const raw=logLines.join("\n")+"\n";
 const profile={...actualProfile,mode:"EXPLICIT_NON_NATIVE_CONTROL",execution_id:"exp3908-explicit-NON_NATIVE-fixture",original_log:pin(raw),complete_manifest:U.identity(mraw),expected_files:rows.map(({path,identity})=>({path,identity})),preserved_parts:[],original_transport_prefix_markers:edit?.bom||edit?.doubleBOM||edit?.headerBOM||edit?.invalidHeaderBOM?logLines.flatMap((r,i)=>r.charCodeAt(0)===0xfeff?[{line:i,complete_original_line:pin(r)}]:[]):[]};
 if(edit?.wrongLog)profile.original_log.sha256="0".repeat(64);
 return {raw,profile,manifest,eof};
}
const positive=fixture(),f=factory(U,T,Codec,J,G,positive.profile),captured=[];const passed=f.receive(positive.raw,authorization,r=>{captured.push({path:r.path,pin:r.complete_pin,raw:r.complete_raw});});
need(passed.whole_files===17&&passed.original_parts===17&&passed.decoder_calls===17,"all17 explicit fixture reports received");need(passed.source_semantic_qualification===false&&passed.native_executed===false&&passed.Torch_executed===false,"fixture never qualifies actual execution");need(captured.length===17&&captured.every(r=>U.identity(r.raw).sha256===r.pin.sha256),"callback retains complete original report bytes");cases.push({name:"positive17-complete-original-bytes",status:"PASS",result:passed,capture_count:captured.length});
const bomFixture=fixture({bom:true}),bomReceiver=factory(U,T,Codec,J,G,bomFixture.profile),bomResult=bomReceiver.receive(bomFixture.raw,authorization);
need(bomResult.whole_files===17&&bomResult.decoder_calls===17&&bomResult.complete_original_transport_prefix_markers.length===1,"exact declared original BOM framing accepted");
need(bomResult.complete_original_transport_prefix_markers[0].JSON_payload_changed===false,"BOM control never changes JSON payload");
cases.push({name:"exact-declared-BOM-prefix",status:"PASS",result:bomResult});
const retainedPositive=Array.from({length:3},(_,i)=>f.completePart(i));
const reuseProfile={...positive.profile,preserved_parts:retainedPositive.map((r,i)=>({ordinal:i,original_path:r.path,original_part:r.part,start:r.start,end:r.end,...r.complete_pin}))};
const reuseReceiver=factory(U,T,Codec,J,G,reuseProfile),reuseResult=reuseReceiver.receive(positive.raw,authorization,undefined,retainedPositive);
need(reuseResult.decoder_calls===14&&reuseResult.reused_complete_original_parts===3&&reuseResult.whole_files===17,"three exact old fixture parts reused without decoder");
need(reuseResult.files.every((r,i)=>r.complete_pin.sha256===passed.files[i].complete_pin.sha256),"reused whole original reports exactly equal");
cases.push({name:"complete-prefix-reuse",status:"PASS",result:reuseResult});
for(const kind of ["wrong-preserved-byte","missing-preserved-part","wrong-preserved-coordinate"]){
 const profile=JSON.parse(JSON.stringify(reuseProfile)),old=retainedPositive.map(r=>({...r}));if(kind==="wrong-preserved-byte")old[0].complete_raw+=" ";if(kind==="missing-preserved-part")old.pop();if(kind==="wrong-preserved-coordinate")profile.preserved_parts[0].original_part=1;
 const receiver=factory(U,T,Codec,J,G,profile);let refused=false;try{receiver.receive(positive.raw,authorization,undefined,old);}catch(e){refused=true;need(receiver.originalThrown().value===e,"exact preserved-prefix refusal "+kind);cases.push({name:kind,status:"EXPECTED_REFUSAL",original_throw:e,snapshot:receiver.snapshot()});}need(refused,"preserved-prefix identity refusal "+kind);
}
for(const mixed of [false,true]){const q=fixture({headerBOM:true,bom:mixed}),r=factory(U,T,Codec,J,G,q.profile),out=r.receive(q.raw,authorization);need(out.whole_files===17&&out.decoder_calls===17&&out.complete_original_transport_prefix_markers.length===(mixed?2:1),"complete original header and optional JSON BOM census");need(out.complete_original_transport_prefix_markers[0].JSON_record===false,"original ordinary header remains distinct from JSON");cases.push({name:mixed?"header-and-JSON-BOM":"ordinary-header-BOM",status:"PASS",result:out});}
let repeated=false;try{f.receive(positive.raw,authorization);}catch(e){repeated=true;cases.push({name:"same-instance-repeat",status:"EXPECTED_REFUSAL",original_throw:e,snapshot:f.snapshot()});}need(repeated,"same receiver cannot repeat original decode");
for(const name of ["wrongLog","duplicateManifest","wrongEOF","missingChunk","swappedChunk","extraChunk","oversizeChunk","overflow","badDecodedPin","badAdler","duplicateBody","undeclaredBOM","doubleBOM","invalidHeaderBOM"]){
 const fixtureValue=fixture({[name]:true}),receiver=factory(U,T,Codec,J,G,fixtureValue.profile);let thrown=false;const retained=[];
 try{receiver.receive(fixtureValue.raw,authorization,r=>{retained.push({path:r.path,part:r.part,pin:r.complete_pin,raw:r.complete_raw});});}catch(e){thrown=true;need(receiver.originalThrown().present&&receiver.originalThrown().value===e,"exact original refusal preserved "+name);cases.push({name,status:"EXPECTED_REFUSAL",original_throw:e,snapshot:receiver.snapshot(),complete_decoded_before_refusal:retained});}
 need(thrown,"targeted refusal "+name);
}
const callbackFixture=fixture(),callbackReceiver=factory(U,T,Codec,J,G,callbackFixture.profile),callbackError=new Error("EXPLICIT_NON_NATIVE callback persistence failure");let callbackThrew=false;
try{callbackReceiver.receive(callbackFixture.raw,authorization,()=>{throw callbackError;});}catch(e){callbackThrew=true;need(e===callbackError&&callbackReceiver.originalThrown().value===callbackError,"original callback failure preserved");need(callbackReceiver.completePart(0).complete_raw.length>0,"complete returned decoder value retained before callback throw");cases.push({name:"callback-throw",status:"EXPECTED_REFUSAL",original_throw:e,snapshot:callbackReceiver.snapshot(),complete_original_part:callbackReceiver.completePart(0)});}
need(callbackThrew,"callback failure stops without rerun");
return {schema:"heptatorch.main3908.exp.source-receiver.explicit-NON_NATIVE-controls.v1",status:"PASS_COMPLETE_POSITIVE_AND_ORIGINAL_REFUSAL_CONTROLS",check_count:checks.length,checks,cases,case_count:cases.length,actual_original_log_decodes:0,actual_log_API_reads:0,actual_native_Torch_Git_ref_calls:0};
}
