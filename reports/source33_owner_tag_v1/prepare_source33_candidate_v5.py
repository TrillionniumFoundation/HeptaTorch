#!/usr/bin/env python3
"""Assemble and execute every original33 source gate on exact image16-2831.

This is source preparation. It never runs the original seven numerical workers,
does not relax their disk or timeout requirements, and never grants original35
qualification. Family trace and every actual Owner/numerical join stay pending.
"""
import argparse
import ast
import difflib
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
MANIFEST = "908161c77d1605032d6017b56a21605b42d18739d18e9cfd1f7ec671df588b28"
PREPARER = "182157257e16d06fa824f07bcb3586359396c19db3823fe1f851328c64c05b7e"
SUPERVISOR = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
OLD_CONSTRUCTOR = "d2f72c446126a478326db99e1e73ac4694a826641a334868a72be96531ccc60f"
PREFLIGHT = "2656ebee5562add68ed7c981d6eb83b33074192d149126f92418a913e792edb9"
ADDONS = {
    "tools/current_runtime/successor_admission/constructor.py":
        (10662, "18777e2d82193f13cedc51a21284f41836611ab0f92df6154857f0658645c620"),
    "tools/current_runtime/successor_admission/constructor_domain.py":
        (24681, "0111dcc06e5f4dbee7a2d38c6970b575707927d49011121c6883eca8c18aca6c"),
    "tools/current_runtime/successor_admission/constructor-domain-pins.json":
        (5178, "7384461d4812308a4301cceecb675d0a37fc39b22d534f0126a2f678cbbf02fc"),
    "tests/current_runtime_metadata10/source.json":
        (3217, "e1019b0629106cbd7b439967536f0a7b5768ed921ce3503d722371793a92eb18"),
    "tools/current_runtime/successor_image16_v1/public192_context.py":
        (14785, "8a462495c0b1a4345c621cfb2a04ffae39b61c9b2f64d660c64dd5ef1aa2b088"),
    "tests/current_runtime_original35/constructor_transition.py":
        (4656, "08ce9c057886ff43329e227a08c948d202661f38379ead700713c0e86e7733e3"),
    "tests/tensor_to_frozen35_accounting/profile.json":
        (61097, "1e5e8db18a2e9a7bc4b98ac1063a427eb0e60613781962371dacafc76414529f"),
    "tests/tensor_to_frozen35_accounting/owner_accounting_to.py":
        (12860, "a496aae3ca0b9f02b7f0e8c26c7177c3ce5b5a8c4198354c22059434b1491914"),
    "tests/tensor_to_frozen35_accounting/run_frozen35_accounted.py":
        (11356, "45b635448e7c4d2db48cbc3a9b31e722eaf3ec93be7e252ef0c51c740d04d949"),
    "tests/tensor_to_frozen35_accounting/check_frozen35_accounted.py":
        (7930, "a86cde9c035e622932560441ad4d496452bef6afd648c836f297240e0b0136bf"),
    "tests/tensor_to_frozen35_accounting/check_owner_snapshots_672.py":
        (14054, "b276b3239d254c52b7877919fe1401e95121014975fdce64f5adc40a264a523e"),
    "tests/tensor_to_frozen35_accounting/legacy_owner_rules.py":
        (30836, "281f1ea437046a9cd884de2c8da34f38649a3b6482ade23123ac4aa992faed64"),
    "tests/tensor_to_frozen35_accounting/owner672_general.py":
        (45909, "6d230e2df25e04e32f76fb10fd0936ec9d220b60acda37c40b52a45633372312"),
    "tests/tensor_to_frozen35_accounting/owner672_fixed35.py":
        (45927, "e58adb23bb65cdc81ec36e3e2fcbd178c0d5198f3b10c5d274afa94da7761a6f"),
    "tests/tensor_to_frozen35_accounting/storage-tombstone-correction.json":
        (1202, "59ece06f7fef4736dd835f78bd6159c055a30f4d91f5ebd579bf109aae3c3577"),
    "tests/tensor_to_frozen35_accounting/structural-profile-adaptation.json":
        (378, "2eff42a0e46122210046fdaa7a8496d671be6acb03392cad044afe0d67c7e8b0"),
    "tools/current_runtime/half_addsub_fe_owner_contract.json":
        (13253, "1539f3026a33fd692f691891ac9a63fc2b4f74c87311332b6657daf5ee9d7e54"),
    "tools/current_runtime/half_addsub_fe_tombstone_contract.json":
        (23576, "5175934e9ffd6cf02c165d4dd9efb86f857a3d99afc371e805888dcd169a8262"),
    "tools/current_runtime/half_addsub_fe_observer_delta.json":
        (13218, "275adaec09dadc1d436eb7cc851239844790c2566452a38a6907eea15fd116b3"),
    "tools/current_runtime/half_addsub_mul_observer_delta.json":
        (10167, "a4f733cc38618af7f7d8ab050735c4012fafc8e37835f0c6e58afd3bd4d67eaf"),
    "tools/current_runtime/half_div_observer_delta.json":
        (10589, "b69283a364db1c1ffc3a8f9772736dad468ddb1916c86ce8304b7121ef36c41f"),
    "tools/current_runtime/public_f64_arithmetic_observer_delta.json":
        (725, "dc6480d2c185415f921d9a4d3cd58c5adb4de2b024202de839a23b88cdc2426f"),
    "tools/current_runtime/same_f64_arithmetic_observer_delta.json":
        (3075, "f4eb2011b3aaf98877cf8994b7dd011b9d8c7146bb8bc1e281210aafc509cebb"),
    "tools/current_runtime/typed_relu_admission_observer_delta.json":
        (7221, "866bd11ce2ed420e968a88521877e256b70f3b2d56045fc542b5075226ce5c51"),
    "tools/current_runtime/typed_relu_observer_delta.json":
        (15219, "e0f5dc30b0489e917427779eb095ad3a5178631440c251c79100c09259e97c9f"),
    "tools/current_runtime/successor_image16_v1/parameter_dispatch_compat.py":
        (9725, "e85cad9421cf8f663bc29e8816771a063846f1d0f5147aa646d7e16c69418137"),
    "tools/current_runtime/successor_image16_v1/observer_domains.py":
        (13182, "8079bd592742f0165c116145f5b9ec20a2473fb509017dd5fe451cd21e6ce29f"),
    'tools/current_runtime/index_signbit_admission_delta.json':
        (26803, '58a6cb8cbc80a045350110c4af311c736da369837dbd63876dac87c4145bb5fb'),
    'tools/current_runtime/source/manifest.json':
        (4429, 'a5cf09f191db4887b4452001e0b72e75fffb2147f2476544cc3be49d8ffa2c85'),
    'tools/current_runtime/successor_image16_v1/owner_tag_domain.py':
        (11952, 'd5886c67acdbc2451a2c4b1534749a353f32795b64a25d135a1d85aba5dd3b2c'),
    'tools/current_runtime/successor_image16_v1/owner_tag_sources.py':
        (3824, '01a053869357d19c8ee8f1a445ffb14178d2ee4025d8cc5db35354039b2db442'),
    "compatibility/pytorch-official-wheel-members.json":
        (2227036, "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"),
}
OLD_OBSERVER_DOMAIN = "2efca91679f73d5a6b68ccac1354a40a1b3594bd12c263f9493888345fa754bd"
WHEEL_SHA256 = "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
WHEEL_BYTES = 209530490
ORIGINAL_STAGES = (
    "actual-build-and-complete-source-inverse",
    "actual-successor-original125-127-parameter-policy",
    "all205-plus-constructor-original-observer-identities",
    "actual-original35-constructor-observer-configure",
    "actual-command-route-asstrided16",
    "actual-command-route-resource7",
    "actual-resource-domain",
    "actual-FE-owner-paths-and-linked-rounding-unit",
    "semantic-terminal-complete-original-donor",
    "typed-unary-ten-explicit-control-source-successors",
    "two-original-F64-sqrt-control-source-successors",
    "coordinator-actual-build",
    "coordinator-cat-source",
    "coordinator-resource7-actual-and-historical-source-paths",
    "coordinator-public192-complete-launch-source-pins",
    "coordinator-public_f64_arithmetic_observer_binding",
    "coordinator-same_f64_arithmetic_observer_binding",
    "coordinator-half_mul_observer_binding",
    "coordinator-typed_relu_observer_binding",
    "coordinator-half_addsub_observer_binding",
    "profile-numeric_predicates",
    "profile-signbit",
    "profile-typed_index_select",
    "profile-indexed_f32",
    "profile-forward_nograd",
    "profile-join_forward",
    "profile-f64_view",
    "arithmetic-source-public_f64_arithmetic",
    "arithmetic-source-same_f64_arithmetic",
    "metadata10-source",
    "public192-complete-reader-source",
    "generator-current-source",
    "all-bound-inputs-unchanged",
)
PHYSICAL = ("st_dev", "st_ino", "st_nlink", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise ValueError("original33 image16 source preparation: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def write(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(mode)
    need(path.read_bytes() == raw and stat.S_IMODE(path.stat().st_mode) == mode,
         "complete newly written bytes and actual mode")


def save(path, value):
    write(path, encoded(value))


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical input path")
        before = path.stat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "independent ordinary source")
        raw = path.read_bytes()
        after = path.stat()
        need(all(getattr(before, name) == getattr(after, name) for name in PHYSICAL),
             "entire stable input read")
        row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode),
                   physical={name: getattr(after, name) for name in PHYSICAL})
        need(expected is None or row["sha256"] == expected, "complete fixed input: " + str(path))
        need(str(path) not in self.records or self.records[str(path)] == row,
             "every previously bound physical input unchanged")
        self.records[str(path)] = row
        return raw

    def recheck(self):
        for path, expected in list(self.records.items()):
            self.bind(Path(path), expected["sha256"])


def load(path, inputs, name, expected=None):
    raw = inputs.bind(path, expected)
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def supervised(supervisor, inputs, root, name, argv, cwd, timeout):
    directory = root / "processes" / name
    directory.mkdir(parents=True, exist_ok=False)
    save(directory / "request.json", dict(argv=argv, cwd=str(cwd), timeout_seconds=timeout))
    receipt = supervisor.execute(argv, directory, timeout, cwd=cwd)
    saved = json.loads(inputs.bind(directory / "runner.json"))
    need(encoded(saved) == encoded(receipt), "entire original supervisor receipt")
    for stream in ("stdout", "stderr"):
        raw = inputs.bind(directory / ("runner." + stream))
        need(len(raw) == receipt[stream + "_bytes"]
             and sha(raw) == receipt[stream + "_sha256"], "whole process stream")
    need(receipt["started"] is True and type(receipt["exit_code"]) is int
         and receipt["stdout_EOF"] is True
         and receipt["stderr_EOF"] is True and not receipt.get("timed_out")
         and not receipt.get("forced_cleanup") and not receipt.get("execution_error")
         and not receipt.get("cleanup_errors") and not receipt.get("error")
         and not receipt.get("running_descendants_after_cleanup"),
         "complete original supervision without timeout or cleanup")
    return receipt


def restore_stage(actual, proof):
    need(sha(actual) == proof["derived_sha256"] and proof["whole_file_inverse_exact"] is True,
         "complete source derivation output identity")
    result = actual
    for edit in reversed(proof["replacements"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(type(edit["count"]) is int and edit["count"] == 1 and result.count(after) == 1,
             "one whole recorded inverse anchor")
        result = result.replace(after, before, 1)
    need(sha(result) == proof["original_sha256"], "entire original source inverse identity")
    return result


def constructor_inverse(old, new, rewrite):
    need(sha(old) == OLD_CONSTRUCTOR
         and sha(new) == ADDONS["tools/current_runtime/successor_admission/constructor.py"][1],
         "the two complete published constructor modules")
    old_lines, new_lines = old.decode().splitlines(keepends=True), new.decode().splitlines(keepends=True)
    rows = []
    for tag, a, b, c, d in difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        before, after = "".join(old_lines[a:b]), "".join(new_lines[c:d])
        need(before and after, "every published constructor edit has a complete nonempty inverse")
        rows.append(dict(label="published actual27 constructor relation " + str(len(rows) + 1),
                         before=before, after=after, count=1))
    actual, proof = rewrite.derive(old, rows, ["checked_transition"])
    need(actual == new and restore_stage(new, proof) == old, "entire9279-to10662 constructor inverse")
    return proof


def clone_complete(source, target, inputs):
    need(not target.exists(), "fresh candidate copy")
    target.mkdir()
    rows = {}
    for path in sorted(source.rglob("*")):
        need(not path.is_symlink(), "no candidate source symlink")
        relative = path.relative_to(source)
        if path.is_dir():
            (target / relative).mkdir(exist_ok=True)
            continue
        raw = inputs.bind(path)
        mode = stat.S_IMODE(path.stat().st_mode)
        write(target / relative, raw, mode)
        rows[relative.as_posix()] = dict(bytes=len(raw), sha256=sha(raw), mode=mode)
    need({p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()} == set(rows),
         "whole copied source population")
    return rows


def write_full_gzip(path, value, inputs):
    raw = encoded(value)
    compressed = gzip.compress(raw, compresslevel=6, mtime=0)
    write(path, compressed)
    need(gzip.decompress(inputs.bind(path, sha(compressed))) == raw,
         "entire proof JSON and gzip CRC/EOF readback")
    return dict(path=str(path), bytes=len(compressed), sha256=sha(compressed),
                uncompressed_bytes=len(raw), uncompressed_sha256=sha(raw))


def check_original_result(directory, inputs):
    result = json.loads(inputs.bind(directory / "report.json"))
    need([r["name"] for r in result["stages"]] == list(ORIGINAL_STAGES)
         and len(result["stages"]) == 33, "all original33 stage names, count and order")
    need(result["original_case_count"] == 16365 and result["original_group_count"] == 35
         and result["mandatory_f64_cases"] == 1124 and result["mandatory_f64_sessions"] == 1175,
         "complete original35 and required F64 denominators")
    need(result["source_sha256"] == SOURCE and result["native_sha256"] == IMAGE
         and result["numerical_execution_performed"] is False
         and result["native_executable_executed"] is False
         and result["original35_qualified"] is False, "actual exact2831 source-only subject")
    failures = []
    for row in result["stages"]:
        if row["status"] != "PASS_SOURCE_ADMISSION_ONLY":
            failures.append(row["name"])
        if row.get("return_value_serialized") is True:
            raw = inputs.bind(directory / (row["name"] + ".json"), row["result_sha256"])
            need(len(raw) == row["result_bytes"], "whole original stage result")
            json.loads(raw)
    need(failures == result["failures"], "every original failed stage remains failed")
    for path, row in result["inputs"].items():
        raw = inputs.bind(Path(path), row["sha256"])
        actual = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(Path(path).stat().st_mode))
        need(encoded(row) == encoded(actual), "whole original preflight input identity, bytes and mode")
    return result


def completed_source_preparation(base, expected_sha256, expected_argv, seed, inputs):
    """Reconsume one completed source-only producer on the same physical inputs.

    This mode requires the caller's complete report SHA and exact original
    process receipt. Restored archive inodes cannot satisfy this physical join.
    No numerical result, running job, or failed source preparation is accepted.
    """
    base = Path(base).resolve(strict=True)
    process = base.parent / "processes/01-original-source-preparer"
    request = json.loads(inputs.bind(process / "request.json"))
    receipt = json.loads(inputs.bind(process / "runner.json"))
    need(request == dict(argv=expected_argv, cwd=str(seed), timeout_seconds=2100)
         and receipt["argv"] == expected_argv and receipt["timeout_seconds"] == 2100,
         "the exact original source-only producer request and output")
    need(receipt["started"] is True and type(receipt["exit_code"]) is int and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["stderr_bytes"] == 0
         and not any(receipt.get(k) for k in ("timed_out", "forced_cleanup", "execution_error",
             "error", "cleanup_errors", "running_descendants_after_cleanup")),
         "only a completed original source preparation may be reused")
    for stream in ("stdout", "stderr"):
        raw = inputs.bind(process / ("runner." + stream))
        need(len(raw) == receipt[stream + "_bytes"] and sha(raw) == receipt[stream + "_sha256"],
             "every byte of the original source producer stream")
    prepared_raw = inputs.bind(base / "preparation.json", expected_sha256)
    prepared = json.loads(prepared_raw)
    physical_fields = {"st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns"}
    readback = {}
    for spelling, expected in prepared["inputs"].items():
        path = Path(spelling)
        raw = inputs.bind(path, expected["sha256"])
        actual = inputs.records[str(path)]
        need(set(expected) == {"bytes", "sha256", "mode", "physical"}
             and set(expected["physical"]) == physical_fields
             and all(actual[k] == expected[k] for k in ("bytes", "sha256", "mode"))
             and {k:actual["physical"][k] for k in physical_fields} == expected["physical"],
             "all completed preparation inputs retain their exact physical identities")
        readback[spelling] = actual
    proof_rows = {}
    for name in ("complete_original37_source_preflight", "complete_original24_backward_source_preflight"):
        row = prepared[name]
        path = Path(row["path"])
        need(path.parent == base and row["full_source_proof_executed"] is True
             and row["native_execution_performed"] is False
             and row["numerical_qualification_transferred"] is False,
             "complete original37/24 source proof belongs to this physical preparation")
        packed = inputs.bind(path, row["gzip_sha256"])
        raw = gzip.decompress(packed)
        need(len(packed) == row["gzip_bytes"] and len(raw) == row["json_bytes"]
             and sha(raw) == row["json_sha256"] and encoded(json.loads(raw)) == raw,
             "entire37/24 proof JSON, scalar types, gzip CRC and EOF")
        proof_rows[name] = row
    need(prepared["candidate"] == str(base / "candidate"), "the actual prepared candidate path")
    return receipt, prepared, dict(schema="heptatorch.original33.same-physical-source-preparation-reuse.v1",
        original_report=dict(path=str(base / "preparation.json"), bytes=len(prepared_raw), sha256=sha(prepared_raw)),
        complete_original_receipt=receipt, complete_physical_input_readback=readback,
        complete_original37_and24_proof_readback=proof_rows,
        original_producer_reexecuted=False, original_producer_executed_here=False,
        every_same_physical_source_input_unchanged=True, source_output_inverses_still_required=True,
        new_full_original33_execution_still_required=True, original7_qualified=False,
        numerical_qualification_transferred=False)


def run(args):
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.version_info[:2] == (3, 12),
         "assertion-enabled CPython3.12 -I -S -B")
    output = args.output.absolute()
    seed = args.seed_repository.resolve(strict=True)
    addons = args.addons_repository.resolve(strict=True)
    need(output.resolve() == output and not output.exists() and output.parent.is_dir()
         and not output.is_relative_to(seed) and not seed.is_relative_to(output)
         and not output.is_relative_to(addons), "fresh independent source-only output")
    output.mkdir()
    inputs = Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(Path(sys.executable).resolve(strict=True))
    manifest_path = args.seed_manifest.resolve(strict=True)
    manifest_raw = inputs.bind(manifest_path, MANIFEST)
    manifest = json.loads(manifest_raw)
    need(manifest["schema"] == "heptatorch.original7.fixed-seed-files.v1"
         and manifest["native_execution_performed"] is False
         and len(manifest["files"]) == 558 and manifest["bytes"] == 10335306,
         "complete fixed558 seed remains separate from this new source33 extension")
    for relative, row in manifest["files"].items():
        path = Path(relative)
        need(str(path) == relative and not path.is_absolute() and ".." not in path.parts,
             "canonical fixed seed member")
        raw = inputs.bind(seed / path, row["sha256"])
        need(len(raw) == row["bytes"] and stat.S_IMODE((seed / path).stat().st_mode) == row["mode"],
             "all558 entire seed files and modes")
    need({p.relative_to(seed).as_posix() for p in seed.rglob("*") if p.is_file()}
         == set(manifest["files"]), "exact frozen seed population, without additions")
    preparer_path = seed / "tools/current_runtime/successor_image16_v1/prepare_resource7.py"
    inputs.bind(preparer_path, PREPARER)
    supervisor = load(seed / "tests/current_runtime_process.py", inputs,
                      "source33_unchanged_original_supervisor", SUPERVISOR)
    admission_path = args.admission.resolve(strict=True)
    admission = json.loads(inputs.bind(admission_path, args.expected_admission_sha256))
    need(admission["status"] == "PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
         and admission["numerical_qualification_transferred"] is False
         and admission["profile"]["source_sha256"] == SOURCE
         and admission["profile"]["native_sha256"] == IMAGE,
         "complete actual cold prerequisite, without numerical transfer")
    report = dict(schema="heptatorch.image16.original33-source-preparation.v1", status="RUNNING",
        source_sha256=SOURCE, native_sha256=IMAGE, original_groups=35, original_cases=16365,
        source_gate_count=33, native_execution_performed=False, Torch_execution_performed=False,
        numerical_qualification_transferred=False, original7_qualified=False,
        full_original35_qualified=False, complete_fixed_validation2829_materialized=False,
        full_pytorch_rewrite_complete=False, independent_family_trace="PENDING",
        complete_actual_Owner_and_numerical_joins="PENDING", original7_resource_floor_modified=False)
    error = None
    try:
        need((args.source_preparation is None) == (args.expected_preparation_sha256 is None),
             "an existing preparation requires its complete externally supplied report SHA")
        base = (args.source_preparation.resolve(strict=True) if args.source_preparation is not None
                else output / "original7-source-preparation")
        flags = [sys.executable, "-I", "-S", "-B"]
        prepare_argv = [*flags, str(preparer_path), "--admission", str(admission_path),
             "--expected-admission-sha256", args.expected_admission_sha256,
             "--seed-manifest", str(manifest_path), "--expected-seed-manifest-sha256", MANIFEST,
             "--output", str(base)]
        if args.source_preparation is None:
            receipt = supervised(supervisor, inputs, output, "01-original-source-preparer",
                                 prepare_argv, seed, 2100)
            need(receipt["exit_code"] == 0 and receipt["stderr_bytes"] == 0,
                 "original complete source preparer succeeded")
            prepared = json.loads(inputs.bind(base / "preparation.json"))
            report["original_preparation_executed_here"] = True
        else:
            receipt, prepared, reuse = completed_source_preparation(
                base, args.expected_preparation_sha256, prepare_argv, seed, inputs)
            report["original_preparation_executed_here"] = False
            report["same_physical_preparation_reuse"] = write_full_gzip(
                output / "complete-same-physical-source-reuse.json.gz", reuse, inputs)
        report["original_preparation_receipt"] = receipt
        need(prepared["status"] == "PREPARED_COMPLETE_ORIGINAL7_WITH_ALL206_INVERSES_ONLY"
             and prepared["original_files"] == 206 and prepared["explicit_derivations"] == 51
             and prepared["unchanged_files"] == 155 and prepared["all_inputs_unchanged"] is True
             and prepared["actual_numerical_execution_performed"] is False
             and prepared["full_original35_qualified"] is False,
             "the entire prior206 source preparation remains mandatory")
        candidate = output / "candidate"
        before_population = clone_complete(base / "candidate", candidate, inputs)
        actual_addons = {}
        for relative, (size, digest) in ADDONS.items():
            raw = inputs.bind(addons / relative, digest)
            need(len(raw) == size and stat.S_IMODE((addons / relative).stat().st_mode) == 0o644,
                 "complete published source33 addon and mode")
            if relative.endswith(".py"):
                ast.parse(raw, filename=relative)
            actual_addons[relative] = raw
        recipe_proofs = json.loads(inputs.bind(base / "stage1/recipe-derivations.json"))
        rewrite_path = base / "stage1/metadata/rewrite.py"
        rewrite = load(rewrite_path, inputs, "source33_complete_original_rewrite",
                       recipe_proofs["rewrite.py"]["derived_sha256"])
        prefix = "tools/current_runtime/successor_admission/"
        constructor_rel = prefix + "constructor.py"
        old_constructor = inputs.bind(base / "candidate" / constructor_rel, OLD_CONSTRUCTOR)
        proof = constructor_inverse(old_constructor, actual_addons[constructor_rel], rewrite)
        observer_helper_rel = "tools/current_runtime/successor_image16_v1/observer_domains.py"
        replaced_helpers = {}
        for relative, raw in actual_addons.items():
            path = candidate / relative
            if path.exists():
                previous = path.read_bytes()
                need(previous == inputs.bind(base / "candidate" / relative),
                     "the whole previous helper is bound before any explicit replacement")
                if previous == raw:
                    need(stat.S_IMODE(path.stat().st_mode) == 0o644, "unchanged addon mode")
                    continue
                expected_previous = {constructor_rel: OLD_CONSTRUCTOR,
                                     observer_helper_rel: OLD_OBSERVER_DOMAIN}
                need(relative in expected_previous and sha(previous) == expected_previous[relative],
                     "only the two complete declared constructor and observer helpers are replaced")
                replaced_helpers[relative] = dict(previous_sha256=sha(previous),
                    actual_sha256=sha(raw), previous_bytes=len(previous), actual_bytes=len(raw))
                path.unlink()
            write(path, raw)
        constructor = load(candidate / constructor_rel, inputs, "source33_actual_constructor",
                           ADDONS[constructor_rel][1])
        contract = json.loads(inputs.bind(candidate / "tools/current_runtime/canonical933_constructor_admission/source-contract.json"))
        transition = inputs.bind(candidate / contract["transition"]["relative"],
                                 contract["transition"]["sha256"])
        constructor_reader, constructor_reader_proof = constructor.source_reader(transition)
        reader_path = candidate / prefix / "constructor_source_reader.py"
        if reader_path.exists():
            need(reader_path.read_bytes() == constructor_reader, "existing complete constructor reader is exact")
        else:
            write(reader_path, constructor_reader)
        original_config_path = base / "candidate" / prefix / "run-config.json"
        original_config = json.loads(inputs.bind(original_config_path))
        config = json.loads(encoded(original_config))
        observer_helper = load(candidate / observer_helper_rel, inputs,
            "source33_reconciled_constructor_pin_subjects", ADDONS[observer_helper_rel][1])
        derivations_path = candidate / prefix / "derivations.json"
        prior_derivations = inputs.bind(base / "candidate" / prefix / "derivations.json",
                                       original_config["derivations_sha256"])
        need(derivations_path.read_bytes() == prior_derivations,
             "the whole prior206 derivation ledger remains the inverse authority")
        derivations = json.loads(prior_derivations)
        observer_rel = observer_helper.RELATIVE
        prior_observer = inputs.bind(base / "candidate" / observer_rel)
        need((candidate / observer_rel).read_bytes() == prior_observer
             and derivations["files"][observer_rel]["derived_sha256"] == sha(prior_observer),
             "complete already-derived original observer subject")
        actual_observer, observer_subject_inverse = observer_helper.reconcile_previous(prior_observer, rewrite)
        need(restore_stage(actual_observer, observer_subject_inverse) == prior_observer,
             "the new27-to25 subject relation restores every prior observer byte")
        (candidate / observer_rel).unlink()
        write(candidate / observer_rel, actual_observer)
        derivations["files"][observer_rel]["stages"].append(observer_subject_inverse)
        owner_tag_rel = "tools/current_runtime/successor_image16_v1/owner_tag_sources.py"
        owner_tag_source = load(candidate / owner_tag_rel, inputs,
            "source33_complete_state_header_tag_relation", ADDONS[owner_tag_rel][1])
        for dependency in owner_tag_source.source_paths():
            inputs.bind(dependency)
        tag_observer, owner_tag_observer_inverse = owner_tag_source.derive_observer(actual_observer, rewrite)
        need(restore_stage(tag_observer, owner_tag_observer_inverse) == actual_observer,
             "the entire constructor-subject observer survives the explicit owner tag integration inverse")
        (candidate / observer_rel).unlink()
        write(candidate / observer_rel, tag_observer)
        derivations["files"][observer_rel]["stages"].append(owner_tag_observer_inverse)
        derivations["files"][observer_rel]["derived_sha256"] = sha(tag_observer)
        derivations_raw = encoded(derivations)
        derivations_path.unlink()
        write(derivations_path, derivations_raw)
        config["derivations_sha256"] = sha(derivations_raw)
        policy_rel = prefix + "source_policy.py"
        prior_policy = inputs.bind(base / "candidate" / policy_rel, original_config["helper_inputs"][policy_rel])
        need((candidate / policy_rel).read_bytes() == prior_policy, "whole prior parameter source policy")
        parameter_before = 'repository / "tools/current_runtime/successor_image16_v1/parameter_domain.py"'
        parameter_after = 'repository / "tools/current_runtime/successor_image16_v1/parameter_dispatch_compat.py"'
        actual_policy, parameter_policy_inverse = rewrite.derive(prior_policy, [
            dict(label="complete checked dispatch representation inverse before original125/127",
                 before=parameter_before, after=parameter_after, count=1)
        ], ["verify_policy"])
        need(restore_stage(actual_policy, parameter_policy_inverse) == prior_policy,
             "the entire original parameter policy remains reversibly bound")
        (candidate / policy_rel).unlink()
        write(candidate / policy_rel, actual_policy)
        config["helper_inputs"][policy_rel] = sha(actual_policy)
        for relative, raw in actual_addons.items():
            if relative in config["helper_inputs"]:
                expected_previous = (replaced_helpers[relative]["previous_sha256"]
                                     if relative in replaced_helpers else sha(raw))
                need(config["helper_inputs"][relative] == expected_previous,
                     "every configured addon retains its complete previous subject identity")
            config["helper_inputs"][relative] = sha(raw)
        config["helper_inputs"][prefix + "constructor_source_reader.py"] = sha(constructor_reader)
        wheel_original = args.official_wheel.resolve(strict=True)
        wheel_raw = inputs.bind(wheel_original, WHEEL_SHA256)
        need(len(wheel_raw) == WHEEL_BYTES, "the complete original official wheel, without installation")
        wheel_path = candidate / "build/pytorch-reference-wheel.whl"
        need(not wheel_path.exists(), "one explicit new byte-identical official-wheel source input")
        write(wheel_path, wheel_raw, stat.S_IMODE(wheel_original.stat().st_mode))
        need(inputs.bind(wheel_path, WHEEL_SHA256) == wheel_raw, "every official wheel byte copied and bound")
        wheel_identity = dict(original=str(wheel_original), copy=str(wheel_path),
                              bytes=len(wheel_raw), sha256=sha(wheel_raw),
                              installed=False, Torch_executed=False, reference_qualification_transferred=False)
        del wheel_raw
        config["preparation_scope"] = "all original33 source predicates and complete public192 context only"
        config["all33_source_gates_executed"] = False
        config["independently_required_family_observation"] = "PENDING"
        config_path = candidate / prefix / "run-config.json"
        need(config_path.read_bytes() == encoded(original_config), "complete copied original configuration")
        config_path.unlink()
        write(config_path, encoded(config))
        original_control = json.loads(inputs.bind(base / "stage1/control-source-derivations.json"))
        preflight_path = candidate / prefix / "preflight_original.py"
        actual_preflight = inputs.bind(preflight_path)
        recovered_preflight = restore_stage(actual_preflight, original_control["original_preflight_derivation"])
        need(recovered_preflight == inputs.bind(seed / "tools/current_runtime/canonical972_admission/preflight972.py", PREFLIGHT),
             "all original33 preflight bytes and predicates survive complete inverse")
        runtime = load(candidate / prefix / "runtime.py", inputs, "source33_complete_current_runtime",
                       config["runtime_implementation_sha256"])
        runtime.configuration(inputs.bind)
        registered = runtime.original_source_pins(*runtime.configuration(inputs.bind))
        need(len(registered) == 206, "all original206 registered sources")
        inverses = {}
        for relative, expected in registered.items():
            raw = inputs.bind(candidate / relative)
            if sha(raw) != expected:
                restored, inverse = runtime.restore_observer(relative, raw, inputs.bind)
                need(sha(restored) == expected and inverse["whole_file_inverse_exact"] is True,
                     "complete unchanged original observer inverse")
                inverses[relative] = inverse
        need(len(inverses) == 51, "every original51 explicit inverse remains consumed")
        new_population = {}
        for path in sorted(candidate.rglob("*")):
            need(not path.is_symlink(), "no assembled source symlink")
            if path.is_file():
                raw = inputs.bind(path)
                new_population[path.relative_to(candidate).as_posix()] = dict(
                    bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(path.stat().st_mode))
        save(output / "assembly.json", dict(
            schema="heptatorch.original33.explicit-source-assembly.v1",
            original558_manifest_sha256=MANIFEST, complete_base_population=before_population,
            complete_actual_population=new_population,
            constructor_module_inverse=proof, constructor_source_reader_inverse=constructor_reader_proof,
            constructor_observer_subject_inverse=observer_subject_inverse,
            actual_owner_tag_observer_inverse=owner_tag_observer_inverse,
            parameter_policy_compatibility_inverse=parameter_policy_inverse,
            explicitly_replaced_complete_helpers=replaced_helpers, official_wheel=wheel_identity,
            original33_preflight_inverse=original_control["original_preflight_derivation"],
            all206_registered_originals_replayed=True, complete51_observer_inverses=inverses,
            original_config_sha256=sha(encoded(original_config)), actual_config_sha256=sha(encoded(config)),
            original_source_preparation=str(base), candidate=str(candidate),
            registered_original_observers_replaced=False, numerical_predicates_replaced=False))
        preflight_output = output / "original33"
        receipt = supervised(supervisor, inputs, output, "02-complete-original33",
            [*flags, str(preflight_path), "--output", str(preflight_output)], candidate, 7200)
        report["original33_receipt"] = receipt
        original33 = check_original_result(preflight_output, inputs)
        report["original33_report"] = write_full_gzip(output / "complete-original33-report.json.gz", original33, inputs)
        supplemental_path = candidate / "tools/current_runtime/successor_image16_v1/public192_context.py"
        supplemental = load(supplemental_path, inputs, "source33_entered_public192",
                            ADDONS["tools/current_runtime/successor_image16_v1/public192_context.py"][1])
        context = supplemental.verify(candidate, inputs, runtime.restore_observer)
        need(context["status"] == "PASS_ENTERED_COMPLETE_ORIGINAL_PUBLIC192_SOURCE_CONTEXT_ONLY"
             and context["original_context_entered"] is True and context["original_context_exited"] is True
             and context["numerical_cases_qualified"] == 0 and context["native_executed"] is False,
             "the additional original public192 context genuinely entered and exited")
        report["complete_public192_context"] = write_full_gzip(output / "complete-public192-context.json.gz", context, inputs)
        need(receipt["exit_code"] == 0 and receipt["stderr_bytes"] == 0
             and original33["failures"] == [] and original33["status"] == "PASS_SOURCE_ADMISSION_ONLY",
             "every original33 source predicate succeeded, without ignoring any failure")
        inputs.recheck()
        report.update(status="PASS_COMPLETE33_CONDITIONAL_SOURCE_AND_PUBLIC192_CONTEXT_ONLY",
            all_original33_predicates_executed=True, original_stage31_context_fully_consumed_separately=True,
            all_inputs_unchanged=True, candidate=str(candidate), inputs=inputs.records)
    except BaseException as caught:
        error = caught
        report.update(status="FAIL_SOURCE33_PREPARATION", error_type=type(caught).__name__,
                      error=str(caught), traceback=traceback.format_exc(), inputs=inputs.records)
    write_full_gzip(output / "complete-report.json.gz", report, Inputs())
    save(output / "summary.json", {k:v for k,v in report.items() if k != "inputs"})
    print(json.dumps({k:report[k] for k in ("status", "source_gate_count",
        "original7_qualified", "full_original35_qualified", "independent_family_trace")}, sort_keys=True))
    if error is not None:
        raise error
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--seed-repository", type=Path, required=True)
    parser.add_argument("--seed-manifest", type=Path, required=True)
    parser.add_argument("--admission", type=Path, required=True)
    parser.add_argument("--expected-admission-sha256", required=True)
    parser.add_argument("--addons-repository", type=Path, default=ROOT)
    parser.add_argument("--official-wheel", type=Path, required=True)
    parser.add_argument("--source-preparation", type=Path)
    parser.add_argument("--expected-preparation-sha256")
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
