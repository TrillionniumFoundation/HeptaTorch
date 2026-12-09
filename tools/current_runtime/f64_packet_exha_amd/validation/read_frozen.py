#!/usr/bin/env python3
"""Read frozen EXHA implementation evidence as data; never import its sources.

This gate verifies snapshot custody only. It does not run or qualify strict55,
Torch, native code, compilers, hardware probes, or a historical reader. Current
working sources may differ from valid historical snapshots. Optional externally
recorded manifest/preflight SHA256 values anchor the complete evidence records.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

ROOT = Path(__file__).resolve().parents[4]
COMPONENT = Path("tools/current_runtime/f64_packet_exha_amd")
CORE_ROLES = frozenset(("project.py", "source-contract.json", "builder.py",
                        "run.py", "readback.py", "ci.py"))
PROFILE_ROLES = frozenset(("profile_guard.py", "measured-profile-contract.json",
                           "profile_admission.py"))
CUSTODY_ROLE = "reference_custody_helper"
ROLE_SETS = (CORE_ROLES | {CUSTODY_ROLE},
             CORE_ROLES | PROFILE_ROLES | {CUSTODY_ROLE})
ORIGINAL_READER = "e9e57e88fccf63130cd11e925610230cf23c82c4ebca7ad43f59b48d74816025"
PHASE_PATHS = ("oracle-lock.waiting.json", "oracle-lock.acquired.json",
               "oracle-lock.released.json", "reference-process.intent.json",
               "reference-process.json", "execution", "execution/report.json",
               "readback.json", "ci.json")


def need(value, message):
    if not value:
        raise ValueError("frozen EXHA source evidence: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def absolute_label(value):
    need(isinstance(value, str) and value.startswith("/")
         and str(Path(value)) == value and os.path.normpath(value) == value,
         "normalized absolute path label")
    return Path(value)


def directory_path(path):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and stat.S_ISDIR(path.lstat().st_mode),
         "physical directory without symlink components: " + str(path))
    return path


def stamp(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink,
            info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def read_regular(path):
    path = absolute_label(str(Path(path)))
    need(path.resolve(strict=True) == path, "no symlink components: " + str(path))
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "one regular non-linked evidence file: " + str(path))
    descriptor = os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW)
    with os.fdopen(descriptor, "rb") as stream:
        need(stamp(os.fstat(stream.fileno())) == stamp(before),
             "same evidence entity opened: " + str(path))
        raw = stream.read()
        after = os.fstat(stream.fileno())
    need(stamp(before) == stamp(after) == stamp(path.lstat())
         and len(raw) == after.st_size, "complete stable file read: " + str(path))
    return raw, dict(bytes=len(raw), sha256=sha(raw),
                     mode=stat.S_IMODE(after.st_mode)), stamp(after)


class Inputs:
    def __init__(self):
        self.records = {}
        self.versions = {}

    def bind(self, path, expected=None):
        path = str(Path(path))
        raw, identity, version = read_regular(path)
        need(expected is None or identity["sha256"] == expected,
             "externally bound SHA256: " + path)
        if path in self.records:
            need(self.records[path] == identity and self.versions[path] == version,
                 "same input throughout readback: " + path)
        self.records[path], self.versions[path] = identity, version
        return raw

    def recheck(self):
        for path, expected in self.records.items():
            _, identity, version = read_regular(path)
            need(identity == expected and version == self.versions[path],
                 "input retained through complete readback: " + path)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON object key: " + key)
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError("frozen EXHA source evidence: non-finite JSON constant " + value)


def json_data(raw):
    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=reject_constant)


def identity_record(value):
    need(isinstance(value, dict) and set(value) == {"bytes", "mode", "sha256"}
         and type(value["bytes"]) is int and value["bytes"] > 0
         and type(value["mode"]) is int and 0 <= value["mode"] <= 0o777
         and isinstance(value["sha256"], str)
         and re.fullmatch("[0-9a-f]{64}", value["sha256"]) is not None,
         "complete typed bytes/SHA256/mode identity")
    return value


def implementation_record(value, roles):
    need(isinstance(value, dict) and set(value) == roles,
         "complete exact implementation role set")
    return {role: identity_record(value[role]) for role in sorted(roles)}


def phase_inventory(directory):
    result = {}
    for relative in PHASE_PATHS:
        path = directory / relative
        try:
            info = path.lstat()
        except FileNotFoundError:
            result[relative] = False
            continue
        need(not stat.S_ISLNK(info.st_mode) and path.resolve(strict=True) == path,
             "phase evidence without symlink components: " + relative)
        need(stat.S_ISDIR(info.st_mode) if relative == "execution"
             else stat.S_ISREG(info.st_mode), "correct phase evidence type: " + relative)
        result[relative] = True
    return result


def qualify(directory, repository=ROOT, expected_manifest_sha256=None,
            expected_preflight_sha256=None):
    """Return only snapshot-integrity findings; never evaluate a numerical result."""
    directory, repository = directory_path(directory), directory_path(repository)
    implementation_dir = directory_path(directory / "implementation")
    phase = phase_inventory(directory)
    inputs = Inputs()
    inputs.bind(Path(__file__).resolve())
    reader_path = repository / "tools/current_f64_consumer/qualify.py"
    inputs.bind(reader_path, ORIGINAL_READER)
    manifest_path = directory / "implementation-manifest.json"
    preflight_path = directory / "preflight.json"
    manifest = json_data(inputs.bind(manifest_path, expected_manifest_sha256))
    preflight = json_data(inputs.bind(preflight_path, expected_preflight_sha256))
    need(isinstance(manifest, dict) and set(manifest) == {"schema", "status", "files"}
         and manifest["schema"] == "heptatorch.f64-packet-exha-implementation-freeze.v1"
         and manifest["status"] == "FROZEN_NATIVE_REFERENCE_NOT_RUN"
         and isinstance(manifest["files"], dict), "complete freeze manifest schema")
    files = manifest["files"]
    roles = frozenset(files)
    need(roles in ROLE_SETS, "complete exact seven- or ten-role freeze manifest")
    snapshot_names = {role + ".snapshot" for role in roles}
    need(set(os.listdir(implementation_dir)) == snapshot_names,
         "complete physical snapshot inventory")
    originals, snapshots = {}, {}
    for role in sorted(roles):
        row = files[role]
        source = (repository / "tests/pinned_reference_custody.py"
                  if role == CUSTODY_ROLE else repository / COMPONENT / role)
        relative = "implementation/" + role + ".snapshot"
        need(isinstance(row, dict)
             and set(row) == {"source", "original", "snapshot", "snapshot_identity"}
             and row["source"] == str(source) and row["snapshot"] == relative,
             "exact source and snapshot role mapping: " + role)
        original = identity_record(row["original"])
        frozen = identity_record(row["snapshot_identity"])
        need(frozen == dict(bytes=original["bytes"], sha256=original["sha256"], mode=0o444),
             "whole original bytes frozen with mode 0444: " + role)
        path = directory / relative
        inputs.bind(path, frozen["sha256"])
        need(inputs.records[str(path)] == frozen, "complete physical snapshot identity: " + role)
        originals[role], snapshots[role] = original, frozen

    preflight_keys = {"schema", "status", "consumer_build", "consumer_build_sha256",
                      "native_sha256", "linked_objects", "original_strict_cases",
                      "original_bad_packet_cases", "mathematical_RNE_status_not_waived",
                      "oracle", "oracle_realpath", "oracle_identity", "implementation",
                      "numeric_timeout_after_lock_seconds", "full_pytorch_rewrite_complete"}
    need(isinstance(preflight, dict) and set(preflight) == preflight_keys
         and preflight["schema"] == "heptatorch.f64-packet-exha-strict55-preflight.v1"
         and preflight["status"] == "PASS_NATIVE_BUILD_AND_SOURCE_ONLY"
         and preflight["original_strict_cases"] == 55
         and preflight["original_bad_packet_cases"] == 16
         and preflight["linked_objects"] == 22
         and preflight["numeric_timeout_after_lock_seconds"] == 900
         and preflight["mathematical_RNE_status_not_waived"] is True
         and preflight["full_pytorch_rewrite_complete"] is False,
         "complete source-only preflight schema and bounded scope")
    need(implementation_record(preflight["implementation"], roles) == originals,
         "every preflight implementation field matches the freeze manifest")
    identity_record(preflight["oracle_identity"])
    for key in ("consumer_build", "oracle", "oracle_realpath"):
        absolute_label(preflight[key])
    for key in ("consumer_build_sha256", "native_sha256"):
        need(isinstance(preflight[key], str)
             and re.fullmatch("[0-9a-f]{64}", preflight[key]) is not None,
             "recorded preflight digest: " + key)

    intent = None
    if phase["reference-process.intent.json"]:
        intent = json_data(inputs.bind(directory / "reference-process.intent.json"))
        need(isinstance(intent, dict) and set(intent) == {
             "argv", "cwd", "environment", "interpreter", "interpreter_realpath",
             "implementation", "supervisor_pid", "timeout_seconds", "started"},
             "complete reference process intent")
        need(implementation_record(intent["implementation"], roles) == originals,
             "every reference intent implementation field matches the freeze manifest")
        argv = intent["argv"]
        need(isinstance(argv, list) and len(argv) == 7
             and argv[:6] == [preflight["oracle"], "-B",
                 str(repository / COMPONENT / "run.py"), "--consumer-build",
                 preflight["consumer_build"], "--output"]
             and absolute_label(argv[6]).name == "execution"
             and intent["cwd"] == str(repository)
             and intent["timeout_seconds"] == 900 and intent["started"] is False
             and type(intent["supervisor_pid"]) is int and intent["supervisor_pid"] > 0
             and identity_record(intent["interpreter"]) == preflight["oracle_identity"]
             and intent["interpreter_realpath"] == preflight["oracle_realpath"],
             "reference intent corresponds to the recorded preflight")
        expected_environment = dict(PATH="/bin:/usr/bin", LANG="C.UTF-8", LC_ALL="C.UTF-8",
            ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
            OPENBLAS_NUM_THREADS="1",
            TORCHINDUCTOR_CACHE_DIR=str(Path(argv[6]) / "reference-custody/torchinductor-cache"))
        need(intent["environment"] == expected_environment,
             "complete recorded strict reference environment")
    if phase["reference-process.json"]:
        need(intent is not None, "reference receipt requires its original intent")
        process = json_data(inputs.bind(directory / "reference-process.json"))
        need(implementation_record(process["implementation"], roles) == originals
             and all(process.get(key) == value for key, value in intent.items() if key != "started")
             and process["started"] is True,
             "receipt retains every frozen implementation and intent field")

    waiting = None
    if phase["oracle-lock.waiting.json"]:
        waiting = json_data(inputs.bind(directory / "oracle-lock.waiting.json"))
        need(isinstance(waiting, dict) and set(waiting) == {
             "path", "supervisor_pid", "status", "numeric_timeout_not_started",
             "numeric_timeout_seconds"} and waiting["status"] == "WAITING"
             and waiting["numeric_timeout_not_started"] is True
             and waiting["numeric_timeout_seconds"] == 900
             and type(waiting["supervisor_pid"]) is int and waiting["supervisor_pid"] > 0,
             "original waiting receipt without a numeric timeout")
        absolute_label(waiting["path"])
        if intent is not None:
            need(intent["supervisor_pid"] == waiting["supervisor_pid"],
                 "same supervisor in waiting receipt and reference intent")

    inputs.recheck()
    need(set(os.listdir(implementation_dir)) == snapshot_names
         and phase_inventory(directory) == phase,
         "snapshot inventory and observed execution phase retained throughout readback")
    pending = waiting is not None and not any(
        phase[name] for name in PHASE_PATHS if name != "oracle-lock.waiting.json")
    return dict(schema="heptatorch.f64-packet-exha-freeze-physical-readback.v1",
        status="PASS_FROZEN_SOURCE_INTEGRITY_ONLY",
        directory=str(directory), repository=str(repository),
        component_roles=len(roles) - 1, total_roles=len(roles),
        role_names=sorted(roles), snapshots_verified=snapshots,
        manifest_identity=inputs.records[str(manifest_path)],
        preflight_identity=inputs.records[str(preflight_path)],
        external_manifest_sha256=expected_manifest_sha256,
        external_preflight_sha256=expected_preflight_sha256,
        original_reader_contract=dict(path=str(reader_path), **inputs.records[str(reader_path)]),
        complete_manifest_preflight_implementation_equal=True,
        reference_intent_present=intent is not None,
        reference_intent_implementation_verified=intent is not None,
        reference_receipt_present=phase["reference-process.json"],
        original_live_sources_compared=False,
        historical_snapshot_changes_to_live_sources_permitted=True,
        observed_execution_phase=phase,
        numeric_execution_occurred=False if pending else None,
        numeric_status=("NOT_STARTED_IN_CAPTURED_SUPERVISOR_STATE" if pending
                        else "NOT_QUALIFIED_BY_FREEZE_READER"),
        numeric_claim_basis=("Waiting receipt exists and no acquired lock, reference intent, "
            "reference receipt, execution directory, or numerical report exists in either "
            "phase observation." if pending else "This reader does not evaluate numerical evidence."),
        numeric_qualification=False, strict55_pass_claimed=False,
        all_reader_inputs_unchanged=True, checked_inputs=inputs.records,
        frozen_or_historical_source_executed=False, Torch_imported=False,
        native_or_compiler_executed=False, hardware_probe_executed=False,
        oracle_lock_acquired_or_changed=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=ROOT)
    parser.add_argument("--expected-manifest-sha256")
    parser.add_argument("--expected-preflight-sha256")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = qualify(args.directory.absolute(), args.repository.absolute(),
                     args.expected_manifest_sha256, args.expected_preflight_sha256)
    raw = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    if args.output is None:
        sys.stdout.buffer.write(raw)
    else:
        destination = args.output.absolute()
        need(not destination.is_relative_to(args.directory.absolute()),
             "write the new report outside the original evidence directory")
        directory_path(destination.parent)
        with destination.open("xb") as stream:
            stream.write(raw)
        print(json.dumps(dict(status=result["status"], total_roles=result["total_roles"],
            numeric_status=result["numeric_status"], output=str(destination),
            bytes=len(raw), sha256=sha(raw)), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
