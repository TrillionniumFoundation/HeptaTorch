#!/usr/bin/env python3
"""Compile all Sum32 producers and syntax-check every complete captured Bash body."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import source

OLD_COMMIT = source.ORIGINAL_COMMIT
HEPTA_COMMIT = "f33d8da316de8fdf27b504371f1a5310997ff548"
CHECKOUT = "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"
SHELL = "python3.12 -I -S -B tools/strict_private_reference_v1/capture.py {0}"
BASE_WORKFLOW_BLOB = "5f2738452236059753d96ca6170d7ad5a22bf9ef"
BASE_WORKFLOW_SHA256 = "abe7a7a16d778bc517532c47a877b3a0b35b327443ef7c16c69c1b3f6f76c884"
BUILD_SCRIPTS = {
    "Rebuild native HIA compiler and both pinned linkers":
        "b183741a4d6a69fd0f2cd1df499b79bdf206c49e5ec75d417a7ad429c718496a",
    "Reconstruct the complete historical2305 parent and cold-build the common2322 image twice":
        "9a7a671c67f3e7ce0d7f198e5fcef04446ec83bacf2be988ef9e69d7af8d8d15",
}
OLD_PINS = {
    "tests/current_runtime_fixtures.py": source.FIXTURES,
    "tests/current_runtime_process.py": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
    "tests/qualify_current_runtime.py": source.COORDINATOR,
    "tests/current_runtime_legacy/run.py": "e4f3c6118ce66bcec7489533a876652075674bca86ecb05cb4183b0a1780cb42",
    "tests/current_runtime_legacy/sum32.py": source.WORKER,
    "tests/current_runtime_legacy/identity-proof.json": "cea99a513d9e85378eef24d6f6e3de163e95027dba402b911ea786ab8148cc38",
    "tools/current_runtime/source/runtime.hepta": source.admission.ANCESTOR,
    "continuation/20261117/evidence/root-sum-integral-native24-reviewed-intent-v2.json":
        "4050bf41236f33080d590d0b65bbf1359f9834d4001eb64883a62cbef2153efc",
    "validation/current-runtime-baseline/complete.tar.xz":
        "7656fa9e918ed4ef73d29009da3cf6fb0840fe0b4d0775f3a37b7871ef25bde8",
    "validation/current-runtime-baseline/manifest.json":
        "e4ac41437792606e36524d85e1f2049c106527ffcbf8055cebf068c4f83547ca",
    "validation/current-runtime-references/complete.tar.xz":
        "3a29420768a1bf7808976f04cb3ce3e6091db55ff6ae7858879f1b7ff70b69ea",
    "validation/current-runtime-references/manifest.json":
        "666fa775586679cfd42606c95656ad261c8856332431931ed4b0fcfd8865057e",
}
REQUIRED = {"source.py", "worker.py", "read.py", "suite.py", "ci_preflight.py", "ci_inventory.py"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "fixed-original", "upstream", "workflow", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need, sha = source.admission.need, source.admission.sha
    need(sys.version_info[:2] == (3, 12) and __debug__ and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated unoptimized CPython3.12")
    repo = args.repository.resolve(strict=True)
    old = args.fixed_original.resolve(strict=True)
    upstream = args.upstream.resolve(strict=True)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / "bash").mkdir()
    inputs, compiled, shells = {}, [], []
    report = dict(schema="heptatorch.original-sum32.integrated2322.ci-preflight.v1", status="RUNNING",
        native_executed=False, Torch_executed=False, HIA_compiler_executed=False,
        original32_qualification_claimed=False, previous_PASS_transferred=False,
        all35_groups_qualified=False, default_runtime_promotion_qualified=False)

    def read(path, pin=None):
        path = Path(path).absolute()
        raw = source.admission.read(path, pin)
        row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(path.stat().st_mode))
        need(inputs.setdefault(str(path), row) == row, "unchanged whole preflight input")
        return raw

    def git_head(path):
        child = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        need(child.returncode == 0 and not child.stderr, "complete checkout identity")
        return child.stdout.decode().strip()

    try:
        need(git_head(old) == OLD_COMMIT and git_head(upstream) == HEPTA_COMMIT,
             "independent original and HIA checkouts have their exact fixed commits")
        workflow = json.loads(read(args.workflow))
        need(workflow["permissions"] == {"contents": "read"} and set(workflow["jobs"]) == {"sum32"},
             "one independent content-read-only Sum32 qualification job")
        job = workflow["jobs"]["sum32"]
        need(job["runs-on"] == "ubuntu-24.04" and job["defaults"]["run"]["shell"] == SHELL,
             "complete original captured shell")
        checkouts = [step for step in job["steps"] if step.get("uses", "").startswith("actions/checkout@")]
        need(len(checkouts) == 3 and all(step["uses"] == CHECKOUT
             and step["with"]["persist-credentials"] is False for step in checkouts),
             "three fixed checkout actions without persisted credentials")
        need(checkouts[1]["with"]["ref"] == HEPTA_COMMIT and checkouts[2]["with"]["ref"] == OLD_COMMIT,
             "both immutable source commits")
        paths = sorted(HERE.glob("*.py"))
        need(REQUIRED == {path.name for path in paths}, "exact complete Sum32 producer census")
        paths.extend(source.COMMON / name for name in source.COMMON_PINS)
        for path in paths:
            raw = read(path, source.COMMON_PINS.get(path.name) if path.parent == source.COMMON else None)
            compile(ast.parse(raw, filename=str(path)), str(path), "exec", dont_inherit=True, optimize=0)
            compiled.append(dict(path=str(path), bytes=len(raw), sha256=sha(raw)))
        for relative, pin in OLD_PINS.items():
            raw = read(old / relative, pin)
            if relative.endswith(".py"):
                compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
        body, inverse = source.derive_worker(old, read)
        need(len(body) == 22261 and sha(body) == "9f6bb98de4f758e8211bf7a1ed9a8fc1dc375d87fac06a5ad0528e1821c44589",
             "only the completely reversible original worker admission assignment changed")
        compile(ast.parse(body), "derived-original-sum32.py", "exec", dont_inherit=True, optimize=0)
        (output / "derived-original-sum32.py").write_bytes(body)
        source.dump(output / "original-worker-inverse.json", inverse)
        unused, final_bytes, final_proof = source.original_gate(old, read)
        compile(ast.parse(final_bytes), "original-final-and-fixture.py", "exec", dont_inherit=True, optimize=0)
        (output / "original-final-and-fixture.py").write_bytes(final_bytes)
        source.dump(output / "original-final-and-fixture.json", final_proof)
        base_path = repo / ".github/workflows/hia-original76-integrated2322.yml"
        base = json.loads(read(base_path, BASE_WORKFLOW_SHA256))
        base_scripts = {step["name"]: step["run"].encode() for step in base["jobs"]["original76"]["steps"] if "run" in step}
        inherited = set()
        for index, step in enumerate(job["steps"]):
            if "run" not in step:
                continue
            need(step.get("shell", SHELL) == SHELL and isinstance(step["run"], str),
                 "every complete run body uses the original process-capturing shell")
            raw = step["run"].encode()
            need(b"\n" in raw and (bytes([92]) + b"n") not in raw, "real Bash line endings")
            path = output / "bash" / ("step-%02d.sh" % index)
            path.write_bytes(raw)
            child = subprocess.run(["bash", "-n", str(path)], stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, timeout=60)
            (output / "bash" / ("step-%02d.stdout" % index)).write_bytes(child.stdout)
            (output / "bash" / ("step-%02d.stderr" % index)).write_bytes(child.stderr)
            need(child.returncode == 0 and not child.stdout and not child.stderr,
                 "complete Bash syntax: " + step["name"])
            if step["name"] in BUILD_SCRIPTS:
                restored = raw.replace(b"hia-sum32-integrated2322", b"hia-original76-integrated2322")
                need(restored == base_scripts[step["name"]] and sha(restored) == BUILD_SCRIPTS[step["name"]]
                     and restored.replace(b"hia-original76-integrated2322", b"hia-sum32-integrated2322") == raw,
                     "entire original toolchain/common-build script inverse and round trip")
                inherited.add(step["name"])
            if step.get("if") == "always()":
                need(b'--pipeline-status "${{ job.status }}"' in raw and "HIA_PIPELINE_STATUS" not in step.get("env", {}),
                     "status is an explicit CLI argument before filtered capture environment")
            shells.append(dict(step=index, name=step["name"], bytes=len(raw), sha256=sha(raw),
                               exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True))
        need(inherited == set(BUILD_SCRIPTS), "both complete inherited cold build stages")
        for path, pin in list(inputs.items()):
            read(path, pin["sha256"])
        report.update(status="PASS_SOURCE_AND_ALL_BASH_PREFLIGHT_ONLY", actual_main_commit=git_head(repo),
            fixed_original_commit=OLD_COMMIT, fixed_hepta_commit=HEPTA_COMMIT,
            original_build_workflow_blob=BASE_WORKFLOW_BLOB, original_build_workflow_sha256=BASE_WORKFLOW_SHA256,
            inherited_build_change="Only output root hia-original76-integrated2322 becomes hia-sum32-integrated2322",
            python_files=compiled, bash_scripts=shells, complete_original_worker_inverse=inverse,
            exact_original_final_and_fixture_functions=final_proof, all_inputs_unchanged=True)
    except BaseException as error:
        report.update(status="FAIL_PREFLIGHT", error=dict(type=type(error).__name__,
                      message=str(error), traceback=traceback.format_exc()))
        raise
    finally:
        report["inputs"] = inputs
        source.dump(output / "report.json", report)
    print(json.dumps(dict(status=report["status"], python_files=len(compiled), bash_scripts=len(shells))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
