async function loadCompleteOriginalLogParts(readText,options) {
  "use strict";
  const {verifyControls=false}=options||{};
  if(typeof readText!=="function")throw Error("complete immutable source reader callback");
  const identity=(()=>{
const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
function utf8(s){if(typeof s!=="string")return s;if(!/[^\x00-\x7f]/.test(s)){const out=new Uint8Array(s.length);for(let i=0;i<s.length;i++)out[i]=s.charCodeAt(i);return out;}let n=0;for(const c of s){const v=c.codePointAt(0);n+=v<128?1:v<2048?2:v<65536?3:4;}const out=new Uint8Array(n);let p=0;for(const c of s){let v=c.codePointAt(0);if(v>=0xd800&&v<=0xdfff)v=0xfffd;if(v<128)out[p++]=v;else if(v<2048){out[p++]=0xc0|(v>>6);out[p++]=0x80|(v&63);}else if(v<65536){out[p++]=0xe0|(v>>12);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}else{out[p++]=0xf0|(v>>18);out[p++]=0x80|((v>>12)&63);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}}return out;}
function digest(input){const a=utf8(input),n=a.length,full=Math.ceil((n+9)/64)*64,data=new Uint8Array(full);data.set(a);data[n]=128;const bits=n*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;for(let i=0;i<4;i++){data[full-8+i]=(hi>>>(24-8*i))&255;data[full-4+i]=(lo>>>(24-8*i))&255;}const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64),R=(v,k)=>(v>>>k)|(v<<(32-k));for(let o=0;o<full;o+=64){for(let i=0;i<16;i++){const p=o+i*4;W[i]=(data[p]<<24)|(data[p+1]<<16)|(data[p+2]<<8)|data[p+3];}for(let i=16;i<64;i++){const x=W[i-15],y=W[i-2];W[i]=(W[i-16]+(R(x,7)^R(x,18)^(x>>>3))+W[i-7]+(R(y,17)^R(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^(~e&g))+K[i]+W[i])>>>0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}for(const[i,v]of[a,b,c,d,e,f,g,h].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,"0")).join("");}
function identity(s){const b=utf8(s);return{bytes:b.length,sha256:digest(b)};}return{identity,digest,utf8};})().identity;
  const PINS={
  "tools/whole_payload_host_v2/dependencies.json": {
    "bytes": 11642,
    "sha256": "88197775b17eb7910bb0636e9810b1ba33ae2a25f0d9f5fa5d77494b5c19761f"
  },
  "tools/whole_payload_host_v2/receive.js": {
    "bytes": 50335,
    "sha256": "6ca3c2f5d0b01811616042a22cb925a6def433b6f5ef8be9c447199b4d41ee65"
  },
  "tools/whole_payload_host_v2/streaming-sha256.js": {
    "bytes": 2750,
    "sha256": "8885be89988acbe99a1cc0fd6d19b9bcf53e1c4eaa8e867e7756414a2d1a7934"
  },
  "tools/complete_original_job_logs_host_v1/strict-json.js": {
    "bytes": 2852,
    "sha256": "92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"
  },
  "tools/complete_original_job_logs_host_v1/utf8.js": {
    "bytes": 2921,
    "sha256": "8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"
  },
  "tools/complete_original_job_logs_host_v1/receive.js": {
    "bytes": 34345,
    "sha256": "1a2ac30d7c72dc2c73e34e2176f6438ee84640bd2214902c6c810fb31fcb8443"
  },
  "tools/complete_original_job_logs_v1/capture.py": {
    "bytes": 16977,
    "sha256": "e9f27a509860f60295a7dce375d85f0a12c354a50f3905a0c2a2be0189517027"
  },
  "tools/complete_original_job_logs_v1/source-contract.json": {
    "bytes": 13906,
    "sha256": "6f3297728101a0ff800243f7c8e1e714bb6e5e312b4203c57162400895ae9256"
  },
  "tools/complete_original_job_logs_v1/source-edits.json": {
    "bytes": 15020,
    "sha256": "d3bec6ce98c064c3cd80c727494e34c3dfd4aed8fcfd1302081cffce18381255"
  },
  "tools/complete_original_job_logs_v1/README.md": {
    "bytes": 2514,
    "sha256": "06ddcff1b46076093fa52f424c66fafff4ef4c5fc096708d5c0ef8d897ad2f43"
  },
  "tools/explicit2492_companion_failure_recovery_v1/recover.py": {
    "bytes": 38994,
    "sha256": "fa14d3996a93bcc75df2e765d27bd65eb7ea41883937269284800ff7054b9b29"
  },
  ".github/workflows/hia-complete-original-job-logs.yml": {
    "bytes": 12787,
    "sha256": "2a24e90be9796c30cc709276869a0ba540bf93c7b32da2eaf81e0360d92ac482"
  },
  "tools/explicit2492_companion_diagnostic_parts_v1/receive.py": {
    "bytes": 64075,
    "sha256": "4abf7a73f5acdd3880cf26984438077174c94528c2afdf6a887d3825fcc961be"
  },
  "tools/explicit2492_companion_diagnostic_parts_v1/source-contract.json": {
    "bytes": 19244,
    "sha256": "c8095e1507255c7dd1219babaf44bbbf23935783d31762712523f248014f28c1"
  },
  ".github/workflows/hia-explicit2492-companion-diagnostic-parts.yml": {
    "bytes": 26346,
    "sha256": "0addff5fb20e117efd3ec6a30bc6ad4e8e466c14e6703e5acec58102d353b4b5"
  },
  "reports/complete_original_job_logs_parts_v1/original-capture-failure.log": {
    "bytes": 36520,
    "sha256": "792d2800e30d752b0d31e1525bbce48e85bf35e7b3bb14781ae7c61ac3abaa3d"
  },
  "reports/complete_original_job_logs_parts_v1/original-capture-run.json": {
    "bytes": 13821,
    "sha256": "72b9e7f5610f20da00203407c1bf18cac022150a594d15d494705030bc093647"
  },
  "reports/complete_original_job_logs_parts_v1/original-capture-jobs.json": {
    "bytes": 2784,
    "sha256": "7f75a3aef0f8090ad0373d80d479f234874431ec8619a4ad94e9ea8f6c3fa532"
  },
  "reports/complete_original_job_logs_parts_v1/original-capture-artifacts.json": {
    "bytes": 798,
    "sha256": "154f11268996b9117fd90d0975088540eaeb35e5e9fd33b2102b07f3e316575f"
  },
  "tools/complete_original_job_logs_parts_v1/receive.py": {
    "bytes": 54006,
    "sha256": "7e074de286791376096ddbe42ea313190955fe676f562182d3b7c920700360a4"
  },
  "tools/complete_original_job_logs_parts_v1/source-contract.json": {
    "bytes": 24652,
    "sha256": "3f00255bfd437e84e844debb3ed80bb4ee38c788c170f08c9ecd30123d80eee8"
  },
  "tools/complete_original_job_logs_parts_v1/source-edits.json": {
    "bytes": 326579,
    "sha256": "5e08de3d5a7a0d96c35fc6eb14d77e06beed3d560904888308b3bf72288361fb"
  },
  "tools/complete_original_job_logs_parts_v1/README.md": {
    "bytes": 4249,
    "sha256": "df47e9d895719adb5174025d522f33f102d7ce1cf84fe0875fe64461a2043aaf"
  },
  "tools/complete_original_job_logs_parts_v1/check.py": {
    "bytes": 20674,
    "sha256": "edeb223915fc09b57221a801b74de35c3187d55664faf017fd6a92e51cc6b7db"
  },
  "tools/complete_original_job_logs_parts_v1/workflow-edits.json": {
    "bytes": 179493,
    "sha256": "7f88634e18e27d1454367291c151cb2a2ce1d330026c9cf12ac13fb0fd374e35"
  },
  ".github/workflows/hia-complete-original-job-log-parts.yml": {
    "bytes": 19666,
    "sha256": "acee0aba135067723459bd979c727ad1e5dbe05da6b9f991635a30e922463469"
  },
  "tools/complete_original_job_logs_parts_host_v1/transport.js": {
    "bytes": 45112,
    "sha256": "c2f5a8ffa4d08f7ed126fc2912069f7d96b1ae5fcc326e1151fa2db0ba785bf1"
  },
  "tools/complete_original_job_logs_parts_host_v1/join.js": {
    "bytes": 19950,
    "sha256": "58c7b5d73bcb203ba519a511d30ae25bf4be3d6255f41c363792e37e8ac48da3"
  },
  "tools/complete_original_job_logs_parts_host_v1/controls.js": {
    "bytes": 20519,
    "sha256": "6c9e4f30b7be4fe1a9484a53b761a64290c789f9b834a3bd8a246708b552659f"
  },
  "tools/complete_original_job_logs_parts_host_v1/source-edits.json": {
    "bytes": 259399,
    "sha256": "c266143f3b2ea677d1e51a6aa34ec8e1e1afe8f1634141705f2de4b0dc7cbe57"
  },
  "tools/complete_original_job_logs_parts_host_v1/README.md": {
    "bytes": 5633,
    "sha256": "0fe0cef99cc39609ec92e21cc37db4f76dd2c53ad24ae54df22f3fd9b6f440fa"
  },
  "reports/complete_original_job_logs_parts_v1/host-source-controls.json": {
    "bytes": 12242,
    "sha256": "f3f2a6ca6f6b281537320b7ce5d45c8e957da0590849d443f16e43f6e2cb5b88"
  }
};
  const root="tools/complete_original_job_logs_parts_host_v1",receiver="tools/complete_original_job_logs_parts_v1",report="reports/complete_original_job_logs_parts_v1/host-source-controls.json";
  const sources=Object.create(null);
  function need(ok,message){if(!ok)throw Error(message);}
  function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
  function equal(a,b){
    if(a===b)return true;
    if(a===null||b===null||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;
    const aa=Object.keys(a).sort(),bb=Object.keys(b).sort();
    return aa.length===bb.length&&aa.every((key,index)=>key===bb[index]&&equal(a[key],b[key]));
  }
  for(const [path,pin]of Object.entries(PINS)){
    const raw=await readText(path);
    need(typeof raw==="string"&&same(identity(raw),pin),"whole pinned source "+path);
    sources[path]=raw;
  }
  function count(raw,part){need(part.length>0,"nonempty whole inverse token");return raw.split(part).length-1;}
  function whole(record){
    need(sources[record.parent_path]===record.original_source,"whole physical original source "+record.parent_path);
    let raw=record.original_source;
    need(same(identity(raw),record.original)&&record.edits.length===record.stages.length,"whole inverse original extent");
    const positions=[];
    for(let i=0;i<record.edits.length;i++){
      const e=record.edits[i],s=record.stages[i];
      need(e.before&&e.after&&e.before!==e.after&&Number.isSafeInteger(e.count)&&e.count>0
        &&count(raw,e.before)===e.count&&same(identity(raw),e.input)&&same(e.input,s.input),"whole edit input/count");
      const local=[];let cursor=0;
      for(let j=0;j<e.count;j++){const at=raw.indexOf(e.before,cursor);need(at>=0,"every complete edit occurrence");
        raw=raw.slice(0,at)+e.after+raw.slice(at+e.before.length);local.push(at);positions.push([at,e.before,e.after]);cursor=at+e.after.length;}
      need(equal(local,s.positions)&&same(identity(raw),e.output)&&same(e.output,s.output),"whole edit positions/output");
    }
    need(raw===sources[record.path]&&same(identity(raw),record.derived)&&equal(positions,record.positions),"whole receiving source result");
    let reverse=raw;
    for(const [at,before,after]of positions.slice().reverse()){
      need(reverse.slice(at,at+after.length)===after,"whole exact recorded-position inverse");
      reverse=reverse.slice(0,at)+before+reverse.slice(at+after.length);
    }
    need(reverse===record.original_source,"entire recorded-position source inverse");
    reverse=raw;
    for(const edit of record.edits.slice().reverse()){
      need(count(reverse,edit.after)===edit.count,"whole global inverse count");
      reverse=reverse.split(edit.after).join(edit.before);
    }
    need(reverse===record.original_source,"entire global source inverse");
    return{path:record.path,original:record.original,current:record.derived,edits:record.edits.length,positions:positions.length,
      whole_forward_and_both_inverses_verified:true};
  }
  const reports=[];
  for(const path of [receiver+"/source-edits.json",receiver+"/workflow-edits.json",root+"/source-edits.json"]){
    const ledger=JSON.parse(sources[path]);
    need(Array.isArray(ledger.records)&&ledger.records.length>0,"whole source ledger "+path);
    reports.push(...ledger.records.map(whole));
  }
  const hostLedger=JSON.parse(sources[root+"/source-edits.json"]);
  function body(raw,name){
    const escaped=name.replace(/[.*+?^$\{\}()|[\]\\]/g,"\\$&");
    const match=new RegExp("^  (?:async )?function "+escaped+"\\(","m").exec(raw);
    need(match,"complete original named JavaScript helper "+name);
    const end=raw.indexOf("\n  }\n",match.index);
    need(end>=0,"complete original JavaScript helper boundary");
    return raw.slice(match.index,end+5);
  }
  const protectedHelpers=[];
  for(const record of hostLedger.records)for(const [name,pin]of Object.entries(record.preserved_complete_definitions||{})){
    const before=body(record.original_source,name),after=body(sources[record.path],name);
    need(before===after&&same(identity(after),pin),"whole unchanged hosted helper "+name);
    protectedHelpers.push({path:record.path,name,...pin});
  }
  const deps=JSON.parse(sources["tools/whole_payload_host_v2/dependencies.json"]);
  const codec=new Function(deps.codec.source)();
  const parseJSON=new Function(sources["tools/complete_original_job_logs_host_v1/strict-json.js"])();
  const utf8=new Function(sources["tools/complete_original_job_logs_host_v1/utf8.js"]+";return createStrictUtf8;")()();
  const streaming=new Function(sources["tools/whole_payload_host_v2/streaming-sha256.js"]+";return createStreamingSHA256;")()();
  const transport=new Function(sources[root+"/transport.js"]+";return createBoundedBundleReceiver;")()(identity,codec,parseJSON,streaming);
  const contractRaw=sources[receiver+"/source-contract.json"];
  const join=new Function(sources[root+"/join.js"]+";return createCompleteOriginalLogPartsJoin;")()(identity,parseJSON,utf8,transport,contractRaw);
  const controls=new Function(sources[root+"/controls.js"]+";return runCompleteOriginalLogPartControls;")();
  const expected=JSON.parse(sources[report]);
  let replay=null;
  if(verifyControls){
    replay=await controls(transport,identity,codec,parseJSON,utf8,join,contractRaw);
    need(equal(replay,expected),"complete finite hosted source-control report reproduction");
  }
  for(const [path,raw]of Object.entries(sources))need(await readText(path)===raw,"entire pinned source unchanged after load "+path);
  return Object.freeze({identity,parseJSON,utf8,transport,join,contractRaw,
    source_admission:{schema:"heptatorch.complete-original-job-logs.parts-host-source-admission.v1",
      status:"PASS_COMPLETE_PINNED_HOST_SOURCE_INVERSES_ONLY",complete_sources:PINS,complete_inverses:reports,
      complete_original_helpers:protectedHelpers,source_controls_replayed:verifyControls,
      source_controls_expected_identity:PINS[report],actual_capture_parts_received:false,
      native_or_Torch_executed:false,original_failure_reclassified:false},
    controls:replay});
}
