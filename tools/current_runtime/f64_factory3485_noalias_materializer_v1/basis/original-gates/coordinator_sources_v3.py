#!/usr/bin/env python3
"""Derive only the spatial census call and per-suite oracle serialization."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
CENSUS_SHA256 = "3e44d3119ceb49ffa6447cd34264849ae7ed7e6007f633aff46afa93cf53c3f4"
QUALIFIER = "tests/qualify_current_runtime.py"
CENSUS_RELATIVE = "tools/current_runtime/successor_admission/spatial_census.py"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("portable original35 coordination: " + message)


def apply(derived, records, extra_files, rewrite, inputs, profile):
    helper = inputs.bind(HERE / "spatial_census.py", CENSUS_SHA256)
    before = derived[QUALIFIER]
    need(profile["derived_qualification_sha256"] == sha(derived["tools/current_runtime/qualification.py"]),
         "separate physical native-reader and original35 coordinator identities")
    need(records["files"][QUALIFIER]["derived_sha256"] == sha(before),
         "entire previously admitted coordinator before the additional inverse")
    census_before = '                    expected = dict(FORWARD_PROOFS[name], reference_sha256=sha(reference_raw))\n'
    census_after = census_before + (
        '                    if name == "spatial_forward":\n'
        '                        import types as _spatial_types\n'
        '                        census_path = ROOT / "tools/current_runtime/successor_admission/spatial_census.py"\n'
        '                        census_raw = inputs.bind(census_path, "' + CENSUS_SHA256 + '")\n'
        '                        census = _spatial_types.ModuleType("actual_spatial_complete_protocol_census")\n'
        '                        census.__file__ = str(census_path)\n'
        '                        exec(compile(census_raw, str(census_path), "exec", dont_inherit=True, optimize=0), census.__dict__)\n'
        '                        exact_counters, row["spatial_protocol_census"] = census.admit(\n'
        '                            report, json.loads(reference_raw), counts, ROOT, directory, inputs.bind)\n'
        '                        expected.update(exact_counters)\n')
    rows = [
        dict(label="explicit shared oracle lock argument", count=1,
             before='    args = parser.parse_args(argv)\n',
             after='    parser.add_argument("--oracle-lock", type=Path, required=True)\n    args = parser.parse_args(argv)\n'),
        dict(label="hold the shared lock before each original reference and native producer", count=1,
             before='            try:\n                directory = output / name\n',
             after='            suite_lock = args.oracle_lock.open("a+b")\n            try:\n                import fcntl\n                oracle_wait_started = time.monotonic()\n                fcntl.flock(suite_lock.fileno(), fcntl.LOCK_EX)\n                row["oracle_lock_wait_seconds"] = time.monotonic() - oracle_wait_started\n                directory = output / name\n'),
        dict(label="release the numerical lock before the independent outer physical replay", count=1,
             before='                receipt = execute(command, execution, SUITE_TIMEOUT_SECONDS[name])\n',
             after='                receipt = execute(command, execution, SUITE_TIMEOUT_SECONDS[name])\n                suite_lock.close()\n'),
        dict(label="release the scoped lock on every failure path", count=1,
             before='                failures.append(name + ": " + str(error))\n            save()\n',
             after='                failures.append(name + ": " + str(error))\n            finally:\n                suite_lock.close()\n            save()\n'),
        dict(label="complete raw replay precedes independent per-session spatial census", count=1,
             before=census_before, after=census_after),
    ]
    after, proof = rewrite.derive(before, rows, ["main"])
    need(proof["whole_file_inverse_exact"] is True and proof["changed_definitions"] == ["main"],
         "only explicit coordinator scheduling and complete census call change")
    changed = dict(derived)
    changed[QUALIFIER] = after
    record = records["files"][QUALIFIER]
    record["stages"].append(proof)
    record["derived_sha256"] = sha(after)
    extra = dict(extra_files)
    need(CENSUS_RELATIVE not in extra and CENSUS_RELATIVE not in derived,
         "new declared helper cannot replace any original source")
    extra[CENSUS_RELATIVE] = helper
    return changed, records, extra, dict(
        schema="heptatorch.successor.original35-scoped-producer-and-spatial-census.v1",
        original_coordinator_sha256=sha(before), derived_coordinator_sha256=sha(after),
        native_build_reader_sha256=sha(derived["tools/current_runtime/qualification.py"]),
        native_build_reader_profile_identity_unchanged=True,
        complete_source_inverse=proof, census_helper_sha256=CENSUS_SHA256,
        original_groups=35, original_cases=16365, spatial_numerical_sessions=344,
        spatial_resource_sessions=3, actual_resource_attempts_fixed=False,
        original_timeouts_and_numerical_predicates_modified=False,
        full_original_physical_replay_required=True,
        native_or_Torch_execution_performed=False, numerical_qualification_transferred=False)
