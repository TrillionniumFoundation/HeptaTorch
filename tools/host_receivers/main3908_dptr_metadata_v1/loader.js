const DPTR_IDENTITY_SOURCE="\nconst K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];\nfunction utf8(s){if(typeof s!==\"string\")return s;if(!/[^\\x00-\\x7f]/.test(s)){const out=new Uint8Array(s.length);for(let i=0;i<s.length;i++)out[i]=s.charCodeAt(i);return out;}let n=0;for(const c of s){const v=c.codePointAt(0);n+=v<128?1:v<2048?2:v<65536?3:4;}const out=new Uint8Array(n);let p=0;for(const c of s){let v=c.codePointAt(0);if(v>=0xd800&&v<=0xdfff)v=0xfffd;if(v<128)out[p++]=v;else if(v<2048){out[p++]=0xc0|(v>>6);out[p++]=0x80|(v&63);}else if(v<65536){out[p++]=0xe0|(v>>12);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}else{out[p++]=0xf0|(v>>18);out[p++]=0x80|((v>>12)&63);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}}return out;}\nfunction digest(input){const a=utf8(input),n=a.length,full=Math.ceil((n+9)/64)*64,data=new Uint8Array(full);data.set(a);data[n]=128;const bits=n*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;for(let i=0;i<4;i++){data[full-8+i]=(hi>>>(24-8*i))&255;data[full-4+i]=(lo>>>(24-8*i))&255;}const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64),R=(v,k)=>(v>>>k)|(v<<(32-k));for(let o=0;o<full;o+=64){for(let i=0;i<16;i++){const p=o+i*4;W[i]=(data[p]<<24)|(data[p+1]<<16)|(data[p+2]<<8)|data[p+3];}for(let i=16;i<64;i++){const x=W[i-15],y=W[i-2];W[i]=(W[i-16]+(R(x,7)^R(x,18)^(x>>>3))+W[i-7]+(R(y,17)^R(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^(~e&g))+K[i]+W[i])>>>0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}for(const[i,v]of[a,b,c,d,e,f,g,h].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,\"0\")).join(\"\");}\nfunction identity(s){const b=utf8(s);return{bytes:b.length,sha256:digest(b)};}return{identity,digest,utf8};";
const DPTR_GIT_SOURCE="function gitBlobSha(raw,U){\n const bytes=U.utf8(raw),prefix=U.utf8(\"blob \"+bytes.length+\"\\0\");\n const length=prefix.length+bytes.length,total=Math.ceil((length+9)/64)*64,data=new Uint8Array(total);\n data.set(prefix);data.set(bytes,prefix.length);data[length]=128;\n const bits=length*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;\n for(let n=0;n<4;n++){data[total-8+n]=(hi>>>(24-8*n))&255;data[total-4+n]=(lo>>>(24-8*n))&255;}\n let h0=0x67452301,h1=0xefcdab89,h2=0x98badcfe,h3=0x10325476,h4=0xc3d2e1f0;\n const w=new Uint32Array(80),rot=(v,n)=>(v<<n)|(v>>>(32-n));\n for(let at=0;at<total;at+=64){\n  for(let n=0;n<16;n++)w[n]=((data[at+4*n]<<24)|(data[at+4*n+1]<<16)|(data[at+4*n+2]<<8)|data[at+4*n+3])>>>0;\n  for(let n=16;n<80;n++)w[n]=rot(w[n-3]^w[n-8]^w[n-14]^w[n-16],1);\n  let a=h0,b=h1,c=h2,d=h3,e=h4;\n  for(let n=0;n<80;n++){\n   const f=n<20?(b&c)|(~b&d):n<40?b^c^d:n<60?(b&c)|(b&d)|(c&d):b^c^d;\n   const z=n<20?0x5a827999:n<40?0x6ed9eba1:n<60?0x8f1bbcdc:0xca62c1d6;\n   const t=(rot(a,5)+f+e+z+w[n])>>>0;e=d;d=c;c=rot(b,30);b=a;a=t;\n  }\n  h0=(h0+a)>>>0;h1=(h1+b)>>>0;h2=(h2+c)>>>0;h3=(h3+d)>>>0;h4=(h4+e)>>>0;\n }\n return [h0,h1,h2,h3,h4].map(n=>n.toString(16).padStart(8,\"0\")).join(\"\");\n}";
async function loadDptrMetadataHost(inputRaw,io,options) {
  "use strict";
  options=options||{};
  const U=new Function(DPTR_IDENTITY_SOURCE)(),G=new Function("return ("+DPTR_GIT_SOURCE+");")();
  function need(v,m){if(!v)throw Error("fixed dptr metadata loader: "+m);}
  const input=JSON.parse(inputRaw);
  need(input&&input.schema==="heptatorch.main3908.dptr-inline.metadata-host-load.v1","exact input schema");
  need(Object.keys(input).sort().join(",")==="execution_start,profile,root_authorization,schema","all explicit input fields");
  need(io&&typeof io.readBlobRaw==="function","complete immutable read interface");
  const readRoster=[];
  async function full(pin,role) {
    need(pin&&typeof pin.blob_sha==="string"&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&pin.bytes<=1048576&&/^[0-9a-f]{64}$/.test(pin.sha256),"bounded complete source locator "+role);
    const raw=await io.readBlobRaw(pin);
    need(typeof raw==="string","complete source text "+role);
    const id=U.identity(raw);
    need(id.bytes===pin.bytes&&id.sha256===pin.sha256&&G(raw,U)===pin.blob_sha,"complete immutable bytes "+role);
    return {raw,receipt:{role,path:pin.path||null,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}};
  }
  const pr=await full(input.profile,"host-profile");readRoster.push(pr.receipt);
  const profile=JSON.parse(pr.raw);
  need(profile.schema==="heptatorch.main3908.dptr-inline.metadata-host-profile.v1"&&profile.default_source_only===true&&profile.actual_metadata_receipt===null&&profile.source_only_preparation_reads_original_log===false&&profile.source_only_preparation_uses_previously_frozen_complete_header_observation===true,"exact nonactual default profile");
  need(Array.isArray(profile.complete_runtime_sources)&&profile.complete_runtime_sources.length===14,"all fourteen complete runtime dependencies");
  const runtimeRows=await Promise.all(profile.complete_runtime_sources.map(p=>full(p,"runtime/"+p.alias)));
  const runtime=Object.create(null);
  for(let i=0;i<runtimeRows.length;i++){const alias=profile.complete_runtime_sources[i].alias;need(!Object.hasOwn(runtime,alias),"unique runtime alias");runtime[alias]=runtimeRows[i].raw;readRoster.push(runtimeRows[i].receipt);}
  need(runtime.identity===DPTR_IDENTITY_SOURCE&&runtime.git===DPTR_GIT_SOURCE,"both exact unchanged bootstrap modules");
  const parse=new Function(runtime.json)(),UTF8=new Function(runtime.utf8+";return createStrictUtf8();")();
  const S=new Function(runtime.support+";return createDptrMetadataSupport;")()(U,parse,UTF8,G);
  S.keys(runtime,["identity","git","utf8","json","strict12","codec","support","admission","transport","archive-plan","window-join","source-zip","semantic","execution"],"all fixed runtime source names");
  const pair=await Promise.all([full(profile.fixed_inputs,"fixed-inputs"),full(profile.frozen_header_observation,"prior-source-header-observation")]);
  for(const p of pair)readRoster.push(p.receipt);
  const fixed=S.parse(pair[0].raw,"whole fixed input definition").value,observation=S.parse(pair[1].raw,"whole prior source header observation").value;
  S.need(fixed.schema==="heptatorch.main3908.dptr-inline.metadata-host-fixed-inputs.v1"&&fixed.metadata_run.run_id===50577550262&&fixed.metadata_run.job_id===156063223818,"exact fixed metadata tuple");
  const inputRows=await Promise.all(fixed.complete_inputs.map(p=>full(p,"original-source/"+p.alias))),raws=Object.create(null);
  for(let i=0;i<inputRows.length;i++){const alias=fixed.complete_inputs[i].alias;S.need(!Object.hasOwn(raws,alias),"unique fixed source alias");raws[alias]=inputRows[i].raw;readRoster.push(inputRows[i].receipt);}
  function factory(alias,name){return new Function(runtime[alias]+";return "+name+";")();}
  const codecBase=new Function(runtime.codec)(),codecCalls={decode_base64:0,inflate_zlib:0};
  const codec={decodeBase64:x=>{codecCalls.decode_base64++;return codecBase.decodeBase64(x);},inflateZlib:(x,n)=>{codecCalls.inflate_zlib++;return codecBase.inflateZlib(x,n);}};
  const Strict=factory("strict12","createShort32FailureReceiver")(U.identity,codec,parse,{create:()=>{throw Error("Dptr metadata host does not use unrelated raw-payload assembler");}});
  const Admission=factory("admission","createDptrMetadataAdmission")(S,U,fixed),admission=Admission.review(raws);
  S.same(observation.whole_log,{bytes:fixed.whole_log.bytes,sha256:fixed.whole_log.sha256},"prior observed complete frozen log identity");
  S.same(observation.streams,fixed.expected_header_streams,"all prior53 chunk/26 stream header observations");
  S.same(observation.ordinary_records,fixed.expected_ordinary_records,"all prior source/metadata/terminal records");
  S.same(observation.byte_order_marks,fixed.expected_byte_order_marks,"prior exact sole BOM");
  S.need(observation.json_records===56&&observation.chunk_count===53&&observation.codec_calls===0&&observation.inventory_or_payload_decoded===false&&observation.actual_host_started===false,"complete prior SOURCE-only format observation");
  const Transport=factory("transport","createDptrMetadataTransport")(S,U,UTF8,Strict,fixed);
  const Archive=factory("archive-plan","createDptrArchivePlanReview")(S,U);
  const Windows=factory("window-join","createDptrWindowMetadataReview")(S,U);
  const SourceZip=factory("source-zip","createDptrMetadataSourceAndZipReview")(S,U,fixed);
  const Semantic=factory("semantic","createDptrMetadataSemanticReview")(S,U,UTF8,fixed,Archive,Windows,SourceZip);
  const Execution=factory("execution","createDptrMetadataExecution")(S,U,fixed,Transport,Semantic);
  const bare={schema:input.schema,profile:input.profile},bareId=U.identity(S.canonical(bare)+"\n");
  const prepared={schema:"heptatorch.main3908.dptr-inline.metadata-host-source-preparation.v1",status:"HOLD_ACTUAL_METADATA_RECEIPT_NOT_STARTED",profile:input.profile,fixed_inputs:profile.fixed_inputs,bare_input_identity:bareId,complete_read_roster:readRoster,complete_source_admission:admission,complete_prior_header_observation:observation,complete_expected_population:profile.expected_population,all_original_metadata_file_paths:fixed.expected_files.map(r=>r.path),original_TAR_member_count_declared:4616,original_ZIP_members_declared:11,original_metadata_members_declared:8,original_job_log_reads_this_preparation:0,actual_inventory_or_payload_reads:0,codec_calls:codecCalls,actual_START_reads:0,actual_metadata_receipt:null,actual_native_report_population:null,actual_application_case_population:null,native_qualified:false,source_image_qualified:false,full_original_qualification:false,original_inline_global_refusal_preserved:true,checks:S.snapshot()};
  if(options.execute_actual_metadata_bytes!==true) {
    S.need(input.execution_start===null&&input.root_authorization===null,"default source input has no actual START or GO");
    if(typeof io.capture==="function")io.capture({kind:"complete-source-preparation",complete_result:prepared});
    return prepared;
  }
  const context={execute_actual_metadata_bytes:true,profile_pin:input.profile,fixed_inputs_pin:profile.fixed_inputs,bare_input_identity:bareId,execution_start:input.execution_start,root_authorization:input.root_authorization};
  const result=await Execution.execute(context,admission,raws,null,io);
  result.complete_source_preparation=prepared;
  result.complete_actual_codec_calls={...codecCalls};
  if(typeof io.capture==="function")io.capture({kind:"complete-loader-return-before-outer-freeze",complete_result:result});
  return result;
}
