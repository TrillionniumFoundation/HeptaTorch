#!/usr/bin/env python3
"""Run frozen roll4602 with explicit original full-Owner capture initialization."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_roll_actual_v1/native.py"
SUPPORT = ROOT / "tests/rankn_expand_v1/run.py"
ORIGINAL_SHA = "6f47155f26bdb0bf8b2d0721ab0880a4105fb65728723ff0816cdc008544e204"
SUPPORT_SHA = "46fc0e34d248edc292291507efd775c2204178b46f866dffa332d6eeca105bab"
BEFORE = b"        self.output = output\n"
AFTER = BEFORE + b"        self.cas = None\n        self.cas_source = None\n"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--output", type=Path, required=True)
    args, _ = parser.parse_known_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "asserted isolated original numerical gate")
    original, support, producer = ORIGINAL.read_bytes(), SUPPORT.read_bytes(), Path(__file__).read_bytes()
    need(sha(original) == ORIGINAL_SHA and sha(support) == SUPPORT_SHA,
         "complete unchanged original roll producer and full-Owner capture support")
    need(original.count(BEFORE) == 1 and AFTER not in original,
         "one exact frozen subclass initialization")
    derived = original.replace(BEFORE, AFTER, 1)
    need(derived.count(AFTER) == 1 and derived.replace(AFTER, BEFORE, 1) == original,
         "whole-source inverse removes only the two explicit capture-mode fields")
    output = args.output.absolute()
    evidence = output.with_name(output.name + "-adapter")
    need(not output.exists() and not evidence.exists(), "new native and derivation evidence directories")
    evidence.mkdir(parents=True)
    (evidence / "original-producer.py").write_bytes(original)
    (evidence / "derived-producer.py").write_bytes(derived)
    receipt = dict(schema="heptatorch.dual-roll-actual.capture-initialization.v1", status="SOURCE_DERIVED",
        original=dict(path=str(ORIGINAL), **identity(original)), support=dict(path=str(SUPPORT), **identity(support)),
        adapter=dict(path=str(Path(__file__).resolve()), **identity(producer)), derived=identity(derived),
        complete_original_source_inverse=True, changes=["Runner.__init__: cas=None", "Runner.__init__: cas_source=None"],
        all_original_numerical_and_owner_predicates_unchanged=True,
        original_full_owner_gzip_mode_selected=True, original_source_modified=False,
        original_numerical_gate_completed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    report_path = evidence / "report.json"

    def checkpoint():
        report_path.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")

    checkpoint()
    module = types.ModuleType("dual_actual_frozen_roll_4602")
    module.__file__ = str(ORIGINAL)
    module.__package__ = None
    exec(compile(derived, str(ORIGINAL), "exec"), module.__dict__)
    try:
        module.main()
        need(ORIGINAL.read_bytes() == original and SUPPORT.read_bytes() == support
             and Path(__file__).read_bytes() == producer, "whole original and adapter sources unchanged")
        need((evidence / "derived-producer.py").read_bytes() == derived
             and (evidence / "original-producer.py").read_bytes() == original,
             "complete original and derived evidence unchanged")
        receipt.update(status="PASS_ORIGINAL_ROLL_GATE_WITH_EXPLICIT_CAPTURE_INITIALIZATION",
                       original_numerical_gate_completed=True)
    finally:
        checkpoint()


if __name__ == "__main__":
    main()
