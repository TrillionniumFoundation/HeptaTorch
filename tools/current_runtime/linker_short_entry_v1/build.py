#!/usr/bin/env python3
"""Cold-build the dedicated HIA linker for the two exact short-output diagnostic entry names."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / "tools/current_runtime/linker_input32_v1/build.py"
ORIGINAL_SHA = "ca2cf0082d1359c74c55eae45a26e1207623e65c6c218d6cbbe393dac7c02387"
SOURCE_PATH = HERE / "source.py"
SOURCE_HELPER_SHA = "e3bc4937a1ca1c89650f613c7b6b8f2a4b55bad06fba439d71cce6e354a2865d"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def source_helper():
    raw = SOURCE_PATH.read_bytes()
    need(sha(raw) == SOURCE_HELPER_SHA, "whole fixed image16 and exact short-entry source derivation")
    spec = importlib.util.spec_from_file_location("image16_fixed_entropy_derivation", SOURCE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def derive():
    original = ORIGINAL.read_bytes()
    need(sha(original) == ORIGINAL_SHA, "whole fixed original input32 bootstrap")
    start = original.index(b"        old = b'  v29:u64 = const()")
    stop = original.index(b'        (out / "bootstrap-authoring.txt")', start)
    entropy_block = original[start:stop].decode()
    changes = [
        ("scope", '"heptatorch.linker-input32.build.v1"', '"heptatorch.linker-short-entry.build.v1"'),
        ("limits", 'INPUT_BYTES, IMAGE_BYTES, WORK_BYTES, STACK_BYTES = 32 << 20, 8 << 20, 16 << 20, 8 << 20',
         'INPUT_BYTES, IMAGE_BYTES, WORK_BYTES, STACK_BYTES = 32 << 20, 16 << 20, 32 << 20, 8 << 20'),
        ("new independent native pin", '"expected_native": "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"',
         '"expected_native": _IMAGE16_EXPECTED_SHA'),
        ("whole derivation inputs", '        bind(Path(__file__))\n',
         '        bind(Path(__file__))\n'
         '        bind(_IMAGE16_DERIVATION_PATH, _IMAGE16_DERIVATION_SHA)\n'
         '        bind(_IMAGE16_SOURCE_PATH, _IMAGE16_SOURCE_SHA)\n'
         '        bind(ROOT / "tools/current_runtime/linker_image16_v1/source.py", "399657c88437e56e56785134c3a11c0db166d0f153846253e15e5b29d9c67598")\n'
         '        bind(ROOT / "tools/current_runtime/linker_short_entry_v1/entry-guard.hepta", "801523f9f2b58e46f8e1c237a79a0c70260a5b4211dccb91b3df65d8705b1878")\n'
         '        if _IMAGE16_LOCK_PATH is not None:\n'
         '            bind(_IMAGE16_LOCK_PATH, _IMAGE16_LOCK_SHA)\n'),
        ("preserve original bootstrap prefix", 'startup.filter_prefix(filter_generator, STACK_BYTES, WORK_BYTES, 8 << 20)',
         'startup.filter_prefix(filter_generator, STACK_BYTES, 16 << 20, 8 << 20)'),
        ("explicit full entropy inverse", entropy_block,
         '        wide_entropy, source_admission = _IMAGE16_SOURCE.transform(entropy)\n'
         '        save(out / "source-admission.json", source_admission)\n'),
        ("all declared source changes", 'entropy_changed_instruction="f0.v29 input length"',
         'entropy_changes=source_admission["changes"]'),
        ("independent pin admission", 'need(sha(executable) == PINS["expected_native"], "fixed native input32 linker identity")',
         'need(PINS["expected_native"] is None or (sha(executable) == PINS["expected_native"]\n'
         '             and len(executable) == _IMAGE16_EXPECTED_BYTES), "declared independent image16 linker identity")'),
        ("separate tool name", 'out / "generator-session-linker32"', 'out / "generator-session-linker-short-entry"'),
        ("honest discovery or pinned status", 'status="PASS_NATIVE_INPUT32_LINKER_BUILD_ONLY"',
         'status=_IMAGE16_SUCCESS_STATUS'),
        ("explicit source-only scope and derivation", 'candidate_executed=False, upstream_commit=UPSTREAM)',
         'candidate_executed=False, upstream_commit=UPSTREAM,\n'
         '                      native_identity_locked=_IMAGE16_EXPECTED_SHA is not None,\n'
         '                      native_lock=_IMAGE16_LOCK_RECORD, build_derivation=_IMAGE16_PROOF)'),
    ]
    derived = original
    for label, before, after in changes:
        need(derived.count(before.encode()) == 1, "exact original bootstrap edit: " + label)
        derived = derived.replace(before.encode(), after.encode(), 1)
    inverse = derived
    for label, before, after in reversed(changes):
        need(inverse.count(after.encode()) == 1, "exact inverse bootstrap edit: " + label)
        inverse = inverse.replace(after.encode(), before.encode(), 1)
    need(inverse == original and ORIGINAL.read_bytes() == original, "complete original bootstrap source inverse")
    proof = dict(schema="heptatorch.linker-short-entry.bootstrap-derivation.v1",
        original_sha256=ORIGINAL_SHA, derived_sha256=sha(derived), complete_original_source_inverse=True,
        source_helper_sha256=SOURCE_HELPER_SHA,
        changed_contexts=[dict(purpose=label, before_sha256=sha(before.encode()), after_sha256=sha(after.encode()))
                          for label, before, after in changes],
        original_bootstrap_workspace_bytes=16 << 20, new_filter_workspace_bytes=32 << 20,
        new_filter_input_bytes=32 << 20, original_tool_process_and_input_predicates_preserved=True)
    return derived, proof


def snapshot_inputs(output):
    report_path = output / "build.json"
    report = json.loads(report_path.read_bytes())
    destination = output / "input-snapshots"
    destination.mkdir(exist_ok=False)
    snapshots = {}
    for name, fact in report["inputs"].items():
        path = Path(name)
        before = path.stat()
        raw = path.read_bytes()
        after = path.stat()
        need((len(raw), sha(raw), stat.S_IMODE(before.st_mode)) ==
             (fact["bytes"], fact["sha256"], fact["mode"]), "whole executed input snapshot")
        fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, field) == getattr(after, field) for field in fields),
             "input stable while preserving its full bytes")
        relative = "input-snapshots/" + fact["sha256"] + ".bin"
        target = output / relative
        if target.exists():
            need(target.read_bytes() == raw, "identical whole duplicate input")
        else:
            target.write_bytes(raw)
            target.chmod(0o400)
        snapshots[name] = dict(path=relative, **fact)
    report["complete_input_snapshots"] = snapshots
    save(report_path, report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("upstream", "stack-build", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--lock", type=Path, default=HERE / "native-lock.json")
    parser.add_argument("--discovery", action="store_true", help="Explicitly unpinned build; cannot qualify the new tool.")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    helper = source_helper()
    derived, proof = derive()
    lock_path, lock_record, lock_sha = None, None, None
    if not args.discovery:
        lock_path = args.lock.resolve(strict=True)
        lock_raw = lock_path.read_bytes()
        lock_record, lock_sha = json.loads(lock_raw), sha(lock_raw)
        need(lock_record["schema"] == "heptatorch.linker-short-entry.native-lock.v1"
             and lock_record["source_helper_sha256"] == SOURCE_HELPER_SHA
             and lock_record["input_bytes"] == 32 << 20 and lock_record["image_bytes"] == 16 << 20
             and lock_record["workspace_bytes"] == 32 << 20 and lock_record["stack_bytes"] == 8 << 20,
             "explicit independent image16 tool lock")
        need(lock_record["native"]["sha256"] not in (
                 "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
                 "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"),
             "the changed tool cannot borrow either original linker identity")
    module = types.ModuleType("image16_complete_fixed_bootstrap")
    module.__file__ = str(ORIGINAL)
    module.__dict__.update(_IMAGE16_SOURCE=helper, _IMAGE16_SOURCE_PATH=SOURCE_PATH,
        _IMAGE16_SOURCE_SHA=SOURCE_HELPER_SHA, _IMAGE16_DERIVATION_PATH=Path(__file__).resolve(),
        _IMAGE16_DERIVATION_SHA=sha(Path(__file__).read_bytes()), _IMAGE16_LOCK_PATH=lock_path,
        _IMAGE16_LOCK_SHA=lock_sha, _IMAGE16_LOCK_RECORD=lock_record, _IMAGE16_PROOF=proof,
        _IMAGE16_EXPECTED_SHA=None if lock_record is None else lock_record["native"]["sha256"],
        _IMAGE16_EXPECTED_BYTES=None if lock_record is None else lock_record["native"]["bytes"],
        _IMAGE16_SUCCESS_STATUS="PASS_UNPINNED_SHORT_ENTRY_DISCOVERY_BUILD" if args.discovery
            else "PASS_NATIVE_SHORT_ENTRY_LINKER_BUILD_ONLY")
    exec(compile(derived, str(ORIGINAL) + ":image16-exact-derivation", "exec",
                 dont_inherit=True, optimize=0), module.__dict__)
    previous = sys.argv
    sys.argv = [str(Path(__file__).resolve()), "--upstream", str(args.upstream),
                "--stack-build", str(args.stack_build), "--output", str(args.output)]
    try:
        module.main()
        snapshot_inputs(args.output.resolve(strict=True))
    finally:
        sys.argv = previous
        if args.output.is_dir():
            (args.output / "derived-build.py").write_bytes(derived)
            save(args.output / "build-derivation.json", proof)


if __name__ == "__main__":
    main()
