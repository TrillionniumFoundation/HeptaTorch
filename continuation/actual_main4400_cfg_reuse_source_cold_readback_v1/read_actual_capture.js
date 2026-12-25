"use strict";
return async function readFixedActualMain4400Capture(IO, H, capturePin) {
  const program = {"path":"continuation/actual_main4400_cfg_reuse_source_cold_readback_v1/read_capture.js","blob_sha":"2e0126b3f863b156786e47c2ea0eb34a7424da75","bytes":34678,"sha256":"9672da56fc387eb34be585d44222805dd061663138efa5f0649887380d6aae41"};
  const input = {"path":"continuation/actual_main4400_cfg_reuse_source_cold_readback_v1/input-pending-capture.json","blob_sha":"a8ffb841112d9905ba8033895de4cc7af92f67c2","bytes":15981,"sha256":"c80ca45c45814755d36a6f8ce53cfbb9dc96cb5730d1af6aa0c69378d0b73ec0"};
  const target = {"repository":"TrillionniumFoundation/HeptaTorch","run_id":51844703399,"run_attempt":1,"job_id":160283331687,"head_sha":"a7f2ce0678b4d84620dce9fc6a1f9adfb6e80918","workflow_path":".github/workflows/hia-main4396-observing-source-two-cold.yml","workflow_name":"Exact BN NLL Gather Affine main4400 SOURCE and two64-object cold builds","job_name":"main4396-source-cold","ref":"refs/heads/hia/continuation-20261215"};
  const keys = ["blob_sha", "bytes", "sha256"];
  function need(ok, message) {
    if (!ok) throw Error("fixed-main4400-entry: " + message);
  }
  need(capturePin && typeof capturePin.path === "string" &&
       capturePin.path.endsWith("/capture.json") &&
       capturePin.path.includes("/" + target.head_sha + "/" + target.job_id + "/") &&
       /^[0-9a-f]{40}$/.test(capturePin.blob_sha) &&
       /^[0-9a-f]{64}$/.test(capturePin.sha256) &&
       Number.isSafeInteger(capturePin.bytes) && capturePin.bytes > 0,
       "a new root-supplied immutable completed capture pin is required before any read");
  need(IO && typeof IO.read === "function" && H && typeof H.identity === "function",
       "explicit complete immutable IO and identity helper");
  const raw = await IO.read(program);
  need(typeof raw === "string" &&
       keys.every(key => H.identity(raw)[key] === program[key]),
       "complete fixed new4400 reader bytes");
  const create = Function(raw + ";return createFixedMain4400Readback;")();
  const reader = create(H);
  // The reader verifies the exact new input and run/job/head/attempt.
  // Return the original whole-body accessors as well as the finite finding.
  // This entry contains no Actions, log or artifact acquisition fallback.
  return await reader.read(IO, input, capturePin);
}
