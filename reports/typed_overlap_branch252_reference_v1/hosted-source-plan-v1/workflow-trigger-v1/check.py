import argparse
import ast
import hashlib
import json
from pathlib import Path
import yaml

WF = ".github/workflows/torch-overlap-branch252-reference-v1.yml"
MOD = "tools/ci/typed_overlap_branch252_reference_v1/"
LOCK_SHA = "8ab2aaa40f20c2debdaa645453207984d47fcaed5a61734dd60c9a674182c1fb"
MARKER = "[branch252-first-reference]"
EXPECTED_IF = """${{ github.event_name == 'workflow_dispatch' ||
    (github.event_name == 'push' && github.ref == 'refs/heads/main' &&
     contains(github.event.head_commit.message, '[branch252-first-reference]')) }}"""

def digest(data):
    return hashlib.sha256(data).hexdigest()

def pin(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": digest(data)}

def inverse(current, basis, edits):
    decoded = current.decode("utf-8")
    for edit in reversed(edits):
        assert decoded.count(edit["after"]) == 1
        decoded = decoded.replace(edit["after"], edit["before"])
    assert decoded.encode("utf-8") == basis
    forward = basis.decode("utf-8")
    for edit in edits:
        assert forward.count(edit["before"]) == 1
        forward = forward.replace(edit["before"], edit["after"])
    assert forward.encode("utf-8") == current

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repository", required=True, type=Path)
    ap.add_argument("--basis", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    assert not args.output.exists()
    edits = json.loads((args.basis / "edits.json").read_text())
    wb = (args.repository / WF).read_bytes()
    rb = (args.repository / MOD / "README.md").read_bytes()
    before_w = (args.basis / "basis.workflow.yml").read_bytes()
    before_r = (args.basis / "basis.README.md").read_bytes()
    inverse(wb, before_w, edits["workflow"]["edits"])
    inverse(rb, before_r, edits["readme"]["edits"])
    for spec, before, after in [(edits["workflow"], before_w, wb),
                                 (edits["readme"], before_r, rb)]:
        assert digest(before) == spec["before_sha256"]
        assert digest(after) == spec["after_sha256"]
    y = yaml.load(wb, Loader=yaml.BaseLoader)
    assert set(y["on"]) == {"workflow_dispatch", "push"}
    assert y["on"]["push"] == {"branches": ["main"], "paths": [WF]}
    job = y["jobs"]["branch252"]
    assert job["if"] == EXPECTED_IF
    assert job["runs-on"] == "ubuntu-24.04" and job["timeout-minutes"] == "180"
    assert y["permissions"] == {"contents": "read"}
    assert y["concurrency"]["cancel-in-progress"] == "false"
    assert len(y["jobs"]) == 1
    steps = job["steps"]
    checkout = steps[0]
    assert checkout["uses"] == "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"
    assert checkout["with"]["persist-credentials"] == "false"
    assert checkout["with"]["sparse-checkout-cone-mode"] == "false"
    lock_path = args.repository / MOD / "inputs.json"
    lock_data = lock_path.read_bytes()
    assert digest(lock_data) == LOCK_SHA
    lock = json.loads(lock_data)
    assert len(lock["files"]) == 19
    assert (lock["reference_cases"], lock["reference_backwards"]) == (252, 756)
    assert (lock["source_timeout_seconds"], lock["reference_timeout_seconds"],
            lock["fixed_environment_timeout_seconds"], lock["required_free_bytes"]) == (
                120, 600, 7500, 20 * 1024**3)
    expected_sparse = {"/" + p for p in lock["files"]} | {
        "/" + WF, "/" + MOD + "inputs.json"}
    assert set(checkout["with"]["sparse-checkout"].splitlines()) == expected_sparse
    inputs_before = {}
    for path, expected in lock["files"].items():
        actual_path = args.repository / path
        actual = pin(actual_path)
        assert actual == expected, (path, actual, expected)
        inputs_before[path] = actual
        if path.endswith(".py"):
            ast.parse(actual_path.read_bytes(), filename=path)
    source_step, actual_step = steps[2], steps[3]
    assert source_step["run"].count(LOCK_SHA) == 1
    assert actual_step["run"].count(LOCK_SHA) == 1
    assert source_step["run"].rstrip().endswith("--plan")
    assert not actual_step["run"].rstrip().endswith("--plan")
    assert steps[4]["if"] == "always()" and steps[5]["if"] == "always()"
    assert "tools/ci/package_evidence_v1.py" in steps[4]["run"]
    assert steps[5]["uses"] == "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"
    assert steps[5]["with"]["if-no-files-found"] == "error"
    assert steps[5]["with"]["compression-level"] == "0"
    assert steps[5]["with"]["retention-days"] == "30"
    controls = []
    for event, branch, message, workflow_changed, wanted in [
        ("push", "refs/heads/main", "first " + MARKER, True, True),
        ("push", "refs/heads/main", "evidence only", True, False),
        ("push", "refs/heads/topic", "first " + MARKER, True, False),
        ("push", "refs/heads/main", "first " + MARKER, False, False),
        ("pull_request", "refs/heads/main", "first " + MARKER, True, False),
        ("workflow_dispatch", "refs/heads/main", "", False, True),
    ]:
        job_condition = event == "workflow_dispatch" or (
            event == "push" and branch == "refs/heads/main" and MARKER in message)
        event_filter = event == "workflow_dispatch" or (
            event == "push" and branch == "refs/heads/main" and workflow_changed)
        actual = job_condition and event_filter
        assert actual is wanted
        controls.append(dict(event=event, branch=branch, message=message,
                             workflow_changed=workflow_changed,
                             expected=wanted, actual=actual))
    inputs_after = {p: pin(args.repository / p) for p in inputs_before}
    assert inputs_after == inputs_before
    report = {
        "status": "PASS_NARROW_MAIN_PUSH_TRIGGER_SOURCE_CHECK",
        "scope": "Static YAML wiring, complete source inverse and fixed-input readback only.",
        "workflow": pin(args.repository / WF),
        "readme": pin(args.repository / MOD / "README.md"),
        "inverse_edits": {"workflow": 2, "readme": 1},
        "whole_old_sources_restored": True,
        "fixed_inputs": inputs_before, "inputs_before_after_equal": True,
        "sparse_paths": len(expected_sparse), "trigger_controls": controls,
        "original_limits_and_population_unchanged": True,
        "manual_dispatch_performed": False, "reference_launched": False,
        "Torch_executed": False, "HIA_native_executed": False,
        "resource_cgroups_executed": False, "desktop48fc_fence_outcome": "UNKNOWN",
    }
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "workflow": report["workflow"],
                      "fixed_inputs": 19, "controls": len(controls),
                      "Torch_executed": False}, sort_keys=True))

if __name__ == "__main__":
    main()
