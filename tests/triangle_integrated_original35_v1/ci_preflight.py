#!/usr/bin/env python3
"""Compile new qualification sources and syntax-check every workflow Bash body."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys

OLD_COMMIT = "44876618468875bd9620ac8d9dea3e4ad814e9d5"
HEPTA_COMMIT = "f33d8da316de8fdf27b504371f1a5310997ff548"
CHECKOUT = "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"
SHELL = "python3.12 -I -S -B tools/strict_private_reference_v1/capture.py {0}"
BASE_WORKFLOW_BLOB = "a878603e5ef8575f25d47a65f933f4f77901c4a1"
BASE_WORKFLOW_SHA256 = "3fa24395bd8a66e23f7ba28a1ecc53615435e04307966e36e90432e278fa73be"
BUILD_SCRIPTS = {
    "Rebuild native HIA compiler and both pinned linkers":
        "b183741a4d6a69fd0f2cd1df499b79bdf206c49e5ec75d417a7ad429c718496a",
    "Reconstruct the complete historical2305 parent and cold-build the common2322 image twice":
        "9a7a671c67f3e7ce0d7f198e5fcef04446ec83bacf2be988ef9e69d7af8d8d15",
}
OLD_PINS = {
    "tests/current_runtime_fixtures.py": "a8c00f1958bf9166d1e36c012bec95b29333a6cd434a19b2296c5ce4434c175b",
    "tests/current_runtime_process.py": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
    "tests/qualify_current_runtime.py": "ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618",
    "tests/current_runtime_legacy/run.py": "e4f3c6118ce66bcec7489533a876652075674bca86ecb05cb4183b0a1780cb42",
    "tests/current_runtime_historical/profile.py": "8ad021bcc8380818f0c8c9c2a177c665aba76a5aabdb85f1b3d3826555df750e",
    "tests/sum_f32_review/fusion.py": "d40259dd324b3f97e5b2a96e241249acd15e9e13fdbfcfc5e75d8b5f88e7112c",
    "tests/sum_f32_review/fusion_support.py": "a6c9639e16d4ac030c86b63e177bc830b70745519be557915bfd7c1ee16a4084",
    "tests/sum_f32_review/source-manifest.json": "a97c262047f17c50a9ad77815754644e1df19350ec2511f274997b4711dda974",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tools/current_runtime/source/runtime.hepta": "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c",
    "tools/current_runtime/integrated_activation1177_gradfn_mode/observer_adapter.py": "de17ccab84ee8367f9e0936b874c87da3ac02a9e3140d5bf0c066aa462331432",
    "continuation/20261117/evidence/root-sum-integral-original76-reviewed-intent-v1.json": "2fb7e1f6a95e5cd6d0fe80468e414d65731f7b9d87852a33ec3c1812fbff07e8",
    "continuation/20261117/evidence/root-sum-integral-native24-reviewed-intent-v2.json": "4050bf41236f33080d590d0b65bbf1359f9834d4001eb64883a62cbef2153efc",
    "validation/current-runtime76-reference/complete.tar.xz": "ce4aff6daaf5bb727fa6a520cbecf98dd8e09e67ffffa6cb60171a210b82e490",
    "validation/current-runtime76-reference/manifest.json": "a3d49014e99b68a98a7cc41a787d4fa6102129b63aed720dc857b5d6e862ef4d",
    "validation/current-runtime-baseline/complete.tar.xz": "7656fa9e918ed4ef73d29009da3cf6fb0840fe0b4d0775f3a37b7871ef25bde8",
    "validation/current-runtime-baseline/manifest.json": "e4ac41437792606e36524d85e1f2049c106527ffcbf8055cebf068c4f83547ca",
}
REQUIRED_PYTHON = {
    "admission.py", "f32.py", "f32_replay.py", "f32_suite.py",
    "legacy76.py", "legacy76_explicit.py", "getter_diagnostic.py",
    "legacy76_read.py", "legacy76_suite.py", "ci_preflight.py", "ci_inventory.py",
    "ci_admission.py", "ci_entry.py",
}


def need(ok, message):
    if not ok:
        raise ValueError("original76 CI preflight: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "fixed-original", "upstream", "workflow", "output"):
        ap.add_argument("--" + name, type=Path, required=True)
    args = ap.parse_args()
    need(sys.version_info[:2] == (3, 12) and __debug__ and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated unoptimized CPython3.12")
    repo = args.repository.resolve(strict=True)
    old = args.fixed_original.resolve(strict=True)
    upstream = args.upstream.resolve(strict=True)
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / "bash").mkdir()
    inputs, compiled, shells = {}, [], []
    report = dict(schema="heptatorch.original76.integrated2322.ci-preflight.v1", status="RUNNING",
        native_executed=False, Torch_executed=False, HIA_compiler_executed=False,
        original76_qualification_claimed=False, default_runtime_promotion_qualified=False)

    def read(path, pin=None):
        path = Path(path).absolute()
        a = path.lstat()
        need(not path.is_symlink() and stat.S_ISREG(a.st_mode), "ordinary complete input " + str(path))
        raw = path.read_bytes()
        b = path.lstat()
        key = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        need(key(a) == key(b) and (pin is None or sha(raw) == pin), "stable exact input " + str(path))
        row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(a.st_mode))
        need(inputs.setdefault(str(path), row) == row, "unchanged complete rebound input")
        return raw

    def git_head(path):
        child = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        need(child.returncode == 0 and not child.stderr, "complete checkout identity")
        return child.stdout.decode().strip()

    try:
        need(git_head(old) == OLD_COMMIT and git_head(upstream) == HEPTA_COMMIT,
             "both independent checkouts have exact fixed commits")
        workflow_raw = read(args.workflow)
        workflow = json.loads(workflow_raw)
        need(workflow["permissions"] == {"contents": "read"} and set(workflow["jobs"]) == {"original76"},
             "one independent read-only-content qualification job")
        job = workflow["jobs"]["original76"]
        need(job["runs-on"] == "ubuntu-24.04" and job["defaults"]["run"]["shell"] == SHELL,
             "original complete process-capturing shell")
        checkouts = [step for step in job["steps"] if step.get("uses", "").startswith("actions/checkout@")]
        need(len(checkouts) == 3 and all(step["uses"] == CHECKOUT
             and step["with"]["persist-credentials"] is False for step in checkouts),
             "three fixed-action credential-free checkouts")
        need(checkouts[1]["with"]["ref"] == HEPTA_COMMIT
             and checkouts[2]["with"]["ref"] == OLD_COMMIT, "exact compiler and historical source refs")
        files = sorted((repo / "tests/triangle_integrated_original35_v1").glob("*.py"))
        need(REQUIRED_PYTHON <= {path.name for path in files}, "all new and inherited qualification producers")
        for path in files:
            raw = read(path)
            tree = ast.parse(raw, filename=str(path))
            compile(tree, str(path), "exec", dont_inherit=True, optimize=0)
            compiled.append(dict(path=str(path), bytes=len(raw), sha256=sha(raw)))
        for relative, pin in OLD_PINS.items():
            raw = read(old / relative, pin)
            if relative.endswith(".py"):
                compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
        intent_path = old / "continuation/20261117/evidence/root-sum-integral-original76-reviewed-intent-v1.json"
        intent = json.loads(read(intent_path, OLD_PINS[str(intent_path.relative_to(old))]))
        payloads = []
        for name, row in intent["source_payloads"].items():
            raw = row["text"].encode()
            need(len(raw) == row["size"] and sha(raw) == row["sha256"], "complete original embedded producer")
            if name.endswith(".py"):
                compile(ast.parse(raw, filename=name), name, "exec", dont_inherit=True, optimize=0)
                payloads.append(dict(name=name, bytes=len(raw), sha256=sha(raw)))
        inherited = set()
        for index, step in enumerate(job["steps"]):
            if "run" not in step:
                continue
            need(step.get("shell", SHELL) == SHELL, "all workflow run bodies use the captured Bash shell")
            raw = step["run"].encode()
            path = out / "bash" / ("step-%02d.sh" % index)
            path.write_bytes(raw)
            child = subprocess.run(["bash", "-n", str(path)], stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, timeout=60)
            (out / "bash" / ("step-%02d.stdout" % index)).write_bytes(child.stdout)
            (out / "bash" / ("step-%02d.stderr" % index)).write_bytes(child.stderr)
            need(child.returncode == 0 and not child.stdout and not child.stderr,
                 "whole Bash syntax preflight: " + step["name"])
            if step["name"] in BUILD_SCRIPTS:
                need(sha(raw) == BUILD_SCRIPTS[step["name"]], "complete unchanged inherited build script except output root")
                inherited.add(step["name"])
            shells.append(dict(step=index, name=step["name"], bytes=len(raw), sha256=sha(raw),
                               exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True))
        need(inherited == set(BUILD_SCRIPTS), "both inherited full toolchain/common-image build stages")
        for path, row in list(inputs.items()):
            need(sha(read(path, row["sha256"])) == row["sha256"], "all complete source inputs unchanged")
        report.update(status="PASS_SOURCE_AND_ALL_BASH_PREFLIGHT_ONLY",
            actual_main_commit=git_head(repo), fixed_original_commit=OLD_COMMIT,
            fixed_hepta_commit=HEPTA_COMMIT, original_workflow_blob=BASE_WORKFLOW_BLOB,
            original_workflow_sha256=BASE_WORKFLOW_SHA256,
            inherited_build_change="Only hia-triangle-integrated output root becomes hia-original76-integrated2322",
            python_files=compiled, embedded_original_python=payloads, bash_scripts=shells,
            all_inputs_unchanged=True)
    except BaseException as error:
        report.update(status="FAIL_PREFLIGHT", error=dict(type=type(error).__name__, message=str(error)))
        raise
    finally:
        report["inputs"] = inputs
        (out / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=report["status"], python_files=len(compiled), bash_scripts=len(shells))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
