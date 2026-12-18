function createNative17ProofPartsReplay(identity){
"use strict";const EXPECTED={
  "builder": {
    "blob": "9ede23e75f7d882c3382ae61ca147d4cecd3e9c3",
    "bytes": 22566,
    "sha256": "609509fd6db4ffcacd27cc5a5009ea404c39d4499ac1623f1909a538bc6f50dc"
  },
  "input": {
    "blob": "0c68db7183c4dd72ee852d42530c499e98cf7ee9",
    "bytes": 2194143,
    "sha256": "6e33ad78054d3e7e937b43dba4c49e1163ca0d00c078e9bce9ae8e873fa0032c"
  },
  "build_report": {
    "blob": "b870d56cf91ca981041ab26c033662af4ef3a335",
    "bytes": 1509172,
    "sha256": "972a2f471eee8ed63970bd88ace25714abbc4edbbfd03f7a92f9f62553b17164"
  },
  "source_reviewer": {
    "blob": "e213aba47efd21c15e296a877545f9a067ac6b7e",
    "bytes": 10923,
    "sha256": "f0c9c94d616e69f669eaeab91254aed20d355c5aefbf35670f19516c54c4d63c"
  },
  "source_report": {
    "blob": "ebca36e3c087a08437fe08ccef053a151c5b7786",
    "bytes": 31232,
    "sha256": "dc234f3c24286f976c560fa6d22e7d4480d2c6d3002913379188b08e5cb761e2"
  },
  "admission": {
    "blob": "acca581e4c0a95fe64d5aa9f70ed9332f76c6f6a",
    "bytes": 6038,
    "sha256": "69a1edb03b5d66f2962050d06cae8250cb5368d110a7bb41f5cf27b71c8862fd"
  },
  "controls": {
    "blob": "e3729dbd651024eb033a259670b509b4c0c99c59",
    "bytes": 20862,
    "sha256": "bb50f81036928bf2dc4229a802d6f7109e0de4897de9c2d102eca3b556d4eddf"
  }
};
function need(v,s){if(!v)throw Error("exact native17 proof-parts replay: "+s);}
function textPin(raw,pin,label){need(typeof raw==="string","whole source string "+label);const got=identity(raw);need(got.bytes===pin.bytes&&got.sha256===pin.sha256,"complete immutable "+label);}
function parseInputs(raw){
 for(const[key,pin]of Object.entries(EXPECTED))textPin(raw[key],pin,key);
 return{input:JSON.parse(raw.input),build:new Function("return ("+raw.builder+");")(),check:new Function("return ("+raw.source_reviewer+");")()};
}
function source(raw){
 const parsed=parseInputs(raw),result=parsed.build(parsed.input,identity),expectedBuild=JSON.parse(raw.build_report),report={...result};delete report.files;delete report.complete_host_input;
 need(JSON.stringify(report,null,2)+"\n"===raw.build_report,"entire source construction, all ledgers and 647 checks match");
 const review=parsed.check(parsed.input,result,identity);need(JSON.stringify(review,null,2)+"\n"===raw.source_report,"entire 379-check preservation and budget review matches");
 const factory=new Function("return ("+result.files["tools/rankn_double_matmul17_proof_parts_host_v2/receive.js"]+");")(),host=factory(identity),admission=host.admitSources(result.complete_host_input);
 need(JSON.stringify(admission,null,2)+"\n"===raw.admission,"all twenty actual complete source admissions match");
 return{status:"PASS_EXACT_SOURCE_ONLY_REPLAY",complete_source_files:result.files,complete_source_identities:result.identities,complete_source_review:review,complete_host_input:result.complete_host_input,complete_admission:admission,complete_build_report:expectedBuild,controls_reexecuted:false,Python_executed:false,archive_received:false,native_executed:false,Torch_executed:false};
}
async function controls(raw){
 const parsed=parseInputs(raw),result=parsed.build(parsed.input,identity),factory=new Function("return ("+result.files["tools/rankn_double_matmul17_proof_parts_host_v2/receive.js"]+");")(),host=factory(identity),review=await host.controls(result.complete_host_input);
 need(JSON.stringify(review,null,2)+"\n"===raw.controls,"entire six-positive forty-seven-refusal generic result matches");
 return review;
}
return Object.freeze({source,controls});
}
