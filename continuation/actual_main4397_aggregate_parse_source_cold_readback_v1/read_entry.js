async function readNewMain4397AggregateCapture(IO, H, rootCapturePin) {
  "use strict";
  const READER = {"path":"continuation/actual_main4397_aggregate_parse_source_cold_readback_v1/read_capture.js","blob_sha":"0afe1fdf39eac13d4c664a505985ab8634e92a05","bytes":29393,"sha256":"77b96a825d948fc05b2d27cb74202cbfe7960558f73df493923b04c3b2984b38"};
  const INPUT = {"path":"continuation/actual_main4397_aggregate_parse_source_cold_readback_v1/input-pending-capture.json","blob_sha":"6354f6702956b7ff32ab54cd67a01d1e75014b78","bytes":12491,"sha256":"c6b3d44415c6f101caabaf0aad0342960933b6dd374a74206e47b64fdf242150"};
  const CAPTURE_PATH = "continuation/actual_collector_terminal_recovery_v1/activation-v1726/992ae7a622dd14471dbb68846ed05b5322507e29/160224373091/capture.json";
  const TARGET = {"run_id":51826240049,"run_attempt":1,"job_id":160224373091,"head_sha":"992ae7a622dd14471dbb68846ed05b5322507e29"};
  function need(ok, message) { if (!ok) throw Error("aggregate-main4397-new-capture: " + message); }
  async function whole(pin) {
    const raw = await IO.read(pin), actual = H.identity(raw);
    for (const key of ["blob_sha", "bytes", "sha256"])
      need(actual[key] === pin[key], "complete fixed input " + pin.path + " " + key);
    return raw;
  }
  need(rootCapturePin && rootCapturePin.path === CAPTURE_PATH,
       "only the root's exact new completed-job capture locator is accepted");
  need(/^[0-9a-f]{40}$/.test(rootCapturePin.blob_sha) &&
       /^[0-9a-f]{64}$/.test(rootCapturePin.sha256) &&
       Number.isSafeInteger(rootCapturePin.bytes) && rootCapturePin.bytes > 0,
       "root must supply the actual complete new capture identity");
  const inputRaw = await whole(INPUT), input = JSON.parse(inputRaw);
  for (const key of Object.keys(TARGET))
    need(input.target[key] === TARGET[key], "fixed new activation target " + key);
  need(input.capture === null && input.actual_execution_claimed === false,
       "preparation never manufactures or pre-admits a capture");
  need(input.reader.path === READER.path &&
       ["blob_sha", "bytes", "sha256"].every(key => input.reader[key] === READER[key]),
       "exact unchanged pure reader in the new namespace");
  const readerRaw = await whole(READER);
  const create = Function(readerRaw + ";return createFixedMain4397Readback;")();
  return create(H).read(IO, INPUT, rootCapturePin);
}
