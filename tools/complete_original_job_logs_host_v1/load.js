async function loadCompleteOriginalJobLogsHost(readText, options) {
  "use strict";
  const identitySource = "\nconst K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];\nfunction utf8(s){if(typeof s!==\"string\")return s;if(!/[^\\x00-\\x7f]/.test(s)){const out=new Uint8Array(s.length);for(let i=0;i<s.length;i++)out[i]=s.charCodeAt(i);return out;}let n=0;for(const c of s){const v=c.codePointAt(0);n+=v<128?1:v<2048?2:v<65536?3:4;}const out=new Uint8Array(n);let p=0;for(const c of s){let v=c.codePointAt(0);if(v>=0xd800&&v<=0xdfff)v=0xfffd;if(v<128)out[p++]=v;else if(v<2048){out[p++]=0xc0|(v>>6);out[p++]=0x80|(v&63);}else if(v<65536){out[p++]=0xe0|(v>>12);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}else{out[p++]=0xf0|(v>>18);out[p++]=0x80|((v>>12)&63);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}}return out;}\nfunction digest(input){const a=utf8(input),n=a.length,full=Math.ceil((n+9)/64)*64,data=new Uint8Array(full);data.set(a);data[n]=128;const bits=n*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;for(let i=0;i<4;i++){data[full-8+i]=(hi>>>(24-8*i))&255;data[full-4+i]=(lo>>>(24-8*i))&255;}const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64),R=(v,k)=>(v>>>k)|(v<<(32-k));for(let o=0;o<full;o+=64){for(let i=0;i<16;i++){const p=o+i*4;W[i]=(data[p]<<24)|(data[p+1]<<16)|(data[p+2]<<8)|data[p+3];}for(let i=16;i<64;i++){const x=W[i-15],y=W[i-2];W[i]=(W[i-16]+(R(x,7)^R(x,18)^(x>>>3))+W[i-7]+(R(y,17)^R(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^(~e&g))+K[i]+W[i])>>>0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}for(const[i,v]of[a,b,c,d,e,f,g,h].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,\"0\")).join(\"\");}\nfunction identity(s){const b=utf8(s);return{bytes:b.length,sha256:digest(b)};}return{identity,digest,utf8};";
  const PINS = {
  "tools/complete_original_job_logs_host_v1/source-contract.json": {
    "bytes": 6697,
    "sha256": "82a32c4522f24b439b2db617e1655def3dbba6d1d91a6622ab014663a32d5f0d"
  },
  "tools/complete_original_job_logs_host_v1/dependencies.json": {
    "bytes": 11642,
    "sha256": "88197775b17eb7910bb0636e9810b1ba33ae2a25f0d9f5fa5d77494b5c19761f"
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
  "tools/complete_original_job_logs_host_v1/collect.js": {
    "bytes": 5499,
    "sha256": "eeeb65ce0d5fee827c5d06b587f0b59c0e2e26d08bd0d4c0ef5138d6de65866b"
  },
  "tools/complete_original_job_logs_host_v1/fixture.js": {
    "bytes": 9203,
    "sha256": "0da96653e5bbed3a1474ba3f0dbc2d893815aecc2b0fecefc38e83ff9fe1a7a9"
  },
  "tools/complete_original_job_logs_host_v1/controls.js": {
    "bytes": 12257,
    "sha256": "b87091677aace6bf236ea6216497729d07e6084ec452bca9c1b01a32b9aaa4d5"
  },
  "tools/complete_original_job_logs_host_v1/controls-result.json": {
    "bytes": 25339,
    "sha256": "7221c2397db53626255083fc91ab44b8bad38ac1c6a8c65a49f3c34b4eac54dd"
  },
  "tools/complete_original_job_logs_host_v1/collector-controls.js": {
    "bytes": 4869,
    "sha256": "3e56a3278970977fa5856bbbbe0d654bbfb96d0bfcd87e30d32822b345e6edb1"
  },
  "tools/complete_original_job_logs_host_v1/collector-controls-result.json": {
    "bytes": 1444,
    "sha256": "add3c454909826f2897e1ce26192b899a0f73ebc728b145aeb4d4dc1b835c6c3"
  },
  "tools/complete_original_job_logs_host_v1/producer-sources.json": {
    "bytes": 108149,
    "sha256": "dc78c5c6860e0655c30d8046d12fc22ea6da80518eed6dd86578016afc49700d"
  },
  "tools/complete_original_job_logs_host_v1/source-edits.json": {
    "bytes": 154842,
    "sha256": "38de381e7db40aa6fe6aa658a7eb1e633d51b88bdc3bc1a898b0fa724ebd1d3d"
  },
  "tools/complete_original_job_logs_host_v1/README.md": {
    "bytes": 7213,
    "sha256": "9d016a545b915cf14d103ce8f3f0df130bb25b7407f4a3b4e8d10fada9adbb9e"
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
  "tools/whole_payload_host_v2/receive.js": {
    "bytes": 50335,
    "sha256": "6ca3c2f5d0b01811616042a22cb925a6def433b6f5ef8be9c447199b4d41ee65"
  },
  "tools/whole_payload_host_v2/dependencies.json": {
    "bytes": 11642,
    "sha256": "88197775b17eb7910bb0636e9810b1ba33ae2a25f0d9f5fa5d77494b5c19761f"
  }
};
  const BASE = "tools/complete_original_job_logs_host_v1/";
  function need(ok, why) { if (!ok) throw new Error(why); }
  const {identity} = new Function(identitySource)();
  function same(raw, expected, why) {
    const actual = identity(raw);
    need(actual.bytes === expected.bytes && actual.sha256 === expected.sha256, why);
  }
  function equal(a,b) {
    if(a===b)return true;
    if(a===null||b===null||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;
    const x=Object.keys(a).sort(),y=Object.keys(b).sort();
    return x.length===y.length&&x.every((key,i)=>key===y[i]&&equal(a[key],b[key]));
  }
  need(typeof readText === "function", "complete exact source reader");
  if(options===undefined)options={};
  need(options && typeof options === "object" && !Array.isArray(options)
    && Object.keys(options).every(key => key === "verifyControls")
    && (options.verifyControls === undefined || typeof options.verifyControls === "boolean"),
    "exact source-control option");
  const names=Object.keys(PINS),results=await Promise.allSettled(names.map(path=>readText(path))),sources={};
  for(let i=0;i<names.length;i++){
    const item=results[i];need(item.status==="fulfilled"&&typeof item.value==="string","complete source read "+names[i]);
    same(item.value,PINS[names[i]],"whole fixed source "+names[i]);sources[names[i]]=item.value;
  }
  const d=JSON.parse(sources[BASE+"dependencies.json"]);
  need(d.identity.source===identitySource,"whole reviewed identity factory");
  for(const name of ["identity","codec","lossless_json"])same(d[name].source,d[name].identity,"whole dependency factory "+name);
  const codec=new Function(d.codec.source)(),parseJSON=new Function(sources[BASE+"strict-json.js"])(),
    utf8=new Function("return "+sources[BASE+"utf8.js"])()();
  const hostRaw=sources[BASE+"source-contract.json"],host=parseJSON(hostRaw).value,
    snapshots=parseJSON(sources[BASE+"producer-sources.json"]).value,
    ledger=parseJSON(sources[BASE+"source-edits.json"]).value;
  need(ledger.schema==="heptatorch.complete-original-job-logs-host.whole-source-edits.v1"
    &&ledger.shared_receiver_modified===false&&ledger.shared_member_whitelist_modified===false,"exact whole derivation scope");
  need(snapshots.ref===host.receiving.head
    &&equal(snapshots.identities,host.complete_capture_source_pins)
    &&equal(Object.keys(snapshots.complete_sources).sort(),Object.keys(host.complete_capture_source_pins).sort()),
    "all complete fixed capture-source snapshots");
  for(const[path,fact]of Object.entries(host.complete_capture_source_pins)){
    same(snapshots.complete_sources[path],fact,"complete producer snapshot "+path);
    need(snapshots.complete_sources[path]===sources[path],"snapshot equals entire physical fixed capture source");
  }
  need(ledger.original_receiver.complete_source===sources[ledger.original_receiver.path],
    "entire actual original receiver source");
  same(ledger.original_receiver.complete_source,ledger.original_receiver.identity,"original receiver identity");
  same(sources[ledger.current_receiver.path],ledger.current_receiver.identity,"whole current receiver identity");
  need(ledger.strict_json.original_complete_source===d.lossless_json.source,"entire original lossless JSON factory");
  need(sources["tools/whole_payload_host_v2/dependencies.json"]===sources[BASE+"dependencies.json"],
    "entire shared dependency file unchanged");
  function occurrences(text,fragment){
    need(typeof fragment==="string"&&fragment.length>0,"nonempty whole inverse fragment");
    const rows=[];let at=0;while((at=text.indexOf(fragment,at))!==-1){rows.push(at);at+=fragment.length;}return rows;
  }
  function inverse(original,current,edits,label){
    need(Array.isArray(edits)&&edits.length>0,"complete original edit set "+label);
    let text=original;
    for(const edit of edits){
      same(text,edit.input,"whole stage input "+label);
      same(edit.before,edit.before_identity,"whole before fragment "+label);
      same(edit.after,edit.after_identity,"whole after fragment "+label);
      const at=occurrences(text,edit.before);need(equal(at,edit.positions_before)&&at.length===1,"exact whole forward offset "+label);
      text=text.slice(0,at[0])+edit.after+text.slice(at[0]+edit.before.length);
      same(text,edit.output,"whole stage output "+label);
      need(equal(occurrences(text,edit.after),edit.positions_after)
        &&equal(edit.positions,edit.positions_after),"exact inverse recorded offsets "+label);
    }
    need(text===current,"entire derived current file "+label);
    let positional=current,global=current;
    for(const edit of edits.slice().reverse()){
      same(positional,edit.output,"whole reverse stage "+label);
      const at=edit.positions[0];need(positional.slice(at,at+edit.after.length)===edit.after,"exact reverse body "+label);
      positional=positional.slice(0,at)+edit.before+positional.slice(at+edit.after.length);
      same(positional,edit.input,"whole restored stage "+label);
      need(occurrences(global,edit.after).length===1,"unique complete global inverse "+label);
      global=global.replace(edit.after,edit.before);
    }
    need(positional===original&&global===original,"entire physical original restored by both inverses "+label);
    return {edits:edits.length,positions:edits.reduce((n,e)=>n+e.positions.length,0),
      complete_forward:true,complete_position_reverse:true,complete_global_reverse:true};
  }
  const receiverInverse=inverse(ledger.original_receiver.complete_source,sources[BASE+"receive.js"],
    ledger.receiver_edits,"receiver");
  const jsonInverse=inverse(ledger.strict_json.original_complete_source,sources[BASE+"strict-json.js"],
    ledger.strict_json.edits,"strict JSON");
  for(const row of ledger.complete_unchanged_helpers){
    same(row.complete_body,row.identity,"complete original helper "+row.name);
    need(occurrences(ledger.original_receiver.complete_source,row.complete_body).length===1
      &&occurrences(sources[BASE+"receive.js"],row.complete_body).length===1,"whole unchanged helper "+row.name);
  }
  const createReceiver=new Function("return "+sources[BASE+"receive.js"])(),
    receiver=createReceiver(identity,codec,parseJSON,utf8,hostRaw),
    createCollector=new Function("return "+sources[BASE+"collect.js"])(),
    collector=createCollector(identity,utf8,parseJSON,receiver.receive,hostRaw),
    createFixture=new Function("return "+sources[BASE+"fixture.js"])(),
    fixture=createFixture(identity,utf8,hostRaw,sources[host.capture_contract.path]),
    createControls=new Function("return "+sources[BASE+"controls.js"])(),
    controls=createControls(identity,utf8,fixture,receiver.receive),
    collectorControls=new Function("return "+sources[BASE+"collector-controls.js"])();
  async function runControls(){
    const main=controls.all(),collect=await collectorControls(createCollector,identity,utf8,parseJSON,
      receiver.receive,hostRaw,sources[host.capture_contract.path],fixture);
    need(equal(main,parseJSON(sources[BASE+"controls-result.json"]).value),"entire finite synthetic receiver result reproduced");
    need(equal(collect,parseJSON(sources[BASE+"collector-controls-result.json"]).value),"entire finite synthetic collector result reproduced");
    return {receiver:main,collector:collect};
  }
  const proof={schema:"heptatorch.complete-original-job-logs-host.source-readback.v1",
    status:"PASS_COMPLETE_HOST_SOURCE_BYTES_AND_WHOLE_INVERSES",
    complete_source_files:names.length,complete_source_pins:PINS,
    whole_receiver_inverse:receiverInverse,whole_JSON_factory_inverse:jsonInverse,
    complete_unchanged_helpers:ledger.complete_unchanged_helpers.length,
    complete_capture_sources:Object.keys(host.complete_capture_source_pins).length,
    shared_receiver_and_whitelist_unchanged:true,controls_replayed:options.verifyControls===true,
    actual_original_logs_received:false,native_or_Torch_executed:false,application_qualified:false};
  const finite=options.verifyControls?await runControls():null;
  return {source_proof:proof,finite_controls:finite,receive:receiver.receive,collect:collector.collect,runControls};
}
