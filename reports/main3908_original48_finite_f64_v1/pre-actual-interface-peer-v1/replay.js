async function replayMain3908F64PreActualPeer(packet,readBlobRawString){
"use strict";
const rawIdentity=await readBlobRawString(packet.identity.blob_sha),U=new Function(rawIdentity)(),reads=[];
function check(raw,p){if(typeof raw!=="string"||U.identity(raw).bytes!==p.bytes||U.identity(raw).sha256!==p.sha256)throw Error("F64 focused peer complete immutable identity");return raw;}
check(rawIdentity,packet.identity);
async function read(p,role){const raw=check(await readBlobRawString(p.blob_sha),p);reads.push({role,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});return raw;}
const fixed=JSON.parse(await read(packet.input,"fixed-input"));
if(fixed.schema!=="heptatorch.main3908.finite-F64.pre-actual-interface-peer.input.v1"||fixed.actual_payloads_allowed!==false||fixed.actual_starts_allowed!==false)throw Error("fixed F64 source-only scope");
const utf8Source=await read(fixed.utf8,"UTF8"),UTF8=new Function(utf8Source+"\nreturn createStrictUtf8;")()(),gitSource=await read(fixed.git_identity,"Git-identity"),G=new Function("return ("+gitSource+");")()(UTF8),parse=new Function(await read(fixed.lossless,"losslessJSON"))();
const input={};for(const row of fixed.complete_sources){if(input[row.role])throw Error("duplicate source role");const raw=await read(row.pin,row.role);if(G.gitBlob(UTF8.encode(raw))!==row.pin.blob_sha)throw Error("whole source Git identity");input[row.role]={pin:row.pin,raw};}
const program=await read(packet.program,"review-program"),result=new Function("return ("+program+");")()(input,U,raw=>G.gitBlob(UTF8.encode(raw)),parse),actual=JSON.stringify(result,null,2)+"\n",expected=await read(packet.result,"expected-result");
if(actual!==expected)throw Error("complete F64 peer result differs");
if(result.status!=="SOURCE_BLOCKED_F64_GUARD_RECEIPT829_METADATA_PASS"||result.complete_findings.length!==1||result.complete_findings[0].id!=="F64_CLAIM_REJECTED_BY_UNCHANGED_F32_DURABLE_IO")throw Error("known exact source finding changed");
return{schema:"heptatorch.main3908.finite-F64.pre-actual-interface-peer.fresh.v1",status:"PASS_EXACT_REPLAY_OF_CONFIRMED_SOURCE_BLOCKER_AND_RECEIPT_METADATA",source_checks:result.checks,complete_result:U.identity(actual),complete_finding_ids:result.complete_findings.map(x=>x.id),complete_read_ledger:reads,source_bodies_read:fixed.complete_sources.length,full25MB_preparation_repeated:false,actual_payload_reads:0,actual_STARTs:0,numeric_comparisons:0,native_or_Torch_calls:0,refs_written:false};
}