#!/usr/bin/env python3
"""Run every original Int64 case and resource predicate on the explicitly admitted new image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_triangle_indices_v1"
PINS = {
    "verify.py": "020dad091c73eae6712fe65f646991bf0c4c135f6b39c78b4432aa3ed405b075",
    "native.py": "1059392d4bf8581a41d66e30f51ca04bf5defad1d7faf662743d4ca83950afc6",
    "replay.py": "7994f65c929006d413489772e8e82a8ea92f6349ec6732b85acf4a452f28ce09",
    "resources.py": "57561e2be6d1b318b8a4133ce3245c946044b688b5d20ace2601af85c9abbf5d"
}
EDITS = [
    [
        "42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450",
        "37ec47312e22ef5880610862f0b0aba56877cdf8d171f1883dcfe27157bfeced"
    ],
    [
        "fce4d606f4ce7e802fa6f20a8f3bf7bb40244b607c1179de6922f14772e4e0b9",
        "27c33f46d8b9badf76a472b44a59bef118d7e8b8df944faba841b3f13c7d5c3b"
    ],
    [
        "value[\"functions\"] == 2313",
        "value[\"functions\"] == 2323"
    ]
]
DERIVED_SHA = "6932b620bb20d3c45acfe49c901981a86a13d09ee2ea95afb8e381ad9819d498"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def derive():
    originals = {name: (ORIGINAL / name).read_bytes() for name in PINS}
    need(all(identity(raw)["sha256"] == PINS[name] for name, raw in originals.items()),
         "every entire original Int64 native/replay/resource producer")
    raw = originals["verify.py"]
    body = raw
    for a, b in EDITS:
        a, b = a.encode(), b.encode()
        need(body.count(a) == 1 and b not in body, "one explicit whole-image binding edit")
        body = body.replace(a, b, 1)
    inverse = body
    for a, b in reversed(EDITS):
        a, b = a.encode(), b.encode()
        need(inverse.count(b) == 1, "one exact image-binding inverse")
        inverse = inverse.replace(b, a, 1)
    need(inverse == raw and identity(body)["sha256"] == DERIVED_SHA,
         "complete original Int64 verifier restored without a changed numerical predicate")
    need(all((ORIGINAL / name).read_bytes() == raw for name, raw in originals.items()),
         "whole original Int64 producers unchanged")
    return body, dict(originals={name: identity(raw) for name, raw in originals.items()},
        derived_verify=identity(body), edits=EDITS, whole_original_source_inverse=True,
        original_cases_controls_ownership_release_and_resource_predicates_unchanged=True,
        original_image_qualification_transferred=False)


def modules():
    body, proof = derive()
    verifier = types.ModuleType("int32_unchanged_i64_verifier")
    verifier.__file__ = str(ORIGINAL / "verify.py")
    exec(compile(body, str(ORIGINAL / "verify.py") + ":explicit2323-admission",
                 "exec", dont_inherit=True, optimize=0), verifier.__dict__)
    original_native = load(ORIGINAL / "native.py", "int32_complete_i64_native")
    original_native.verify = verifier
    original_native.s = verifier.s
    original_native.bind = verifier.bind
    original_native.execute = verifier.execute
    original_native.controls = verifier.controls
    original_native.prepare = verifier.prepare
    producer_paths = original_native.producer_paths
    def complete_producers():
        return sorted(set(producer_paths()) | {HERE / "i64.py", HERE / "source_check.py",
                                              HERE / "source-edits.json"})
    original_native.producer_paths = complete_producers
    original_replay = load(ORIGINAL / "replay.py", "int32_complete_i64_replay")
    original_replay.native = original_native
    original_replay.s = original_native.s
    original_resources = load(ORIGINAL / "resources.py", "int32_complete_i64_resources")
    original_resources.native = original_native
    original_resources.replay = original_replay
    original_resources.s = original_native.s
    return original_native, original_replay, original_resources, proof


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "complete original isolated producer profile")
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--entry", choices=("native", "replay", "resource-native", "resource-replay"),
                        required=True)
    parser.add_argument("--output", type=Path, required=True)
    args, rest = parser.parse_known_args()
    own = Path(__file__).read_bytes()
    native, replay, resources, before = modules()
    selected = native if args.entry == "native" else replay if args.entry == "replay" else resources
    argv = [str(selected.__file__), "--output", str(args.output), *rest]
    if args.entry.startswith("resource-"):
        argv += ["--mode", args.entry.removeprefix("resource-")]
    saved = list(sys.argv)
    try:
        sys.argv = argv
        selected.main()
    finally:
        sys.argv = saved
    need(derive()[1] == before and Path(__file__).read_bytes() == own,
         "complete original predicates and explicit binding unchanged after execution/readback")
    result = dict(schema="heptatorch.triidx32.i64-original-entry.v1",
        status="PASS_COMPLETE_ORIGINAL_I64_ENTRY_ON_EXACT2323", entry=args.entry,
        complete_source_derivation=before, adapter=identity(own),
        native_executed=args.entry in ("native", "resource-native"),
        actual_Torch_executed=False, full_pytorch_rewrite_complete=False)
    with (args.output / "i64-entry-admission.json").open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "entry", "native_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
