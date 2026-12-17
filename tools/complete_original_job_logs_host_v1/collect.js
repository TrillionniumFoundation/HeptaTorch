function createOriginalJobLogsCollector(identity, utf8, parseJSON, receive, hostContractRaw) {
  "use strict";
  const EXPECTED_HOST_CONTRACT = {"bytes":6697,"sha256":"82a32c4522f24b439b2db617e1655def3dbba6d1d91a6622ab014663a32d5f0d"};
  function need(ok, why) { if (!ok) throw new Error(why); }
  need(JSON.stringify(identity(hostContractRaw)) === JSON.stringify(EXPECTED_HOST_CONTRACT),
    "whole immutable hosted collector contract");
  const c = parseJSON(hostContractRaw).value, r = c.receiving;
  function parsed(raw, label) {
    need(typeof raw === "string", label + " entire original API text");
    utf8.encode(raw);
    const result = parseJSON(raw);
    need(result.stats.complete_parse && result.stats.duplicate_keys_rejected
      && result.stats.exact_nonfinite_number_tokens === 0, label + " strict complete JSON");
    return result.value;
  }
  async function collect(io, captureContractRaw) {
    need(io && typeof io.getAPI === "function" && typeof io.getJobLog === "function"
      && typeof io.save === "function" && typeof io.readSaved === "function",
      "whole GitHub API/log read and exclusive immutable save/readback callbacks");
    need(JSON.stringify(identity(captureContractRaw)) === JSON.stringify(c.capture_contract.identity),
      "whole frozen capture source contract");
    const custody = [];
    async function save(path, raw) {
      need(typeof raw === "string", "entire text evidence");
      const expected = identity(utf8.encode(raw)), token = await io.save(path, raw);
      const back = await io.readSaved(token);
      need(typeof back === "string" && back === raw
        && JSON.stringify(identity(utf8.encode(back))) === JSON.stringify(expected),
        "every complete saved evidence body independently read back");
      const row = {path, identity: expected, complete_readback_equal: true};
      custody.push(row);
      return row;
    }
    const prefix = "https://api.github.com/repos/" + c.repository + "/actions/runs/" + r.run;
    await save("capture-source-contract.json", captureContractRaw);
    const beforeRunRaw = await io.getAPI(prefix + "/attempts/" + r.attempt);
    await save("official/run.before.json", beforeRunRaw);
    const beforeJobsRaw = await io.getAPI(prefix + "/attempts/" + r.attempt + "/jobs?per_page=100");
    await save("official/jobs.before.json", beforeJobsRaw);
    const beforeRun = parsed(beforeRunRaw, "before run"), beforeJobs = parsed(beforeJobsRaw, "before jobs");
    need(beforeRun.id === r.run && beforeRun.run_attempt === r.attempt && beforeRun.head_sha === r.head
      && beforeRun.path === r.workflow && beforeRun.repository?.full_name === c.repository,
      "immutable actual receiving run before any log fetch");
    need(beforeJobs.total_count === 1 && Array.isArray(beforeJobs.jobs) && beforeJobs.jobs.length === 1,
      "complete actual one-job receiving population before log fetch");
    const beforeJob = beforeJobs.jobs[0];
    need(beforeJob.id === r.job && beforeJob.run_id === r.run && beforeJob.head_sha === r.head
      && beforeJob.run_attempt === r.attempt && beforeJob.name === r.job_name,
      "exact actual receiving job before any log fetch");
    if (beforeRun.status !== "completed" || beforeRun.conclusion !== "success"
      || beforeJob.status !== "completed" || beforeJob.conclusion !== "success")
      return {proof: {schema: "heptatorch.complete-original-job-logs-host.collect.v1",
        status: "HOLD_RECEIVING_JOB_NOT_SUCCESSFUL", complete_saved_inputs: custody,
        receiving_run_status: beforeRun.status, receiving_run_conclusion: beforeRun.conclusion,
        receiving_job_status: beforeJob.status, receiving_job_conclusion: beforeJob.conclusion,
        original_log_read_started: false, artifact_requested: false,
        actual_original_log_bytes_received: false, native_or_Torch_executed: false,
        original_failures_reclassified: false, application_qualified: false}};
    const log = await io.getJobLog(c.repository, r.job);
    await save("official/complete-receiving-job.log", log);
    // Preserve the whole log before any later metadata or artifact operation may fail.
    const runRaw = await io.getAPI(prefix + "/attempts/" + r.attempt);
    await save("official/run.after.json", runRaw);
    const jobsRaw = await io.getAPI(prefix + "/attempts/" + r.attempt + "/jobs?per_page=100");
    await save("official/jobs.after.json", jobsRaw);
    const artifactsRaw = await io.getAPI(prefix + "/artifacts?per_page=100");
    await save("official/artifacts.json", artifactsRaw);
    const result = receive({captureContractRaw, log, runRaw, jobsRaw, artifactsRaw});
    await save("complete-original-logs.json", result.manifest.raw);
    for (const row of result.logs) await save(row.member, row.raw);
    const proof = {schema: "heptatorch.complete-original-job-logs-host.collect.v1",
      status: "PASS_COMPLETE_ORIGINAL_JOB_LOG_HOST_COLLECTION",
      complete_receiving_proof: result.proof, complete_saved_inputs: custody.slice(),
      every_saved_original_body_read_back: true,
      before_and_after_receiving_API_raw_bytes_saved: true,
      original_target_after_metadata_raw_bytes_received: false,
      artifact_ZIP_bytes_received: false, native_or_Torch_executed: false,
      original_failures_reclassified: false, application_qualified: false};
    await save("host-readback.json", JSON.stringify(proof, null, 2) + "\n");
    return {proof, result, complete_saved_receipts: custody};
  }
  return Object.freeze({collect});
}
