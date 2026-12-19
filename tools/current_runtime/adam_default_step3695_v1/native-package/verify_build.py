#!/usr/bin/env python3
"""Reexecute the full common3692 verifier and complete Adam3695 builder inverses."""
import argparse
import ast
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import stat
import subprocess
import sys

HERE = Path(__file__).resolve().parent

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(), "ordinary whole source")
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in
         ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable whole source")
    return raw

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value

def main(argv=None):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "checked isolated complete verifier")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--basis-native", type=Path, required=True)
    parser.add_argument("--source-proof", type=Path, required=True)
    args = parser.parse_args(argv)
    basis = args.basis_native.resolve(strict=True)
    manifest_raw = read(HERE / "native-source-manifest.json")
    manifest = json.loads(manifest_raw)
    expected = {**manifest["files"], "native-source-manifest.json": pin(manifest_raw)}
    actual_paths = list(HERE.rglob("*"))
    need(all(not p.is_symlink() for p in actual_paths) and
         {p.relative_to(HERE).as_posix() for p in actual_paths if p.is_file()} == set(expected) and
         len(expected) == 22 and manifest["functions"] == 3695 and manifest["source_input_count"] == 12,
         "all22 complete new builder/source files")
    inputs = {}
    def capture(path, wanted=None):
        raw = read(path)
        if wanted is not None:
            need(pin(raw) == wanted, "whole frozen input: " + str(path))
        need(stat.S_IMODE(Path(path).stat().st_mode) == 0o644, "unchanged frozen source mode")
        inputs[str(Path(path).resolve())] = raw
        return raw
    for name, wanted in expected.items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts, "ordinary relative package path")
        capture(HERE / relative, wanted)
        if name.endswith(".py"):
            ast.parse(inputs[str((HERE / relative).resolve())], filename=name)
    S = module(HERE / "source_admission.py", "adam3695_complete_source_admission")
    original_manifest = S.admit_basis(basis, capture)
    original = module(basis / "verify_build.py", "adam3695_original_complete3692_build_verifier")
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        original.main()
    inherited = json.loads(output.getvalue())
    need(inherited["status"] == "PASS_COMPLETE_CORE3692_BUILD_SOURCE_ONLY" and
         inherited["source_files"] == 364 and inherited["producer_source_files"] == 353 and
         inherited["total_build_inverses"] == 10 and
         inherited["all_original_limits_and_terminal_predicates_unchanged"] and
         inherited["whole_original_supervisor_and_resource_unchanged"] and
         inherited["original1200s_phase_implementation_unchanged"] and
         inherited["original3675_source_gate_still_executed_by_new_builder"] and
         inherited["all_inputs_unchanged"], "entire unchanged original364-file verifier actually executed")
    derivations = json.loads(capture(HERE / "build-controller-derivations.json"))
    need(len(derivations["records"]) == 2 and derivations["inherited_records"] == 10,
         "both complete new builder inverses and all ten inherited inverses")
    inverse_reports = []
    for row in derivations["records"]:
        before = capture(basis / row["basis"], row["original"])
        after = capture(HERE / row["target"], row["derived"])
        text = before.decode()
        for edit in row["changes"]:
            need(text.count(edit["before"]) == edit["count"], "whole forward edit occurrence")
            text = text.replace(edit["before"], edit["after"])
        need(text.encode() == after, "whole new controller reproduced")
        for edit in reversed(row["changes"]):
            need(text.count(edit["after"]) == edit["count"], "whole reverse edit occurrence")
            text = text.replace(edit["after"], edit["before"])
        need(text.encode() == before, "every original controller byte restored")
        old_tree, new_tree = ast.parse(before), ast.parse(after)
        for variable in ("BAD", "LIMITS", "RESOURCE", "SUPERVISOR"):
            def assignments(tree):
                return [ast.dump(n.value, include_attributes=False) for n in tree.body
                    if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == variable for t in n.targets)]
            need(assignments(old_tree) == assignments(new_tree), "whole unchanged original " + variable)
        if row["target"] == "build.py":
            def phase_nodes(tree):
                return [ast.dump(n, include_attributes=False) for n in ast.walk(tree)
                        if isinstance(n, ast.FunctionDef) and n.name == "phase"]
            need(len(phase_nodes(old_tree)) == 1 and phase_nodes(old_tree) == phase_nodes(new_tree),
                 "whole original1200-second phase, complete stream and cleanup/error gates")
        inverse_reports.append(dict(target=row["target"], original=row["original"], derived=row["derived"],
                                    complete_inverse=True, edits=len(row["changes"])))
    for name in ("native-builder-lock.json", "native-basis-process.py", "native-basis-resource.py"):
        need(capture(HERE / name) == capture(basis / name), "whole original native implementation: " + name)
    original_admission = module(basis / "source_admission.py", "adam3695_unchanged3692_source_admission")
    proof_raw = capture(args.source_proof, S.PROOF)
    proof = json.loads(proof_raw)
    common = S.validate(proof, original_admission)
    need(S.encode(proof) == proof_raw and common["source"] == S.COMMON, "entire canonical independently executed new source proof")
    lock_raw = capture(HERE / "source-package/source-lock.json")
    component = {**json.loads(lock_raw)["files"], "source-lock.json": pin(lock_raw)}
    need(len(component) == 12 and proof["source_inputs"] == component, "all12 source inputs equal actual executed proof")
    for name, wanted in component.items():
        capture(HERE / "source-package" / name, wanted)
    tests = [
        ("wrong_new_source", lambda p: p["source"].update(bytes=1)),
        ("removed_original_F32_body", lambda p: p.update(exact_original_F32_exponent_alias_inverse=False)),
        ("changed_exponent_domain", lambda p: p.update(original_step_exponent_domain_unchanged=False)),
        ("lost_original_input", lambda p: p["original_basis_source_inputs"].pop(next(iter(p["original_basis_source_inputs"])))),
        ("lost_actual_control", lambda p: p["negative_controls"].pop()),
        ("numeric_transfer", lambda p: p.update(numerical_qualification_transferred=True)),
        ("Owner14_transfer", lambda p: p.update(old14_field_Owner_qualification_complete=True)),
    ]
    rejected = []
    for name, mutate in tests:
        changed = copy.deepcopy(proof)
        mutate(changed)
        try:
            S.validate(changed, original_admission)
        except (ValueError, KeyError, TypeError) as error:
            rejected.append(dict(name=name, status="REJECTED", error=str(error)))
        else:
            raise ValueError("corrupted source proof accepted: " + name)
    cli = []
    for name in ("build.py", "resource_build.py"):
        child = subprocess.run([sys.executable, "-I", "-S", "-B", str(HERE / name), "--help"],
                               capture_output=True, timeout=30)
        need(child.returncode == 0 and child.stderr == b"" and b"--basis-native" in child.stdout and
             b"--actual-parent" in child.stdout and b"--compiler" in child.stdout and b"--output" in child.stdout,
             "complete actual new builder CLI")
        cli.append(dict(source=name, exit_code=child.returncode, stdout=pin(child.stdout), stderr=pin(child.stderr)))
    for path, raw in inputs.items():
        need(read(path) == raw and stat.S_IMODE(Path(path).stat().st_mode) == 0o644,
             "every complete builder/source input and mode unchanged")
    report = dict(schema="heptatorch.adam3695.complete-builder-inverses.v1",
        status="PASS_COMPLETE_ADAM3695_BUILD_SOURCE_ONLY", source=manifest["source"], source_proof=S.PROOF,
        source_files=22, source_component_files=12, complete_original_native_package_files=364,
        complete_original_source_files=353, complete_original_build_verifier_report=inherited,
        new_complete_inverses=inverse_reports, total_build_inverses=12,
        source_corruption_controls=rejected, actual_CLIs=cli, inputs={p: pin(raw) for p, raw in inputs.items()},
        all_inputs_unchanged=True, all_source_modes_preserved=True,
        original1200s_phase_implementation_unchanged=True, original3600s_resource_profile_unchanged=True,
        whole_original_supervisor_and_resource_unchanged=True, all_original_limits_and_terminal_predicates_unchanged=True,
        original3675_builder_gate_still_required=True, compiler_executed=False, linker_executed=False,
        runtime_executed=False, numerical_qualification_granted=False,
        old14_field_Owner_qualification_complete=False, full_PyTorch_rewrite_complete=False)
    print(json.dumps(report, sort_keys=True), flush=True)
    return report

if __name__ == "__main__":
    main()
