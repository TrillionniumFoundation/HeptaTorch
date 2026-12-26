"use strict";
const FIXED={"reader":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/authority-bound-source-v1/read_finite_capture.js","blob_sha":"6cd0c3d128f8a3bf8a91bbd15805cd89c57f5f05","bytes":83907,"sha256":"c9a325cd778bc971d83aeeedb6c9aec792be9a6df0511a8ca269aeb7ea24cd5f"},"saver":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-readback-v1/save_result.js","blob_sha":"42a58fbafd308ba915cacba3f2f8cb95cb5557f6","bytes":9130,"sha256":"910471b4021a82506bbcacb5e24f1c8e8f1f726988fc1d1b41680b0f851d47a3"},"input":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/input-pending-capture.json","blob_sha":"4a75764dbb152d2980d2b18409d2e6f9d2d2a0af","bytes":12593,"sha256":"bbe312c149b723838e087f041683d4eba84008846e5c926aa1a5d697b0b154ec"}};
const TARGET={"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51988009880,"run_attempt":1,"job_id":160739479268,"head_sha":"6739684e8f90adfd4c7dd83de86f6dbb01e326b6","workflow_path":".github/workflows/hia-ps-scope-identity-reuse-finite-tests.yml","job_name":"ps-scope-identity-finite","workflow_name":"HIA PureShrink scope identity reuse five finite SOURCE tests","capture_prefix":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/capture/6739684e8f90adfd4c7dd83de86f6dbb01e326b6/160739479268/"};
const PERSISTENCE_PREFIX="continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/root-finite-readback-v1/";
let attempted=false;
return async function readAndPreserveFixedSavedPSScopeFiveCapture(IO,H,capturePin,onSeal){
 function need(ok,message){if(!ok)throw Error("fixed-ps-scope-five-saved-entry: "+message);}
 need(!attempted,"this entry instance is CLOSED; no retry");
 attempted=true;
 need(capturePin&&Object.keys(capturePin).length===4&&["path","blob_sha","bytes","sha256"].every(k=>Object.prototype.hasOwnProperty.call(capturePin,k))&&
  capturePin.path===TARGET.capture_prefix+"capture.json"&&/^[0-9a-f]{40}$/.test(capturePin.blob_sha)&&
  /^[0-9a-f]{64}$/.test(capturePin.sha256)&&Number.isSafeInteger(capturePin.bytes)&&capturePin.bytes>0,
  "exact genuine immutable capture pin before any read");
 need(H&&typeof H.identity==="function"&&typeof H.utf8==="function"&&
  IO&&typeof IO.read==="function"&&typeof IO.put==="function"&&
  typeof IO.forCapture==="function"&&typeof IO.stats==="function"&&
  IO.evidence_cache_policy&&Object.keys(IO.evidence_cache_policy).length===2&&
  IO.evidence_cache_policy.raw_body_cache_bytes===0&&
  IO.evidence_cache_policy.functions_store_evidence_bodies===false&&typeof onSeal==="function",
  "caller-constructed exact 71a bareIO and awaited per-pin durable journal required");
 async function whole(pin){
  const raw=await IO.read(pin);
  need(typeof raw==="string","complete fixed SOURCE UTF8 body "+pin.path);
  const id=H.identity(raw);
  need(["blob_sha","bytes","sha256"].every(k=>id[k]===pin[k]),"whole fixed SOURCE three identities "+pin.path);
  return raw;
 }
 const readerRaw=await whole(FIXED.reader);
 const saverRaw=await whole(FIXED.saver);
 await whole(FIXED.input);
 // This local once flag does not supply durable authorization. The caller must
 // first publish and close the original capture-only invocation, then obtain
 // a separate exact saved-consumer release and durable once reservation.
 // The reader independently rereads its fixed input and all required sources.
 // Every returned body, including failed, empty or partial available output,
 // is passed unchanged to the saver in this same call. No PASS-only shortcut.
 const reader=Function(readerRaw+";return createPSScopeFiveFiniteReadback;")()(H);
 const saver=Function(saverRaw+";return createPSScopeFiveFiniteSaver;")()(H);
 const result=await reader.read(IO,FIXED.input,capturePin);
 return await saver.save(IO,result,PERSISTENCE_PREFIX,onSeal);
};
