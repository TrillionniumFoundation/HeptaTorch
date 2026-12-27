#!/usr/bin/env python3
"""Exercise immutable input, specification and path boundaries of the layout overlay."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--base-assembly", type=Path, required=True)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.package = args.package.resolve(strict=True)
    args.base_assembly = args.base_assembly.resolve(strict=True)
    args.repository = args.repository.resolve(strict=True)
    args.output.mkdir(parents=True, exist_ok=False)
    loader = importlib.util.spec_from_file_location("layout_apply_under_test", args.package / "apply.py")
    module = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(module)
    spec_raw = (args.package / "SPEC.json").read_bytes()
    spec = json.loads(spec_raw)
    inputs = {key: module.read_tree(args.base_assembly / directory, spec["before"][key])
              for key, directory in module.GROUPS.items()}
    package_pins = {p.name: pin(p.read_bytes()) for p in (args.package / "apply.py", args.package / "SPEC.json")}
    rows = []
    matching = inputs["client14"][module.TENSOR]
    matching_after = module.transform_tensor(matching)
    canonical = inputs["canonical_client14"][module.TENSOR]
    functional = inputs["canonical_client14"][module.FUNCTIONAL]
    preimages = [
        ("duplicate_transform_anchor", module.transform_tensor,
         matching + b"\n_STORAGE_DTYPES = (complex32,) + _FLOAT8_DTYPES\n"),
        ("missing_transform_anchor", module.transform_tensor,
         matching.replace(b"    def clone(self, *args, **kwargs):", b"    def other_clone(self, *args, **kwargs):")
         .replace(b"and metadata.dtype in (float32, float64, int64, bool_dtype)", b"and False")),
        ("changed_canonical_clone_preimage", lambda raw: module.transform_canonical(raw, matching_after),
         canonical.replace(b"    def clone(self):", b"    def old_clone(self):")),
        ("changed_functional_preimage", module.transform_functional,
         functional.replace(b"def clone(input):", b"def old_clone(input):")),
    ]
    for name, transform, raw in preimages:
        try:
            transform(raw)
        except ValueError as exc:
            rows.append({"case": name, "status": "PASS", "expected_acceptance": False,
                         "rejection": str(exc), "output_created": False})
        else:
            raise AssertionError(name + ": invalid transform preimage accepted")
    with tempfile.TemporaryDirectory(prefix="apply-review-", dir=args.output) as temporary:
        temporary = Path(temporary)
        clone = temporary / "base"
        for key, directory in module.GROUPS.items():
            shutil.copytree(args.base_assembly / directory, clone / directory)

        def run(name, base=clone, output=None, package=args.package, repository=args.repository, accepted=False):
            output = temporary / (name + "-out") if output is None else output
            existed = output.exists() or output.is_symlink()
            command = [sys.executable, "-I", "-S", "-B", str(package / "apply.py"),
                       "--base-assembly", str(base), "--output", str(output),
                       "--repository", str(repository)]
            process = subprocess.run(command, capture_output=True, timeout=60)
            (args.output / (name + ".stdout")).write_bytes(process.stdout)
            (args.output / (name + ".stderr")).write_bytes(process.stderr)
            assert (process.returncode == 0) is accepted, name + ": wrong exit status"
            if not accepted and not existed:
                assert not output.exists() and not output.is_symlink(), name + ": rejection created output"
            rows.append({"case": name, "status": "PASS", "expected_acceptance": accepted,
                         "exit_code": process.returncode, "stdout": pin(process.stdout),
                         "stderr": pin(process.stderr), "output_created": output.exists() and not existed})
            return output

        valid = run("valid_complete_assembly", accepted=True)
        for key, directory in module.GROUPS.items():
            module.read_tree(valid / directory, spec["after"][key])
        run("existing_output", output=valid)
        run("input_equals_output", output=clone)
        run("output_nested_in_input", output=clone / "nested")
        run("dotdot_output_equals_input", output=clone / "unused" / "..")
        symlink_base = temporary / "base-link"
        symlink_base.symlink_to(clone, target_is_directory=True)
        run("symlink_input", base=symlink_base)
        symlink_output = temporary / "output-link"
        symlink_output.symlink_to(temporary / "target", target_is_directory=True)
        run("symlink_output", output=symlink_output)
        member = clone / "client14/heptatorch/_tensor.py"
        original = member.read_bytes()
        member.write_bytes(original + b"\n# altered client\n")
        run("changed_client")
        member.write_bytes(original)
        missing = clone / "canonical-client14/heptatorch/_functional_ops.py"
        missing_raw = missing.read_bytes()
        missing.unlink()
        run("missing_client_member")
        missing.write_bytes(missing_raw)
        extra = clone / "client14/unindexed.py"
        extra.write_text("pass\n")
        run("extra_client_member")
        extra.unlink()
        member.unlink()
        member.symlink_to(args.base_assembly / "client14/heptatorch/_tensor.py")
        run("symlink_client_member")
        member.unlink()
        member.write_bytes(original)
        native_name = next(name for name in inputs["source82"] if name.endswith("runtime.hepta"))
        native_member = clone / "source82" / native_name
        native_raw = native_member.read_bytes()
        native_member.write_bytes(native_raw + b"\n")
        run("changed_native_source")
        native_member.write_bytes(native_raw)
        modified_package = temporary / "package"
        modified_package.mkdir()
        shutil.copyfile(args.package / "apply.py", modified_package / "apply.py")
        changed = json.loads(spec_raw)
        changed["counts_after"]["functions"] += 1
        (modified_package / "SPEC.json").write_bytes(module.encode(changed))
        run("changed_specification", package=modified_package)
        fake_repository = temporary / "repository"
        parent = fake_repository / module.PARENT_PATH
        parent.parent.mkdir(parents=True)
        parent.write_bytes((args.repository / module.PARENT_PATH).read_bytes() + b" ")
        run("changed_parent_specification", repository=fake_repository)
        for key, directory in module.GROUPS.items():
            assert module.read_tree(clone / directory, spec["before"][key]) == inputs[key]
    for key, directory in module.GROUPS.items():
        assert module.read_tree(args.base_assembly / directory, spec["before"][key]) == inputs[key]
    assert package_pins == {p.name: pin(p.read_bytes()) for p in (args.package / "apply.py", args.package / "SPEC.json")}
    result = {"schema": "heptatorch.storage-layout-apply-review.r49.v1", "status": "PASS",
              "cases": len(rows), "rows": rows, "package": package_pins,
              "runner": pin(Path(__file__).read_bytes()), "native_executed": False,
              "original_complete_input_changed": False}
    (args.output / "RESULT.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "cases": result["cases"]}))


if __name__ == "__main__":
    main()
