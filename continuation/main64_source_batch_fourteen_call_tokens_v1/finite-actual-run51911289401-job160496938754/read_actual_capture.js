return async function readAndPreserveFixedFourteenCallTokenFinite(IO,H,capturePin,onSeal) {
"use strict";
const INPUT={"path":"continuation/main64_source_batch_fourteen_call_tokens_v1/finite-actual-run51911289401-job160496938754/input-pending-capture.json","blob_sha":"8709455d3adc8a3d869c32c61ad748d5995b0b93","bytes":8264,"sha256":"17d70a7abe1ba631f24451517b3ae69576a3d564efa9450779fc1445db92cfd5"}, PROGRAM={"path":"continuation/main64_source_batch_fourteen_call_tokens_v1/finite-readback-v1/read_finite_capture.js","blob_sha":"6688bf2e27d19762dc6f033779aaec49496fad7f","bytes":26976,"sha256":"d37c64996df4159c3993a977ad229f203d9e401768bce6c17ac2eab46250ac7d"}, SAVER={"path":"continuation/main64_source_batch_fourteen_call_tokens_v1/finite-readback-v1/save_result.js","blob_sha":"f4976e8d708f7d546156e8aaae3cc30bf3943887","bytes":8531,"sha256":"9f21511b833fc6fbcc8ab51f78c6b3cd190a8288207ac6ae34d50a5ae59ea09f"}, REGISTRATION={"path":"continuation/main64_source_batch_fourteen_call_tokens_v1/finite-actual-run51911289401-job160496938754/registered-target.json","blob_sha":"66ff19937caaae60ba6c03594572219ff1d3f591","bytes":22766,"sha256":"6c304267d8e6c22106bade44a3164a81f833be294c22ad729c2a0fb8aabf63f5"};
const TARGET={"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51911289401,"run_attempt":1,"job_id":160496938754,"head_sha":"cc4d34f1bd6ccc2b8640f52ff2e265412bc2441f","workflow_path":".github/workflows/hia-source-fourteen-call-tokens-finite-tests.yml","job_name":"fourteen-call-tokens-finite","capture_prefix":"continuation/main64_source_batch_fourteen_call_tokens_v1/finite-actual-run51911289401-job160496938754/capture/cc4d34f1bd6ccc2b8640f52ff2e265412bc2441f/160496938754/","workflow_name":"HIA fourteen CALL tokens twelve finite SOURCE tests"}, SPEC={"run":51911289401,"job":160496938754,"head":"cc4d34f1bd6ccc2b8640f52ff2e265412bc2441f","workflow_path":".github/workflows/hia-source-fourteen-call-tokens-finite-tests.yml","job_name":"fourteen-call-tokens-finite","prefix":"continuation/main64_source_batch_fourteen_call_tokens_v1/finite-actual-run51911289401-job160496938754/capture/cc4d34f1bd6ccc2b8640f52ff2e265412bc2441f/160496938754/"}, OUTPUT="continuation/main64_source_batch_fourteen_call_tokens_v1/finite-actual-run51911289401-job160496938754/root-finite-readback-v1/";
function need(x,m){if(!x)throw Error("fixed-fourteen-call-token-finite-entry: "+m);}
function same(a,b){if(Object.is(a,b))return true;if(typeof a!==typeof b||!a||!b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));}
async function whole(pin){const raw=await IO.read(pin),id=H.identity(raw);need(typeof raw==="string"&&["blob_sha","bytes","sha256"].every(k=>id[k]===pin[k]),"whole exact SOURCE authority");return raw;}
need(IO&&typeof IO.read==="function"&&typeof IO.put==="function"&&typeof onSeal==="function","caller immutable IO and immediate pin notification");
need(capturePin&&capturePin.path===SPEC.prefix+"capture.json","sole capture from exact registered target");
const inputRaw=await whole(INPUT),I=JSON.parse(inputRaw),registration=JSON.parse(await whole(REGISTRATION));
need(I.binding_complete===true&&I.capture===null&&I.actual_execution_claimed===false&&same(I.program,PROGRAM)&&same(I.saver,SAVER)&&same(I.registered_target,REGISTRATION)&&same(I.target,TARGET)&&same(I.capture_spec,SPEC)&&I.persistence_prefix===OUTPUT,"complete fixed input binding");
need(same(registration.target,TARGET)&&same(registration.spec,SPEC)&&registration.maximum_original_log_GETs===1&&registration.maximum_original_entry_calls===1&&registration.on_lost_return==="CLOSED_NO_RETRY","real immutable registration, external one-call reservation");
const programRaw=await whole(PROGRAM),saverRaw=await whole(SAVER);
const reader=Function(programRaw+";return createFourteenCallTokenFiniteReadback;")()(H);
const saver=Function(saverRaw+";return createFourteenCallTokenFiniteSaver;")()(H);
const result=await reader.read(IO,INPUT,capturePin);
need(same(result.finding.target,TARGET)&&same(result.finding.capture,capturePin),"read result exact same capture");
const saved=await saver.save(IO,result,OUTPUT,onSeal);
return {schema:"heptatorch.fourteen-call-token.finite-readback.entry-result.v1",target:TARGET,
 input:INPUT,capture:capturePin,reader:PROGRAM,saver:SAVER,saved,status:result.finding.status,
 complete_finite_source_validation:result.finding.complete_finite_source_validation,
 original_log_GETs:1,additional_log_or_artifact_GETs:0,actual_entry_invocations:1,
 separate_stdout_or_stderr_file_observed:false,independent_process_receipt_observed:false,
 native_qualification:false,numerical_qualification:false,formal_acceptance:"HOLD0/17"};
};
