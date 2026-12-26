return async function readFixedControlArtifactCapture(IO,H,capturePin) {
"use strict";
const INPUT={"path":"continuation/nll252_fixed_artifact_preservation_v1/actual-run51881496031-job160401642272/input-pending-capture.json","blob_sha":"969b1273ea6e7b3f3cc7dba4827ce37cbaf515cf","bytes":8096,"sha256":"40751d1601b779d546274750e3b7743e6d48d2221e029fc7c9b59c0b5096ce9d"};
const PROGRAM={"path":"continuation/nll252_fixed_artifact_preservation_v1/readback-v1/read_capture.js","blob_sha":"0f632a07f2905844939d1e5657d01bcd47732a66","bytes":49399,"sha256":"98cfe5ae4c821dd51283795382a5b6b45c5f831693a853a7e19fefdf849c030f"};
const REGISTERED={"path":"continuation/nll252_fixed_artifact_preservation_v1/actual-run51881496031-job160401642272/registered-target.json","blob_sha":"a9e367aee2b62e75341c9c039d764b2b30b02b7b","bytes":22019,"sha256":"14e656c3bdf7075fdaada04ae1a58a3ac3a67b36f11bae6524fd526683e61a4a"};
const TARGET={"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51881496031,"job_id":160401642272,"run_attempt":1,"head_sha":"a2ef033b722da672315461e1be17a43edbf0e5f2","workflow_path":".github/workflows/hia-nll252-fixed-artifact-preservation.yml","workflow_name":"Preserve fixed NLL Control artifact originals","job_name":"preserve-fixed-control-artifact","capture_prefix":"continuation/nll252_fixed_artifact_preservation_v1/actual-run51881496031-job160401642272/capture/a2ef033b722da672315461e1be17a43edbf0e5f2/160401642272/"};

function need(v,m){if(!v)throw Error("fixed-Control-artifact-entry: "+m);}
function sameID(a,b){return a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;}
need(IO&&typeof IO.read==="function"&&H&&typeof H.identity==="function","read-only IO and complete identity functions");
need(capturePin&&capturePin.path===TARGET.capture_prefix+"capture.json"&&/^[0-9a-f]{40}$/.test(capturePin.blob_sha)&&/^[0-9a-f]{64}$/.test(capturePin.sha256)&&Number.isSafeInteger(capturePin.bytes)&&capturePin.bytes>=0&&capturePin.bytes<=1048576,"first gate: exact new capture path and identity");
async function whole(pin){const raw=await IO.read(pin);need(typeof raw==="string"&&sameID(H.identity(raw),pin),"complete immutable input");return raw;}
const inputRaw=await whole(INPUT),I=JSON.parse(inputRaw);
need(I.capture===null&&I.actual_execution_claimed===false&&JSON.stringify(I.target)===JSON.stringify(TARGET)&&I.event==="push"&&JSON.stringify(I.reader_program)===JSON.stringify(PROGRAM)&&JSON.stringify(I.registered_target)===JSON.stringify(REGISTERED),"exact frozen new bound input");
const raw=await whole(PROGRAM);
const reader=Function(raw+";return createFixedControlArtifactReadback;")()(H);
return await reader.read(IO,INPUT,capturePin);
};
