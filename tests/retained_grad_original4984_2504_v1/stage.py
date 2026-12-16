#!/usr/bin/env python3
"""Stage original4984 for exact2504 with complete2478 and original2436 inverses."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

OLD = Path("/data/heptatorch-26f138-retained2478-original4984-v1")
OR = OLD / "source"
OS = OR / "tests/retained_grad_original4984_v1"
D = Path("/data/heptatorch-26f138-retained2504-original4984-v1")
R = D / "source"
S = R / "tests/retained_grad_original4984_2504_v1"
C = Path("/data/heptatorch-26f138-f64-autograd-retained2504-candidate01")
OLD_C = Path("/data/heptatorch-26f138-recovery/native_gap/retained2478-candidate01")
SOURCE = "f552260a09c83d650f238cba820913db1219b0fab50f2fb6c847922e9e1d370b"
NATIVE = "f89333f1401a157f4fba33255eae9202096dcddce50376d26705be0f108ec386"
OLD_SOURCE = "bc4961f840f453372c9a8e5d2d05d93ab56d188e3511f54f8d67c39b7db4e2b7"
OLD_NATIVE = "6dc0901546bd53d49c0fba0d8b36f417f8e3f289bffdf3fee3685564b031b83d"
OLD_STAGE_SHA = "130c8342cec40baeee1ebd6630e0f0c10494e4f1a12cf35d0a82f6d0c7c71a27"
CHECKER_SHA = "af3366c059da76b757ead205237df51d3933cf05e009983ea6411e0cdf191e8a"
SPECS = (
    "rankn_strided_chained_layout_v1/native-edits.json",
    "rankn_strided_chained_layout_legacy_v1/native-edits.json",
    "rankn_strided_chained_layout_regression_v1/admission-edits.json",
)


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(path):
    p = Path(path)
    before = p.lstat()
    need(p.is_file() and not p.is_symlink(), "ordinary complete source")
    raw = p.read_bytes()
    after = p.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, k) == getattr(after, k) for k in fields), "complete stable source")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), mode=before.st_mode & 0o7777)


def write(path, raw, mode=0o600):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(mode)


def dump(path, value):
    write(path, (json.dumps(value, sort_keys=True, indent=2) + "\n").encode())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete source admission")
    payload = json.load(sys.stdin)
    old_stage_raw = (OLD / "source-stage.json").read_bytes()
    need(hashlib.sha256(old_stage_raw).hexdigest() == OLD_STAGE_SHA, "entire frozen2478 source-stage identity")
    old_stage = json.loads(old_stage_raw)
    old_inverse = json.loads((OS / "complete-source-inverses.json").read_bytes())
    helper_path = OS / "stage.py"
    need(identity(helper_path)["sha256"] == "d045f3088c1ae4df5cc69cd8bcff973008224cfc7eadc0f4cfb6315c287094f3",
         "whole original staging inverse engine")
    h = load(helper_path, "original2478_complete_inverse_helpers")
    for name, pin in old_stage["source_census"].items():
        need(identity(OR / name) == pin, "all complete frozen2478 source inputs")
    need(identity(C / "paired-v1/native-first/runtime.hepta")["sha256"] == SOURCE and
         identity(C / "paired-v1/native-first/heptatorch")["sha256"] == NATIVE,
         "exact newly cold-built2504 image and complete source")
    D.mkdir(exist_ok=False)
    selected = {}
    old_prefix = "tests/retained_grad_original4984_v1/"
    for name, pin in old_stage["source_census"].items():
        if not name.startswith(old_prefix):
            write(R / name, (OR / name).read_bytes(), pin["mode"])
            need(identity(R / name) == pin, "every original source byte and mode copied")
            selected[name] = pin
    S.mkdir(parents=True)
    for name, pin in old_stage["source_census"].items():
        if name.startswith(old_prefix):
            write(S / "basis2478" / name[len(old_prefix):], (OR / name).read_bytes(), pin["mode"])
    write(S / "stage.py", Path(__file__).read_bytes())
    write(S / "basis2478/source-stage.json", old_stage_raw)
    reader_files = {}
    for row in payload["files"]:
        raw = row["text"].encode()
        need(len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"], "whole frozen reader transfer")
        path = R / "tests/f64_autograd_retained_build_v1" / row["name"]
        write(path, raw)
        reader_files[str(path)] = identity(path)
    need(identity(R / "tests/f64_autograd_retained_build_v1/cli_bridge.py")["sha256"] == CHECKER_SHA,
         "exact original-CLI bridge")
    substitutions = (
        ("tools/current_runtime/rankn_strided_retain_grad_v1/recheck.py", "tests/f64_autograd_retained_build_v1/cli_bridge.py"),
        ("2cd739cf8d76a35cff4f72bd867bf77b62d40da9995216e96ae9ddeaee8d2a16", CHECKER_SHA),
        (OLD_SOURCE, SOURCE), (OLD_NATIVE, NATIVE),
        ('top["functions"]==2478', 'top["functions"]==2504'),
        ('value["functions"]!=2478', 'value["functions"]!=2504'),
        ("return dict(functions=2478", "return dict(functions=2504"),
        ("PASS_COMPLETE_STRIDED_RETAINED_GRADIENT_BUILD_RECORD_RECHECK", "PASS_COMPLETE_F64_AUTOGRAD_RETAINED2504_BUILD_RECORD_RECHECK"),
        ("provided_exact_2448", "provided_exact_2479"),
        ("native_products=284,native_processes=92", "native_products=290,native_processes=94"),
        ("actual2478 HIA image", "actual2504 HIA image"),
    )
    changed, specifications = {}, {}
    for name in SPECS:
        path = R / "tests" / name
        raw = path.read_bytes()
        value = json.loads(raw)
        current, edits, field_changes = raw.decode(), [], []
        for index, field in enumerate(value["edits"]):
            before = field["after"]
            after, inner = before, []
            for number, (old, new) in enumerate(substitutions):
                if old in after:
                    after = h.replace(after, old, new, after.count(old), "explicit-image-field-" + str(number), inner)
            if after != before:
                current = h.replace(current, json.dumps(before), json.dumps(after), 1,
                                    "complete-after-field-" + str(index), edits)
                field_changes.append(dict(index=index, before=before, after=after, inner_edits=inner))
        need(field_changes, "nonempty explicit image-only changes")
        proof = h.inverse(current, raw, edits)
        restored = json.loads(current)
        for old, new in zip(value["edits"], restored["edits"]):
            new["after"] = old["after"]
        need(restored == value, "only original image-admission after fields changed")
        prior = old_inverse["specifications"][name]
        original = raw.decode()
        for edit in reversed(prior["edits"]):
            need(original.count(edit["after"]) == edit["count"], "whole inherited2436 inverse occurrence")
            original = original.replace(edit["after"], edit["before"])
        need(original.encode() == (OS / "basis" / name).read_bytes(), "complete original2436 specification recovered")
        path.write_bytes(current.encode())
        changed["tests/" + name] = identity(path)
        proof.update(field_changes=field_changes, complete_original2436_inverse=True,
                     previous2478_proof=prior, numerical_population_or_reference_changed=False)
        specifications[name] = proof
    payload_proofs = {}
    for name in ("native-payload.json", "legacy-payload.json"):
        old_raw = (OS / name).read_bytes()
        value = json.loads(old_raw)
        original = json.loads(old_raw)
        if name == "native-payload.json":
            value["native-edits.json"] = (R / "tests" / SPECS[0]).read_text()
        else:
            value["legacy"]["native-edits.json"] = (R / "tests" / SPECS[1]).read_text()
            value["direct"]["admission-edits.json"] = (R / "tests" / SPECS[2]).read_text()
        dump(S / name, value)
        restored = json.loads((S / name).read_bytes())
        if name == "native-payload.json":
            restored["native-edits.json"] = original["native-edits.json"]
        else:
            restored["legacy"]["native-edits.json"] = original["legacy"]["native-edits.json"]
            restored["direct"]["admission-edits.json"] = original["direct"]["admission-edits.json"]
        need(restored == original, "all original payload producers unchanged except three admission specifications")
        payload_proofs[name] = dict(original=identity(OS / name), derived=identity(S / name), complete_original_object_inverse=True)
    coordinator_proofs = {}
    for name in ("probe.py", "native1692.py", "native3292.py", "read1692.py", "read3292.py"):
        raw = (OS / name).read_bytes()
        current, edits = raw.decode(), []
        pairs = [(str(OLD_C), str(C)), (str(OLD), str(D)),
                 ("tests/retained_grad_original4984_v1/", "tests/retained_grad_original4984_2504_v1/")]
        if name == "read3292.py":
            pairs += [(OLD_SOURCE, SOURCE), (OLD_NATIVE, NATIVE)]
        for index, (old, new) in enumerate(pairs):
            if old in current:
                current = h.replace(current, old, new, current.count(old), "explicit-path-or-image-" + str(index), edits)
        proof = h.inverse(current, raw, edits)
        functions = lambda text: {n.name: ast.get_source_segment(text, n) for n in ast.parse(text).body
                                  if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
        need(functions(current) == functions(raw.decode()), "every whole original coordinator function unchanged")
        prior = old_inverse["coordinators"][name]
        original = raw.decode()
        for edit in reversed(prior["edits"]):
            need(original.count(edit["after"]) == edit["count"], "whole original coordinator inverse occurrence")
            original = original.replace(edit["after"], edit["before"])
        need(hashlib.sha256(original.encode()).hexdigest() == prior["original"]["sha256"],
             "complete original2436 coordinator recovered")
        write(S / name, current.encode())
        proof.update(complete_unchanged_function_names=sorted(functions(current)), previous2478_proof=prior,
                     complete_original2436_inverse=True, numerical_owner_negative_predicates_changed=False)
        coordinator_proofs[name] = proof
    dump(S / "complete-source-inverses.json", dict(specifications=specifications, payloads=payload_proofs,
        coordinators=coordinator_proofs, all_original_python_gate_files_byte_identical=True,
        only_original_specifications_changed=sorted(changed), effective_image_functions=2504,
        source_sha256=SOURCE, native_sha256=NATIVE, reader_sources=reader_files,
        historical2436_schema_and_status_labels_retained_as_literal_comparator_contract=True))
    helps = []
    for package, names in (("rankn_strided_chained_layout_v1", ("native.py", "replay.py", "negative.py")),
        ("rankn_strided_chained_layout_legacy_v1", ("native.py", "replay.py", "negative.py")),
        ("rankn_strided_chained_layout_regression_v1", ("native.py", "targeted.py", "replay.py", "targeted_replay.py", "negative.py", "targeted_negative.py"))):
        for name in names:
            path = R / "tests" / package / name
            process = subprocess.run([sys.executable, "-I", "-S", "-B", str(path), "--help"],
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
            label = package + "-" + name
            write(D / (label + ".stdout.bin"), process.stdout)
            write(D / (label + ".stderr.bin"), process.stderr)
            helps.append(dict(path=str(path), exit_code=process.returncode, stdout_bytes=len(process.stdout), stderr_bytes=len(process.stderr)))
            need(process.returncode == 0 and not process.stderr, "entire original CLI import")
    admissions = {}
    for label, package in (("1692", "rankn_strided_chained_layout_v1"), ("1032", "rankn_strided_chained_layout_legacy_v1"),
                           ("2260", "rankn_strided_chained_layout_regression_v1")):
        module = load(R / "tests" / package / "native.py", "original4984_exact2504_" + label)
        args = (C / "paired-v1/native-first/heptatorch", C / "paired-v1/report.json")
        proof = module.bind(*args, SOURCE, NATIVE) if label == "2260" else module.bind(*args)
        need(proof["functions"] == 2504 and proof["source_sha256"] == SOURCE and proof["native_sha256"] == NATIVE,
             "complete strict exact2504 original gate admission")
        need(proof["complete_build_proof"]["counts"] == dict(native_products=290, native_processes=94, coordinator_processes=4),
             "all actual paired46-unit cold-build products and processes")
        admissions[label] = proof
    for name, pin in selected.items():
        need(identity(R / name) == changed.get(name, pin) and identity(OR / name) == pin,
             "every inherited source byte/mode unchanged except explicit three admission specifications")
    for name, pin in old_stage["source_census"].items():
        need(identity(OR / name) == pin, "entire old2478 source qualification remains unchanged")
    census = {p.relative_to(R).as_posix(): identity(p) for p in sorted(R.rglob("*")) if p.is_file()}
    report = dict(status="PASS_SOURCE_ONLY_EXACT2504_ORIGINAL4984_ADMISSION", candidate=str(C), output=str(D),
        source_sha256=SOURCE, native_sha256=NATIVE, source_census=census, changed_original_specifications=changed,
        source_only_basis=identity(OLD / "source-stage.json"), original_source_files=162,
        unchanged_original_source_files=159, cli_help=helps, admission=admissions,
        complete_source_inverse=identity(S / "complete-source-inverses.json"),
        native_executed=False, torch_executed=False, original4984_qualified=False, parent_pass_transferred=False)
    dump(D / "source-stage.json", report)
    need((OLD / "source-stage.json").read_bytes() == old_stage_raw, "whole old source-stage report unchanged")
    print(json.dumps(dict(status=report["status"], source_files=len(census), source_stage=identity(D / "source-stage.json"))), flush=True)


if __name__ == "__main__":
    main()
