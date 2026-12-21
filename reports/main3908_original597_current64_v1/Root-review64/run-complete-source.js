async function runRootCurrent64ReadOnlyReview64(input, readWhole, U, C, createCapture) {
  if (input.schema !== "heptatorch.original597.Root64.readonly-input.v1" ||
      input.scope !== "Root64-complete-current64-SOURCE" ||
      input.prior_scope_status !== "UNKNOWN_AFTER_RUNTIME_REPLACEMENT" ||
      input.native_execution !== false) throw Error("exact new read-only SOURCE scope required");
  const capture = createCapture(C, U, {
    maximum_events: 4096, maximum_unique_string_bytes: 268435456, large_string_threshold: 4096
  });
  let snapshot;
  const observed = async pin => capture.tool("whole-fixed-source", pin, readWhole);
  let original;
  try {
    original = await capture.run(async () => {
      capture.required("complete-fixed-new-scope-input", input);
      const programRaw = await observed(input.program);
      const packetRaw = await observed(input.packet);
      const replay = new Function(programRaw + ";return replayOriginal597Current64;")();
      return await replay(JSON.parse(packetRaw), observed);
    }, value => { snapshot = value; });
  } catch (error) {
    const completeCaptureRaw = C.render(C.pack(snapshot || capture.snapshot()));
    const failure = new Error("New Root64 read-only SOURCE review stopped; complete original throw preserved");
    failure.complete_capture_raw = completeCaptureRaw;
    failure.prior_scope_status = input.prior_scope_status;
    throw failure;
  }
  const completeOriginalRaw = JSON.stringify(original, null, 2) + "\n";
  const completeCaptureRaw = C.render(C.pack(snapshot));
  if (original.status !== "PASS_FRESH_COMPLETE_CURRENT64_SOURCE_REPLAY_ONLY" ||
      original.complete_result.check_count !== 6144 || original.complete_callbacks !== 61 ||
      original.original597_numeric_qualified !== false || original.CPython_executed !== false ||
      original.Torch_executed !== false || original.native_executed !== false)
    throw Object.assign(new Error("New complete SOURCE return scope mismatch"),
      {complete_original_raw: completeOriginalRaw, complete_capture_raw: completeCaptureRaw});
  return {complete_original_raw: completeOriginalRaw, complete_capture_raw: completeCaptureRaw,
    original_status: original.status, SOURCE_checks: original.complete_result.check_count,
    callback_count: original.complete_callbacks, prior_scope_status: input.prior_scope_status,
    prior_scope_restarted: false, native_qualified: false};
}
