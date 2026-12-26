return async function readAndPreserveFixedNLL252Finite(IO,H,capturePin,onSeal) {
"use strict";
const INPUT={"path":"continuation/nll252_fixed_reference_only_v1/finite-actual-run51891247710-job160432956871/input-pending-capture.json","blob_sha":"aed39f220d92222ff14c6744cc3145eea2068600","bytes":6377,"sha256":"14d761379b42917b9a387b20bc61b4b4f0558a1b518a2f0fe055b6e19cf84718"}, PROGRAM={"path":"continuation/nll252_fixed_reference_only_v1/finite-readback-v1/read_finite_capture.js","blob_sha":"c0257d86c25bd27e34e5a3fb9ee4a1bb58e49a8a","bytes":21970,"sha256":"95b4586edc4f4d4322b83a35453bb1bb2ebddc8ed07d3c7d23a82ed4eec72fe0"}, SAVER={"path":"continuation/nll252_fixed_reference_only_v1/finite-readback-v1/save_result.js","blob_sha":"4302cf34c3159a8f5372b9e066464a52782cc661","bytes":8488,"sha256":"8b802e65262cd675cc5fd3a199bc42d9089b96cabd142ebca466d636dfc37559"}, REGISTRATION={"path":"continuation/nll252_fixed_reference_only_v1/finite-actual-run51891247710-job160432956871/registered-target.json","blob_sha":"3fbd8fdf699b612c05589de60cb342b47ded6004","bytes":19207,"sha256":"5c525ca6c7c9b24d4ab038cfac91193f3b20de5aa8c2beb615ccd71f217a52d6"};
const TARGET={"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51891247710,"run_attempt":1,"job_id":160432956871,"head_sha":"828a46fbf5c53fdaed81747450cde508c779d1a0","workflow_path":".github/workflows/hia-nll252-reference-source-finite-tests.yml","job_name":"reference-source-finite","workflow_name":"Fixed original NLL252 reference source finite tests","capture_prefix":"continuation/nll252_fixed_reference_only_v1/finite-actual-run51891247710-job160432956871/capture/828a46fbf5c53fdaed81747450cde508c779d1a0/160432956871/"}, SPEC={"run":51891247710,"job":160432956871,"head":"828a46fbf5c53fdaed81747450cde508c779d1a0","workflow_path":".github/workflows/hia-nll252-reference-source-finite-tests.yml","job_name":"reference-source-finite","prefix":"continuation/nll252_fixed_reference_only_v1/finite-actual-run51891247710-job160432956871/capture/828a46fbf5c53fdaed81747450cde508c779d1a0/160432956871/"}, OUTPUT="continuation/nll252_fixed_reference_only_v1/finite-actual-run51891247710-job160432956871/root-finite-readback-v1/";
function need(x,m){if(!x)throw Error("fixed-nll252-finite-entry: "+m);}
function same(a,b){if(Object.is(a,b))return true;if(typeof a!==typeof b||!a||!b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));}
async function whole(pin){const raw=await IO.read(pin),id=H.identity(raw);need(typeof raw==="string"&&["blob_sha","bytes","sha256"].every(k=>id[k]===pin[k]),"whole exact SOURCE authority");return raw;}
need(IO&&typeof IO.read==="function"&&typeof IO.put==="function"&&typeof onSeal==="function","caller immutable IO and immediate pin notification");
need(capturePin&&capturePin.path===SPEC.prefix+"capture.json","sole capture from exact registered target");
const inputRaw=await whole(INPUT),I=JSON.parse(inputRaw),registration=JSON.parse(await whole(REGISTRATION));
need(I.binding_complete===true&&I.capture===null&&I.actual_execution_claimed===false&&same(I.program,PROGRAM)&&same(I.saver,SAVER)&&same(I.registered_target,REGISTRATION)&&same(I.target,TARGET)&&same(I.capture_spec,SPEC)&&I.persistence_prefix===OUTPUT,"complete fixed input binding");
need(same(registration.target,TARGET)&&same(registration.spec,SPEC)&&registration.maximum_original_log_GETs===1&&registration.maximum_original_entry_calls===1&&registration.on_lost_return==="CLOSED_NO_RETRY","real immutable registration, external one-call reservation");
const programRaw=await whole(PROGRAM),saverRaw=await whole(SAVER);
const reader=Function(programRaw+";return createNLL252ReferenceFiniteReadback;")()(H);
const saver=Function(saverRaw+";return createNLL252ReferenceFiniteSaver;")()(H);
const result=await reader.read(IO,INPUT,capturePin);
need(same(result.finding.target,TARGET)&&same(result.finding.capture,capturePin),"read result exact same capture");
const saved=await saver.save(IO,result,OUTPUT,onSeal);
return {schema:"heptatorch.nll252.reference-finite-readback.entry-result.v1",target:TARGET,
 input:INPUT,capture:capturePin,reader:PROGRAM,saver:SAVER,saved,status:result.finding.status,
 complete_finite_source_validation:result.finding.complete_finite_source_validation,
 original_log_GETs:1,additional_log_or_artifact_GETs:0,actual_entry_invocations:1,
 separate_stdout_or_stderr_file_observed:false,independent_process_receipt_observed:false,
 native_qualification:false,numerical_qualification:false,formal_acceptance:"HOLD0/17"};
};
