"""Verify captured official CI authority without substituting metadata for raw ZIP readback."""
import argparse
import hashlib
import json
import re
from pathlib import Path

RUN = 49485818668
JOB = 152340151503
HEAD = "10088bf27ca5c156c3fb46f7c4f14e5edd3daec9"
SOURCE = "d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b"
NATIVE = "0fb77e7ed6e2f275782da4ccffc0aa83522c798171a8069f72bc188527e0b6fd"
ARTIFACT = 16871548340
DIGEST = "bb5d8c22adda81694f2a32d8f5cfd130806d54de9f35a203450f65bac410cca3"
SCHEMA = "heptatorch.combined2043.ci-complete-three-gates.v1"
SCOPE = "one op44 edge; finite seed; positive injective nonempty view; strict contiguous leaf; retain_graph=True"

def require(value, message):
    if not value:
        raise ValueError(message)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--evidence-root", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    inputs = {}
    def read(name):
        raw = (a.evidence_root / name).read_bytes()
        inputs[name] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
        return raw
    run = json.loads(read("official-run.json"))
    jobs = json.loads(read("official-jobs.json"))
    artifacts = json.loads(read("official-artifacts.json"))
    log = read("complete-job.log").decode("utf-8")
    recorded = json.loads(read("complete-three-gates.stdout.json"))
    download = json.loads(read("artifact-download-attempt.json"))
    require((run["id"], run["head_sha"], run["run_attempt"], run["status"], run["conclusion"]) ==
            (RUN, HEAD, 1, "completed", "success"), "official run identity/result")
    require(run["path"] == ".github/workflows/hia2043-extensions.yml", "workflow")
    require(jobs["total_count"] == 1 and len(jobs["jobs"]) == 1, "complete official job population")
    job = jobs["jobs"][0]
    require((job["id"], job["run_id"], job["head_sha"], job["run_attempt"], job["status"], job["conclusion"]) ==
            (JOB, RUN, HEAD, 1, "completed", "success"), "official job identity/result")
    steps = {s["number"]: s for s in job["steps"]}
    require(len(steps) == len(job["steps"]), "duplicate step number")
    expected_success = set(range(1, 26)) | {27, 53, 54, 55}
    require(set(steps) == expected_success | {26}, "complete step population")
    for n in expected_success:
        require(steps[n]["status"] == "completed" and steps[n]["conclusion"] == "success",
                "required step " + str(n))
    require(steps[26]["status"] == "completed" and steps[26]["conclusion"] == "skipped",
            "retry only skipped after primary success")
    require(artifacts["total_count"] == 1 and len(artifacts["artifacts"]) == 1, "artifact population")
    artifact = artifacts["artifacts"][0]
    require((artifact["id"], artifact["name"], artifact["size_in_bytes"], artifact["digest"], artifact["expired"]) ==
            (ARTIFACT, "hia2043-49485818668-1", 1881491590, "sha256:" + DIGEST, False),
            "official artifact identity")
    require((artifact["workflow_run"]["id"], artifact["workflow_run"]["head_sha"]) == (RUN, HEAD),
            "artifact execution binding")
    found = []
    for line in log.splitlines():
        text = re.sub(r"^\d{4}-\d\d-\d\dT[0-9:.]+Z ", "", line)
        if text.startswith("{") and '"schema": "' + SCHEMA + '"' in text:
            doc = json.loads(text)
            if doc.get("schema") == SCHEMA:
                found.append(doc)
    require(len(found) == 1 and found[0] == recorded, "one complete joined stdout report")
    require(recorded["status"] == "PASS_COMPLETE2043_ORIGINAL136_FIVE_ENTRY120_AND_MIXED6", "joined result")
    require((recorded["source_sha256"], recorded["native_sha256"], recorded["functions"], recorded["units"]) ==
            (SOURCE, NATIVE, 2043, 37), "complete runtime identity")
    require(recorded["explicit120"] == {
        "case_runs":120, "entry_runs":5, "original_cases":24, "fields":23800,
        "raw_files":1855, "refused":40, "supported":80,
        "complete_denominators":{"events":7520,"frames":1680,"owners":5840,"queries":560,"snapshots":1400,"tensors":440}
    }, "whole five-entry120 denominator")
    require(recorded["original136"] == {
        "cases":136,"counts":{"backwards":460,"clears":40,"domain_refusals":16,"format_refusals":408,
        "gradients_created":160,"late_rollbacks":460,"private_leaf_backwards":60,"snapshots":3384,"tensors_retired":568},
        "fields":57528,"frames":4030,"ordered_events":16884,"owner_observations":12854,
        "raw_files":2729,"refused":16,"supported":120
    }, "whole original136 denominator")
    require(recorded["mixed6"] == {
        "cases":6,"counts":{"attached_binding_exports":70,"clear_late_rollbacks":2,"cleared_binding_exports":10,
        "explicit_exports":80,"explicit_full17_snapshots":80,"explicit_late_rollbacks":80,"explicit_releases":80,
        "opcode212":16,"opcode213":16,"opcode214":16,"opcode215":16,"opcode216":16,
        "private_leaf_backwards_preserved":4,"stale_backward_refusals":2},
        "explicit_output_fields":1360,"frames":490,"ordered_events":2014,"owner_observations":1524,"raw_files":287
    }, "whole mixed6 denominator")
    for k in ["all_three_gates_executed_on_same_native_image", "complete117_cold_pair_before_and_after",
              "original_numerical_Owner_and_replay_predicates_unchanged"]:
        require(recorded[k] is True, k)
    for k in ["automatic_backward_uses_combined216", "other_parent_runtime_numerical_acceptance_inherited",
              "full_pytorch_rewrite_complete"]:
        require(recorded[k] is False, k)
    require(recorded["automatic_scope"] == SCOPE, "automatic domain retained")
    expected_reports = {
        "automatic-admission-after.json", "automatic-admission-before.json",
        "automatic-five-entry-original24/report.json", "automatic-mixed6/replay.json", "automatic-mixed6/report.json",
        "automatic-original136/actual/replay.json", "automatic-original136/actual/report.json",
        "automatic-original136/report.json"
    }
    require(set(recorded["complete_reports"]) == expected_reports, "complete report identities")
    for identity in recorded["complete_reports"].values():
        require(set(identity) == {"bytes", "sha256"} and type(identity["bytes"]) is int and identity["bytes"] > 0
                and re.fullmatch("[0-9a-f]{64}", identity["sha256"]), "report identity")
    require(recorded["complete_reports"]["automatic-admission-after.json"] ==
            recorded["complete_reports"]["automatic-admission-before.json"], "complete cold pair before/after")
    require("SHA256 digest of uploaded artifact zip is " + DIGEST in log and
            "Final size is 1881491590 bytes. Artifact ID is " + str(ARTIFACT) in log,
            "upload log matches official artifact")
    require(download["isError"] is True and download["structuredContent"]["error_code"] == "UNKNOWN",
            "preserved actual ZIP download failure")
    result = {
        "schema":"heptatorch.combined2043.independent-official-ci-authority.v1",
        "status":"PASS_COMPLETE2043_OFFICIAL_CI_AND_ALL_THREE_GATES",
        "run_id":RUN,"job_id":JOB,"head_sha":HEAD,"attempt":1,
        "source_sha256":SOURCE,"native_sha256":NATIVE,"functions":2043,"units":37,"complete_artifacts":117,
        "case_executions":262,"raw_gate_files":4871,"frames":6200,"owner_observations":20218,
        "ordered_events":26418,"full17_fields":82688,
        "required_successful_steps":sorted(expected_success),"skipped_retry_step":26,
        "official_finalized_artifact":artifact,
        "artifact_ZIP_download_and_readback_claimed":False,
        "runtime_results_reexecuted_by_this_reader":False,
        "desktop_failures_reclassified":False,
        "automatic_scope":SCOPE,
        "full_pytorch_rewrite_complete":False,
        "all_complete_input_files":inputs
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))

if __name__ == "__main__":
    main()
