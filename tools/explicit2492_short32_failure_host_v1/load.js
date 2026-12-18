async function loadShort32FailureHost(readText,options) {
  "use strict";
  const {verifyControls=false,readOriginalText=null}=options||{};
  if(typeof readText!=="function")throw Error("complete immutable source reader callback");
  const identity=(()=>{
const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
function utf8(s){if(typeof s!=="string")return s;if(!/[^\x00-\x7f]/.test(s)){const out=new Uint8Array(s.length);for(let i=0;i<s.length;i++)out[i]=s.charCodeAt(i);return out;}let n=0;for(const c of s){const v=c.codePointAt(0);n+=v<128?1:v<2048?2:v<65536?3:4;}const out=new Uint8Array(n);let p=0;for(const c of s){let v=c.codePointAt(0);if(v>=0xd800&&v<=0xdfff)v=0xfffd;if(v<128)out[p++]=v;else if(v<2048){out[p++]=0xc0|(v>>6);out[p++]=0x80|(v&63);}else if(v<65536){out[p++]=0xe0|(v>>12);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}else{out[p++]=0xf0|(v>>18);out[p++]=0x80|((v>>12)&63);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}}return out;}
function digest(input){const a=utf8(input),n=a.length,full=Math.ceil((n+9)/64)*64,data=new Uint8Array(full);data.set(a);data[n]=128;const bits=n*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;for(let i=0;i<4;i++){data[full-8+i]=(hi>>>(24-8*i))&255;data[full-4+i]=(lo>>>(24-8*i))&255;}const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64),R=(v,k)=>(v>>>k)|(v<<(32-k));for(let o=0;o<full;o+=64){for(let i=0;i<16;i++){const p=o+i*4;W[i]=(data[p]<<24)|(data[p+1]<<16)|(data[p+2]<<8)|data[p+3];}for(let i=16;i<64;i++){const x=W[i-15],y=W[i-2];W[i]=(W[i-16]+(R(x,7)^R(x,18)^(x>>>3))+W[i-7]+(R(y,17)^R(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^(~e&g))+K[i]+W[i])>>>0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}for(const[i,v]of[a,b,c,d,e,f,g,h].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,"0")).join("");}
function identity(s){const b=utf8(s);return{bytes:b.length,sha256:digest(b)};}return{identity,digest,utf8};})().identity;
  const PINS={
  "tools/explicit2492_short32_failure_recovery_v1/recover.py": {
    "bytes": 51045,
    "sha256": "b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"
  },
  "tools/explicit2492_short32_failure_recovery_v1/part.py": {
    "bytes": 20233,
    "sha256": "d060c053d9caabb86192fa8d0dddf31190056842e54e96172fae63f108bbe58d"
  },
  "tools/explicit2492_short32_failure_recovery_v1/source-contract.json": {
    "bytes": 104606,
    "sha256": "0c34034189b510a52a0b46d17095ac528a30ee630b444b196895dcccf60783e4"
  },
  "tools/explicit2492_short32_failure_recovery_v1/source-edits.json": {
    "bytes": 136895,
    "sha256": "118a302aff1b7286991955757a90afd925382c130d7a74a02ffb880d498c7b0f"
  },
  "tools/explicit2492_short32_failure_recovery_v1/workflow-edits.json": {
    "bytes": 35077,
    "sha256": "81e62fc74064ef9949550452593314cdc6f21f1df0aa307859da169973ceab05"
  },
  "tools/explicit2492_short32_failure_recovery_v1/README.md": {
    "bytes": 5648,
    "sha256": "c37db2fea30ffda50b2d4bd9f8a94a25b783070b98704ed768fd7c82fa1ef7ba"
  },
  ".github/workflows/hia-explicit2492-short32-failure-recovery.yml": {
    "bytes": 22987,
    "sha256": "ff338085702d0c0cef605d51c11d76b87b71ff86c3555893b8fbfb56c65c4930"
  },
  "tools/explicit2492_companion_failure_recovery_v1/recover.py": {
    "bytes": 38994,
    "sha256": "fa14d3996a93bcc75df2e765d27bd65eb7ea41883937269284800ff7054b9b29"
  },
  ".github/workflows/hia-explicit2492-companion-failure-recovery.yml": {
    "bytes": 3608,
    "sha256": "5a643989299cf9c1f59513fcb89a600e6edc1dad79824073547e6f71c309cefa"
  },
  "tools/whole_payload_host_v2/dependencies.json": {
    "bytes": 11642,
    "sha256": "88197775b17eb7910bb0636e9810b1ba33ae2a25f0d9f5fa5d77494b5c19761f"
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
  "tools/complete_original_job_logs_parts_host_v1/transport.js": {
    "bytes": 45112,
    "sha256": "c2f5a8ffa4d08f7ed126fc2912069f7d96b1ae5fcc326e1151fa2db0ba785bf1"
  },
  "reports/explicit2492_short32_failure_recovery_v1/actual-original-archive-receipt.json": {
    "bytes": 1947,
    "sha256": "821699ffd9f7bf505b492a77ad0e6eec340ec2380bc1ab4122a1d0a33d4a93d4"
  },
  "reports/explicit2492_short32_failure_recovery_v1/actual-preparation-input-capsule.json": {
    "bytes": 200857,
    "sha256": "e6cf5cd91a5518366e438d47edac7918911270293106e2bbbe2cd59b74e0b8d8"
  },
  "reports/explicit2492_short32_failure_recovery_v1/host-independent-rebound-counterexample.json": {
    "bytes": 271224,
    "sha256": "a18842b076edd3747cc4ee6ceac3ed2fc4eac59dfd84d97283e6207d378ab0b7"
  },
  "tools/explicit2492_short32_failure_host_v1/transport.js": {
    "bytes": 54859,
    "sha256": "338aaaa42d552d2c99731463aec55b98e652c1c3d1f959a0dac9d6a4b427bb76"
  },
  "tools/explicit2492_short32_failure_host_v1/controls.js": {
    "bytes": 14195,
    "sha256": "48fca4ccf0fa50d38e0b06055ecc67d3b7a4132520391344a0cb5a440a07776a"
  },
  "tools/explicit2492_short32_failure_host_v1/source-edits.json": {
    "bytes": 268147,
    "sha256": "acfd0ea9db8d4fcd35f16aa9acbde9c707beba25194295779448ab216a029695"
  },
  "tools/explicit2492_short32_failure_host_v1/actual-input-template.json": {
    "bytes": 3096,
    "sha256": "81cd36d5841b5bc1d224f3f5d5c819e42a908b7a35fa5f122f0e01b0fc9df25e"
  },
  "tools/explicit2492_short32_failure_host_v1/README.md": {
    "bytes": 8806,
    "sha256": "2f41109b39d7615fd76987bca778aa38e9a578aefb9874ea7b9cd0e5bcccd580"
  },
  "tools/explicit2492_short32_failure_host_v1/source-contract.json": {
    "bytes": 20532,
    "sha256": "64b26be25aec51de5289f2282376b9b5dafe78114a7b39c7d260b44372724cda"
  },
  "reports/explicit2492_short32_failure_recovery_v1/host-source-controls.json": {
    "bytes": 12826,
    "sha256": "3a2bf10c7b1a1cad36d7f982feb58c4d66e5c2d472d2ef38d3ee1a9b90d7d8f8"
  }
};
  const root="tools/explicit2492_short32_failure_host_v1",receiver="tools/explicit2492_short32_failure_recovery_v1",report="reports/explicit2492_short32_failure_recovery_v1/host-source-controls.json";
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
  for(const path of [root+"/source-edits.json"]){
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
  const transport=new Function(sources[root+"/transport.js"]+";return createShort32FailureReceiver;")()(identity,codec,parseJSON,streaming);
  const contractRaw=sources[receiver+"/source-contract.json"];
  const hostContract=JSON.parse(sources[root+"/source-contract.json"]);
  need(equal(transport.profiles.short32FailureV1.completeProductionPins,hostContract.complete_receiver_production_pins)
    && equal(transport.profiles.short32FailureV1.completeInputPins,hostContract.complete_receiving_source_gate_pins)
    && same(identity(contractRaw),hostContract.receiver_contract),"entire receiver production/gate/profile closure");
  const receiptSource=hostContract.actual_archive_receipt_source;
  need(receiptSource && receiptSource.path==="reports/explicit2492_short32_failure_recovery_v1/actual-original-archive-receipt.json"
    &&same(identity(sources[receiptSource.path]),{bytes:receiptSource.bytes,sha256:receiptSource.sha256}),
    "complete fixed original archive receipt is an immutable receiving source");
  const fixedReceipt=parseJSON(sources[receiptSource.path]).value;
  need(Object.keys(fixedReceipt).length===21
    &&same(transport.profiles.short32FailureV1.archiveReceiptIdentity,
      {bytes:receiptSource.bytes,sha256:receiptSource.sha256})
    &&same(transport.profiles.short32FailureV1.archiveReceiptIdentity,hostContract.immutable_actual_archive_receipt_identity)
    &&fixedReceipt.complete_file_payload_identities===transport.profiles.short32FailureV1.originalCompleteFilePayloadIdentities
    &&fixedReceipt.complete_file_payload_identities===receiptSource.original_complete_file_payload_identities
    &&fixedReceipt.complete_members===receiptSource.original_complete_members
    &&receiptSource.whole_original_manifest_bytes_received===false
    &&receiptSource.whole_original_archive_received===false,
    "whole fixed original receipt binds the actual complete-file census without claiming archive-byte receipt");
  const expectedPins={...hostContract.fixed_inputs,...hostContract.local_sources,
    [root+"/source-contract.json"]:identity(sources[root+"/source-contract.json"]),
    [report]:{bytes:hostContract.finite_control_report.bytes,sha256:hostContract.finite_control_report.sha256}};
  need(equal(PINS,expectedPins),"every complete fixed and local source pin exactly once");
  const controls=new Function(sources[root+"/controls.js"]+";return runShort32FailureHostControls;")();
  const expected=JSON.parse(sources[report]);
  let replay=null;
  const originalControlSources=Object.create(null),originalControlReadbacks=[];
  if(verifyControls){
    need(typeof readOriginalText==="function","explicit immutable original-source reader for finite controls");
    const receiverContract=parseJSON(contractRaw).value,rule=hostContract.original_control_sources;
    need(rule.ref===receiverContract.run_head&&rule.archive_prefix==="workspace/"
      &&equal(rule.complete_archived_source_pins,receiverContract.source_pins),
      "entire original archived-source fixture map and fixed failed head");
    for(const [member,pin]of Object.entries(rule.complete_archived_source_pins)){
      need(member.startsWith(rule.archive_prefix),"exact original workspace source prefix");
      const path=member.slice(rule.archive_prefix.length),before=await readOriginalText(path,rule.ref);
      need(typeof before==="string"&&same(identity(before),pin),"every whole original finite-control source "+path);
      originalControlSources[member]=before;
      originalControlReadbacks.push({path,member,ref:rule.ref,...pin});
    }
    const currentControlSources=Object.create(null);
    for(const [path,pin]of Object.entries(receiverContract.receiver_inputs)){
      need(typeof sources[path]==="string"&&same(identity(sources[path]),pin),"complete current finite-control receiver input");
      currentControlSources[path]=sources[path];
    }
    replay=await controls(transport,identity,codec,parseJSON,utf8,contractRaw,originalControlSources,currentControlSources,
      sources["reports/explicit2492_short32_failure_recovery_v1/actual-preparation-input-capsule.json"],
      sources["reports/explicit2492_short32_failure_recovery_v1/host-independent-rebound-counterexample.json"]);
    need(equal(replay,expected),"complete finite hosted source-control report reproduction");
    for(const row of originalControlReadbacks)
      need(await readOriginalText(row.path,row.ref)===originalControlSources[row.member],
        "complete original control source unchanged after replay "+row.path);
  }
  for(const [path,raw]of Object.entries(sources))need(await readText(path)===raw,"entire pinned source unchanged after load "+path);
  return Object.freeze({identity,parseJSON,utf8,transport,contractRaw,
    source_admission:{schema:"heptatorch.explicit2492.short32-failure-host-source-admission.v1",
      status:"PASS_COMPLETE_PINNED_HOST_SOURCE_INVERSES_ONLY",complete_sources:PINS,complete_inverses:reports,
      complete_original_helpers:protectedHelpers,source_controls_replayed:verifyControls,
      complete_original_control_source_readbacks:originalControlReadbacks,
      source_controls_expected_identity:PINS[report],
      receiver_production_pins:hostContract.complete_receiver_production_pins,
      actual_preparation_received:false,actual_parts_received:0,actual_payload_received:false,
      native_or_Torch_executed:false,original_failure_reclassified:false,public_qualification:"HOLD"},
    controls:replay});
}
