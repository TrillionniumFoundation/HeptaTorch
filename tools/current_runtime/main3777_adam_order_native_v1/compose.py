"""Execute the published Adam two-body producer after its complete original ancestor and patch checker."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "96c205a4f429e899aaa443382268402545cab978417b2686e16abcc0a4d70465":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("adam3777_complete_common")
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
                             "adam3777_fixed_successor_source_preparer",
                             contract["repository_inputs"][path])
    need(preparer.ROOT == common.ROOT and preparer.SOURCE == common.SOURCE
         and preparer.PARENT_SOURCE == contract["parent_source"]
         and preparer.CONTRACT == contract["repository_inputs"][contract["source_composition_contract_path"]]
         and preparer.INDEX == contract["repository_inputs"][contract["source_index_path"]]
         and preparer.PARENT_PREPARE == contract["repository_inputs"][contract["ancestor_preparer_path"]]
         and preparer.PARENT_LOCK == contract["repository_inputs"][contract["source_preparation_lock_path"]],
         "whole published successor producer and its unchanged ancestor/patch contracts")
    need(output.name == "source" and output.parent.name == "literal"
         and output.parent.is_dir() and not output.exists(),
         "fresh successor beside original ancestor and focused patch report")
    report = preparer.prepare(output, common.ROOT, output.parent / "ancestor",
                              output.parent / "focused-patch.json")
    need(report["source"] == common.SOURCE and report["parent_source"] == contract["parent_source"]
         and report["functions"] == 3777 and report["Owner_source"] == contract["Owner_source"]
         and all(report[key] is True for key in
                 ("original_ancestor_prepare_executed", "original_patch_checker_executed",
                  "all3775_unmodified_bodies_equal", "all3777_ABIs_unchanged",
                  "original_block_checker_executed", "original_ssa_slot_checker_executed",
                  "original_call_DAG_and_arity_checked", "all63_original_source_checks_executed",
                  "all_inputs_unchanged"))
         and report["actual_original_patch_controls"] == 4
         and report["unchanged_complete_unit_count"] == 62
         and report["native_executed"] is False and report["Torch_executed"] is False
         and report["actual_new_native_image"] is None,
         "complete current source and all original gates, without inherited native qualification")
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
