return async function readAndPreserveFixedMainThreadDiagnosticFinite(IO,H,capturePin,onSeal) {
"use strict";
const INPUT={"path":"continuation/main64_source_batch_main_thread_diagnostic_v1/finite-actual-run51894123079-job160442149851/input-pending-capture.json","blob_sha":"34a43bab6ebdef1297ad94063e7f851b97ad418c","bytes":7873,"sha256":"b3f76a35f175cf50515b68d6d17269d272647e24319299866a53b742302c4db6"}, PROGRAM={"path":"continuation/main64_source_batch_main_thread_diagnostic_v1/finite-readback-v1/read_finite_capture.js","blob_sha":"ec9f366fec5736a2ebd0e236d6997e98e30c31df","bytes":22984,"sha256":"88b27215d4902701a1b03cfc74ee8ef3b49336b5abc5b10a3558f797e7e994dc"}, SAVER={"path":"continuation/main64_source_batch_main_thread_diagnostic_v1/finite-readback-v1/save_result.js","blob_sha":"55778a92b7e2dccb9711e02dca3c1d5f2fbba7b5","bytes":8589,"sha256":"d2c5b1dc808a17c1c995863e570cdabe20e5ec0180117c2a8d677737135ce2bc"}, REGISTRATION={"path":"continuation/main64_source_batch_main_thread_diagnostic_v1/finite-actual-run51894123079-job160442149851/registered-target.json","blob_sha":"d05fb195e9de4bdb73493891fe243bea21c9bff6","bytes":20207,"sha256":"d2fc4f07b82d66e83d7acf1a9fafd7abd9d7e80b0f6c15a240f2a501f9987aec"};
const TARGET={"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51894123079,"run_attempt":1,"job_id":160442149851,"head_sha":"ba1359ca872f336d08588b99c33bbd99825c2f5a","workflow_path":".github/workflows/hia-source-main-thread-diagnostic-finite-tests.yml","job_name":"source-main-thread-finite","workflow_name":"HIA SOURCE own-main-thread fifteen finite diagnostic tests","capture_prefix":"continuation/main64_source_batch_main_thread_diagnostic_v1/finite-actual-run51894123079-job160442149851/capture/ba1359ca872f336d08588b99c33bbd99825c2f5a/160442149851/"}, SPEC={"run":51894123079,"job":160442149851,"head":"ba1359ca872f336d08588b99c33bbd99825c2f5a","workflow_path":".github/workflows/hia-source-main-thread-diagnostic-finite-tests.yml","job_name":"source-main-thread-finite","prefix":"continuation/main64_source_batch_main_thread_diagnostic_v1/finite-actual-run51894123079-job160442149851/capture/ba1359ca872f336d08588b99c33bbd99825c2f5a/160442149851/"}, OUTPUT="continuation/main64_source_batch_main_thread_diagnostic_v1/finite-actual-run51894123079-job160442149851/root-finite-readback-v1/";
function need(x,m){if(!x)throw Error("fixed-main-thread-diagnostic-finite-entry: "+m);}
function same(a,b){if(Object.is(a,b))return true;if(typeof a!==typeof b||!a||!b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));}
async function whole(pin){const raw=await IO.read(pin),id=H.identity(raw);need(typeof raw==="string"&&["blob_sha","bytes","sha256"].every(k=>id[k]===pin[k]),"whole exact SOURCE authority");return raw;}
need(IO&&typeof IO.read==="function"&&typeof IO.put==="function"&&typeof onSeal==="function","caller immutable IO and immediate pin notification");
need(capturePin&&capturePin.path===SPEC.prefix+"capture.json","sole capture from exact registered target");
const inputRaw=await whole(INPUT),I=JSON.parse(inputRaw),registration=JSON.parse(await whole(REGISTRATION));
need(I.binding_complete===true&&I.capture===null&&I.actual_execution_claimed===false&&same(I.program,PROGRAM)&&same(I.saver,SAVER)&&same(I.registered_target,REGISTRATION)&&same(I.target,TARGET)&&same(I.capture_spec,SPEC)&&I.persistence_prefix===OUTPUT,"complete fixed input binding");
need(same(registration.target,TARGET)&&same(registration.spec,SPEC)&&registration.maximum_original_log_GETs===1&&registration.maximum_original_entry_calls===1&&registration.on_lost_return==="CLOSED_NO_RETRY","real immutable registration, external one-call reservation");
const programRaw=await whole(PROGRAM),saverRaw=await whole(SAVER);
const reader=Function(programRaw+";return createMainThreadDiagnosticFiniteReadback;")()(H);
const saver=Function(saverRaw+";return createMainThreadDiagnosticFiniteSaver;")()(H);
const result=await reader.read(IO,INPUT,capturePin);
need(same(result.finding.target,TARGET)&&same(result.finding.capture,capturePin),"read result exact same capture");
const saved=await saver.save(IO,result,OUTPUT,onSeal);
return {schema:"heptatorch.source-main-thread-diagnostic.finite-readback.entry-result.v1",target:TARGET,
 input:INPUT,capture:capturePin,reader:PROGRAM,saver:SAVER,saved,status:result.finding.status,
 complete_finite_source_validation:result.finding.complete_finite_source_validation,
 original_log_GETs:1,additional_log_or_artifact_GETs:0,actual_entry_invocations:1,
 separate_stdout_or_stderr_file_observed:false,independent_process_receipt_observed:false,
 native_qualification:false,numerical_qualification:false,formal_acceptance:"HOLD0/17"};
};
