function matchesRun(run, expected, repository) {
  const keys = ["id", "head_sha", "head_branch", "path", "workflow_id", "event",
    "run_attempt", "run_number", "name", "created_at"];
  return !!run && !!expected && keys.every(key => run[key] === expected[key])
    && run.repository?.full_name === repository && run.head_repository?.full_name === repository;
}
function cancellationDecision(run, expected, superseding, anchor, comparison, repository, jobs) {
  if (!matchesRun(run, expected, repository)) return "run-identity-changed";
  if (run.status === "completed") return "already-completed";
  if (!superseding || !anchor || !/^[0-9a-f]{40}$/.test(superseding.head_sha || "")
      || superseding.repository?.full_name !== repository
      || superseding.head_repository?.full_name !== repository
      || superseding.head_branch !== expected.head_branch || anchor.head_branch !== expected.head_branch
      || superseding.path !== expected.path || anchor.path !== expected.path
      || superseding.workflow_id !== expected.workflow_id || anchor.workflow_id !== expected.workflow_id
      || !Number.isSafeInteger(superseding.id) || !Number.isSafeInteger(superseding.run_number)
      || !["queued", "pending", "in_progress", "completed"].includes(superseding.status)
      || (expected.kind === "obsolete_codeql" && ["cancelled", "skipped"].includes(superseding.conclusion)))
    return "superseding-run-invalid";
  if (run.id === superseding.id || run.head_sha === superseding.head_sha
      || run.id === anchor.id || run.head_sha === anchor.head_sha) return "latest-scan-preserved";
  if (superseding.run_number < anchor.run_number
      || Date.parse(superseding.created_at) < Date.parse(anchor.created_at)
      || !(superseding.run_number > run.run_number)
      || !(Date.parse(superseding.created_at) > Date.parse(run.created_at)))
    return "not-newer-same-branch-run";
  if (superseding.run_number === anchor.run_number && !matchesRun(superseding, anchor, repository))
    return "fixed-baseline-changed";
  if (expected.kind === "obsolete_codeql") {
    if (expected.path !== "dynamic/github-code-scanning/codeql"
        || expected.head_branch !== "main" || expected.workflow_id !== 419314907
        || expected.event !== "dynamic" || !["queued", "in_progress"].includes(run.status))
      return "outside-codeql-domain";
  } else if (expected.kind === "superseded_source") {
    if (expected.id !== 51561146140
        || expected.head_sha !== "f6091e0f253d41b92ec6b0316adcc52a988d8ef5"
        || expected.head_branch !== "hia/continuation-20261215"
        || expected.path !== ".github/workflows/hia-i64-expanded-source.yml"
        || expected.workflow_id !== 466677938 || expected.event !== "push"
        || expected.run_attempt !== 1 || run.status !== "queued"
        || anchor.id !== 51563321245
        || anchor.head_sha !== "a612fb262958047b5d6af14389fdc742d6b9d2ec"
        || !matchesRun(superseding, anchor, repository))
      return "outside-exact-source-exception";
    if (!jobs || jobs.total_count !== 1 || !Array.isArray(jobs.jobs) || jobs.jobs.length !== 1)
      return "source-job-shape-changed";
    const job = jobs.jobs[0];
    if (job.id !== 159356416709 || job.run_id !== run.id || job.head_sha !== run.head_sha
        || job.status !== "queued" || job.runner_id !== 0
        || !Array.isArray(job.steps) || job.steps.length !== 0)
      return "source-started-or-job-changed";
  } else return "outside-fixed-kind";
  if (!comparison || comparison.status !== "ahead" || comparison.behind_by !== 0
      || !Number.isSafeInteger(comparison.ahead_by) || comparison.ahead_by <= 0
      || comparison.base_commit?.sha !== run.head_sha
      || comparison.merge_base_commit?.sha !== run.head_sha
      || comparison.html_url !== "https://github.com/" + repository + "/compare/"
        + run.head_sha + "..." + superseding.head_sha)
    return "not-obsolete-ancestor";
  return expected.kind === "obsolete_codeql" ? "cancel-obsolete-run" : "cancel-exact-superseded-source";
}

const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");
const repository = "TrillionniumFoundation/HeptaTorch";
if (context.repo.owner + "/" + context.repo.repo !== repository || context.eventName !== "push"
    || context.ref !== "refs/heads/hia/continuation-20261215") throw Error("fixed maintenance context");
const planPin = {"path":"continuation/ci_queue_maintenance_v2/superseded-runs-plan.json","blob_sha":"95e1484afbc26919535ccabd1b07b805bddab087","bytes":188610,"sha256":"07e2186792967f6125219a718fe106a3cd6ecfd864b672b21c795016203b4aa9"};
const api = {owner: context.repo.owner, repo: context.repo.repo, request: {timeout: 15000}};
const entry = (await github.rest.repos.getContent({...api, path: planPin.path, ref: context.sha})).data;
if (entry.type !== "file" || entry.encoding !== "base64" || entry.path !== planPin.path || entry.sha !== planPin.blob_sha)
  throw Error("fixed whole plan entry");
const raw = Buffer.from(entry.content, "base64");
const sha256 = crypto.createHash("sha256").update(raw).digest("hex");
const git = crypto.createHash("sha1").update(Buffer.from("blob " + raw.length + "\0")).update(raw).digest("hex");
if (raw.length !== planPin.bytes || sha256 !== planPin.sha256 || git !== planPin.blob_sha) throw Error("whole plan identity");
const plan = JSON.parse(raw.toString("utf8"));
if (plan.schema !== "heptatorch.ci.superseded-runs.fixed-cancellation-plan.v2"
    || plan.repository !== repository || plan.targets.length !== 171 || plan.selection.total !== 171
    || new Set(plan.targets.map(x => x.id)).size !== 171
    || plan.targets.filter(x => x.kind === "obsolete_codeql").length !== 170
    || plan.targets.filter(x => x.kind === "superseded_source").length !== 1
    || plan.execution.max_api_requests !== 900 || plan.execution.max_elapsed_ms !== 480000
    || plan.execution.ordinary_cancel_only !== true || plan.execution.force_cancel !== false
    || plan.execution.retries !== 0 || plan.execution.request_timeout_ms !== 15000
    || plan.execution.source_fixed_baseline_may_be_auto_superseded_cancelled !== true
    || plan.protected_observed_functional_runs.some(p => plan.targets.some(t => t.id === p.id)))
  throw Error("fixed target domain");
for (const target of plan.targets) {
  const anchor = plan.baselines[target.baseline];
  if (!anchor || !Number.isSafeInteger(target.id) || !Number.isSafeInteger(target.workflow_id)
      || !Number.isSafeInteger(target.run_attempt) || !Number.isSafeInteger(target.run_number)
      || !/^[0-9a-f]{40}$/.test(target.head_sha)
      || !Number.isFinite(Date.parse(target.created_at))
      || target.ancestry.base !== target.head_sha || target.ancestry.head !== anchor.head_sha
      || target.ancestry.status !== "ahead" || target.ancestry.behind_by !== 0
      || !Number.isSafeInteger(target.ancestry.ahead_by) || target.ancestry.ahead_by <= 0
      || target.ancestry.base_commit !== target.head_sha || target.ancestry.merge_base_commit !== target.head_sha)
    throw Error("fixed complete preparation ancestry");
}
let apiRequests = 1;
async function apiCall(operation, terminalRead = false) {
  if (apiRequests >= 900 || (!terminalRead && Date.now() >= deadline)) {
    const error = new Error("fixed API/time budget exhausted");
    error.name = "MaintenanceBudgetExceeded";
    throw error;
  }
  apiRequests += 1;
  return await operation();
}
const directory = path.join(process.env.RUNNER_TEMP, "heptatorch-superseded-maintenance-" + context.runId);
fs.mkdirSync(directory, {recursive: false, mode: 0o700});
core.exportVariable("CODEQL_MAINTENANCE_OUTPUT", directory);
function save(name, value) {
  const text = JSON.stringify(value, null, 2) + "\n";
  fs.writeFileSync(path.join(directory, name), text, {encoding: "utf8", flag: "wx", mode: 0o600});
}
save("plan.json", plan);
const report = {schema: "heptatorch.ci.superseded-runs.cancellation-result.v2",repository,
  workflow_head: context.sha,workflow_run: context.runId,plan: planPin,rows:[],
  force_cancel:false,automatic_retry:false,security_configuration_changed:false,
  other_functional_runs_cancelled:false,exact_source_exception:51561146140};
const deadline = Date.now() + 8 * 60000;
try {
  for (const expected of plan.targets) {
    if (Date.now() >= deadline || apiRequests >= 898) { report.budget_exhausted = true; break; }
    const row = {run_id: expected.id, expected_head: expected.head_sha, kind:expected.kind, cancel_requested:false};
    report.rows.push(row);
    try {
      let run = await apiCall(async () => (await github.rest.actions.getWorkflowRun({...api,run_id:expected.id})).data);
      save(String(expected.id) + "-before.json", run);
      row.observed_status = run.status;
      if (run.status === "completed") { row.decision = "already-completed"; continue; }
      if (plan.protected_snapshot_heads.includes(run.head_sha)) {
        row.decision = "protected-snapshot-head-preserved"; continue;
      }
      const anchor = plan.baselines[expected.baseline];
      let superseding;
      if (expected.kind === "obsolete_codeql") {
        const latest = await apiCall(async () => (await github.rest.actions.listWorkflowRuns({
          ...api,workflow_id:expected.workflow_id,branch:expected.head_branch,per_page:1,page:1})).data);
        save(String(expected.id) + "-latest-branch-scan.json", latest);
        if (!Array.isArray(latest.workflow_runs) || latest.workflow_runs.length !== 1) {
          row.decision = "latest-branch-scan-unavailable"; continue;
        }
        superseding = latest.workflow_runs[0];
      } else {
        superseding = await apiCall(async () => (await github.rest.actions.getWorkflowRun({...api,run_id:anchor.id})).data);
        save(String(expected.id) + "-fixed-superseding-run.json", superseding);
      }
      let jobs = null;
      if (expected.kind === "superseded_source") {
        jobs = await apiCall(async () => (await github.rest.actions.listJobsForWorkflowRun({
          ...api,run_id:expected.id,filter:"latest",per_page:100})).data);
        save(String(expected.id) + "-queued-jobs-before.json", jobs);
      }
      row.superseding_run = {id:superseding.id,head_sha:superseding.head_sha,
        head_branch:superseding.head_branch,workflow_id:superseding.workflow_id,run_number:superseding.run_number};
      row.decision = cancellationDecision(run,expected,superseding,anchor,null,repository,jobs);
      if (row.decision !== "not-obsolete-ancestor") continue;
      const comparison = await apiCall(async () => (await github.rest.repos.compareCommitsWithBasehead({
        ...api,basehead:expected.head_sha + "..." + superseding.head_sha,per_page:1,page:2})).data);
      save(String(expected.id) + "-complete-ancestry.json", comparison);
      row.ancestry = {status:comparison.status,ahead_by:comparison.ahead_by,
        behind_by:comparison.behind_by,base:comparison.base_commit?.sha,merge_base:comparison.merge_base_commit?.sha};
      if (expected.kind === "superseded_source") {
        jobs = await apiCall(async () => (await github.rest.actions.listJobsForWorkflowRun({
          ...api,run_id:expected.id,filter:"latest",per_page:100})).data);
        run = await apiCall(async () => (await github.rest.actions.getWorkflowRun({...api,run_id:expected.id})).data);
        save(String(expected.id) + "-queued-jobs-immediately-before.json", jobs);
        save(String(expected.id) + "-run-immediately-before.json", run);
      }
      row.decision = cancellationDecision(run,expected,superseding,anchor,comparison,repository,jobs);
      save(String(expected.id) + "-decision.json", row);
      if (!["cancel-obsolete-run", "cancel-exact-superseded-source"].includes(row.decision)) continue;
      if (Date.now() >= deadline || apiRequests + 2 > 900) {
        row.decision = "mutation-budget-expired";
        report.budget_exhausted = true;
        save(String(expected.id) + "-result.json", row);
        break;
      }
      row.cancel_requested = true;
      save(String(expected.id) + "-intent.json", {run_id:expected.id,head_sha:expected.head_sha,
        superseding_run:row.superseding_run,attempt:expected.run_attempt,request:"ordinary-cancel",automatic_retry:false});
      try {
        const cancelled = await apiCall(() => github.rest.actions.cancelWorkflowRun({...api,run_id:expected.id}));
        row.response_status = cancelled.status;
        if (cancelled.status !== 202) throw Error("unexpected cancel response");
      } catch (error) {
        row.response_status = typeof error.status === "number" ? error.status : null;
        row.cancel_error = String(error.name || "Error");
        if (error.status !== 409) throw error;
      }
      const after = await apiCall(async () => (await github.rest.actions.getWorkflowRun({...api,run_id:expected.id})).data, true);
      save(String(expected.id) + "-after.json", after);
      row.after_status = after.status;
      row.after_conclusion = after.conclusion;
    } catch (error) {
      row.error = {name:String(error.name || "Error"),status:typeof error.status === "number" ? error.status : null};
      if (error.status === 403 || error.status === 429) {
        row.terminal_api_stop = true;
        save(String(expected.id) + "-result.json", row);
        report.terminal_api_stop = {run_id:expected.id,status:error.status,automatic_retry:false};
        break;
      }
    }
    save(String(expected.id) + "-result.json", row);
  }
} finally {
  report.api_requests = apiRequests;
  report.examined = report.rows.length;
  report.requests = report.rows.filter(x=>x.cancel_requested).length;
  report.accepted = report.rows.filter(x=>x.response_status===202).length;
  report.source_cancel_requests = report.rows.filter(x=>x.kind==="superseded_source"&&x.cancel_requested).length;
  report.codeql_cancel_requests = report.rows.filter(x=>x.kind==="obsolete_codeql"&&x.cancel_requested).length;
  report.readback_cancelled = report.rows.filter(x=>x.after_status==="completed"&&x.after_conclusion==="cancelled").length;
  report.status = report.rows.some(x=>x.error) || report.budget_exhausted
    ? "PARTIAL_RESULT_RETAINED" : "COMPLETE_FIXED_DOMAIN_EXAMINED";
  save("report.json", report);
  core.info(JSON.stringify(report));
}
return {status:report.status,examined:report.examined,requests:report.requests,
  accepted:report.accepted,readback_cancelled:report.readback_cancelled};
