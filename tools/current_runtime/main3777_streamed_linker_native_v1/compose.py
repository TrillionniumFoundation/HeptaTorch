"""Admit every exact main3777 body and both original support modules before native compilation."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "36b115e9280dae3063e2e8a3bc5186df141547eca3ee7984877958b26a3de659":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("main3777_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save

import argparse

def compose(output, base, contract):
    inputs = common.bind_inputs(base, contract)
    path = contract["source_preparer_path"]
    preparer = inputs.module(common.relative(common.ROOT, path),
                             "main3777_complete_two_parent_source_preparer",
                             contract["repository_inputs"][path])
    need(preparer.ROOT == common.ROOT and preparer.SOURCE == common.SOURCE
         and preparer.LOCK_PIN == contract["repository_inputs"][contract["source_preparation_lock_path"]]
         and preparer.BUILDER_PIN == contract["repository_inputs"][contract["affinity_builder_path"]],
         "complete published source preparer, original portable builder and fixed two-parent lock")
    report = preparer.prepare(output, common.ROOT)
    need(report["source"] == common.SOURCE and report["functions"] == 3777
         and report["Owner_source"] == contract["Owner_source"]
         and report["actual_two_parent_composition_executed"] is True
         and report["all348_main_added_bodies_unchanged"] is True
         and report["all3727_main_ABIs_unchanged"] is True
         and report["original_block_checker_executed"] is True
         and report["original_ssa_slot_checker_executed"] is True
         and report["original_call_DAG_and_arity_checked"] is True
         and report["all_inputs_unchanged"] is True
         and report["native_executed"] is False,
         "actual exact composition and all original source gates completed before native")
    inputs.finish()
    return report


def main():
    common.environment()
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    contract = decode(read(HERE / "contract.json")[0])
    result = compose(args.output.absolute(), args.base.absolute(), contract)
    print(common.canonical({key: result[key] for key in
                           ("status", "source", "functions", "Owner_source", "native_executed")}), flush=True)


if __name__ == "__main__":
    main()
