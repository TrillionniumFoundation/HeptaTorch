#!/usr/bin/env python3
"""Finite real-process umask controls; no HIA, Torch or complete source replay."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def functions(raw):
    lines = raw.splitlines(keepends=True)
    return {node.name: b"".join(lines[node.lineno - 1:node.end_lineno])
            for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef)}

def mask():
    value = os.umask(0)
    os.umask(value)
    return value

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--inputs-manifest", type=Path, required=True)
    parser.add_argument("--expected-manifest-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "exact isolated Python flags and assertions")
    manifest_raw = args.inputs_manifest.read_bytes()
    need(pin(manifest_raw)["sha256"] == args.expected_manifest_sha256, "fixed complete control input manifest")
    manifest = json.loads(manifest_raw)
    need(manifest["schema"] == "heptatorch.e891.creation-umask.control-inputs.v1", "separate finite control inputs")
    root = args.inputs_manifest.parent
    need(root.is_absolute() and root.resolve(strict=True) == root, "canonical source-only control root")
    for relative, expected in manifest["files"].items():
        path = root / relative
        need(not path.is_symlink() and path.is_file() and path.stat().st_nlink == 1,
             "independent regular source input")
        need(pin(path.read_bytes()) == {"bytes": expected["bytes"], "sha256": expected["sha256"]},
             "entire fixed control input")
        need(stat.S_IMODE(path.stat().st_mode) == 0o644, "fixed source input mode")
    K = load(root / "original-custody.py", "mode_control_original_custody")
    old = load(root / "old/common.py", "mode_control_old_common")
    new = load(root / "candidate/common.py", "mode_control_new_common")
    original_inputs = {name: K.read(root / name, value, 0o644)[1]
                       for name, value in manifest["files"].items()}
    original_inputs["inputs-manifest.json"] = K.read(args.inputs_manifest, pin(manifest_raw), 0o644)[1]
    out = args.output
    need(out.is_absolute() and out.parent.resolve(strict=True) == out.parent and
         not out.exists() and not out.is_symlink(), "fresh control output")
    need(not out.is_relative_to(root) and not root.is_relative_to(out), "separate fixed inputs and outputs")
    out.mkdir()
    positives, rejections = [], []
    def positive(name, value=None):
        positives.append({"name": name, "passed": True, "evidence": value})
    def reject(name, call, expected):
        try:
            call()
        except BaseException as exc:
            need(expected in str(exc), "rejection occurred at its intended gate: " + name + ": " + repr(exc))
            rejections.append({"name": name, "exception": type(exc).__name__, "message": str(exc),
                               "expected_gate": expected, "rejected": True})
        else:
            raise AssertionError("mutation unexpectedly accepted: " + name)

    proof = K.parse_json(K.read(root / "mode-derivation.json", mode=0o644)[0])
    old_common = K.read(root / "old/common.py")[0]
    new_common = K.read(root / "candidate/common.py")[0]
    common_inverse = new.exact_inverse(K, old_common, new_common, proof["edits"])
    need(K.same(common_inverse["original"], proof["original"]) and
         K.same(common_inverse["derived"], proof["derived"]), "exact common identities")
    old_functions, new_functions = functions(old_common), functions(new_common)
    need(set(old_functions) == set(new_functions), "no added or removed common function")
    changed = sorted(name for name in old_functions if old_functions[name] != new_functions[name])
    need(changed == ["read_stage", "stage"], "only child launch policy and its receipt validation changed")
    need(old_functions["child_limits"] == new_functions["child_limits"], "whole original limits body")
    need(b"os.chmod" not in new_common and b"os.umask" not in new_common,
         "no permission rewrite or parent-process umask modification")
    positive("complete common inverse and unchanged limits/helpers", common_inverse)

    old_source = K.read(root / "old/source.py")[0]
    new_source = K.read(root / "candidate/source.py")[0]
    source_inverse = new.exact_inverse(K, old_source, new_source, proof["source_consumer_inverse"]["edits"])
    need(functions(old_source) == functions(new_source), "every complete source-consumer function is unchanged")
    need(K.same(source_inverse["original"], proof["source_consumer_inverse"]["original"]) and
         K.same(source_inverse["derived"], proof["source_consumer_inverse"]["derived"]), "whole source pin relation")
    positive("complete source inverse; all original source functions unchanged", source_inverse)

    old_lock = K.parse_json(K.read(root / "old/inputs.json")[0])
    new_lock = K.parse_json(K.read(root / "candidate/inputs.json")[0])
    restored_lock = json.loads(json.dumps(new_lock))
    for name in ("common.py", "source.py"):
        restored_lock["files"][name] = old_lock["files"][name]
        need(K.same(new_lock["files"][name], pin(K.read(root / "candidate" / name)[0])), "actual new fixed source closure")
    need(K.same(restored_lock, old_lock), "only the two explicit source pins changed in the complete lock")
    positive("whole source lock retains all other inputs", {"old": pin(K.read(root / "old/inputs.json")[0]),
                                                          "new": pin(K.read(root / "candidate/inputs.json")[0])})
    for name in ("parent-compose.py", "successor-compose.py"):
        raw = K.read(root / name)[0]
        need(b".write_bytes(" in raw and b".chmod(" not in raw and b"umask" not in raw,
             "fixed producer ordinary creation with no mode normalization")
    positive("whole original producer writers unchanged",
             {name: pin(K.read(root / name)[0]) for name in ("parent-compose.py", "successor-compose.py")})

    writer = out / "ordinary-python-writer.py"
    writer_source = b'''import hashlib,json,os,stat,sys\nfrom pathlib import Path\nout=Path(sys.argv[1]);out.mkdir()\nobserved=os.umask(0);os.umask(observed)\nvalues={"aggregate.hepta":b"complete source bytes\\n","shared-training-bodies/body.hepta":b"complete body bytes\\n","source-admission.json":b"{}\\n","report.json":b"{}\\n","source-gates.json":b"[]\\n","partition/manifest.json":b"[]\\n"}\nrows={}\nfor name,raw in values.items():\n p=out/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)\n rows[name]={"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"mode":stat.S_IMODE(p.stat().st_mode)}\nprint(json.dumps({"observed_child_umask":observed,"files":rows},sort_keys=True),flush=True)\n'''
    K.save(writer, writer_source)
    original_parent_umask = mask()
    child_records = []
    try:
        os.umask(0o077)
        old_argv = [sys.executable, "-I", "-S", "-B", str(writer), str(out / "old-inherited-output")]
        old_term = old.stage(K, old_argv, out, out / "old-inherited-stage")
        old_actual = K.parse_json(K.read(out / "old-inherited-stage/stdout")[0])
        need(old_actual["observed_child_umask"] == 0o077 and
             all(row["mode"] == 0o600 for row in old_actual["files"].values()), "real inherited0077 reproduction")
        need(mask() == 0o077, "old stage leaves parent umask unchanged")
        raw, old_mode_row = K.read(out / "old-inherited-output/aggregate.hepta")
        reject("old actual600 rejected by unchanged644 gate",
               lambda: K.read(out / "old-inherited-output/aggregate.hepta", pin(raw), 0o644), "exact file mode")
        positive("actual old0077 creates0600; bytes and failure-mode original retained",
                 {"terminal": old_term, "observed": old_actual, "original_file": old_mode_row})
        child_records.append({"role": "old_failure_mechanism", "terminal": old_term,
                              "qualification": "ORDINARY_PYTHON_WRITER_ONLY"})
        roles = ("parent-source-replay", "parent-compose", "successor-compose", "partition")
        for index, (role, parent_mask) in enumerate(zip(roles, (0o077, 0o027, 0o000, 0o022))):
            os.umask(parent_mask)
            destination = out / ("new-output-%02d" % index)
            stage = out / ("new-stage-%02d" % index)
            argv = [sys.executable, "-I", "-S", "-B", str(writer), str(destination)]
            term = new.stage(K, argv, out, stage)
            observed = K.parse_json(K.read(stage / "stdout")[0])
            need(type(observed["observed_child_umask"]) is int and observed["observed_child_umask"] == 0o022,
                 "actual child explicit0022")
            need(mask() == parent_mask, "new policy leaves parent umask unchanged")
            for name, row in observed["files"].items():
                need(row["mode"] == 0o644 and type(row["mode"]) is int, "every fresh output exact644")
                K.read(destination / name, row, 0o644)
            checked = new.read_stage(K, stage, argv, out, term)
            need(checked["request"]["file_creation_umask"] == 0o022, "complete reader consumes creation policy")
            positive("all outputs and complete receipt " + role,
                     {"parent_umask": parent_mask, "observed": observed, "readback": checked})
            child_records.append({"role": role, "terminal": term, "qualification": "ORDINARY_PYTHON_WRITER_ONLY"})
        need(len(child_records) == 5 and len({row["terminal"]["pid"] for row in child_records}) == 5,
             "five distinct actual ordinary Python children")
    finally:
        os.umask(original_parent_umask)
    need(mask() == original_parent_umask, "caller umask restored")
    positive("five independent processes and parent umask restoration",
             {"actual_children": 5, "original_parent_umask": original_parent_umask})

    stage = out / "new-stage-00"
    term = child_records[1]["terminal"]
    req = K.parse_json(K.read(stage / "request.json")[0])
    for index, replacement in enumerate(("MISSING", False, True, 18.0, 0o077, 0)):
        mutated = dict(req)
        if replacement == "MISSING":
            mutated.pop("file_creation_umask")
        else:
            mutated["file_creation_umask"] = replacement
        directory = out / ("request-mutation-%02d" % index)
        directory.mkdir()
        K.save(directory / "request.json", mutated)
        K.save(directory / "terminal.json", term)
        reject("request-umask-" + repr(replacement),
               lambda directory=directory: new.read_stage(K, directory, req["argv"], out, term),
               "entire exact source command and original source budget")
    for index, wrong_mode in enumerate((0o600, 0o640, 0o444, 0o666)):
        path = out / ("mode-mutation-%02d" % index)
        K.save(path, b"same complete bytes\n")
        path.chmod(wrong_mode)
        reject("incorrect mode remains rejected " + oct(wrong_mode),
               lambda path=path: K.read(path, mode=0o644), "exact file mode")
    for index, timeout in enumerate((True, 1200.0, 1199, 1201)):
        reject("exact deadline " + repr(timeout),
               lambda index=index, timeout=timeout: new.stage(K, req["argv"], out, out / ("bad-deadline-%02d" % index), timeout=timeout),
               "unchanged original source/partition deadline")
    for index, wrong_flags in enumerate((["-S", "-B"], ["-I", "-B"], ["-I", "-S"])):
        argv = [sys.executable, *wrong_flags, str(writer), str(out / ("never-output-%02d" % index))]
        reject("exact isolated prefix " + repr(wrong_flags),
               lambda index=index, argv=argv: new.stage(K, argv, out, out / ("bad-flags-%02d" % index)),
               "fixed isolated Python source process")
    new.immutable(K, original_inputs)
    report = {"schema": "heptatorch.e891.creation-umask.finite-controls.v1",
              "status": "PASS_FINITE_CHILD_CREATION_UMASK_AND_WHOLE_SOURCE_INVERSES_ONLY",
              "positive_controls": positives, "rejection_controls": rejections,
              "positive_count": len(positives), "rejection_count": len(rejections),
              "actual_ordinary_python_children": len(child_records), "child_records": child_records,
              "actual_AI_failure_tree_touched": False, "actual_AI_failure_mode_inferred_from_control": False,
              "existing_source_file_mode_gate_unchanged": True, "original_child_limits_unchanged": True,
              "original_input_files": original_inputs, "all_original_inputs_unchanged": True,
              "compiler_executed": False, "native_application_executed": False, "Torch_executed": False,
              "complete_e891_source_chain_executed": False, "runtime_qualified": False}
    K.save(out / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "positive_count", "rejection_count",
                                                 "actual_ordinary_python_children")}, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
