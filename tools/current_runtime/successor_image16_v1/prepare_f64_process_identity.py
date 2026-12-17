#!/usr/bin/env python3
"""Register one reversible F64 Session observer before a new complete source gate.

The existing cold builds, F64 coordinator, F64 numerical methods, complete
Owner comparisons and replay methods are unchanged. This preparation does not
run a process or transfer the earlier source gate to the changed observer.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
PREFIX = "tools/current_runtime/successor_admission/"
EXTRA = "tools/current_runtime/successor_image16_v1/"
RELATIVE = "tests/half_logical/native.py"
ORIGINAL = "9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f"
INVENTORY = "a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78"
REWRITE = "0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df"
HELPERS = {
    "full35_standard_process_sources.py": "7d022bad064b9371147671fbf920eca315fca4afbe62aed5cad7b5edd6515666",
    "full35_standard_process_identity.py": "2306411c4e320103057032a5c5e912f3991dc935c6b77c6deeca828660985abb",
    "resource_process_identity.py": "e7bcf597971aed6fb788a210c21acbc016ea07815ecd649a9fe0bb39a747a81b",
}
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("F64 process observation preparation: " + message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def strict_json(raw):
    def pairs(rows):
        need(len(rows) == len(dict(rows)), "no repeated JSON field")
        return dict(rows)
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def source_paths():
    return [Path(__file__).resolve(), *(HERE / name for name in HELPERS)]


def physical(path, expected=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "canonical complete physical file")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "one independent regular file")
    raw = path.read_bytes()
    after = path.lstat()
    names = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in names)
         and len(raw) == before.st_size, "whole input remains unchanged while read")
    digest = sha(raw)
    need(expected is None or digest == expected, "whole input SHA")
    return raw, dict(path=str(path), bytes=len(raw), sha256=digest,
                     mode=stat.S_IMODE(before.st_mode))


def save(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(mode)


def load(path, raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def restore(raw, row):
    need(sha(raw) == row["derived_sha256"], "complete current observer identity")
    for stage in reversed(row["stages"]):
        need(sha(raw) == stage["derived_sha256"] and stage["whole_file_inverse_exact"] is True,
             "complete recorded observer stage")
        for edit in reversed(stage["replacements"]):
            before, after = edit["before"].encode(), edit["after"].encode()
            need(type(edit["count"]) is int and edit["count"] == 1
                 and raw.count(after) == 1, "one whole recorded inverse anchor")
            raw = raw.replace(after, before, 1)
        need(sha(raw) == stage["original_sha256"], "every entire intermediate inverse")
    need(sha(raw) == row["original_sha256"] == ORIGINAL, "all original Half transport bytes recovered")
    return raw


def plan(prior, config_raw, records_raw, profile_raw, inventory_raw, *,
         candidate, capture_root, rewrite):
    """Build explicit new bytes from complete current metadata; no execution."""
    candidate = Path(candidate).absolute()
    capture_root = Path(capture_root).absolute()
    config, records, profile, inventory = map(strict_json,
        (config_raw, records_raw, profile_raw, inventory_raw))
    need(config["schema"] == "heptatorch.canonical-current-isolated-admission.v1"
         and config["native_execution_performed_by_preparation"] is False
         and config["whole_pytorch_rewrite_complete"] is False,
         "the complete source-only configuration remains explicit")
    need(sha(records_raw) == config["derivations_sha256"]
         and sha(profile_raw) == config["actual_profile_sha256"]
         and sha(inventory_raw) == INVENTORY,
         "whole prior configuration, derivations, actual profile and original205 manifest")
    need((type(profile["functions"]), profile["functions"], type(profile["units"]), profile["units"])
         == (int, 2831, int, 54) and profile["source_sha256"] == SOURCE
         and profile["native_sha256"] == IMAGE,
         "the same explicit full2831 actual image")
    need(len(inventory["original_files"]) == 205
         and inventory["original_files"][RELATIVE] == ORIGINAL
         and (inventory["original_group_count"], inventory["original_case_count"],
              inventory["additional_f64_view_cases"], inventory["additional_f64_view_sessions"])
         == (35, 16365, 1124, 1175), "all original full qualification denominators")
    previous = records["files"].get(RELATIVE)
    if previous is None:
        need(sha(prior) == ORIGINAL, "the complete previously unchanged original observer")
        restored = prior
        previous = dict(original_sha256=ORIGINAL, derived_sha256=ORIGINAL, stages=[])
    else:
        restored = restore(prior, previous)
    need(sha(restored) == ORIGINAL, "complete original source before additional observation")
    adapter_path = candidate / EXTRA / "full35_standard_process_sources.py"
    raw, _ = physical(adapter_path, HELPERS[adapter_path.name])
    adapter = load(adapter_path, raw, "prepared_F64_complete_session_source_inverse")
    derived, inverse = adapter.derive(prior, RELATIVE, rewrite, profile=profile,
        identity_path=candidate / EXTRA / "full35_standard_process_identity.py",
        capture_root=capture_root)
    records["files"][RELATIVE] = dict(previous,
        derived_sha256=sha(derived), stages=[*previous["stages"], inverse])
    need(restore(derived, records["files"][RELATIVE]) == restored,
         "the new complete observer recovers the same entire original input")
    new_records = encoded(records)
    config["derivations_sha256"] = sha(new_records)
    for name, digest in HELPERS.items():
        key = EXTRA + name
        need(key not in config["helper_inputs"] or config["helper_inputs"][key] == digest,
             "no unrelated helper identity replaced")
        config["helper_inputs"][key] = digest
    need(RELATIVE not in config["helper_inputs"],
         "the original numerical observer is recovered by the original derivation ledger")
    need(config.get("independently_required_family_observation") == "PENDING"
         and config.get("all33_source_gates_executed") is False,
         "no previous conditional execution or source-gate flag is promoted")
    original_config, original_records = strict_json(config_raw), strict_json(records_raw)
    reduced = strict_json(encoded(config))
    reduced["derivations_sha256"] = original_config["derivations_sha256"]
    reduced["helper_inputs"] = original_config["helper_inputs"]
    need(encoded(reduced) == encoded(original_config), "all other configuration fields retained exactly")
    reduced_records = strict_json(new_records)
    if RELATIVE in original_records["files"]:
        reduced_records["files"][RELATIVE] = original_records["files"][RELATIVE]
    else:
        del reduced_records["files"][RELATIVE]
    need(encoded(reduced_records) == encoded(original_records),
         "every other complete original source-derivation field retained")
    result = {
        RELATIVE: derived,
        PREFIX + "derivations.json": new_records,
        PREFIX + "run-config.json": encoded(config),
    }
    proof = dict(schema="heptatorch.original35.f64-session-source-plan.v1",
        status="PASS_ONE_COMPLETE_SESSION_CONSTRUCTOR_INVERSE_ONLY",
        original_observer_sha256=ORIGINAL, previous_observer_sha256=sha(prior),
        actual_observer_sha256=sha(derived), inverse=inverse,
        previous_config_sha256=sha(config_raw), actual_config_sha256=sha(result[PREFIX + "run-config.json"]),
        previous_derivations_sha256=sha(records_raw), actual_derivations_sha256=sha(new_records),
        previous_derived_files=len(original_records["files"]), actual_derived_files=len(records["files"]),
        registered_original_files=206, original_groups=35, original_cases=16365,
        mandatory_f64_cases=1124, mandatory_f64_sessions=1175,
        source_sha256=SOURCE, native_sha256=IMAGE, actual_capture_root=str(capture_root),
        added_complete_helpers={EXTRA + k: v for k, v in HELPERS.items()},
        original_session_arguments_retained=True, original_finish_and_Owner_methods_unchanged=True,
        original_F64_or_coordinator_methods_modified=False,
        new_complete_source33_required=True, new_complete_family_trace_required=True,
        previous_source_gate_transferred=False, native_executed=False, Torch_executed=False,
        original35_qualified=False, F64_qualified=False)
    return result, proof


def census(root):
    records = {}
    for path in sorted(root.rglob("*")):
        before = path.lstat()
        need(not path.is_symlink() and path.resolve(strict=True) == path,
             "all candidate paths are canonical without symlinks")
        if path.is_dir():
            continue
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "all candidate files remain independent ordinary originals")
        digest = hashlib.sha256()
        count = 0
        with path.open("rb") as stream:
            while block := stream.read(1 << 20):
                digest.update(block)
                count += len(block)
        after = path.lstat()
        need(all(getattr(before, k) == getattr(after, k) for k in
             ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns"))
             and count == before.st_size, "complete candidate file stable during census")
        records[path.relative_to(root).as_posix()] = dict(bytes=count,
            sha256=digest.hexdigest(), mode=stat.S_IMODE(before.st_mode))
    return records


def prepare(candidate, capture_root, output, *, expected_config_sha256):
    need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "original predicates under isolated CPython3.12 -I -S -B")
    candidate = Path(candidate).absolute()
    capture_root, output = Path(capture_root).absolute(), Path(output).absolute()
    need(candidate.resolve(strict=True) == candidate and candidate.is_dir(), "canonical new working candidate")
    need(capture_root.resolve() == capture_root and not capture_root.exists()
         and not capture_root.is_relative_to(candidate) and not candidate.is_relative_to(capture_root),
         "new explicit observations outside all immutable candidate inputs")
    need(output.resolve() == output and not output.exists()
         and not output.is_relative_to(candidate) and not candidate.is_relative_to(output)
         and not output.is_relative_to(capture_root) and not capture_root.is_relative_to(output),
         "new separate whole-source preparation evidence")
    output.mkdir(parents=True)
    before = census(candidate)
    source_inputs = {}
    for path in source_paths():
        raw, row = physical(path, HELPERS.get(path.name))
        source_inputs[path.name] = row
        save(output / "producer" / path.name, raw, row["mode"])
    config_raw, config_row = physical(candidate / PREFIX / "run-config.json", expected_config_sha256)
    config = strict_json(config_raw)
    records_raw, _ = physical(candidate / PREFIX / "derivations.json", config["derivations_sha256"])
    profile_raw, _ = physical(candidate / PREFIX / "actual-profile.json", config["actual_profile_sha256"])
    inventory_raw, _ = physical(candidate / PREFIX / "original-inputs.json", INVENTORY)
    prior, prior_row = physical(candidate / RELATIVE)
    need(len(strict_json(inventory_raw)["original_files"]) == 205
         and all((candidate / rel).is_file() for rel in strict_json(inventory_raw)["original_files"]),
         "all205 original observer subjects are physically present before the additional observer")
    rewrite_path = candidate / "tools/current_runtime/canonical972_admission/metadata/rewrite.py"
    rewrite_raw, rewrite_row = physical(rewrite_path, REWRITE)
    rewrite = load(rewrite_path, rewrite_raw, "F64_identity_original_whole_file_rewrite")
    save(output / "producer/original-rewrite.py", rewrite_raw, rewrite_row["mode"])
    selected = {RELATIVE: prior, PREFIX + "run-config.json": config_raw,
                PREFIX + "derivations.json": records_raw, PREFIX + "actual-profile.json": profile_raw,
                PREFIX + "original-inputs.json": inventory_raw}
    for rel, raw in selected.items():
        save(output / "before" / rel, raw, before[rel]["mode"])
    save(output / "candidate-before.json", encoded(before))
    status = dict(status="FAIL_F64_SESSION_SOURCE_PREPARATION", native_executed=False,
                  Torch_executed=False, source33_executed=False, historical_qualification_transferred=False)
    try:
        added = []
        for name, digest in HELPERS.items():
            source, source_row = physical(HERE / name, digest)
            target = candidate / EXTRA / name
            if target.exists():
                need(physical(target, digest)[0] == source, "entire existing unchanged observation helper")
            else:
                save(target, source, source_row["mode"])
                added.append(EXTRA + name)
        changed, proof = plan(prior, config_raw, records_raw, profile_raw, inventory_raw,
            candidate=candidate, capture_root=capture_root, rewrite=rewrite)
        for relative, raw in changed.items():
            target = candidate / relative
            need(physical(target, before[relative]["sha256"])[0] == selected[relative],
                 "complete selected predecessor remains unchanged until explicit replacement")
            target.unlink()
            save(target, raw, before[relative]["mode"])
            save(output / "after" / relative, raw, before[relative]["mode"])
        after = census(candidate)
        need(set(after) == set(before) | set(added), "no original file removed or undeclared file added")
        expected = dict(before)
        for relative, raw in changed.items():
            expected[relative] = dict(bytes=len(raw), sha256=sha(raw), mode=before[relative]["mode"])
        for relative in added:
            raw, row = physical(candidate / relative)
            expected[relative] = dict(bytes=len(raw), sha256=sha(raw), mode=row["mode"])
        need(after == expected, "every candidate byte and mode unchanged outside the three recorded subjects")
        save(output / "candidate-after.json", encoded(after))
        save(output / "source-plan.json", encoded(proof))
        for name, row in source_inputs.items():
            physical(Path(row["path"]), row["sha256"])
        status.update(status="PREPARED_COMPLETE_F64_SESSION_IDENTITY_SOURCE_ONLY",
            source_plan=proof, candidate=str(candidate), source_inputs=source_inputs,
            capture_root=str(capture_root), changed_paths=sorted(changed), added_paths=sorted(added),
            files_before=len(before), files_after=len(after), every_original_byte_and_mode_rechecked=True,
            original_source33_reexecution_required=True, F64_execution_still_pending=True)
        return status
    except BaseException:
        status["error"] = traceback.format_exc()
        raise
    finally:
        save(output / "report.json", encoded(status))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--capture-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-config-sha256", required=True)
    args = parser.parse_args()
    result = prepare(args.candidate, args.capture_root, args.output,
                     expected_config_sha256=args.expected_config_sha256)
    print(json.dumps({key: result[key] for key in
          ("status", "changed_paths", "added_paths", "files_before", "files_after")}, sort_keys=True))


if __name__ == "__main__":
    main()
