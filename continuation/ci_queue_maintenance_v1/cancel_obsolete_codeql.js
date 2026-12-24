function cancellationDecision(run, expected, currentMain, comparison, repository) {
  if (typeof currentMain !== "string" || !/^[0-9a-f]{40}$/.test(currentMain)) return "invalid-current-main";
  if (run.status === "completed") return "already-completed";
  if (run.id !== expected.id || run.head_sha !== expected.head_sha
      || run.head_branch !== "main" || expected.head_branch !== "main"
      || run.path !== "dynamic/github-code-scanning/codeql" || run.path !== expected.path
      || run.workflow_id !== expected.workflow_id || run.event !== expected.event
      || run.run_attempt !== expected.run_attempt
      || run.repository?.full_name !== repository || run.head_repository?.full_name !== repository)
    return "run-identity-changed";
  if (run.head_sha === currentMain) return "current-main-preserved";
  if (!comparison || comparison.status !== "ahead" || comparison.behind_by !== 0
      || comparison.merge_base_commit?.sha !== run.head_sha || !(comparison.ahead_by > 0))
    return "not-obsolete-ancestor";
  return "cancel-obsolete-run";
}

const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");
const repository = "TrillionniumFoundation/HeptaTorch";
if (context.repo.owner + "/" + context.repo.repo !== repository || context.eventName !== "push"
    || context.ref !== "refs/heads/hia/continuation-20261215") throw Error("fixed maintenance context");
const planPin = {"path":"continuation/ci_queue_maintenance_v1/obsolete-codeql-plan.json","blob_sha":"5c1e5c7a50a07bff06900d2d10078bff0372c059","bytes":18430,"sha256":"f62af56665fa53af4731d4778cc032b5ec02b2736f99953aa71b914532a07cf9"};
const api = {owner: context.repo.owner, repo: context.repo.repo, request: {timeout: 15000}};
const entry = (await github.rest.repos.getContent({...api, path: planPin.path, ref: context.sha})).data;
if (entry.type !== "file" || entry.encoding !== "base64" || entry.path !== planPin.path || entry.sha !== planPin.blob_sha)
  throw Error("fixed whole plan entry");
const raw = Buffer.from(entry.content, "base64");
const sha256 = crypto.createHash("sha256").update(raw).digest("hex");
const git = crypto.createHash("sha1").update(Buffer.from("blob " + raw.length + "\0")).update(raw).digest("hex");
if (raw.length !== planPin.bytes || sha256 !== planPin.sha256 || git !== planPin.blob_sha) throw Error("whole plan identity");
const plan = JSON.parse(raw.toString("utf8"));
if (plan.schema !== "heptatorch.ci.obsolete-codeql.fixed-cancellation-plan.v1"
    || plan.repository !== repository || plan.targets.length !== 68 || plan.observed_count !== 68
    || new Set(plan.targets.map(x => x.id)).size !== 68) throw Error("fixed target domain");
const directory = path.join(process.env.RUNNER_TEMP, "heptatorch-codeql-maintenance-" + context.runId);
fs.mkdirSync(directory, {recursive: false, mode: 0o700});
core.exportVariable("CODEQL_MAINTENANCE_OUTPUT", directory);
function save(name, value) {
  const text = JSON.stringify(value, null, 2) + "\n";
  fs.writeFileSync(path.join(directory, name), text, {encoding: "utf8", flag: "wx", mode: 0o600});
}
save("plan.json", plan);
const report = {schema: "heptatorch.ci.obsolete-codeql.cancellation-result.v1",repository,
  workflow_head: context.sha,workflow_run: context.runId,plan: planPin,rows:[],
  force_cancel:false,security_configuration_changed:false,functional_runs_cancelled:false};
const deadline = Date.now() + 8 * 60000;
try {
  for (const expected of plan.targets) {
    if (Date.now() >= deadline) { report.budget_exhausted = true; break; }
    const row = {run_id: expected.id, expected_head: expected.head_sha, cancel_requested:false};
    report.rows.push(row);
    try {
      const run = (await github.rest.actions.getWorkflowRun({...api,run_id:expected.id})).data;
      save(String(expected.id) + "-before.json", run);
      row.observed_status = run.status;
      if (run.status === "completed") { row.decision = "already-completed"; continue; }
      const current = (await github.rest.git.getRef({...api,ref:"heads/main"})).data.object.sha;
      row.current_main = current;
      if (run.head_sha === current || run.head_sha === plan.observed_main) {
        row.decision = "protected-main-preserved"; continue;
      }
      const comparison = (await github.rest.repos.compareCommitsWithBasehead({
        ...api,basehead:expected.head_sha + "..." + current,per_page:1,page:2})).data;
      row.ancestry = {status:comparison.status,ahead_by:comparison.ahead_by,
        behind_by:comparison.behind_by,merge_base:comparison.merge_base_commit?.sha};
      row.decision = cancellationDecision(run,expected,current,comparison,repository);
      save(String(expected.id) + "-decision.json", row);
      if (row.decision !== "cancel-obsolete-run") continue;
      if (Date.now() >= deadline) {
        row.decision = "mutation-budget-expired";
        report.budget_exhausted = true;
        save(String(expected.id) + "-result.json", row);
        break;
      }
      row.cancel_requested = true;
      save(String(expected.id) + "-intent.json", {run_id:expected.id,head_sha:expected.head_sha,
        current_main:current,attempt:expected.run_attempt,request:"ordinary-cancel",automatic_retry:false});
      try {
        const cancelled = await github.rest.actions.cancelWorkflowRun({...api,run_id:expected.id});
        row.response_status = cancelled.status;
        if (cancelled.status !== 202) throw Error("unexpected cancel response");
      } catch (error) {
        row.response_status = typeof error.status === "number" ? error.status : null;
        row.cancel_error = String(error.name || "Error");
        if (error.status !== 409) throw error;
      }
      const after = (await github.rest.actions.getWorkflowRun({...api,run_id:expected.id})).data;
      save(String(expected.id) + "-after.json", after);
      row.after_status = after.status;
      row.after_conclusion = after.conclusion;
    } catch (error) {
      row.error = {name:String(error.name || "Error"),status:typeof error.status === "number" ? error.status : null};
    }
    save(String(expected.id) + "-result.json", row);
  }
} finally {
  report.examined = report.rows.length;
  report.requests = report.rows.filter(x=>x.cancel_requested).length;
  report.accepted = report.rows.filter(x=>x.response_status===202).length;
  report.readback_cancelled = report.rows.filter(x=>x.after_status==="completed"&&x.after_conclusion==="cancelled").length;
  report.status = report.rows.some(x=>x.error) || report.budget_exhausted
    ? "PARTIAL_RESULT_RETAINED" : "COMPLETE_FIXED_DOMAIN_EXAMINED";
  save("report.json", report);
  core.info(JSON.stringify(report));
}
return {status:report.status,examined:report.examined,requests:report.requests,
  accepted:report.accepted,readback_cancelled:report.readback_cancelled};
