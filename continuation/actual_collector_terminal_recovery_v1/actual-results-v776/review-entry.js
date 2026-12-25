"use strict";
async function runPinnedHeavisideObservedReview(IO,H){
const pins={
  "capture": {
    "path": "continuation/actual_collector_terminal_recovery_v1/activation-v625/d0c8da938b08c36d0ff547a9e0c86bf62595d744/159807995699capture.json",
    "blob_sha": "43a294e7ab35edfb9918079c2d7ae5998b8612f6",
    "bytes": 7961,
    "sha256": "15c900ed5ef24039a11fbc484611f4d91010e78bc345a84dccdc72a929b9c159"
  },
  "review": {
    "path": "continuation/actual_collector_terminal_recovery_v1/actual-results-v776/review_heaviside.js",
    "blob_sha": "7c802265dcc58c576ede77738d3ac9f46ffb0be0",
    "bytes": 14768,
    "sha256": "0e624d9e08af5e3f11a7320291be34ff71cc5245eaf1857888ca9d91fd4203a2"
  },
  "decoder": {
    "path": "continuation/actual_collector_terminal_recovery_v1/whole-binary-frame-v1/decode.js",
    "blob_sha": "c68f14a0fbaecd5320ea9d30a325b64d85ce5265",
    "bytes": 4185,
    "sha256": "6f8ed4009b8f6f57a17681369bafbfbbf29a74e8ea6eb9e1950740bef5dd43b8"
  },
  "codec": {
    "blob_sha": "d71afe3c33ec76534d196951a98409513fd7d636",
    "bytes": 9309,
    "sha256": "be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"
  },
  "metadata": {
    "path": "continuation/actual_collector_terminal_recovery_v1/strict-terminal-metadata-v1/read_metadata.js",
    "blob_sha": "245991b2ea3f21d6c48d242f0256fbf18853de04",
    "bytes": 713,
    "sha256": "b7a41db5615a7dc1974277a82f846ab62998046bbc74d76c4763f2e0bdfbaa4a"
  }
};
const same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
async function read(p){const s=await IO.read(p);if(!same(H.identity(s),p))throw Error("whole pinned input identity: "+p.path);return s;}
const cap=JSON.parse(await read(pins.capture)),m=JSON.parse(await read(cap.terminal.manifest));
if(!same(m.whole_identity,cap.terminal.identity)||JSON.stringify(m.parts)!==JSON.stringify(cap.terminal.parts))throw Error("whole terminal manifest binding");
let terminal="",offset=0;
for(let i=0;i<m.parts.length;i++){const p=m.parts[i];if(p.ordinal!==i||p.byte_offset!==offset)throw Error("complete ordered terminal parts");const s=await read(p.pin);terminal+=s;offset+=H.identity(s).bytes;}
if(!same(H.identity(terminal),m.whole_identity))throw Error("complete terminal whole identity");
const decoder=Function(await read(pins.decoder)+";return decoderFactory")()(H);
const codec=Function(await read(pins.codec)+";return createStoppedDiagnosticSourceDecoder")()(H);
const metadata=Function(await read(pins.metadata)+";return readExactTerminalMetadata")();
return Function(await read(pins.review)+";return reviewHeavisideObserved")()(terminal,H,decoder,codec,metadata);
}
