#!/usr/bin/env python3
"""Verify the entire original270 wrapper inverse and immutable dependencies."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EDITS = [
  [
    "ROOT = Path(__file__).resolve().parents[1]",
    "ROOT = Path(__file__).resolve().parents[2]",
    1
  ],
  [
    "sys.path.insert(0, str(ROOT / 'tests/current_runtime_original35'))",
    "sys.path.insert(0, str(ROOT / 'tests/common2019_original35_v1'))",
    1
  ],
  [
    "ROOT / 'tools/current_runtime/qualification.py'",
    "ROOT / 'tests/common2019_runtime_regressions_v1/build_admission.py'",
    2
  ],
  [
    "        inputs.bind(ROOT / 'tests/current_runtime_original35/binding.py')",
    "        inputs.bind(ROOT / 'tests/common2019_original35_v1/binding.py')\n        for path in sorted(Path(__file__).resolve().parent.glob('*.py')):\n            inputs.bind(path)\n        for path in sorted(Path(__file__).resolve().parent.glob('*.json')):\n            inputs.bind(path)",
    1
  ],
  [
    "    require(not sys.flags.optimize, 'all original270 assertions must remain enabled')",
    "    require(not sys.flags.optimize, 'all original270 assertions must remain enabled')\n    from common2019_base270_v1.verify_migration import verify\n    gate_inverse = verify()",
    1
  ],
  [
    "            prepare_only=args.prepare_only, original_runner_exit=result, binding=proof,",
    "            prepare_only=args.prepare_only, original_runner_exit=result, binding=proof,\n            complete_original_wrapper_inverse=gate_inverse,",
    1
  ]
]
PINS = {
    "tests/current_runtime270.py": "34b22a6c838a5374b8f4a4649a75a787f0d004a5",
    "tests/current_runtime_fixtures.py": "06b970d7299b32179ac11f5873e5e4c24beab682",
    "tests/common2019_original35_v1/binding.py": "60ad1750fa494ccf0747051aff4f177166e9f0bf",
    "tests/common2019_original35_v1/admission.py": "ad3e45cb88a00639a386b63613bb85aeac5077da",
}
def require(value, message):
    if not value:
        raise AssertionError(message)

def read(path):
    require(path.is_file() and not path.is_symlink(), "regular immutable source file")
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    require((before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)
            == (after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),
            "source changed while reading")
    return raw

def verify():
    require(__debug__, "all assertions enabled")
    frozen = {}
    for relative, expected in PINS.items():
        raw = read(ROOT / relative)
        actual = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        require(actual == expected, "exact original Git blob: " + relative)
        frozen[relative] = raw
    original = frozen["tests/current_runtime270.py"].decode()
    current = original
    for before, after, count in EDITS:
        require(current.count(before) == count, "exact complete forward edit count")
        current = current.replace(before, after)
    executed = read(HERE / "run.py")
    require(executed == current.encode(), "complete executed wrapper equals the exact identity adapter")
    restored = current
    for before, after, count in reversed(EDITS):
        require(restored.count(after) == count, "exact complete inverse edit count")
        restored = restored.replace(after, before)
    require(restored == original, "entire original wrapper byte inverse")
    require(ast.dump(ast.parse(restored), include_attributes=False)
            == ast.dump(ast.parse(original), include_attributes=False), "entire original wrapper AST inverse")
    ast.parse(current)
    for relative, expected in {
        "validation/current-runtime270-source/complete.tar.xz": "47afac432997a33aa5b874c2c088fa1b238262903f7d2c230abc2be34a2ad40a",
        "validation/current-runtime270-source/manifest.json": "45e251c6cd275797c5bf121a7e190c5e89232e2f6592ae95bed37369a313ecef",
    }.items():
        require(hashlib.sha256(read(ROOT / relative)).hexdigest() == expected, "complete frozen source package identity")
    contract = json.loads(read(HERE / "migration.json"))
    require(contract["edits"] == EDITS and contract["original_git_blob"] == PINS["tests/current_runtime270.py"],
            "migration declaration equals the fixed allowed adapter")
    require(contract["cases"] == 270 and contract["frames"] == 284 and contract["native_sessions"] == 270
            and contract["refusal_pairs"] == 14 and contract["original_numeric_predicates_changed"] is False
            and contract["original_frozen_runner_changed"] is False, "full original denominator and predicates")
    return dict(status="PASS_COMPLETE_ORIGINAL270_WRAPPER_SOURCE_INVERSE",
                original_git_blob=PINS["tests/current_runtime270.py"],
                executed_sha256=hashlib.sha256(executed).hexdigest(),
                exact_original_byte_and_AST_inverse=True, original_frozen_package_unchanged=True,
                cases=270, frames=284, native_executed=False, runtime_qualified=False)

if __name__ == "__main__":
    print(json.dumps(verify(),sort_keys=True))
