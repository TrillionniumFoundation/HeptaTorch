async function loadShortEntryDiscoveryHost(readText) {
  "use strict";
  const identitySource = "\nconst K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];\nfunction utf8(s){if(typeof s!==\"string\")return s;if(!/[^\\x00-\\x7f]/.test(s)){const out=new Uint8Array(s.length);for(let i=0;i<s.length;i++)out[i]=s.charCodeAt(i);return out;}let n=0;for(const c of s){const v=c.codePointAt(0);n+=v<128?1:v<2048?2:v<65536?3:4;}const out=new Uint8Array(n);let p=0;for(const c of s){let v=c.codePointAt(0);if(v>=0xd800&&v<=0xdfff)v=0xfffd;if(v<128)out[p++]=v;else if(v<2048){out[p++]=0xc0|(v>>6);out[p++]=0x80|(v&63);}else if(v<65536){out[p++]=0xe0|(v>>12);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}else{out[p++]=0xf0|(v>>18);out[p++]=0x80|((v>>12)&63);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}}return out;}\nfunction digest(input){const a=utf8(input),n=a.length,full=Math.ceil((n+9)/64)*64,data=new Uint8Array(full);data.set(a);data[n]=128;const bits=n*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;for(let i=0;i<4;i++){data[full-8+i]=(hi>>>(24-8*i))&255;data[full-4+i]=(lo>>>(24-8*i))&255;}const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64),R=(v,k)=>(v>>>k)|(v<<(32-k));for(let o=0;o<full;o+=64){for(let i=0;i<16;i++){const p=o+i*4;W[i]=(data[p]<<24)|(data[p+1]<<16)|(data[p+2]<<8)|data[p+3];}for(let i=16;i<64;i++){const x=W[i-15],y=W[i-2];W[i]=(W[i-16]+(R(x,7)^R(x,18)^(x>>>3))+W[i-7]+(R(y,17)^R(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^(~e&g))+K[i]+W[i])>>>0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}for(const[i,v]of[a,b,c,d,e,f,g,h].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,\"0\")).join(\"\");}\nfunction identity(s){const b=utf8(s);return{bytes:b.length,sha256:digest(b)};}return{identity,digest,utf8};";
  const {identity}=new Function(identitySource)();
  const PINS = {
  "tools/current_runtime/linker_short_entry_discovery_host_v1/receive.js": {
    "bytes": 40013,
    "sha256": "9d5e6944a7c454a16934cd60f19f317ea39315979790d25efb296e648cb52c00"
  },
  "tools/current_runtime/linker_short_entry_discovery_host_v1/collect.js": {
    "bytes": 4729,
    "sha256": "58a4938f798b3356504069b63a11c9b4946d7ca26bea9ca43f463c9e2a75c019"
  },
  "tools/current_runtime/linker_short_entry_discovery_host_v1/git-blob-store.js": {
    "bytes": 4329,
    "sha256": "cc62822e752d1785bf73011141ddbc202e74361c942487e4e4a59e7888d6099b"
  },
  "tools/current_runtime/linker_short_entry_discovery_host_v1/source-contract.json": {
    "bytes": 33949,
    "sha256": "d3660cb61b5506025aaf4627d4d7328de3de534316d41f9a9a3ab8fa4de32d60"
  },
  "tools/current_runtime/linker_short_entry_discovery_host_v1/dependencies.json": {
    "bytes": 11642,
    "sha256": "88197775b17eb7910bb0636e9810b1ba33ae2a25f0d9f5fa5d77494b5c19761f"
  },
  "tools/current_runtime/linker_short_entry_discovery_host_v1/strict-json.js": {
    "bytes": 2852,
    "sha256": "92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"
  },
  "tools/current_runtime/linker_short_entry_discovery_host_v1/utf8.js": {
    "bytes": 2921,
    "sha256": "8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"
  },
  "tools/current_runtime/linker_short_entry_discovery_host_v1/source-edits.json": {
    "bytes": 116796,
    "sha256": "51de137b137adaecddc0970f634da006a0ada7d6dc7a26690d8d75cbd1b89771"
  },
  "tools/current_runtime/linker_short_entry_v1/entry-guard.hepta": {
    "bytes": 1813,
    "sha256": "801523f9f2b58e46f8e1c237a79a0c70260a5b4211dccb91b3df65d8705b1878"
  },
  "tools/current_runtime/linker_short_entry_v1/source.py": {
    "bytes": 5983,
    "sha256": "e3bc4937a1ca1c89650f613c7b6b8f2a4b55bad06fba439d71cce6e354a2865d"
  },
  "tools/current_runtime/linker_short_entry_v1/build.py": {
    "bytes": 9810,
    "sha256": "0f7b65fd026a2c4531058ea0b1a01cf69294e49e342da8bc71e66c7ca38ff53d"
  },
  "tools/current_runtime/linker_short_entry_v1/check.py": {
    "bytes": 10629,
    "sha256": "d36781ab82b9c84f90bd9b1a7ec39541c109a9709152d403088e5a78fcff412d"
  },
  "tools/current_runtime/linker_short_entry_v1/source-edits.json": {
    "bytes": 341363,
    "sha256": "50fda714aa9e904e5f0b34ce6c56a94fc63f0a6e45fcab30ac2f91df32c3b953"
  },
  "tools/current_runtime/linker_short_entry_v1/guard-controls.js": {
    "bytes": 7120,
    "sha256": "23cbfbeeb83ba9cc6ab79eeb1e2a48bd5e5d380b01a2b88599408fbad0c171b2"
  },
  "tools/current_runtime/linker_short_entry_v1/guard-controls-run.cjs": {
    "bytes": 5432,
    "sha256": "e698e9a9c21ed7f7dcf8ec43bc703248caadc55e5212454e462762b41cfca320"
  },
  "tools/current_runtime/linker_short_entry_v1/README.md": {
    "bytes": 2731,
    "sha256": "168b65118d83c63e8ac5e4465a783cd7f91f5d889947bcbdacddcdc995ca149a"
  },
  "tools/current_runtime/linker_short_entry_v1/source-contract.json": {
    "bytes": 4130,
    "sha256": "3088d1a3dcd803849fed6bf66c9058507f23ac669234e46ee04c4969f7e539f4"
  },
  "tools/current_runtime/linker_short_entry_v1/discovery.py": {
    "bytes": 28495,
    "sha256": "8f90b988ec47ad6ccbc925177e83de31bd9bbb3120149e4bd1bae13ca30a935b"
  },
  "tools/current_runtime/linker_short_entry_v1/discovery-source-edits.json": {
    "bytes": 102219,
    "sha256": "c82608bd0082dd1b2326841a4d0ad5f57ee24be6d26d07cf9b999d5e84c1a201"
  },
  ".github/workflows/hia-linker-short-entry-discovery.yml": {
    "bytes": 38776,
    "sha256": "ce89a9e688dc1affea1f662f751dc630d3cf39a5776d739cdecf1ebf88b67705"
  },
  ".github/workflows/hia-linker-short-entry-discovery-edits.json": {
    "bytes": 563600,
    "sha256": "6d2120e956cca339672452921d73e59f4f93a17892a711ee3b736c869aadb5f7"
  },
  "tools/whole_payload_host_v2/receive.js": {
    "bytes": 50335,
    "sha256": "6ca3c2f5d0b01811616042a22cb925a6def433b6f5ef8be9c447199b4d41ee65"
  },
  "tools/whole_payload_host_v2/dependencies.json": {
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
  }
};
  const PREFIX = "tools/current_runtime/linker_short_entry_discovery_host_v1/";
  const need=(ok,message)=>{if(!ok)throw Error(message);};
  need(typeof readText==="function","whole fixed source reader");
  const source=Object.create(null), names=Object.keys(PINS);
  const fetched=await Promise.allSettled(names.map(async path=>{
    const raw=await readText(path);need(typeof raw==="string","entire source text "+path);
    const got=identity(raw),expected=PINS[path];
    need(got.bytes===expected.bytes&&got.sha256===expected.sha256,"whole exact fixed source "+path);
    return {path,raw};
  }));
  const failures=[];
  for(let i=0;i<fetched.length;i++) {
    const row=fetched[i];
    if(row.status==="rejected")failures.push({path:names[i],error:String(row.reason?.message||row.reason)});
    else source[row.value.path]=row.value.raw;
  }
  need(failures.length===0,"complete fixed source set: "+JSON.stringify(failures));
  const at=name=>source[PREFIX+name];
  const parseJSON=new Function(at("strict-json.js"))();
  const ledger=parseJSON(at("source-edits.json")).value;
  const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
  need(ledger.schema==="heptatorch.linker-short-entry.discovery-host.whole-source-ledger.v1",
    "whole source ledger schema");
function wholeInverse(r,raw){
 const need=(v,m)=>{if(!v)throw Error(m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(typeof r.original_source==="string"&&eq(identity(r.original_source),r.original),"whole original identity");
 let current=r.original_source,flat=[],stages=[];
 need(r.edits.length===r.stages.length,"complete stage census");
 for(let k=0;k<r.edits.length;k++){
  const e=r.edits[k],s=r.stages[k];need(typeof e.before==="string"&&e.before.length&&typeof e.after==="string"&&e.after.length&&e.before!==e.after,"whole exact edit");
  need(eq(identity(current),e.input)&&eq(e.input,s.input),"whole stage input");
  const at=[];let p=current.indexOf(e.before);while(p>=0){at.push(p);p=current.indexOf(e.before,p+e.before.length);}
  need(at.length===e.count,"whole occurrence census");
  const expected=at.map((p,i)=>p+i*(e.after.length-e.before.length));need(eq(expected,s.positions),"exact sequential occurrence coordinates");
  const original=current,global=current.split(e.before).join(e.after);
  for(const pos of expected){need(current.slice(pos,pos+e.before.length)===e.before,"complete original interval");current=current.slice(0,pos)+e.after+current.slice(pos+e.before.length);flat.push([pos,e.before,e.after]);}
  need(current===global&&eq(identity(current),e.output)&&eq(e.output,s.output),"whole two independent forwards");
  let inverse=current;for(const pos of expected.slice().reverse()){need(inverse.slice(pos,pos+e.after.length)===e.after,"complete inverse interval");inverse=inverse.slice(0,pos)+e.before+inverse.slice(pos+e.after.length);}
  need(inverse===original&&current.split(e.after).length-1===e.count&&current.split(e.after).join(e.before)===original,"two entire stage inverses");
  stages.push({label:e.label,input:e.input,output:e.output,count:e.count,original_positions:at,sequential_positions:expected,complete_forward_and_two_inverses:true});
 }
 need(current===raw&&eq(identity(raw),r.derived)&&eq(flat,r.positions),"complete final raw and all recorded edit coordinates");
 let inverse=raw;for(const[pos,before,after]of flat.slice().reverse()){need(inverse.slice(pos,pos+after.length)===after,"whole inverse current interval");inverse=inverse.slice(0,pos)+before+inverse.slice(pos+after.length);}
 need(inverse===r.original_source,"whole final positional inverse");
 let global=raw;for(const e of r.edits.slice().reverse()){need(global.split(e.after).length-1===e.count,"whole final inverse occurrence census");global=global.split(e.after).join(e.before);}need(global===r.original_source,"whole final global inverse");
 return {path:r.path,parent_path:r.parent_path,original:r.original,derived:r.derived,edits:r.edits.length,positions:flat.length,stages,complete_forward_and_two_whole_inverses:true};
}
  const decoder=ledger.complete_decoder, refinement=ledger.authored_receiver_refinements;
  let decoderRaw=decoder.original_source;
  for(const edit of decoder.edits)decoderRaw=decoderRaw.split(edit.before).join(edit.after);
  const decoderProof=wholeInverse(decoder,decoderRaw);
  const receiverProof=wholeInverse(refinement,at("receive.js"));
  need(at("receive.js").split(decoderRaw).length-1===1,"one entire derived original decoder");
  const parent=ledger.whole_parent_receiver;
  need(source[parent.path]===parent.complete_source&&same(identity(parent.complete_source),parent.identity),
    "whole original parent source");
  const helpers=ledger.complete_original_helper_block;
  need(same(identity(helpers.complete_body),helpers.identity)
    && at("receive.js").split(helpers.complete_body).length-1===1,
    "complete reviewed helper grouping in derived receiver");
  const originalHelpers=helpers.complete_body.match(/^  function [A-Za-z_][A-Za-z0-9_]*\([\s\S]*?^  \}\n/gm);
  need(originalHelpers&&originalHelpers.join("")===helpers.complete_body&&originalHelpers.length===8,
    "eight complete original helper definitions");
  need(JSON.stringify(originalHelpers.map(body=>body.match(/^  function ([^(]+)/)[1]))
    ===JSON.stringify(helpers.original_function_names),"exact original helper names and order");
  for(const body of originalHelpers)
    need(source[parent.path].split(body).length-1===1&&at("receive.js").split(body).length-1===1,
      "entire original helper unchanged at its original individual location");
  for(const [entry,name] of [
    ["complete_original_dependency_copy","dependencies.json"],
    ["copied_strict_JSON","strict-json.js"],["copied_UTF8","utf8.js"]]) {
    const original=ledger[entry];
    need(source[original.path]===at(name)&&same(identity(at(name)),original.identity),
      "entire original unchanged dependency "+name);
  }
  for(const row of ledger.whole_producer_source_files)
    need(same(identity(source[row.path]),{bytes:row.bytes,sha256:row.sha256}),
      "whole original producer source "+row.path);
  need(ledger.whole_producer_source_files.length===13,
    "all thirteen original dedicated discovery producer sources");
  for(const [entry,name] of [["complete_receiver","receive.js"],["complete_collector","collect.js"],
    ["complete_blob_store","git-blob-store.js"]])
    need(same(identity(at(name)),ledger[entry]),"whole reviewed executable "+name);
  const kit={contractRaw:at("source-contract.json"),dependenciesRaw:at("dependencies.json"),
    strictJsonRaw:at("strict-json.js"),utf8Raw:at("utf8.js")};
  const host=new Function("return "+at("receive.js"))()(kit);
  const utf8=new Function("return "+at("utf8.js"))()();
  const deps=JSON.parse(at("dependencies.json")),codec=new Function(deps.codec.source)();
  const collect=new Function("return "+at("collect.js"))()(host,identity,utf8);
  const createStore=new Function("return "+at("git-blob-store.js"))();
  const proof=Object.freeze({schema:"heptatorch.linker-short-entry.discovery-host.loader.v1",
    status:"PASS_COMPLETE_FIXED_SOURCES_AND_WHOLE_SOURCE_INVERSES",
    complete_fixed_sources:names.length,whole_source_identities:PINS,
    whole_inverse_results:{decoder:decoderProof,receiver:receiverProof},
    actual_original_job_log_received:false,actual_candidate_identity:null,
    native_or_Torch_executed:false,application_qualified:false});
  return Object.freeze({host,collect,createGitBlobEnvelopeStore:io=>createStore(io,identity,codec,parseJSON),
    proof,identity,utf8});
}
