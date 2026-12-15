#!/usr/bin/env python3
"""Verify the exact narrow-push successor, retaining whole forward/reverse source data."""
import ast
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE / "package/repository"
CI = "tools/ci/select_backward60003_reference_v1"
WORKFLOW = ".github/workflows/select-backward60003-reference.yml"
OLD = BASE / "evidence/manual-v1"


def fact(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def main():
    old_pins = json.loads((OLD / "prepared-contract-pins.json").read_text())
    new_pins = json.loads((BASE / "evidence/prepared-contract-pins.json").read_text())
    assert old_pins["reference_source_lock"] == new_pins["reference_source_lock"]
    assert old_pins["carrier_lock"] == new_pins["carrier_lock"]
    before = (OLD / "workflow.yml").read_text()
    after = (ROOT / WORKFLOW).read_text()
    insertion = ("  push:\n    branches:\n    - codex/hia-native-20261210-closure\n"
                 "    paths:\n    - tests/rankn_select_backward60003_v2_reference/**\n"
                 "    - tools/ci/select_backward60003_reference_v1/**\n")
    assert before.count("  workflow_dispatch: {}\n") == after.count("  workflow_dispatch: {}\n") == 1
    expected = before.replace("  workflow_dispatch: {}\n", "  workflow_dispatch: {}\n" + insertion)
    for left, right in ((old_pins["ci_source_lock"]["sha256"], new_pins["ci_source_lock"]["sha256"]),
                        (old_pins["verifier"]["sha256"], new_pins["verifier"]["sha256"]),
                        ("len(b)==" + str(old_pins["verifier"]["bytes"]), "len(b)==" + str(new_pins["verifier"]["bytes"]))):
        expected = expected.replace(left, right)
    assert expected == after
    reverse = after.replace(insertion, "")
    for left, right in ((new_pins["ci_source_lock"]["sha256"], old_pins["ci_source_lock"]["sha256"]),
                        (new_pins["verifier"]["sha256"], old_pins["verifier"]["sha256"]),
                        ("len(b)==" + str(new_pins["verifier"]["bytes"]), "len(b)==" + str(old_pins["verifier"]["bytes"]))):
        reverse = reverse.replace(left, right)
    assert reverse == before
    old_verify = (OLD / "verify.py").read_text()
    new_verify = (ROOT / CI / "verify.py").read_text()
    assert old_verify.replace("workflow_is_observed_dispatch_source=True", "workflow_is_observed_trigger_source=True") == new_verify
    old_lock = json.loads((OLD / "ci-source-lock.json").read_text())
    new_lock = json.loads((ROOT / CI / "source-lock.json").read_text())
    assert set(old_lock["files"]) == set(new_lock["files"]) and len(new_lock["files"]) == 57
    changed = [p for p in new_lock["files"] if new_lock["files"][p] != old_lock["files"][p]]
    assert changed == [CI + "/verify.py"]
    spec = importlib.util.spec_from_file_location("select_push_successor_source_only", ROOT / CI / "verify.py")
    module = importlib.util.module_from_spec(spec)
    exec(compile((ROOT / CI / "verify.py").read_bytes(), str(ROOT / CI / "verify.py"), "exec"), module.__dict__)
    _, facts, bodies = module.sources(ROOT, new_pins["ci_source_lock"]["sha256"])
    for name, raw in bodies.items():
        if name.endswith(".py"):
            ast.parse(raw, filename=name)
        if name.endswith(".json"):
            module.document(raw)
    pairs = {}
    for target, prior in ((WORKFLOW, "workflow.yml"), (CI + "/verify.py", "verify.py"),
                          (CI + "/source-lock.json", "ci-source-lock.json")):
        old_raw, new_raw = (OLD / prior).read_bytes(), (ROOT / target).read_bytes()
        pairs[target] = dict(before=fact(old_raw), after=fact(new_raw),
            whole_before_utf8=old_raw.decode(), whole_after_utf8=new_raw.decode(),
            forward_diff="".join(difflib.unified_diff(old_raw.decode().splitlines(True), new_raw.decode().splitlines(True),
                fromfile="manual-v1/" + target, tofile="push-v2/" + target)),
            reverse_diff="".join(difflib.unified_diff(new_raw.decode().splitlines(True), old_raw.decode().splitlines(True),
                fromfile="push-v2/" + target, tofile="manual-v1/" + target)))
    result = dict(schema="heptatorch.select60003.reference-push-entry-successor.v1",
        status="PASS_COMPLETE_ENTRY_SUCCESSOR_SOURCE_ONLY",
        branch="codex/hia-native-20261210-closure",
        paths=["tests/rankn_select_backward60003_v2_reference/**", "tools/ci/select_backward60003_reference_v1/**"],
        manual_entry_preserved=True, exact_forward_and_reverse=True,
        source_changes=["narrow branch/path push event", "neutral observed-trigger provenance key", "dependent exact CI pins"],
        reference_core_and_all_original_carriers_unchanged=True,
        unchanged_exact_CI_inputs=56, changed_exact_CI_inputs=changed,
        original_sealed_pins=old_pins, successor_pins=new_pins,
        pairs=pairs, all_current_source_pins=facts,
        trigger_documentation=[
            "https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_dispatch",
            "https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow"],
        reason="The brand-new workflow must be initialized without relying on default-branch manual registration; the allowed push starts only the new public reference and read-only original-data comparison.",
        native_executed=False, Torch_executed=False, original_process_rerun=False,
        official_reference=None, strict_reference_comparison=None, ref_writes=False)
    target = BASE / "evidence/push-successor-v2.json"
    with target.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps({key:result[key] for key in ("status", "branch", "paths", "manual_entry_preserved", "unchanged_exact_CI_inputs", "official_reference")}, sort_keys=True))


if __name__ == "__main__":
    main()
