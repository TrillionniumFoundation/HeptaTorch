const DPTR_REPLAY_IDENTITY="\nconst K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];\nfunction utf8(s){if(typeof s!==\"string\")return s;if(!/[^\\x00-\\x7f]/.test(s)){const out=new Uint8Array(s.length);for(let i=0;i<s.length;i++)out[i]=s.charCodeAt(i);return out;}let n=0;for(const c of s){const v=c.codePointAt(0);n+=v<128?1:v<2048?2:v<65536?3:4;}const out=new Uint8Array(n);let p=0;for(const c of s){let v=c.codePointAt(0);if(v>=0xd800&&v<=0xdfff)v=0xfffd;if(v<128)out[p++]=v;else if(v<2048){out[p++]=0xc0|(v>>6);out[p++]=0x80|(v&63);}else if(v<65536){out[p++]=0xe0|(v>>12);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}else{out[p++]=0xf0|(v>>18);out[p++]=0x80|((v>>12)&63);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}}return out;}\nfunction digest(input){const a=utf8(input),n=a.length,full=Math.ceil((n+9)/64)*64,data=new Uint8Array(full);data.set(a);data[n]=128;const bits=n*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;for(let i=0;i<4;i++){data[full-8+i]=(hi>>>(24-8*i))&255;data[full-4+i]=(lo>>>(24-8*i))&255;}const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64),R=(v,k)=>(v>>>k)|(v<<(32-k));for(let o=0;o<full;o+=64){for(let i=0;i<16;i++){const p=o+i*4;W[i]=(data[p]<<24)|(data[p+1]<<16)|(data[p+2]<<8)|data[p+3];}for(let i=16;i<64;i++){const x=W[i-15],y=W[i-2];W[i]=(W[i-16]+(R(x,7)^R(x,18)^(x>>>3))+W[i-7]+(R(y,17)^R(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^(~e&g))+K[i]+W[i])>>>0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}for(const[i,v]of[a,b,c,d,e,f,g,h].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,\"0\")).join(\"\");}\nfunction identity(s){const b=utf8(s);return{bytes:b.length,sha256:digest(b)};}return{identity,digest,utf8};";
const DPTR_REPLAY_GIT="function gitBlobSha(raw,U){\n const bytes=U.utf8(raw),prefix=U.utf8(\"blob \"+bytes.length+\"\\0\");\n const length=prefix.length+bytes.length,total=Math.ceil((length+9)/64)*64,data=new Uint8Array(total);\n data.set(prefix);data.set(bytes,prefix.length);data[length]=128;\n const bits=length*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;\n for(let n=0;n<4;n++){data[total-8+n]=(hi>>>(24-8*n))&255;data[total-4+n]=(lo>>>(24-8*n))&255;}\n let h0=0x67452301,h1=0xefcdab89,h2=0x98badcfe,h3=0x10325476,h4=0xc3d2e1f0;\n const w=new Uint32Array(80),rot=(v,n)=>(v<<n)|(v>>>(32-n));\n for(let at=0;at<total;at+=64){\n  for(let n=0;n<16;n++)w[n]=((data[at+4*n]<<24)|(data[at+4*n+1]<<16)|(data[at+4*n+2]<<8)|data[at+4*n+3])>>>0;\n  for(let n=16;n<80;n++)w[n]=rot(w[n-3]^w[n-8]^w[n-14]^w[n-16],1);\n  let a=h0,b=h1,c=h2,d=h3,e=h4;\n  for(let n=0;n<80;n++){\n   const f=n<20?(b&c)|(~b&d):n<40?b^c^d:n<60?(b&c)|(b&d)|(c&d):b^c^d;\n   const z=n<20?0x5a827999:n<40?0x6ed9eba1:n<60?0x8f1bbcdc:0xca62c1d6;\n   const t=(rot(a,5)+f+e+z+w[n])>>>0;e=d;d=c;c=rot(b,30);b=a;a=t;\n  }\n  h0=(h0+a)>>>0;h1=(h1+b)>>>0;h2=(h2+c)>>>0;h3=(h3+d)>>>0;h4=(h4+e)>>>0;\n }\n return [h0,h1,h2,h3,h4].map(n=>n.toString(16).padStart(8,\"0\")).join(\"\");\n}";
async function replayDptrMetadataHostSource(replayInputRaw,readBlobRaw) {
  "use strict";
  const U=new Function(DPTR_REPLAY_IDENTITY)(),G=new Function("return ("+DPTR_REPLAY_GIT+");")();
  function need(ok,why){if(!ok)throw Error("Dptr metadata SOURCE replay: "+why);}
  const input=JSON.parse(replayInputRaw),roster=[],rawCache=new Map(),pendingReads=new Map();
  need(input.schema==="heptatorch.main3908.dptr-inline.metadata-host-source-replay-input.v1","fixed replay input");
  need(typeof readBlobRaw==="function","whole immutable source reader");
  const originalLog=input.forbidden_original_log_blob;
  async function full(pin,role) {
    need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&pin.bytes<=2097152&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete bounded source locator "+role);
    need(pin.blob_sha!==originalLog,"source replay never rereads the fixed original job log");
    const row={role,path:pin.path||null,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};
    roster.push(row);
    if(!pendingReads.has(pin.blob_sha))pendingReads.set(pin.blob_sha,(async()=>{
      const raw=await readBlobRaw(pin);need(typeof raw==="string","complete immutable source body "+role);
      rawCache.set(pin.blob_sha,raw);return raw;
    })());
    const raw=await pendingReads.get(pin.blob_sha),id=U.identity(raw);
    need(id.bytes===pin.bytes&&id.sha256===pin.sha256&&G(raw,U)===pin.blob_sha,"whole immutable source identity "+role);
    return raw;
  }
  const fileEntries=Object.entries(input.files),loadedRows=await Promise.all(fileEntries.map(([name,pin])=>full(pin,"replay/"+name)));
  const loaded=Object.fromEntries(fileEntries.map(([name],i)=>[name,loadedRows[i]]));
  const hostInput=JSON.parse(loaded.host_input);
  need(hostInput.execution_start===null&&hostInput.root_authorization===null,"source input has no actual START or GO");
  const loader=new Function(loaded.host_loader+";return loadDptrMetadataHost;")();
  const capture=[];
  const pending=await loader(loaded.host_input,{readBlobRaw:pin=>full(pin,"prepared/"+pin.path),capture:record=>{capture.push(record.kind);}},{execute_actual_metadata_bytes:false});
  need(pending.status==="HOLD_ACTUAL_METADATA_RECEIPT_NOT_STARTED"&&pending.original_job_log_reads_this_preparation===0&&pending.actual_inventory_or_payload_reads===0&&pending.actual_START_reads===0,"actual source path stays HOLD before all data");
  need(pending.codec_calls.decode_base64===0&&pending.codec_calls.inflate_zlib===0,"no actual codec in source replay");
  const profile=JSON.parse(rawCache.get(hostInput.profile.blob_sha)),runtime={};
  for(const pin of profile.complete_runtime_sources){const raw=rawCache.get(pin.blob_sha);need(typeof raw==="string","fresh runtime source exists "+pin.alias);runtime[pin.alias]=raw;}
  const parse=new Function(runtime.json)(),UTF8=new Function(runtime.utf8+";return createStrictUtf8();")();
  const S=new Function(runtime.support+";return createDptrMetadataSupport;")()(U,parse,UTF8,G),checks=[];
  function check(ok,why,detail=null){need(ok,why);checks.push({number:checks.length+1,label:why,detail});}
  function same(a,b,why){check(S.canonical(a)===S.canonical(b),why);}
  const pendingRaw=S.canonical(pending)+"\n";
  check(pendingRaw===loaded.pending_result,"complete source preparation replays byte for byte",U.identity(pendingRaw));
  const fixedRaw=rawCache.get(profile.fixed_inputs.blob_sha),fixed=S.parse(fixedRaw,"replay fixed inputs").value,original={};
  for(const pin of fixed.complete_inputs){const raw=rawCache.get(pin.blob_sha);check(typeof raw==="string","fresh original full source "+pin.alias);original[pin.alias]=raw;}
  const observedRaw=rawCache.get(profile.frozen_header_observation.blob_sha);
  const reviewInput={schema:"heptatorch.main3908.dptr-inline.metadata-host-source-review-input.v1",runtime,original,fixedRaw,profileRaw:rawCache.get(hostInput.profile.blob_sha),observationRaw:observedRaw,pendingRaw};
  same(reviewInput,JSON.parse(loaded.source_review_input),"every source-review input byte comes from complete independently pinned readback");
  const reviewer=new Function(loaded.source_reviewer+";return reviewDptrMetadataHostSource;")();
  const result=await reviewer(reviewInput,U,G),resultRaw=S.canonical(result)+"\n";
  check(resultRaw===loaded.source_review_result,"all finite source checks and nonnative errors replay byte for byte",U.identity(resultRaw));
  function editsProof(value,label) {
    const edits=value.complete_edits||value.edits||(value.edit?[value.edit]:null);
    check(typeof value.complete_before==="string"&&typeof value.complete_after==="string"&&Array.isArray(edits),label+" whole before/after and exact edits");
    let next=value.complete_before;
    for(const[rowIndex,row]of edits.entries()){
      check(typeof row.before==="string"&&row.before.length>0&&typeof row.after==="string"&&Number.isSafeInteger(row.at),label+" edit fields "+rowIndex);
      check(next.indexOf(row.before)===row.at&&next.indexOf(row.before,row.at+1)<0,label+" unique whole coordinate "+rowIndex);
      if(row.before_source)same(U.identity(next),row.before_source,label+" entire before identity "+rowIndex);
      next=next.slice(0,row.at)+row.after+next.slice(row.at+row.before.length);
      if(row.after_source)same(U.identity(next),row.after_source,label+" entire after identity "+rowIndex);
    }
    check(next===value.complete_after,label+" complete forward bytes");
    let coordinate=next,global=next;
    for(const[rowIndex,row]of edits.slice().reverse().entries()){
      check(coordinate.slice(row.at,row.at+row.after.length)===row.after,label+" reverse exact coordinate "+rowIndex);
      check(global.indexOf(row.after)>=0&&global.indexOf(row.after,global.indexOf(row.after)+1)<0,label+" reverse unique global replacement "+rowIndex);
      coordinate=coordinate.slice(0,row.at)+row.before+coordinate.slice(row.at+row.after.length);
      global=global.replace(row.after,row.before);
    }
    check(coordinate===value.complete_before&&global===value.complete_before,label+" both complete inverse bytes");
    if(value.complete_inverse!==undefined)check(value.complete_inverse===coordinate,label+" stored full inverse agrees");
    return{label,edits:edits.length,complete_before_identity:U.identity(value.complete_before),complete_after_identity:U.identity(value.complete_after),coordinate_and_global_inverses:true};
  }
  const transport=JSON.parse(loaded.transport_derivation),captureDelta=JSON.parse(loaded.execution_derivation),logDelta=JSON.parse(loaded.log_derivation);
  const derivations=[editsProof(transport,"durable-part source"),editsProof(captureDelta,"first-error source"),editsProof(logDelta,"read-log-after-START source")];
  check(transport.complete_after===runtime.transport,"entire final transport source bound");
  check(captureDelta.complete_after===logDelta.complete_before&&logDelta.complete_after===runtime.execution,"entire execution source chain bound");
  const syntax=JSON.parse(loaded.loader_syntax);
  check(loaded.host_loader.endsWith(syntax.complete_after_function),"entire corrected loader function bound");
  const oldHeader='async function loadDptrMetadataHost(inputRaw,io,options={}) {\n  "use strict";';
  const newHeader='async function loadDptrMetadataHost(inputRaw,io,options) {\n  "use strict";\n  options=options||{};';
  check(syntax.complete_before_function_reconstructed.replace(oldHeader,newHeader)===syntax.complete_after_function,"complete original loader syntax one-edit correction");
  check(syntax.complete_after_function.replace(newHeader,oldHeader)===syntax.complete_before_function_reconstructed,"complete loader syntax inverse");
  check(syntax.observed_error.name==="SyntaxError"&&syntax.actual_START_or_payload_decode===false,"actual original source syntax error preserved");
  const history=JSON.parse(loaded.source_review_history);
  for(const name of ["complete_constructor_correction","complete_inventory_anchor_correction","complete_archive_anchor_correction","complete_official_header_addition"])derivations.push(editsProof(history[name],"reviewer "+name));
  check(history.complete_constructor_correction.complete_after===history.complete_inventory_anchor_correction.complete_before&&history.complete_inventory_anchor_correction.complete_after===history.complete_archive_anchor_correction.complete_before&&history.complete_archive_anchor_correction.complete_after===history.complete_official_header_addition.complete_before&&history.complete_official_header_addition.complete_after===loaded.source_reviewer,"all complete reviewer versions in exact order");
  for(const name of ["complete_inventory_anchor_correction","complete_archive_anchor_correction"]){
    const value=history[name],fail=value.complete_prior_failure;
    same(fail.source,U.identity(value.complete_before),"preserved true reviewer source failure identity "+name);
    check(fail.actual_payload_decoded===false&&fail.actual_START_published===false&&fail.production_modified===false,"reviewer failure scope "+name);
  }
  const recovery=JSON.parse(loaded.source_recovery);
  check(recovery.runtime_replaced===true&&recovery.actual_decoder_invocations===0&&recovery.actual_START_created===false&&recovery.unknown_objects_recreated===false&&recovery.no_original_job_log_refetched===true&&recovery.no_original_payload_decoded===true,"runtime replacement and no actual restart preserved");
  check(recovery.complete_unknown_objects.length===2,"both prior unknown source creates retained");
  for(const row of recovery.complete_unknown_objects){
    S.whole(row.complete_expected_raw,row.pin,"complete prior unknown source expected bytes");
    same(row.complete_read_only_probe.expected,row.pin,"exact expected immutable probe identity");
    const response=row.complete_read_only_probe.complete_response;
    check(response.isError===true&&response.structuredContent.error_code==="NOT_FOUND"&&response.structuredContent.error_data.status==="404","complete explicit404 recovery response, no create retry");
  }
  same(recovery.complete_final_profile,hostInput.profile,"recovery final profile exact");
  const priorProfile=JSON.parse(recovery.complete_unknown_objects.find(x=>x.pin.path.endsWith("/profile.json")).complete_expected_raw);
  const expectedProfile={...priorProfile,complete_runtime_sources:priorProfile.complete_runtime_sources.map(row=>row.alias==="execution"?{...row,blob_sha:profile.complete_runtime_sources.find(x=>x.alias==="execution").blob_sha,bytes:profile.complete_runtime_sources.find(x=>x.alias==="execution").bytes,sha256:profile.complete_runtime_sources.find(x=>x.alias==="execution").sha256}:row),frozen_header_observation:profile.frozen_header_observation,source_only_preparation_reads_original_log:false,source_only_preparation_uses_previously_frozen_complete_header_observation:true};
  same(expectedProfile,profile,"complete old profile changed only execution source and explicit no-reread preparation fields");
  same(capture,["complete-source-preparation"],"no actual capture in source loader");
  const ordered=roster.slice().sort((a,b)=>a.role<b.role?-1:a.role>b.role?1:0);
  check(new Set(ordered.map(r=>r.role)).size===ordered.length,"stable unique complete source read roles");
  return{
    schema:"heptatorch.main3908.dptr-inline.metadata-host-source-replay.v1",
    status:"PASS_COMPLETE_SOURCE_PENDING_AND_FINITE_REVIEW_REPLAY_ONLY",
    complete_source_read_roster:ordered,complete_source_reads:ordered.length,unique_source_blobs:rawCache.size,
    complete_source_preparation:pending,complete_source_review:result,complete_derivation_proofs:derivations,
    complete_replay_checks:checks,replay_check_count:checks.length,
    source_preparation_complete_identity:U.identity(pendingRaw),source_review_complete_identity:U.identity(resultRaw),
    no_original_log_read:true,no_original_inventory_or_payload_decode:true,
    actual_START_published:false,actual_metadata_receipt:null,native_qualified:false,source_image_qualified:false,full_original_qualification:false,
    original_global_refusal_preserved:true
  };
}
