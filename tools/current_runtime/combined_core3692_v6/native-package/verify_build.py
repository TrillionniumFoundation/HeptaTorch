#!/usr/bin/env python3
"""Reexecute the whole original build checks and every new complete-file inverse."""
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
ORIGINAL = "source-package/basis-core3692/basis-core3675/"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and not path.is_symlink(), "ordinary complete source")
    raw = path.read_bytes()
    b = path.lstat()
    need(len(raw) == a.st_size and all(getattr(a, k) == getattr(b, k) for k in
         ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "whole stable source")
    return raw


def module(path, label):
    spec = importlib.util.spec_from_file_location(label, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated checked source verifier")
    manifest_raw = read(HERE / "native-source-manifest.json")
    manifest = json.loads(manifest_raw)
    expected = set(manifest["files"]) | {"native-source-manifest.json"}
    actual = {p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}
    need(len(expected) == 364 and actual == expected and manifest["functions"] == 3692 and
         manifest["source_input_count"] == 353, "complete364-file native package and353 original producers")
    inputs = {"native-source-manifest.json": manifest_raw}
    for name, wanted in manifest["files"].items():
        path = Path(name)
        need(not path.is_absolute() and ".." not in path.parts, "ordinary frozen relative source")
        raw = read(HERE / name)
        need(pin(raw) == wanted, "complete frozen production source: " + name)
        inputs[name] = raw
    source = module(HERE / "source-package/compose.py", "core3692_full_source_lock")
    frozen = source.source_inputs()
    need(len(frozen) == 353 and all(inputs["source-package/" + name] == raw for name, raw in frozen.items()),
         "all353 complete closed producer inputs")
    original = module(HERE / ORIGINAL / "verify_build.py", "core3692_original3675_build_verifier")
    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        original.main()
    inherited = json.loads(captured.getvalue())
    need(inherited["status"] == "PASS_COMPLETE_CORE3675_BUILD_SOURCE_ONLY" and
         inherited["source_files"] == 87 and inherited["total_build_inverses"] == 8 and
         inherited["whole_original_limits_and_terminal_predicates_unchanged"] and
         inherited["whole_original_supervisor_and_resource_unchanged"] and
         inherited["all_eight_frozen_builders_unchanged"],
         "all eight original full builder inverses actually reexecuted")
    declaration = json.loads(inputs["build-controller-derivations.json"])
    need(declaration["inherited_records"] == 8 and declaration["new_records"] == 2 and
         len(declaration["records"]) == 2 and declaration["all_original_limits_and_terminal_predicates_unchanged"],
         "complete old and new inverse population")
    records = []
    for row in declaration["records"]:
        old, new = inputs[row["basis"]], inputs[row["target"]]
        need(pin(old) == row["original"] and pin(new) == row["derived"], "whole original and derived files")
        text = old.decode()
        for edit in row["changes"]:
            need(text.count(edit["before"]) == edit["count"], "whole forward occurrence count")
            text = text.replace(edit["before"], edit["after"])
        need(text.encode() == new, "whole new file reproduced")
        for edit in reversed(row["changes"]):
            need(text.count(edit["after"]) == edit["count"], "whole inverse occurrence count")
            text = text.replace(edit["after"], edit["before"])
        need(text.encode() == old, "every original file byte recovered")
        before, after = ast.parse(old), ast.parse(new)
        for variable in ("BAD", "LIMITS", "RESOURCE", "SUPERVISOR"):
            def assignments(tree):
                return [ast.dump(n.value, include_attributes=False) for n in tree.body
                        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == variable for t in n.targets)]
            need(assignments(before) == assignments(after), "entire unchanged original " + variable)
        if row["target"] == "build.py":
            def phases(tree):
                return [ast.dump(n, include_attributes=False) for n in ast.walk(tree)
                        if isinstance(n, ast.FunctionDef) and n.name == "phase"]
            need(len(phases(before)) == 1 and phases(before) == phases(after),
                 "entire original1200s phase/stream/error gate unchanged")
        records.append(dict(target=row["target"], original=row["original"], derived=row["derived"],
                            complete_inverse=True, edits=len(row["changes"])))
    for name in ("native-builder-lock.json", "native-basis-process.py", "native-basis-resource.py"):
        need(inputs[name] == inputs[ORIGINAL + name], "whole original frozen implementation unchanged: " + name)
    lock = json.loads(inputs["native-builder-lock.json"])
    need(len(lock["builder_pins"]) == 8, "all eight original builder files")
    for name, wanted in lock["builder_pins"].items():
        need(pin(inputs[ORIGINAL + "basis-core3670/frozen-builder/" + name]) == wanted, "whole original builder: " + name)
    admission = module(HERE / "source_admission.py", "core3692_complete_fresh_source_admission")
    full_raw = inputs["basis-actual-source-proof.json"]
    need(pin(full_raw) == admission.PROOF, "whole independent actual Mac source proof")
    full = json.loads(full_raw)
    original_common = admission.validate(full)
    need(admission.encode(full) == full_raw and admission.pin(admission.encode(original_common)) == admission.COMMON_PROOF and
         full["source_inputs"] == {name: pin(raw) for name, raw in frozen.items()},
         "all embedded proof bytes and all353 source pins checked")
    cases = [
        ("wrong_complete_source", lambda p: p["source"].update(bytes=1)),
        ("missing_source_input", lambda p: p["source_inputs"].pop(next(iter(p["source_inputs"])))),
        ("lost_whole_ancestor", lambda p: p["all_seventeen_whole_source_inverses"].pop()),
        ("false_whole_ancestor", lambda p: p["all_seventeen_whole_source_inverses"][0].update(complete_byte_inverse=False)),
        ("rank_guard_removed", lambda p: p["rank_guard"].update(conjunction="numel_equal")),
        ("old_gradient_body", lambda p: p["all22_MSE_body_identities"].update(gradient_direct=admission.RANK_BEFORE)),
        ("missing_rank_control", lambda p: p["negative_controls"].pop()),
        ("changed_ND_contract", lambda p: p.update(all_corrected_ND_math_bodies_unchanged=False)),
        ("private14_transfer", lambda p: p.update(old14_field_Owner_qualification_complete=True)),
        ("old_common_fallback_changed", lambda p: p["complete_previous_core_source_proof"]["complete_four_common_fallback_inverses"][
            "mse3608_previous_partial_apply_node"].update(complete_common_inverse=False)),
        ("MSE_control_count_weakened", lambda p: p["complete_MSE_v5_source_proof"].update(original_source_control_count=17)),
        ("numerical_transfer", lambda p: p.update(numerical_qualification_transferred=True)),
    ]
    rejected = []
    for name, mutate in cases:
        altered = copy.deepcopy(full)
        mutate(altered)
        try:
            admission.validate(altered)
        except (ValueError, KeyError, TypeError) as error:
            rejected.append(dict(name=name, status="REJECTED", error=str(error)))
        else:
            raise ValueError("source corruption was accepted: " + name)
    cli = []
    for name in ("build.py", "resource_build.py"):
        child = subprocess.run([sys.executable, "-I", "-S", "-B", str(HERE / name), "--help"],
            capture_output=True, timeout=30)
        need(child.returncode == 0 and child.stderr == b"" and b"--parent" in child.stdout and
             b"--compiler" in child.stdout and b"--output" in child.stdout, "actual complete CLI: " + name)
        cli.append(dict(source=name, exit_code=child.returncode, stdout=pin(child.stdout), stderr=pin(child.stderr)))
    need(all(read(HERE / name) == raw for name, raw in inputs.items()), "all364 complete inputs reread")
    result = dict(schema="heptatorch.core3692.complete-build-inverse-admission.v6",
        status="PASS_COMPLETE_CORE3692_BUILD_SOURCE_ONLY", source_files=364, producer_source_files=353,
        source_manifest=pin(manifest_raw), exact_new_source=admission.SOURCE,
        complete_source_proof=admission.PROOF, complete_original_eight_inverse_report=inherited,
        new_complete_inverses=records, total_build_inverses=10, source_corruption_controls=rejected, actual_CLIs=cli,
        all_eight_frozen_builders_unchanged=True, all_original_limits_and_terminal_predicates_unchanged=True,
        whole_original_supervisor_and_resource_unchanged=True, original1200s_phase_implementation_unchanged=True,
        original3675_source_gate_still_executed_by_new_builder=True,
        all353_producer_inputs_unchanged=True, all_inputs_unchanged=True,
        units_and_product_counts_not_inherited=True, compiler_executed=False, linker_executed=False,
        runtime_executed=False, numerical_qualification_granted=False,
        old14_field_Owner_qualification_complete=False, full_PyTorch_rewrite_complete=False)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
