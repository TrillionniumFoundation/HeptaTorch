#!/usr/bin/env python3
"""Materialize the fixed full35 inputs before one new joint source gate.

This program never runs HIA, Torch, a reference, or a numerical suite.  It
keeps the original execution_inputs.py and validation_inputs.py unchanged.
Their complete domains are restored, not replaced with a small fixture set.
The original33, F64, Family observation and all35 numerical gates remain open.
"""
import argparse
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import tarfile
import traceback
import types

HERE = Path(__file__).resolve().parent
PREFIX = "tools/current_runtime/successor_admission/"
LOCK_SHA = "89ca056f731d542ab7e4825d1a810bd4a1bbb212c180554b592b05b8f5c6db56"
WHEEL = "build/pytorch-reference-wheel.whl"
CONFIG = PREFIX + "run-config.json"
RECORDS = PREFIX + "derivations.json"
INVENTORY = PREFIX + "original-inputs.json"
CANONICAL = "tools/current_runtime/source/runtime.hepta"
PHYSICAL_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise ValueError("full35 complete input materialization: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def strict_json(raw):
    def pairs(rows):
        need(len(rows) == len(dict(rows)), "no duplicate JSON fields")
        return dict(rows)
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def same(left, right):
    return encoded(left) == encoded(right)


def relative(value):
    need(type(value) is str and value and "\\" not in value, "nonempty relative POSIX path")
    path = PurePosixPath(value)
    need(path.as_posix() == value and not path.is_absolute() and ".." not in path.parts
         and "." not in path.parts, "canonical relative file path")
    return value


def identity(path):
    value = path.lstat()
    return tuple(getattr(value, key) for key in PHYSICAL_FIELDS)


def complete_file(path, expected=None, *, payload=False):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical physical file: " + str(path))
    before = identity(path)
    need(stat.S_ISREG(before[2]) and before[3] == 1, "one independent regular file")
    digest, count, chunks = hashlib.sha256(), 0, []
    with path.open("rb") as stream:
        while block := stream.read(1 << 20):
            digest.update(block)
            count += len(block)
            if payload:
                chunks.append(block)
    need(identity(path) == before and count == before[4], "entire file remains unchanged during read")
    row = dict(path=str(path), bytes=count, sha256=digest.hexdigest(), mode=stat.S_IMODE(before[2]))
    need(expected is None or row["sha256"] == expected, "complete file SHA: " + str(path))
    return (b"".join(chunks) if payload else None), row, before


class Inputs:
    """Keep full physical metadata, never all input payloads in memory."""
    def __init__(self):
        self.records = {}
        self.identities = {}

    def bind(self, path, expected=None):
        raw, row, ident = complete_file(path, expected, payload=True)
        self.remember(row, ident)
        return raw

    def scan(self, path, expected=None):
        _, row, ident = complete_file(path, expected)
        self.remember(row, ident)
        return row

    def remember(self, row, ident):
        name = row["path"]
        need(name not in self.records or same(self.records[name], row), "same entire input on every read")
        need(name not in self.identities or self.identities[name] == ident, "same physical input on every read")
        self.records[name], self.identities[name] = row, ident

    def recheck(self):
        for spelling, expected in sorted(self.records.items()):
            _, row, ident = complete_file(Path(spelling), expected["sha256"])
            need(same(row, expected) and ident == self.identities[spelling], "complete final input recheck")


def save(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    need(path.parent.resolve(strict=True) == path.parent, "canonical destination parent")
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(mode)


def files(root):
    root = Path(root).absolute()
    need(root.resolve(strict=True) == root and root.is_dir(), "canonical source directory")
    result = {}
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink() and path.resolve(strict=True) == path, "no symlinks in source population")
        if path.is_dir():
            continue
        name = relative(path.relative_to(root).as_posix())
        need(path.is_file(), "regular files and directories only")
        result[name] = path
    return result


def verify_inventory(root, pins, inputs, *, external_wheel=None):
    actual = files(root)
    missing = set(pins) - set(actual)
    if external_wheel is not None:
        need(missing == {WHEEL}, "only the exact separately retained wheel can be supplied externally")
        actual[WHEEL] = Path(external_wheel).absolute()
    need(set(actual) == set(pins), "exact complete source population; no missing or additional files")
    rows = {}
    for name, path in sorted(actual.items()):
        pin = pins[name]
        need(type(pin["bytes"]) is int and type(pin["mode"]) is int, "exact integer byte/mode fields")
        row = inputs.scan(path, pin["sha256"])
        need(row["bytes"] == pin["bytes"] and row["mode"] == pin["mode"], "full input bytes and mode: " + name)
        rows[name] = row
    return actual, rows


def copy_input(origin, target, pin, inputs):
    row = inputs.scan(origin, pin["sha256"])
    need(row["bytes"] == pin["bytes"], "complete source before independent copy")
    target.parent.mkdir(parents=True, exist_ok=True)
    need(target.parent.resolve(strict=True) == target.parent and not target.exists(), "new physical destination")
    before = identity(origin)
    with Path(origin).open("rb") as source, target.open("xb") as destination:
        shutil.copyfileobj(source, destination, 1 << 20)
    target.chmod(pin["mode"])
    _, after, target_identity = complete_file(target, pin["sha256"])
    need(after["bytes"] == pin["bytes"] and after["mode"] == pin["mode"]
         and target_identity[:2] != before[:2] and identity(origin) == before,
         "whole independent copy, expected mode, unchanged source")
    return after


def load(path, raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def extract_capsule(path, lock, destination, inputs):
    cap = lock["capsule"]
    raw = inputs.bind(path, cap["sha256"])
    need(len(raw) == cap["bytes"] and type(cap["file_count"]) is int
         and cap["file_count"] == len(cap["files"]) == 55, "entire fixed original-input capsule")
    decoder = lzma.LZMADecompressor()
    decoded = decoder.decompress(raw)
    need(decoder.eof and not decoder.unused_data and decoder.check == lzma.CHECK_CRC64,
         "one complete XZ stream and CRC64")
    destination.mkdir(parents=True, exist_ok=False)
    seen = set()
    with tarfile.open(fileobj=io.BytesIO(decoded), mode="r:") as archive:
        for member in archive:
            name = relative(member.name)
            need(member.isfile() and not member.issym() and not member.islnk()
                 and name not in seen and name in cap["files"], "one declared ordinary original capsule file")
            pin = cap["files"][name]
            data = archive.extractfile(member).read()
            need(member.size == len(data) == pin["bytes"] and member.mode == pin["mode"]
                 and sha(data) == pin["sha256"], "every entire original capsule member and mode")
            need(hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
                 == pin["git_blob_sha1"], "complete original Git blob object")
            save(destination / name, data, pin["mode"])
            inputs.scan(destination / name, pin["sha256"])
            seen.add(name)
    need(seen == set(cap["files"]) and sum(cap["files"][name]["bytes"] for name in seen)
         == cap["payload_bytes"], "all fifty-five fixed source files and complete payload")
    return dict(files=len(seen), payload_bytes=cap["payload_bytes"], capsule_sha256=cap["sha256"],
                every_complete_member_verified=True, source_code_executed=False)


def restore_observers(candidate_files, original_files, inputs, lock):
    config_raw = inputs.bind(candidate_files[CONFIG])
    config = strict_json(config_raw)
    records_raw = inputs.bind(candidate_files[RECORDS], config["derivations_sha256"])
    records = strict_json(records_raw)
    inventory = strict_json(inputs.bind(candidate_files[INVENTORY], lock["original_inputs_sha256"]))
    need((inventory["original_group_count"], inventory["original_case_count"],
          inventory["additional_f64_view_cases"], inventory["additional_f64_view_sessions"])
         == (35, 16365, 1124, 1175), "all original complete gate denominators")
    selected = dict(inventory["original_files"], **config["additional_original_inputs"])
    need(len(inventory["original_files"]) == 205 and len(selected) == 206
         and set(selected) | {CANONICAL} == set(original_files), "all original205 plus constructor and canonical source")
    profile = strict_json(inputs.bind(candidate_files[PREFIX + "actual-profile.json"], config["actual_profile_sha256"]))
    need(type(profile["functions"]) is int and profile["functions"] == 2831
         and type(profile["units"]) is int and profile["units"] == 54
         and profile["source_sha256"] == lock["original_runtime_source_sha256"]
         and profile["native_sha256"] == lock["original_runtime_native_sha256"], "same explicit full2831 source and image")
    originals, derived, inverses = {}, {}, {}
    need(set(records["files"]) <= set(selected), "all recorded transformations have original subjects")
    for relative_name, expected in sorted(selected.items()):
        old = inputs.bind(original_files[relative_name], expected)
        actual = inputs.bind(candidate_files[relative_name])
        value = actual
        row = records["files"].get(relative_name)
        if row is not None:
            need(sha(value) == row["derived_sha256"], "whole actual derived observer")
            for stage in reversed(row["stages"]):
                need(stage["whole_file_inverse_exact"] is True and sha(value) == stage["derived_sha256"],
                     "whole recorded source stage")
                for edit in reversed(stage["replacements"]):
                    before, after = edit["before"].encode(), edit["after"].encode()
                    need(type(edit["count"]) is int and edit["count"] == 1 and value.count(after) == 1,
                         "one exact entire source inverse anchor")
                    value = value.replace(after, before, 1)
                need(sha(value) == stage["original_sha256"], "whole intermediate source inverse")
            need(row["original_sha256"] == expected, "same fixed original source subject")
        need(value == old, "every original observer byte and order restored: " + relative_name)
        originals[relative_name], derived[relative_name] = old, actual
        inverses[relative_name] = dict(original_sha256=sha(old), actual_sha256=sha(actual),
                                      stages=0 if row is None else len(row["stages"]), whole_file_inverse_exact=True)
    return config, config_raw, originals, derived, inverses


def context(candidate, original, capsule, output, *, external_wheel=None):
    inputs = Inputs()
    own_raw = inputs.bind(Path(__file__).resolve())
    lock_raw = inputs.bind(HERE / "inputs.json", LOCK_SHA)
    lock = strict_json(lock_raw)
    need(lock["schema"] == "heptatorch.full35.exact-input-materialization-lock.v1"
         and (lock["original_groups"], lock["original_cases"], lock["mandatory_f64_cases"], lock["mandatory_f64_sessions"])
         == (35, 16365, 1124, 1175), "fixed complete original gate lock")
    output = Path(output).absolute()
    candidate, original = Path(candidate).absolute(), Path(original).absolute()
    need(output.resolve() == output and not output.exists(), "one new independent preparation directory")
    need(all(not output.is_relative_to(path) and not path.is_relative_to(output) for path in (candidate, original)),
         "source and output directories do not overlap")
    candidate_files, before = verify_inventory(candidate, lock["source33"]["candidate"], inputs,
                                               external_wheel=external_wheel)
    original_files, original_before = verify_inventory(original, lock["source33"]["original_repository"], inputs)
    output.mkdir(parents=True)
    fixed = output / "fixed-original-inputs"
    capsule_proof = extract_capsule(Path(capsule), lock, fixed, inputs)
    config, config_raw, originals, derived, inverses = restore_observers(candidate_files, original_files, inputs, lock)
    modules = {}
    for name in ("execution_inputs.py", "validation_inputs.py"):
        path = fixed / PREFIX / name
        raw = inputs.bind(path, lock["readers"][name]["sha256"])
        modules[name] = load(path, raw, "full35_unchanged_" + name.replace(".", "_"))
    return dict(inputs=inputs, lock=lock, lock_raw=lock_raw, own_raw=own_raw, output=output, fixed=fixed,
                candidate=candidate, candidate_files=candidate_files, before=before,
                original_files=original_files, original_before=original_before,
                config=config, config_raw=config_raw, originals=originals, derived=derived,
                inverses=inverses, modules=modules, capsule_proof=capsule_proof)


def source_resolver(ctx):
    inputs, fixed = ctx["inputs"], ctx["fixed"]
    original, candidate = ctx["original_files"], ctx["candidate_files"]
    bindings = {}

    def resolve(relative_name, expected=None):
        relative(relative_name)
        candidates = [fixed / relative_name, original.get(relative_name), candidate.get(relative_name)]
        matches = []
        for path in candidates:
            if path is None or not path.is_file():
                continue
            row = inputs.scan(path)
            if expected is None or row["sha256"] == expected:
                matches.append((path, row))
        need(matches, "complete fixed source exists: " + relative_name)
        hashes = {row["sha256"] for _, row in matches}
        need(len(hashes) == 1, "unambiguous original source bytes: " + relative_name)
        path, row = matches[0]
        bindings[relative_name] = row
        return path

    def bind(path, expected=None):
        name = Path(path).relative_to(fixed).as_posix()
        return inputs.bind(resolve(name, expected), expected)

    return resolve, bind, bindings


def declared_contracts(ctx):
    inputs, fixed = ctx["inputs"], ctx["fixed"]
    execution = ctx["modules"]["execution_inputs.py"]
    resolve, bind, bindings = source_resolver(ctx)
    pins = execution.collect(fixed, bind)
    need(len(pins) == ctx["lock"]["complete_execution_contract_inputs"] == 221,
         "the unchanged original complete execution input contract")
    metadata = strict_json(inputs.bind(resolve("tests/current_runtime_metadata10/source.json",
        "e1019b0629106cbd7b439967536f0a7b5768ed921ce3503d722371793a92eb18")))
    stride = strict_json(inputs.bind(resolve("tests/current_runtime_asstrided/sources.json",
        "28ebdd8182315916c6caa58220f3225fae30050038b2419f674d28ddcad9639b")))
    need(len(metadata["dependencies"]) == 7 and len(stride["repository_files"]) == 23
         and len(stride["reference_files"]) == 11, "complete original metadata and asstrided mode contracts")
    modes = dict(metadata["dependencies"])
    for name, pin in stride["repository_files"].items():
        need(name not in modes or same(modes[name], pin), "consistent complete mode contracts")
        modes[name] = pin
    references = {"validation/tensor-to-original16-recovery/" + name: pin for name, pin in stride["reference_files"].items()}
    for name, pin in {**pins, **modes}.items():
        path = resolve(name, pin["sha256"])
        need(inputs.scan(path, pin["sha256"])["bytes"] == pin["bytes"], "every complete original source contract")
    return pins, modes, references, resolve, bindings


def audit(ctx):
    pins, modes, references, resolve, bindings = declared_contracts(ctx)
    inputs, fixed = ctx["inputs"], ctx["fixed"]
    validation = ctx["modules"]["validation_inputs.py"]
    raw = inputs.bind(fixed / PREFIX / "frozen-validation-tree.json",
                      ctx["lock"]["readers"]["frozen-validation-tree.json"]["sha256"])
    validation_pins = validation.verify_manifest(strict_json(raw))
    existing, missing, mismatched = {}, [], []
    for name, pin in sorted(validation_pins.items()):
        key = "validation/" + name
        if key not in ctx["candidate_files"]:
            missing.append(name)
            continue
        data = inputs.bind(ctx["candidate_files"][key])
        if len(data) != pin["size"] or validation.git_hash("blob", data) != pin["sha"]:
            mismatched.append(name)
        else:
            existing[name] = dict(bytes=len(data), sha256=sha(data), git_blob_sha1=pin["sha"])
    missing_execution = sorted(set(pins) - set(ctx["candidate_files"]))
    source_changes = {name: dict(original=pin["sha256"], actual=ctx["before"][name]["sha256"])
                      for name, pin in pins.items() if name in ctx["before"] and pin["sha256"] != ctx["before"][name]["sha256"]}
    need(set(source_changes) <= set(ctx["inverses"]), "every changed execution subject has a complete original inverse")
    declared_missing = sorted(set(ctx["lock"]["explicit_qualifier_inputs"]) - set(ctx["candidate_files"]))
    return dict(schema="heptatorch.full35.complete-input-audit.v1",
        status="PASS_FIXED_ORIGINAL_INPUT_CENSUS_ONLY", source_candidate_files=len(ctx["candidate_files"]),
        whole_original_source_inverses=ctx["inverses"], original_source_files=len(ctx["inverses"]),
        execution_contract=dict(files=len(pins), missing=missing_execution, explicit_derived_subjects=source_changes, pins=pins),
        explicit_qualifier=dict(files=112, missing=declared_missing),
        mode_contracts=dict(source_files=len(modes), reference_files=len(references)),
        validation=dict(expected_files=2829, expected_bytes=708963896, present=existing,
                        missing=missing, mismatched=mismatched),
        original_source_bindings=bindings, exact_original_capsule=ctx["capsule_proof"],
        original_groups=35, original_cases=16365, mandatory_f64_cases=1124, mandatory_f64_sessions=1175,
        native_executed=False, Torch_executed=False, source33_executed=False,
        complete_full35_execution_inputs_materialized=False, numerical_qualification_transferred=False,
        original35_qualified=False)


def materialize(ctx, validation_source):
    output, inputs, lock, fixed = ctx["output"], ctx["inputs"], ctx["lock"], ctx["fixed"]
    before = audit(ctx)
    save(output / "before-audit.json", encoded(before))
    pins, mode_pins, reference_pins, resolve, bindings = declared_contracts(ctx)
    validation_source = Path(validation_source).absolute()
    need(validation_source.resolve(strict=True) == validation_source and validation_source.is_dir()
         and not validation_source.is_relative_to(output) and not output.is_relative_to(validation_source),
         "complete immutable validation source outside all new outputs")
    wanted_bytes = sum(row["bytes"] for row in lock["source33"]["candidate"].values()) + 708963896 + 20 * 1024 * 1024
    need(shutil.disk_usage(output).free >= wanted_bytes, "enough space for complete independent input copies")
    candidate, original = output / "candidate", output / "original"
    candidate.mkdir()
    original.mkdir()
    for name, origin in sorted(ctx["candidate_files"].items()):
        copy_input(origin, candidate / name, lock["source33"]["candidate"][name], inputs)
    for name, origin in sorted(ctx["original_files"].items()):
        copy_input(origin, original / name, lock["source33"]["original_repository"][name], inputs)
    added = {}
    for name, pin in sorted(lock["capsule"]["files"].items()):
        target = candidate / name
        if target.exists():
            actual, row, _ = complete_file(target)
            need(row["sha256"] == pin["sha256"] and row["bytes"] == pin["bytes"],
                 "additional frozen input never overwrites a derived source: " + name)
        else:
            added[name] = copy_input(fixed / name, target, pin, inputs)
    historical = output / "historical-execution-inputs"
    historical.mkdir()
    execution = ctx["modules"]["execution_inputs.py"]
    required = {**pins, **mode_pins}
    for name, digest in execution.MANIFESTS.items():
        path = resolve(name, digest)
        row = inputs.scan(path, digest)
        required[name] = dict(bytes=row["bytes"], sha256=digest, mode=row["mode"])
    for name in ("validation/current-generator-candidate/complete.tar.xz",):
        path = resolve(name, execution.GENERATOR_ARCHIVE)
        row = inputs.scan(path, execution.GENERATOR_ARCHIVE)
        required[name] = dict(bytes=row["bytes"], sha256=row["sha256"], mode=row["mode"])
    for name, pin in sorted(required.items()):
        source = resolve(name, pin["sha256"])
        copy_input(source, historical / name, pin, inputs)
        target = candidate / name
        expected = ctx["derived"].get(name)
        if expected is None:
            expected = inputs.bind(source, pin["sha256"])
        if not target.exists():
            save(target, expected, pin["mode"])
            added[name] = complete_file(target)[1]
        else:
            data, _, _ = complete_file(target, payload=True)
            need(data == expected, "all preserved candidate source bytes before original mode restoration")
        target.chmod(pin["mode"])
        if (original / name).exists():
            (original / name).chmod(pin["mode"])
    wanted_modes = {name: pin["mode"] for name, pin in {**mode_pins, **reference_pins}.items()}
    validation = ctx["modules"]["validation_inputs.py"]
    fixture_proof = validation.materialize(validation_source, candidate, inputs.bind, wanted_modes)
    need(fixture_proof["expected_files"] == 2829 and fixture_proof["expected_bytes"] == 708963896,
         "all unchanged original validation input files")
    execution_proof = execution.materialize(historical, output, ctx["originals"], ctx["derived"], inputs)
    need(execution_proof["files_count"] == 221, "all unchanged original execution source contracts")
    for name, pin in reference_pins.items():
        row = inputs.scan(candidate / name, pin["sha256"])
        need(row["bytes"] == pin["bytes"] and row["mode"] == pin["mode"], "all eleven full original reference inputs")
    for name in lock["explicit_qualifier_inputs"]:
        inputs.scan(candidate / name)
    frozen = strict_json(inputs.bind(fixed / PREFIX / "frozen-observer-inputs.json",
                                     lock["readers"]["frozen-observer-inputs.json"]["sha256"]))
    frozen_rows = {}
    for name, expected in frozen.items():
        row = inputs.scan(candidate / name)
        need(row["sha256"] == lock["source33"]["candidate"][name]["sha256"],
             "same already-derived fixed observer helper bytes")
        frozen_rows[name] = dict(historical_sha256=expected, actual_sha256=row["sha256"])
    proof = dict(schema="heptatorch.full35.exact-original-materialization.v1",
        status="PASS_COMPLETE_ORIGINAL_INPUT_MATERIALIZATION_ONLY", prior_source33_scope=lock["source33"]["source_gate_sha256"],
        old_source_gate_transferred=False, original_groups=35, original_cases=16365,
        mandatory_f64_cases=1124, mandatory_f64_sessions=1175,
        whole_original_source_inverses=ctx["inverses"], execution_inputs=execution_proof,
        validation_inputs=fixture_proof, exact_original_capsule=ctx["capsule_proof"],
        original_frozen_helpers=frozen_rows, added_files=added,
        all_existing_numerical_source_bytes_unchanged=True, original_expectations_modified=False,
        source33_executed=False, F64_executed=False, native_executed=False, Torch_executed=False,
        independently_required_family_observation="PENDING", original35_qualified=False,
        full_pytorch_rewrite_complete=False)
    proof_path = output / "complete-input-proof.json"
    proof_raw = encoded(proof)
    save(proof_path, proof_raw)
    config = strict_json(ctx["config_raw"])
    config["original_repository"] = str(original)
    config["full_original35_execution_inputs_complete"] = True
    config["full_validation2829_materialized"] = True
    config["component_admission_inputs"][str(proof_path)] = sha(proof_raw)
    config["full35_execution_input_preparation"] = dict(proof=str(proof_path), sha256=sha(proof_raw),
        producer_sha256=sha(ctx["own_raw"]), lock_sha256=sha(ctx["lock_raw"]),
        source33_required_again=True, F64_required_under_same_source_gate=True,
        family_observation_required=True, original35_numeric_required=True)
    for name in ("execution_inputs.py", "validation_inputs.py", "frozen-validation-tree.json", "frozen-observer-inputs.json"):
        relative_name = PREFIX + name
        digest = lock["readers"][name]["sha256"]
        need(relative_name not in config["helper_inputs"] or config["helper_inputs"][relative_name] == digest,
             "no unrelated existing helper identity replacement")
        config["helper_inputs"][relative_name] = digest
    need(config["independently_required_family_observation"] == "PENDING"
         and config["all33_source_gates_executed"] is False
         and config["native_execution_performed_by_preparation"] is False,
         "source preparation cannot promote conditional execution gates")
    save(output / "prior-run-config.json", ctx["config_raw"], ctx["before"][CONFIG]["mode"])
    with (candidate / CONFIG).open("wb") as stream:
        stream.write(encoded(config))
    need(same(strict_json(inputs.bind(candidate / RECORDS)), strict_json(inputs.bind(ctx["candidate_files"][RECORDS]))),
         "all previous source transformations remain identical")
    inputs.recheck()
    final = {name: complete_file(path)[1] for name, path in files(candidate).items()}
    for name, pin in ctx["before"].items():
        need(name == CONFIG or (final[name]["sha256"] == pin["sha256"] and final[name]["bytes"] == pin["bytes"]),
             "every existing candidate byte remains unchanged except explicit run configuration")
    save(output / "candidate-complete-census.json", encoded(final))
    result = dict(status=proof["status"], proof_sha256=sha(proof_raw), candidate=str(candidate),
        candidate_files=len(final), candidate_bytes=sum(row["bytes"] for row in final.values()),
        actual_config_sha256=sha(encoded(config)), inputs=inputs.records,
        inputs_rechecked=True, validation_files=2829, validation_bytes=708963896,
        original_execution_inputs=221, original_source_inverses=206,
        source33_executed=False, F64_executed=False, native_executed=False, Torch_executed=False,
        all35_qualified=False, pending=["freeze all independent launcher capture domains",
            "new complete original33 and public192 context", "same-gate F64 original1124/1175",
            "all35 original16365 and complete Family process/wire trace"])
    save(output / "report.json", encoded(result))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--original-repository", type=Path, required=True)
    parser.add_argument("--capsule", type=Path, default=HERE / "inputs/fixed-original-inputs.tar.xz")
    parser.add_argument("--validation-source", type=Path)
    parser.add_argument("--external-wheel", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--audit-only", action="store_true")
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "original predicates under isolated CPython3.12 -I -S -B")
    need(args.audit_only or args.validation_source is not None, "complete validation source is required for materialization")
    ctx = None
    try:
        ctx = context(args.candidate, args.original_repository, args.capsule, args.output,
                      external_wheel=args.external_wheel)
        if args.audit_only:
            result = audit(ctx)
            ctx["inputs"].recheck()
            result["inputs"] = ctx["inputs"].records
            result["inputs_rechecked"] = True
            save(ctx["output"] / "report.json", encoded(result))
        else:
            result = materialize(ctx, args.validation_source)
        print(json.dumps({key: value for key, value in result.items()
                          if key in ("status", "candidate", "candidate_files", "candidate_bytes", "validation_files",
                                     "validation_bytes", "original_execution_inputs", "original_source_inverses", "all35_qualified")},
                         sort_keys=True), flush=True)
        return 0
    except Exception as error:
        if ctx is not None:
            failure = dict(status="FAIL_COMPLETE_INPUT_PREPARATION", error=repr(error), traceback=traceback.format_exc(),
                           inputs=ctx["inputs"].records, native_executed=False, Torch_executed=False, original35_qualified=False)
            save(ctx["output"] / "failure.json", encoded(failure))
        raise


if __name__ == "__main__":
    raise SystemExit(main())
