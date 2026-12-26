function inspectNewTargetUnusedState(target, keys, read) {
  "use strict";
  if (!target || !Number.isSafeInteger(target.run_id) || target.run_id <= 0 ||
      !Number.isSafeInteger(target.job_id) || target.job_id <= 0 ||
      typeof read !== "function") throw new TypeError("Complete positive run/job identity and read-only state reader required");
  const roles = ["original_log_GETs", "entry_calls", "capture_attempt", "entry_attempt",
    "capture_pin_journal", "reader_pin_journal", "capture_return", "entry_intent",
    "entry_return", "entry_return_pin", "closure", "closure_pin", "reservation_publication"];
  if (!keys || Object.keys(keys).length !== roles.length ||
      !roles.every(role => typeof keys[role] === "string" && keys[role].length > 0) ||
      new Set(roles.map(role => keys[role])).size !== roles.length)
    throw new TypeError("Thirteen distinct exact state keys required");
  const jobKey = String(target.run_id) + ":" + String(target.job_id);
  const state = roles.map(role => ({role, key: keys[role], absent: read(keys[role]) === undefined}));
  const prefixes = ["R309:JobCapture:", "R309:JobCaptureIntent:", "R309:JobCaptureResponse:", "R309:JobTerminalRaw:"];
  const legacy = prefixes.map(prefix => ({key: prefix + jobKey, absent: read(prefix + jobKey) === undefined}));
  const runStops = read("R92:LogGETStops"), jobStops = read("R309:JobLogGETStops");
  const stopListsValid = (runStops === undefined || Array.isArray(runStops)) &&
    (jobStops === undefined || Array.isArray(jobStops));
  const runStopped = Array.isArray(runStops) && runStops.some(value => String(value) === String(target.run_id));
  const jobStopped = Array.isArray(jobStops) && jobStops.some(value => String(value) === jobKey);
  return {job_key: jobKey, state, legacy_exact_job_state: legacy, stop_lists_valid: stopListsValid,
    legacy_run_stop_present: runStopped, legacy_job_stop_present: jobStopped,
    all_passed: state.every(row => row.absent) && legacy.every(row => row.absent) &&
      stopListsValid && !runStopped && !jobStopped, state_writes: 0, original_calls: 0};
}
