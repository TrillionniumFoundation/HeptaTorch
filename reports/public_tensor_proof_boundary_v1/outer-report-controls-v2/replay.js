async function replayOuterReportProofControls(config,io){
"use strict";
if(config.schema!=="heptatorch.public.tensor.outer-report-proof-controls.replay-inputs.v1"||!io||typeof io.read!=="function")throw Error("outer proof replay: complete input/API");
const received=[];
const rawIdentity=await io.read(config.identity,"complete original identity");
if(typeof rawIdentity!=="string")throw Error("outer proof replay: whole UTF8 identity");
const U=new Function(rawIdentity)();
function check(raw,pin,label){if(typeof raw!=="string")throw Error("outer proof replay: whole UTF8 "+label);const actual=U.identity(raw);if(actual.bytes!==pin.bytes||actual.sha256!==pin.sha256)throw Error("outer proof replay: entire identity "+label);received.push({role:label,blob_sha:pin.blob_sha,...actual});return raw;}
check(rawIdentity,config.identity,"complete original identity");
async function read(pin,label){return check(await io.read(pin,label),pin,label);}
const review=await read(config.review,"entire reviewer");
const inputRaw=await read(config.input,"complete source input");
const expected=await read(config.expected,"complete original SOURCE proof");
const candidate=await read(config.candidate,"entire candidate Python control");
const before=await read(config.before,"entire original Python control");
const input=JSON.parse(inputRaw);
if(input.complete_candidate_control!==candidate||input.complete_before_control!==before)throw Error("outer proof replay: every embedded source matches complete fresh blob");
const result=new Function("return ("+review+");")()(input,U),raw=JSON.stringify(result,null,2)+"\n";
if(raw!==expected)throw Error("outer proof replay: complete original result not reproduced byte for byte");
return{schema:"heptatorch.public.tensor.outer-report-proof-controls.fresh-source-replay.v1",status:"PASS_ENTIRE_CONTROL_SOURCE_AND_SOURCE_PROOF_REPRODUCED",checks:result.checks,complete_reads:received,complete_result:U.identity(raw),entire_expected_result_equal:true,complete_candidate:U.identity(candidate),complete_before:U.identity(before),actual_CPython_controls_executed:false,Python_syntax_compilation_executed:false,actual_native_processes:0,Tensor_or_Autograd_application_qualified:false,workflows_or_contracts_changed:false,refs_mutated:false};
}