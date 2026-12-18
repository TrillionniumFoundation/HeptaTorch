#!/usr/bin/env python3
"""Static source and workflow wiring only; no network, Torch, or HIA."""
import ast
import hashlib
import json
from pathlib import Path
import sys

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def main():
    repo = Path(sys.argv[1]).resolve(strict=True)
    target = Path(sys.argv[2])
    need(not target.exists(), "new workflow review record")
    driver_path = "tools/ci/typed_overlap_branch252_transport_v1/run.py"
    lock_path = "tools/ci/typed_overlap_branch252_transport_v1/inputs.json"
    workflow_path = ".github/workflows/torch-branch252-original-artifact-transport-v1.yml"
    driver = (repo / driver_path).read_bytes()
    lock_raw = (repo / lock_path).read_bytes()
    workflow_raw = (repo / workflow_path).read_bytes()
    workflow = workflow_raw.decode()
    lock = json.loads(lock_raw)
    fixed = lock["files"]
    wanted = {
        driver_path,
        "tools/ci/typed_overlap_branch252_reference_v1/read_artifact.py",
        "tools/ci/package_evidence_v1.py",
    }
    need(set(fixed) == wanted, "all three exact source inputs")
    imports = {}
    for name, record in fixed.items():
        raw = (repo / name).read_bytes()
        need(pin(raw) == record, "whole fixed source " + name)
        parsed = ast.parse(raw, filename=name)
        compile(parsed, name, "exec", dont_inherit=True)
        imports[name] = sorted({a.name.split(".")[0] for n in ast.walk(parsed)
            if isinstance(n, ast.Import) for a in n.names}
            | {n.module.split(".")[0] for n in ast.walk(parsed)
               if isinstance(n, ast.ImportFrom) and n.module})
        need(not ({"torch", "numpy", "ctypes"} & set(imports[name])),
             "ordinary Python import boundary")
    need(lock["original_artifact_id"] == 17206034707
         and lock["original_reference_run"] == 50251042279
         and lock["original_reference_restart"] is False
         and lock["ordinary_Python_only"] is True
         and lock["partition_bytes"] == 134217728, "original read-only custody boundary")
    need(lock["original_artifact"] == dict(bytes=698953419,
        sha256="8e8078fa2c1fd34ef9eee30fc00710ce63df86cf43bf7019ff76f5d21bf8e946"),
        "whole original ZIP pinned")
    need(workflow.count("--input-lock-sha256 " + pin(lock_raw)["sha256"]) == 3,
         "plan, controls, and actual run all consume the same whole lock")
    for text in (
        "    branches: [main]",
        "      - " + workflow_path,
        "github.event_name == 'push' && github.ref == 'refs/heads/main'",
        "contains(github.event.head_commit.message, '[branch252-original-artifact-transport]')",
        "  cancel-in-progress: false",
        "  contents: read\n  actions: read",
        "    timeout-minutes: 30",
        "          persist-credentials: false",
        '          GH_TOKEN: ${{ github.token }}',
    ):
        need(text in workflow, "exact read-only workflow/unique trigger field " + text)
    need(workflow.count("uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803") == 1,
         "exact pinned checkout action")
    need(workflow.count("uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02") == 7,
         "one small artifact and six exact-part artifacts")
    sparse = workflow.split("          sparse-checkout: |\n", 1)[1].split("      - name:", 1)[0]
    actual_sparse = {line.strip().removeprefix("/") for line in sparse.splitlines() if line.strip()}
    need(actual_sparse == wanted | {workflow_path, lock_path}, "closed five-path sparse checkout")
    need(workflow.count("--plan\n") == 1 and workflow.count("--selftest\n") == 1,
         "one source-only and one ordinary small-file control stage")
    need(workflow.count('            --output "$RUNNER_TEMP/branch252-original-transport/actual"') == 1,
         "one actual artifact-read stage")
    need(workflow.count("      - name: Upload unchanged original ZIP part ") == 6,
         "six unmodified-ZIP partition uploads")
    small_upload = workflow.index("      - name: Upload complete small reference and custody evidence first")
    all_parts = []
    for number in range(6):
        key = "%02d" % number
        start = workflow.index("      - name: Upload unchanged original ZIP part " + key)
        need(start > small_upload, "small complete reference evidence is uploaded first")
        block = workflow[start:].split("\n      - name:", 1)[0]
        need("        if: always()" in block
             and "part-" + key + "/\n" in block
             and "          if-no-files-found: warn" in block
             and "          compression-level: 0" in block
             and "          retention-days: 30" in block,
             "preserve available original parts on success and failure " + key)
        all_parts.append(key)
    need("            --exclude actual/download-process/stdout \\\n" in workflow
         and "            --exclude actual/parts \\\n" in workflow,
         "small archive explicitly externalizes raw ZIP and part trees")
    need(workflow.count("        if: always()") == 8,
         "packaging and all seven artifact uploads retain failure outputs")
    src = driver.decode()
    for token in (
        "require_expected=before==expected", "source_matches_expected=before==expected",
        'need(pin(archive)==EXPECTED,"whole original official ZIP bytes")',
        'quota["remaining"]>=6',
        '"status"]=="completed" and original_job["conclusion"]=="success"',
        '"reference_full_reader_passed"] is True',
        '==(252,756)',
        'new_Torch_executed=False,new_HIA_native_executed=False',
        'original_reference_restarted=False,candidate2962_qualified=False',
    ):
        need(token in src, "whole-source custody and no-qualification-transfer guard " + token)
    need('"POST"' not in src and '"PATCH"' not in src and '"PUT"' not in src,
         "no GitHub API write in transport process")
    result = dict(status="PASS_TRANSPORT_WORKFLOW_STATIC_WIRING_ONLY",
        workflow=pin(workflow_raw), driver=pin(driver), input_lock=pin(lock_raw),
        fixed_sources=fixed, imported_modules=imports, parts=all_parts,
        original_reference_restarted=False, actual_artifact_downloaded_by_this_check=False,
        Torch_HIA_native_executed=False, synthetic_controls_are_not_actual_reference=True)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=result["status"],fixed_inputs=len(fixed),parts=len(all_parts))))
if __name__ == "__main__":
    main()
