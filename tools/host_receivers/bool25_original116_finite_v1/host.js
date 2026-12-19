async function loadBool25Original116(inputs, io, options) {
 "use strict";
 options=options||{};
 const need=(ok,label)=>{if(!ok)throw Error("Bool116 host: "+label);};
 need(inputs&&io&&typeof io.fetchBlob==="function","complete fixed loader inputs and immutable blob reader");
 const sourceReads=[],raws=Object.create(null);
 const first=inputs.primitives.find(x=>x.key==="identity");
 need(first&&first.blob_sha==="b941e0e007540b1c2e7e4badf2867f0d30449de3","original whole identity helper");
 const firstRaw=await io.fetchBlob(first.blob_sha);
 need(typeof firstRaw==="string","whole identity source");
 const U=new Function(firstRaw)();
 function bind(raw,pin,label){need(typeof raw==="string","whole UTF8 "+label);const got=U.identity(raw);need(got.bytes===pin.bytes&&got.sha256===pin.sha256,"entire source bytes and SHA "+label);return raw;}
 async function read(pin,key){
  const raw=pin.blob_sha===first.blob_sha?firstRaw:await io.fetchBlob(pin.blob_sha);
  bind(raw,pin,key);raws[key]=raw;
  sourceReads.push({key,blob_sha:pin.blob_sha,identity:{bytes:pin.bytes,sha256:pin.sha256},complete_remote_readback_verified:true});
 }
 for(const row of inputs.primitives)await read(row,row.key);
 for(const row of inputs.modules)await read(row,row.name);
 await read(inputs.profile,"profile.json");
 await read(inputs.complete_source_input,"complete-source-input.json");
 const UTF8=new Function(raws.utf8+";return createStrictUtf8;")()();
 const parseJSON=new Function(raws.strict_json)();
 const codec=new Function(raws.codec+";return createReceiptZipCodec;")()();
 const Git=new Function(raws.git_identity+";return createReceiptGitBlobIdentity;")()(UTF8);
 for(const row of sourceReads)need(Git.gitBlob(UTF8.encode(raws[row.key]))===row.blob_sha,"complete source Git blob identity "+row.key);
 const ZIP=new Function(raws.zip_reader+";return createFixedReceiptZipReader;")()(codec,UTF8,U);
 const S=new Function(raws["support.js"]+";return createBool25FiniteSupport;")()(U,UTF8,parseJSON,codec);
 const Owner=new Function(raws["owner.js"]+";return createBool25OwnerDecoder;")()(S);
 const Wire=new Function(raws["wire-cas.js"]+";return createBool25WireAndCAS;")()(S,UTF8);
 const Trajectory=new Function(raws["trajectory.js"]+";return createBool25TrajectoryReader;")()(S,UTF8,Wire,Owner);
 const Reference=new Function(raws["reference.js"]+";return createBool25ReferenceComparison;")()(S,Owner);
 const Semantic=new Function(raws["semantic.js"]+";return createBool25FiniteSemanticReader;")()(S,UTF8,Wire,Owner,Trajectory,Reference);
 const Receiver=new Function(raws["receive.js"]+";return createBool25SelectedMemberReceiver;")()(U,UTF8,parseJSON,codec,Git,ZIP,Semantic);
 function base64(raw){
  const abc="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
  const chunks=[];let word="";
  for(let i=0;i<raw.length;i+=3){
   const remain=raw.length-i,n=(raw[i]<<16)|((remain>1?raw[i+1]:0)<<8)|(remain>2?raw[i+2]:0);
   word+=abc[(n>>>18)&63]+abc[(n>>>12)&63]+(remain>1?abc[(n>>>6)&63]:"=")+(remain>2?abc[n&63]:"=");
   if(word.length>=16384){chunks.push(word);word="";}
  }
  if(word)chunks.push(word);
  return chunks.join("");
 }
 async function durable(name,whole,expected){
  need(typeof io.publish==="function","explicit immutable full publication interface");
  need(whole instanceof Uint8Array&&whole.length<=16777216,"bounded whole original or terminal bytes");
  const wholeId=U.identity(whole);
  need(wholeId.bytes===expected.bytes&&wholeId.sha256===expected.sha256,"whole durable input identity");
  const parts=[];let at=0;
  do{
   const end=Math.min(at+675000,whole.length),part=whole.subarray(at,end),encoded=base64(part),encodedId=U.identity(encoded);
   need(encoded.length<=900000&&encoded.length===4*Math.ceil(part.length/3),"fixed canonical-base64 storage part");
   const saved=await io.publish(encoded,name+".part-"+String(parts.length).padStart(4,"0")+".b64");
   need(saved&&/^[0-9a-f]{40}$/.test(saved.blob_sha||"")&&saved.bytes===encodedId.bytes&&saved.sha256===encodedId.sha256,"complete publication identity");
   need(Git.gitBlob(UTF8.encode(encoded))===saved.blob_sha,"complete canonical-base64 Git SHA1");
   const fresh=await io.fetchBlob(saved.blob_sha);
   bind(fresh,encodedId,"durable original part");
   need(fresh===encoded,"entire immutable part fresh readback");
   const restored=codec.decodeBase64(fresh),restoredId=U.identity(restored),partId=U.identity(part);
   need(restoredId.bytes===partId.bytes&&restoredId.sha256===partId.sha256,"complete raw part fresh readback");
   parts.push({index:parts.length,start:at,end,raw_identity:partId,blob_sha:saved.blob_sha,base64_identity:encodedId,complete_publication_response:saved,complete_remote_readback_verified:true});
   at=end;
  }while(at<whole.length);
  need(parts.length>0&&at===whole.length,"whole original includes canonical empty part");
  return{name,identity:wholeId,encoding:"canonical-base64-whole-original-bytes",complete_parts:parts,complete_remote_readback_verified:true};
 }
 const executed=options.execute_actual_member_decoding===true;
 const result=await Receiver.receive({
  complete_profile_raw:raws["profile.json"],complete_source_input_raw:raws["complete-source-input.json"],
  execute_actual_member_decoding:executed
 },{
  fetchBlob:io.fetchBlob,
  saveOriginal:(name,bytes,expected)=>durable(name,bytes,expected),
  saveResult:raw=>durable("complete-terminal-result.json",UTF8.encode(raw),U.identity(raw)),
  onProgress:io.onProgress
 });
 return{
  schema:"heptatorch.bool25-original116.complete-host.v1",
  source_readbacks:sourceReads,execute_actual_member_decoding:executed,
  complete_receive_result:result,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,
  archived_code_executed:false,qualification:"HOLD_FULL_ORIGINAL_QUALIFIER_BOUNDARIES"
 };
}
