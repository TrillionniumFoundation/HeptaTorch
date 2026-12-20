async function replayMain3908F64GuardSource(packet,readBlobRawString){
"use strict";
const ir=await readBlobRawString(packet.identity.blob_sha),U=new Function(ir)(),reads=[];
function verify(raw,p){if(typeof raw!=="string"||U.identity(raw).bytes!==p.bytes||U.identity(raw).sha256!==p.sha256)throw Error("F64 guard replay complete identity");return raw;}
verify(ir,packet.identity);
async function read(p,role){const raw=verify(await readBlobRawString(p.blob_sha),p);reads.push({role,...p});return raw;}
const utf8=await read(packet.utf8,"UTF8"),T=new Function(utf8+"\nreturn createStrictUtf8;")()(),G=new Function("return ("+await read(packet.git_identity,"Git-identity")+");")()(T),git=raw=>G.gitBlob(T.encode(raw));
const fixed=JSON.parse(await read(packet.input,"fixed-input")),I={...fixed};
for(const[role,pin]of Object.entries(fixed.complete_before)){I[role]=role==="plan"?{pin}:{pin,raw:await read(pin,"before/"+role)};}
const program=await read(packet.generator,"generator"),result=new Function("return ("+program+");")()(I,U,git),raw=JSON.stringify(result,null,2)+"\n";
if(raw!==await read(packet.result,"complete-derivation-result"))throw Error("guard complete derivation result differs");
for(const row of result.complete_outputs){if(await read(row,"after/"+row.role)!==row.raw)throw Error("whole production afterimage differs");}
const controlsRaw=await read(packet.controls,"complete-NON_NATIVE-controls"),controlResult=JSON.parse(await read(packet.control_result,"complete-author-NON_NATIVE-control-result"));
if(controlResult.status!=="PASS_EXACT_GUARD_ONLY_NON_NATIVE_CONTROLS"||controlResult.checks!==12||controlResult.complete_cases.length!==6||controlResult.real_tool_calls!==0||controlResult.actual_STARTs!==0||controlResult.actual_payload_reads!==0||!controlResult.complete_checks.every(x=>x.passed))throw Error("complete saved guard-control proof");
if(!controlsRaw.includes('beforeRaw,afterRaw,U,git')||!controlResult.complete_cases[0].complete_error.complete_stack)throw Error("full original counterexample source and stack required");
return{schema:"heptatorch.main3908.finite-F64.guard-fix.source-fresh-replay.v1",status:"PASS_COMPLETE_GUARD_DERIVATION_AND_AFTERIMAGES_ONLY",source_checks:result.source_checks,complete_result:U.identity(raw),complete_read_ledger:reads,complete_final_production:result.complete_final_production,author_NON_NATIVE_control_checks:12,author_NON_NATIVE_control_cases:6,controls_reexecuted_by_this_replay:false,complete_original_control_errors_preserved:true,plan_pin_preserved_without_reloading_large_plan:true,actual_STARTs:0,actual_payload_reads:0,actual_IO_or_state_calls:0,native_or_Torch_calls:0,refs_written:false};
}