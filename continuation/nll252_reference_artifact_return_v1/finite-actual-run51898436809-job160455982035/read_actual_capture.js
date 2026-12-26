return async function readAndPreserveFixedNLLReferenceArtifactFinite(IO,H,capturePin,onSeal) {
"use strict";
const INPUT={"path":"continuation/nll252_reference_artifact_return_v1/finite-actual-run51898436809-job160455982035/input-pending-capture.json","blob_sha":"7e29fe615559473e2452cd9f05c99fb7965f173e","bytes":7989,"sha256":"216519af6ae95c8797218814803231701ff0c75a63239a3dd91b55b444e3a8d9"}, PROGRAM={"path":"continuation/nll252_reference_artifact_return_v1/finite-readback-v1/read_finite_capture.js","blob_sha":"a307e1d50ddbed00fc8f6ee280ff8e50798f8d59","bytes":24252,"sha256":"285bd3175ee096c60bcf26b61c9ff9c961d5c07e5c75ef1d8e10fc87cb5e8b01"}, SAVER={"path":"continuation/nll252_reference_artifact_return_v1/finite-readback-v1/save_result.js","blob_sha":"ace7e07d46cf7b8041497462ff21512016f472e0","bytes":8559,"sha256":"972f66259ab307307a7a442d56cdbdabccc125a11cfad11d539282bf5b8133d9"}, REGISTRATION={"path":"continuation/nll252_reference_artifact_return_v1/finite-actual-run51898436809-job160455982035/registered-target.json","blob_sha":"649856d47c7a7d074bf7f6cd4891486dacf5ee41","bytes":22179,"sha256":"a2646ee8e4b378f81d811929ea9671965f8775fb2932f8a1ae4994f0bf3ea1f7"};
const TARGET={"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51898436809,"run_attempt":1,"job_id":160455982035,"head_sha":"f7c8336d0e2f4e91d7c3ef919195b091a0e283be","workflow_path":".github/workflows/hia-nll252-reference-artifact-return-finite-tests.yml","job_name":"reference-artifact-finite","workflow_name":"HIA NLL252 reference artifact twelve finite storage tests","capture_prefix":"continuation/nll252_reference_artifact_return_v1/finite-actual-run51898436809-job160455982035/capture/f7c8336d0e2f4e91d7c3ef919195b091a0e283be/160455982035/"}, SPEC={"run":51898436809,"job":160455982035,"head":"f7c8336d0e2f4e91d7c3ef919195b091a0e283be","workflow_path":".github/workflows/hia-nll252-reference-artifact-return-finite-tests.yml","job_name":"reference-artifact-finite","prefix":"continuation/nll252_reference_artifact_return_v1/finite-actual-run51898436809-job160455982035/capture/f7c8336d0e2f4e91d7c3ef919195b091a0e283be/160455982035/"}, OUTPUT="continuation/nll252_reference_artifact_return_v1/finite-actual-run51898436809-job160455982035/root-finite-readback-v1/";
function need(x,m){if(!x)throw Error("fixed-nll-reference-artifact-finite-entry: "+m);}
function same(a,b){if(Object.is(a,b))return true;if(typeof a!==typeof b||!a||!b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));}
async function whole(pin){const raw=await IO.read(pin),id=H.identity(raw);need(typeof raw==="string"&&["blob_sha","bytes","sha256"].every(k=>id[k]===pin[k]),"whole exact SOURCE authority");return raw;}
need(IO&&typeof IO.read==="function"&&typeof IO.put==="function"&&typeof onSeal==="function","caller immutable IO and immediate pin notification");
need(capturePin&&capturePin.path===SPEC.prefix+"capture.json","sole capture from exact registered target");
const inputRaw=await whole(INPUT),I=JSON.parse(inputRaw),registration=JSON.parse(await whole(REGISTRATION));
need(I.binding_complete===true&&I.capture===null&&I.actual_execution_claimed===false&&same(I.program,PROGRAM)&&same(I.saver,SAVER)&&same(I.registered_target,REGISTRATION)&&same(I.target,TARGET)&&same(I.capture_spec,SPEC)&&I.persistence_prefix===OUTPUT,"complete fixed input binding");
need(same(registration.target,TARGET)&&same(registration.spec,SPEC)&&registration.maximum_original_log_GETs===1&&registration.maximum_original_entry_calls===1&&registration.on_lost_return==="CLOSED_NO_RETRY","real immutable registration, external one-call reservation");
const programRaw=await whole(PROGRAM),saverRaw=await whole(SAVER);
const reader=Function(programRaw+";return createNLLReferenceArtifactFiniteReadback;")()(H);
const saver=Function(saverRaw+";return createNLLReferenceArtifactFiniteSaver;")()(H);
const result=await reader.read(IO,INPUT,capturePin);
need(same(result.finding.target,TARGET)&&same(result.finding.capture,capturePin),"read result exact same capture");
const saved=await saver.save(IO,result,OUTPUT,onSeal);
return {schema:"heptatorch.nll252.reference-artifact.finite-readback.entry-result.v1",target:TARGET,
 input:INPUT,capture:capturePin,reader:PROGRAM,saver:SAVER,saved,status:result.finding.status,
 complete_finite_source_validation:result.finding.complete_finite_source_validation,
 original_log_GETs:1,additional_log_or_artifact_GETs:0,actual_entry_invocations:1,
 separate_stdout_or_stderr_file_observed:false,independent_process_receipt_observed:false,
 native_qualification:false,numerical_qualification:false,formal_acceptance:"HOLD0/17"};
};
