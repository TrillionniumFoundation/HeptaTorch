async function replayStateCopyAuthorPhase(F,readWhole,capture,phase) {
"use strict";
if(F?.schema!=="heptatorch.state-copy60200.phase-replay-input.v1"||!F.phases.includes(phase)||typeof readWhole!=="function"||typeof capture!=="function")throw Error("exact source replay interface");
const history=[],helper={};
for(const name of ["identity","utf8","git"]){const pin=F.helpers[name];const raw=await readWhole(pin.blob_sha);if(typeof raw!=="string")throw Error("complete helper raw "+name);helper[name]=raw;}
const U=new Function(helper.identity)(),T=new Function(helper.utf8+";return createStrictUtf8();")(),git=new Function(helper.git+";return gitBlobSha;")(),G={gitBlob:bytes=>git(bytes,U)};
function verify(pin,raw,label){const observed={blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)};if(observed.blob_sha!==pin.blob_sha||observed.bytes!==pin.bytes||observed.sha256!==pin.sha256)throw Error("complete source replay identity "+label);return observed;}
for(const name of ["identity","utf8","git"])history.push({label:"helper/"+name,...verify(F.helpers[name],helper[name],"helper/"+name)});
async function read(pin,label){const raw=await readWhole(pin.blob_sha);if(typeof raw!=="string")throw Error("complete raw source "+label);history.push({label,...verify(pin,raw,label)});return raw;}
const program=await read(F.reviewer,"reviewer"),inputRaw=await read(F.fixed_input,"fixed-input"),I=JSON.parse(inputRaw);
const R=new Function(program+";return createStateCopySourceReview;")()(U,T,G);
let raw;
try {
 raw=await R.review(I,{read:(pin,label)=>read(pin,"phase/"+label),capture},phase);
 await capture(phase+"/wrapper-complete-generated-before-comparison",raw);
 const spec=F.expected[phase];let expected;
 if(spec.kind==="whole")expected=await read(spec.pin,"whole-expected/"+phase);
 else{
  const manifest=JSON.parse(await read(spec.manifest,"expected-manifest/"+phase));let end=0;const chunks=[];
  for(let i=0;i<manifest.parts.length;i++){const p=manifest.parts[i];if(p.ordinal!==i||p.start!==end||p.end-p.start!==p.bytes||p.bytes>900000)throw Error("complete bounded ordered expected parts");chunks.push(await read(p,"expected-part/"+i));end=p.end;}
  expected=chunks.join("");verify(manifest.whole,expected,"whole reassembled expected");
 }
 await capture(phase+"/wrapper-complete-read-roster",JSON.stringify({phase,complete_reads:history},null,2)+"\n");
 if(raw!==expected)throw Error("whole phase result differs: "+phase);
 return raw;
} catch(error) {
 await capture(phase+"/wrapper-failure",JSON.stringify({schema:"heptatorch.state-copy60200.phase-replay-failure.v1",phase,complete_reads:history,complete_result_captured_before_comparison:raw!==undefined,undefined_error:error===undefined,error:error instanceof Error?{name:error.name,message:error.message,stack:error.stack}:error,actual:false},null,2)+"\n");
 throw error;
}
}
