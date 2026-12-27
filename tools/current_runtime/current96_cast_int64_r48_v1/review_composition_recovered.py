#!/usr/bin/env python3
"""Execute isolated composition identity/refusal checks after executor recovery.

Only disposable copies are altered. This records fresh observations and does
not reconstruct any evidence produced by the lost executor.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
GROUPS = (("source82", "source82"), ("client14", "client14"),
          ("canonical_client14", "canonical-client14"))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def tree(path):
    paths = sorted(path.rglob("*"))
    require(not path.is_symlink() and not any(p.is_symlink() for p in paths), "regular reviewed tree")
    return {p.relative_to(path).as_posix(): pin(p.read_bytes()) for p in paths if p.is_file()}


def identity(assembly):
    return {key: tree(assembly / directory) for key, directory in GROUPS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-assembly", type=Path, required=True)
    parser.add_argument("--composition-package", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    base = args.base_assembly.resolve(strict=True)
    package = args.composition_package.resolve(strict=True)
    root = package.parents[2]
    output = args.output.resolve()
    require(not output.exists() and base not in output.parents and output not in base.parents,
            "fresh review output outside input")
    apply = package / "apply.py"
    specification = package / "SPEC.json"
    spec_raw = specification.read_bytes()
    spec = json.loads(spec_raw)
    apply_before = pin(apply.read_bytes())
    real_before = identity(base)
    require(real_before == spec["before"], "exact input assembly")
    dependencies = {name: pin((root / name).read_bytes()) for name in spec["dependencies"]}
    require(dependencies == spec["dependencies"], "exact real dependencies")
    output.mkdir(parents=True)
    work = output / "work"
    work.mkdir()
    observations = []

    def run(name, program, source, destination, expected_success=False, expected_error=None):
        existed = destination.exists()
        prior_members = tree(destination) if existed else None
        command = [sys.executable, "-I", "-S", "-B", str(program),
                   "--base-assembly", str(source), "--output", str(destination)]
        result = subprocess.run(command, cwd=root, capture_output=True)
        (output / (name + ".stdout")).write_bytes(result.stdout)
        (output / (name + ".stderr")).write_bytes(result.stderr)
        error = result.stderr.decode("utf-8", errors="replace")
        record = {"case": name, "command": command, "exit_code": result.returncode,
                  "output_existed_before": existed, "output_exists_after": destination.exists(),
                  "stdout": result.stdout.decode("utf-8", errors="replace"), "stderr": error,
                  "apply": pin(program.read_bytes())}
        if expected_success:
            record["passed"] = result.returncode == 0 and identity(destination) == spec["after"]
            if record["passed"]:
                applied = json.loads((destination / "REPORT.json").read_text())
                record["passed"] = (applied["status"] == "PASS_SOURCE_ASSEMBLY"
                                    and applied["counts"] == spec["counts_after"]
                                    and applied["limits"] == spec["limits"])
        else:
            untouched_output = tree(destination) == prior_members if existed else not destination.exists()
            record["output_untouched"] = untouched_output
            record["expected_error"] = expected_error
            record["passed"] = (result.returncode != 0 and untouched_output
                                and expected_error in error)
        observations.append(record)
        (output / "OBSERVATIONS.json").write_bytes(encode(observations))
        require(record["passed"], "review case passed: " + name)

    run("valid", apply, base, work / "valid", expected_success=True)
    copied = work / "input-copy"
    shutil.copytree(base, copied)
    require(identity(copied) == real_before, "disposable input byte identity")
    client_file = copied / "client14/heptatorch/__init__.py"
    original = client_file.read_bytes()
    client_file.write_bytes(original + b"\n# isolated rejection probe\n")
    run("changed-client", apply, copied, work / "changed-client-output",
        expected_error="complete source/client identity")
    client_file.write_bytes(original)
    client_file.unlink()
    run("missing-client", apply, copied, work / "missing-client-output",
        expected_error="complete source/client membership mismatch")
    client_file.write_bytes(original)
    extra = copied / "source82/UNEXPECTED_REVIEW_MEMBER.txt"
    extra.write_text("isolated membership rejection probe\n")
    run("extra-source-member", apply, copied, work / "extra-member-output",
        expected_error="complete source/client membership mismatch")
    extra.unlink()
    client_file.unlink()
    client_file.symlink_to(base / "client14/heptatorch/__init__.py")
    run("symlink-client", apply, copied, work / "symlink-client-output",
        expected_error="symlink in source/client tree")
    client_file.unlink()
    client_file.write_bytes(original)
    require(identity(copied) == real_before, "disposable mutations restored")
    existing = work / "existing-output"
    existing.mkdir()
    run("existing-output", apply, copied, existing, expected_error="fresh nonsymlink output required")
    alias_route = work / "alias-route"
    alias_route.mkdir()
    overlap = alias_route / "../input-copy/source82/.rejected-overlap"
    run("aliased-overlap", apply, copied, overlap, expected_error="fresh disjoint output")
    require(identity(copied) == real_before, "aliased output rejected without input mutation")

    def shadow(name):
        shadow_root = work / ("shadow-" + name)
        target = shadow_root / package.relative_to(root)
        target.mkdir(parents=True)
        shutil.copyfile(apply, target / "apply.py")
        shutil.copyfile(specification, target / "SPEC.json")
        for relative in dependencies:
            destination = shadow_root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / relative, destination)
        return shadow_root, target

    shadow_root, target = shadow("dependency")
    dependency = next(name for name in dependencies if "int64" in name and name.endswith("apply.py"))
    changed = shadow_root / dependency
    changed.write_bytes(changed.read_bytes() + b"\n# isolated changed dependency\n")
    run("changed-dependency", target / "apply.py", base, work / "dependency-output",
        expected_error="pinned composition dependency")
    for case, field, key in (("tampered-counts", "counts_after", "functions"),
                             ("tampered-limits", "limits", "objects")):
        shadow_root, target = shadow(case)
        modified = json.loads(spec_raw)
        modified[field][key] = 1
        (target / "SPEC.json").write_bytes(encode(modified))
        run(case, target / "apply.py", base, work / (case + "-output"),
            expected_error="native cast identity preserved by client composition")
    require(identity(base) == real_before, "real base unchanged")
    require(pin(apply.read_bytes()) == apply_before and specification.read_bytes() == spec_raw,
            "real composition files unchanged")
    require({name: pin((root / name).read_bytes()) for name in dependencies} == dependencies,
            "real dependencies unchanged")
    report = {
        "schema": "heptatorch.independent-source-composition-review.r48.v2",
        "status": "PASS_INPUT_IDENTITY_REJECTION_REVIEW", "cases": len(observations),
        "passed": sum(row["passed"] for row in observations), "failed": 0,
        "composition_apply": apply_before, "composition_spec": pin(spec_raw),
        "review_script": pin(Path(__file__).read_bytes()), "dependencies": dependencies,
        "observations": observations, "real_base_modified": False,
        "real_dependencies_modified": False, "native_executed": False,
        "lost_executor_results_reused": False,
    }
    (output / "RESULT.json").write_bytes(encode(report))
    print(json.dumps({key: report[key] for key in ("status", "cases", "passed", "failed")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
