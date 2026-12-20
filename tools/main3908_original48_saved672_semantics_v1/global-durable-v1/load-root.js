const GLOBAL_ROOT_IDENTITY_SOURCE="\nconst K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];\nfunction utf8(s){if(typeof s!==\"string\")return s;if(!/[^\\x00-\\x7f]/.test(s)){const out=new Uint8Array(s.length);for(let i=0;i<s.length;i++)out[i]=s.charCodeAt(i);return out;}let n=0;for(const c of s){const v=c.codePointAt(0);n+=v<128?1:v<2048?2:v<65536?3:4;}const out=new Uint8Array(n);let p=0;for(const c of s){let v=c.codePointAt(0);if(v>=0xd800&&v<=0xdfff)v=0xfffd;if(v<128)out[p++]=v;else if(v<2048){out[p++]=0xc0|(v>>6);out[p++]=0x80|(v&63);}else if(v<65536){out[p++]=0xe0|(v>>12);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}else{out[p++]=0xf0|(v>>18);out[p++]=0x80|((v>>12)&63);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}}return out;}\nfunction digest(input){const a=utf8(input),n=a.length,full=Math.ceil((n+9)/64)*64,data=new Uint8Array(full);data.set(a);data[n]=128;const bits=n*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;for(let i=0;i<4;i++){data[full-8+i]=(hi>>>(24-8*i))&255;data[full-4+i]=(lo>>>(24-8*i))&255;}const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64),R=(v,k)=>(v>>>k)|(v<<(32-k));for(let o=0;o<full;o+=64){for(let i=0;i<16;i++){const p=o+i*4;W[i]=(data[p]<<24)|(data[p+1]<<16)|(data[p+2]<<8)|data[p+3];}for(let i=16;i<64;i++){const x=W[i-15],y=W[i-2];W[i]=(W[i-16]+(R(x,7)^R(x,18)^(x>>>3))+W[i-7]+(R(y,17)^R(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^(~e&g))+K[i]+W[i])>>>0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}for(const[i,v]of[a,b,c,d,e,f,g,h].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,\"0\")).join(\"\");}\nfunction identity(s){const b=utf8(s);return{bytes:b.length,sha256:digest(b)};}return{identity,digest,utf8};";
const GLOBAL_ROOT_GIT_SOURCE="function gitBlobSha(raw,U){\n const bytes=U.utf8(raw),prefix=U.utf8(\"blob \"+bytes.length+\"\\0\");\n const length=prefix.length+bytes.length,total=Math.ceil((length+9)/64)*64,data=new Uint8Array(total);\n data.set(prefix);data.set(bytes,prefix.length);data[length]=128;\n const bits=length*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;\n for(let n=0;n<4;n++){data[total-8+n]=(hi>>>(24-8*n))&255;data[total-4+n]=(lo>>>(24-8*n))&255;}\n let h0=0x67452301,h1=0xefcdab89,h2=0x98badcfe,h3=0x10325476,h4=0xc3d2e1f0;\n const w=new Uint32Array(80),rot=(v,n)=>(v<<n)|(v>>>(32-n));\n for(let at=0;at<total;at+=64){\n  for(let n=0;n<16;n++)w[n]=((data[at+4*n]<<24)|(data[at+4*n+1]<<16)|(data[at+4*n+2]<<8)|data[at+4*n+3])>>>0;\n  for(let n=16;n<80;n++)w[n]=rot(w[n-3]^w[n-8]^w[n-14]^w[n-16],1);\n  let a=h0,b=h1,c=h2,d=h3,e=h4;\n  for(let n=0;n<80;n++){\n   const f=n<20?(b&c)|(~b&d):n<40?b^c^d:n<60?(b&c)|(b&d)|(c&d):b^c^d;\n   const z=n<20?0x5a827999:n<40?0x6ed9eba1:n<60?0x8f1bbcdc:0xca62c1d6;\n   const t=(rot(a,5)+f+e+z+w[n])>>>0;e=d;d=c;c=rot(b,30);b=a;a=t;\n  }\n  h0=(h0+a)>>>0;h1=(h1+b)>>>0;h2=(h2+c)>>>0;h3=(h3+d)>>>0;h4=(h4+e)>>>0;\n }\n return [h0,h1,h2,h3,h4].map(n=>n.toString(16).padStart(8,\"0\")).join(\"\");\n}";
const GLOBAL_ROOT_JSON_SOURCE="function parseLargeLosslessJson(text){\n if(typeof text!==\"string\")throw Error(\"complete JSON text required\");\n let at=0,unsafeIntegers=0,nonFiniteNumbers=0,tokens=0,maxDepth=0;\n const integerExamples=[],numberExamples=[],n=text.length,number=/-?(?:0|[1-9][0-9]*)(?:\\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/y;\n const fail=why=>{throw Error(why+\" at character \"+at);};\n function space(){while(at<n){const c=text.charCodeAt(at);if(c===32||c===9||c===10||c===13)at++;else break;}}\n function string(){const start=at;if(text[at]!=='\"')fail(\"JSON string required\");let search=at+1;while(true){const end=text.indexOf('\"',search);if(end<0)fail(\"unterminated JSON string\");let k=end-1,slashes=0;while(k>start&&text[k]===\"\\\\\"){slashes++;k--;}if(slashes%2){search=end+1;continue;}at=end+1;try{return JSON.parse(text.slice(start,at));}catch{fail(\"invalid complete JSON string\");}}}\n function value(depth){if(depth>512)fail(\"JSON structural depth exceeds512\");if(depth>maxDepth)maxDepth=depth;space();tokens++;const c=text[at];\n  if(c==='\"')return string();\n  if(c===\"{\"){at++;space();const obj=Object.create(null);if(text[at]===\"}\"){at++;return obj;}while(true){space();const key=string();if(Object.prototype.hasOwnProperty.call(obj,key))fail(\"duplicate JSON object key\");space();if(text[at++]!==\":\")fail(\"JSON colon required\");obj[key]=value(depth+1);space();const d=text[at++];if(d===\"}\")return obj;if(d!==\",\")fail(\"JSON object separator required\");}}\n  if(c===\"[\"){at++;space();const arr=[];if(text[at]===\"]\"){at++;return arr;}while(true){arr.push(value(depth+1));space();const d=text[at++];if(d===\"]\")return arr;if(d!==\",\")fail(\"JSON array separator required\");}}\n  for(const [word,v]of[[\"true\",true],[\"false\",false],[\"null\",null]])if(text.startsWith(word,at)){at+=word.length;return v;}\n  if(c===\"-\"||(c>=\"0\"&&c<=\"9\")){number.lastIndex=at;const m=number.exec(text);if(!m)fail(\"invalid JSON number\");const raw=m[0];at=number.lastIndex;\n   if(!/[.eE]/.test(raw)){const parsed=Number(raw);if(!Number.isSafeInteger(parsed)){unsafeIntegers++;if(integerExamples.length<16)integerExamples.push({offset:at-raw.length,literal:raw});return{exact_integer:raw};}return parsed;}\n   const parsed=Number(raw);if(!Number.isFinite(parsed)){nonFiniteNumbers++;if(numberExamples.length<16)numberExamples.push({offset:at-raw.length,literal:raw});return{exact_number:raw};}return{exact_decimal:raw};}\n  fail(\"JSON value required\");\n }\n const result=value(0);space();if(at!==n)fail(\"extra JSON data\");\n return {value:result,stats:{complete_characters:n,complete_parse:true,tokens,max_depth:maxDepth,exact_unsafe_integer_tokens:unsafeIntegers,exact_nonfinite_number_tokens:nonFiniteNumbers,unsafe_integer_examples_first16:integerExamples,nonfinite_number_examples_first16:numberExamples,all_unsafe_numeric_lexemes_preserved:true,duplicate_keys_rejected:true}};\n}return parseLargeLosslessJson;\n";
async function prepareMain3908GlobalDurableRoot(manifestPin,tools,state){
 "use strict";
 const U=new Function(GLOBAL_ROOT_IDENTITY_SOURCE)(),G=new Function(GLOBAL_ROOT_GIT_SOURCE+";return gitBlobSha;")(),git=raw=>G(raw,U),parse=new Function(GLOBAL_ROOT_JSON_SOURCE)();
 const audit=[],local=[],cache=new Map(),captureFailures=[];
 function need(v,m){if(!v)throw Error("main3908 global SOURCE bootstrap: "+m);}
 const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const error=e=>e===null||e===undefined?{name:"NonErrorThrow",message:String(e),complete_stack:null,complete_thrown_value:e===null?{type:"null",value:null}:{type:"undefined"}}:
  {name:String(e.name||"Error"),message:String(e.message||e),complete_stack:typeof e.stack==="string"?e.stack:null};
 need(state&&typeof state.get==="function"&&typeof state.set==="function","synchronous source capture store");
 function put(key,value){
  local.push({key,complete_value:value});
  try{const r=state.set(key,value);need(!(r&&typeof r.then==="function"),"source capture is synchronous");}
  catch(e){captureFailures.push({key,complete_pending_value:value,complete_original_capture_error:error(e)});throw e;}
 }
 async function full(p,role){
  need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&p.bytes<=16777216&&/^[0-9a-f]{64}$/.test(p.sha256),"complete SOURCE locator "+role);
  if(cache.has(p.blob_sha)){const raw=cache.get(p.blob_sha);need(U.identity(raw).bytes===p.bytes&&U.identity(raw).sha256===p.sha256,"duplicate complete SOURCE identity");return raw;}
  const row={ordinal:audit.length,role,pin:p,status:"READ_DISPATCHED"};audit.push(row);
  put("main3908-global-durable-bootstrap:read:"+row.ordinal,row);let timer;
  try{
   const response=await Promise.race([tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:p.blob_sha}),
    new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error("45 second complete SOURCE read unknown; no automatic retry")),45000);})]);
   row.complete_response=response;put("main3908-global-durable-bootstrap:response:"+row.ordinal,row);
   const raw=!response?.isError?response?.structuredContent?.content:null;
   need(typeof raw==="string"&&U.identity(raw).bytes===p.bytes&&U.identity(raw).sha256===p.sha256&&git(raw)===p.blob_sha,"entire immutable SOURCE bytes "+role);
   row.complete_response_JSON_identity=U.identity(JSON.stringify(response));row.complete_response=null;row.verified_immutable_body={blob_sha:p.blob_sha,...U.identity(raw)};row.status="WHOLE_SOURCE_VERIFIED";
   put("main3908-global-durable-bootstrap:response:"+row.ordinal,row);cache.set(p.blob_sha,raw);return raw;
  }catch(e){row.complete_error=error(e);row.status="SOURCE_READ_FAILED";
   try{put("main3908-global-durable-bootstrap:failure:"+row.ordinal,row);}catch(secondary){row.complete_secondary_capture_error=error(secondary);}throw e;
  }finally{clearTimeout(timer);}
 }
 try{
  need(manifestPin.bytes<=1048576,"whole bounded wrapper manifest");
  const manifestRaw=await full(manifestPin,"wrapper-manifest"),manifest=parse(manifestRaw).value;
  need(manifest.schema==="heptatorch.main3908.complete-global.durable-source-manifest.v1"&&manifest.actual_START===null&&manifest.actual_GO===null,"unexecuted wrapper source manifest");
  need(manifest.source_profile.blob_sha==="9a89c68f1f4357b44ea75549d2e05836db6fd556"&&manifest.fixed_source_inputs.blob_sha==="53ead19840aa1e85b0b3626465feed604b35bf9b","complete unchanged global source profile and fixed source map");
  need(Object.keys(manifest.programs).sort().join(",")==="bootstrap,capture,capture_JSON,durable_IO,root_runner","exact five whole wrapper programs");
  need(manifest.programs.durable_IO.blob_sha==="4e7c306761895df10954a0fd722e0bfe0b4bb1b6"&&manifest.programs.capture_JSON.blob_sha==="851945886d191bd33ef28657c50041462abdf29b","corrected frozen global IO and lossless custody parser");
  const profileRaw=await full(manifest.source_profile,"source-profile"),profile=parse(profileRaw).value,fixedRaw=await full(manifest.fixed_source_inputs,"fixed-source-inputs"),fixed=parse(fixedRaw).value;
  need(profile.status==="SOURCE_READY_GLOBAL_ACTUAL_PENDING"&&profile.execution_enabled===false&&same(profile.complete_global_plan,manifest.complete_global_plan)&&same(profile.complete_read_schedule,manifest.complete_read_schedule),"complete original disabled profile and plan/schedule pins");
  need(same(profile.complete_fixed_source_inputs,manifest.fixed_source_inputs)&&Object.keys(profile.complete_sources).length===25&&Object.keys(fixed.complete_inputs).length===25,"all25 reader programs and25 whole source/metadata inputs");
  need(profile.complete_sources.executor.blob_sha==="bd14f92f6c52ab178ae95005a9056dadfae521fe"&&profile.complete_sources.prepare_environment.blob_sha==="26aa703d8e6d71d9f69d6b7a97eebc6ded3e7fe6","unchanged actual executor and original environment preparation");

  const expected=[
   {role:"source-profile",pin:manifest.source_profile},{role:"fixed-source-inputs",pin:manifest.fixed_source_inputs},
   {role:"complete-plan",pin:manifest.complete_global_plan},{role:"complete-read-schedule",pin:manifest.complete_read_schedule},{role:"pending-input",pin:manifest.pending_input},
   ...Object.entries(profile.complete_sources).map(([role,pin])=>({role:"reader/"+role,pin})),
   ...Object.entries(fixed.complete_inputs).map(([role,pin])=>({role:"fixed/"+role,pin})),
   ...Object.entries(manifest.programs).map(([role,pin])=>({role:"wrapper/"+role,pin}))];
  const rosterRaw=await full(manifest.complete_source_read_roster,"whole SOURCE read roster"),roster=parse(rosterRaw).value;
  need(JSON.stringify(roster.rows)===JSON.stringify(expected)&&roster.rows.length===60&&roster.original_payloads_included===false,"exact source-owned60 read rows; no original data or log locator");
  const by=Object.create(null);
  for(const row of expected)by[row.role]=await full(row.pin,row.role);
  need(by["pending-input"]===manifest.complete_pending_input_raw&&by["wrapper/capture_JSON"]===GLOBAL_ROOT_JSON_SOURCE,"complete original pending input and exact capture parser");
  const sourceRaw=Object.fromEntries(Object.keys(profile.complete_sources).map(k=>[k,by["reader/"+k]]));
  const inputRaw=Object.fromEntries(Object.keys(fixed.complete_inputs).map(k=>[k,by["fixed/"+k]]));
  const prepare=new Function("return ("+sourceRaw.prepare_environment+");")();
  const E=prepare(profile,manifest.source_profile,fixed,sourceRaw,inputRaw,by["complete-plan"],by["complete-read-schedule"]);
  const Base=new Function(by["wrapper/durable_IO"]+";return createMain3908CompleteGlobalGithubIO;")();
  const Capture=new Function(by["wrapper/capture"]+";return createMain3908GlobalCaptureCodec;")()(U,parse);
  const Runner=new Function(by["wrapper/root_runner"]+";return createMain3908GlobalRootRunner;")();
  const receipt={schema:"heptatorch.main3908.complete-global.durable-SOURCE-bootstrap.v1",complete_manifest:manifestPin,
   complete_source_read_roster:manifest.complete_source_read_roster,complete_reads:audit,whole_source_row_count:60,
   unique_whole_source_reads:audit.length,unique_whole_source_bytes:audit.reduce((n,r)=>n+r.pin.bytes,0),
   complete_original_environment_preparation:E.preparation,actual_original_or_prior_result_reads:0,actual_STARTs:0,actual_executor_calls:0,
   actual_log_or_archive_read:false,native_or_Torch_executed:false,original_raw_input_cache_released_after_preparation:true,global_qualification:"HOLD"};
  put("main3908-global-durable-bootstrap:complete",receipt);
  for(const key of Object.keys(by))delete by[key];for(const key of Object.keys(sourceRaw))delete sourceRaw[key];for(const key of Object.keys(inputRaw))delete inputRaw[key];cache.clear();
  return Runner(E,Base,Capture,manifest,manifestPin,tools,state,receipt);
 }catch(original){
  const complete={schema:"heptatorch.main3908.complete-global.durable-SOURCE-bootstrap-failure.v1",complete_original_error:error(original),complete_read_history:audit,complete_local_state:local,complete_capture_failures:captureFailures,
   actual_original_or_prior_result_reads:0,actual_STARTs:0,actual_executor_calls:0,automatic_retry:false};
  const e=Error("Complete global SOURCE preparation failed; original evidence retained");e.complete_original_failure=complete;throw e;
 }
}
