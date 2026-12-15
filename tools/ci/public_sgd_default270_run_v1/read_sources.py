#!/usr/bin/env python3
"""Repeat one unchanged ancestor's complete source-only admission in isolation."""
import argparse
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--expected-config-sha256", required=True)
    parser.add_argument("--kind", choices=("inherited", "owned"), required=True)
    parser.add_argument("--phase", choices=("before", "after"), required=True)
    args = parser.parse_args()
    core.need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
        and sys.dont_write_bytecode and sys.version_info[:2] == (3, 12),
        "the real original cold Python source reader")
    repository, root = args.repository.absolute(), args.root.absolute()
    core.need(root.resolve(strict=True) == root and not root.is_relative_to(repository),
        "existing independent new evidence namespace")
    config, frozen = core.inputs(repository, args.expected_config_sha256)
    initial = json.loads(core.stable(root / "initial-inputs.json")[0])
    core.need(initial == frozen, "whole initial input identity through actual SOURCE and two cold builds")
    parent = config["parents"][args.kind]
    verifier = core.checked_module(repository, parent["verifier"],
                                   "public_state_original_" + args.kind + "_source_verifier", config)
    core.need(verifier.PACKAGE == parent["package"] and verifier.TOOL == parent["tool"],
        "unchanged original verifier namespace")
    contract, _ = core.stable(repository / parent["package"] / "source-contract.json")
    complete = verifier.source_inputs(repository, core.pin(contract)["sha256"],
        config["repository_inputs"][parent["verifier"]]["sha256"])
    core.need(complete["source_count"] == parent["complete_generated_source_count"]
        and complete["native_executed"] is False and complete["Torch_executed"] is False,
        "entire original source reader result without transferred numerical qualification")
    prepared_raw, prepared_record = core.stable(root / (args.kind + "-preparation.json"))
    prepared = json.loads(prepared_raw)
    core.need(prepared["status"] == "PASS_ACTUAL_SOURCE_AND_DUAL_COLD_ENTRY_PREPARATION_ONLY"
        and prepared["repository"] == str(repository)
        and prepared["target"] == str(repository / parent["package"])
        and prepared["native_executed"] is False and prepared["Torch_executed"] is False
        and prepared["derivation"] == complete["exact_generated_derivation"],
        "the exact actual preparation and complete regenerated source")
    prepare = core.checked_module(repository, parent["tool"] + "/prepare.py",
                                  "public_state_actual_" + args.kind + "_preparation_reader", config)
    for name, expected in prepared["complete_input_records"].items():
        core.need(prepare.read(Path(name))[1] == expected, "whole original preparation input " + name)
    for name, expected in prepared["created_source_records"].items():
        core.need(prepare.read(repository / parent["package"] / name)[1] == expected,
            "whole originally created source metadata " + name)
    core.need(len(prepared["created_source_records"]) == parent["generated_members"]
        and set(prepared["source_manifest"]) == set(prepared["created_source_records"]),
        "exact ten or45 generated original members")
    base = dict(schema="heptatorch.public-state.default270.parent-source-read.v1",
        kind=args.kind, parent_complete=complete, original_preparation=prepared_record,
        current_fixed_sources=frozen, native_executed=False, Torch_executed=False)
    before_path = root / "source-checks" / (args.kind + "-before.json")
    output = root / "source-checks" / (args.kind + "-" + args.phase + ".json")
    core.need(output.parent.resolve(strict=True) == output.parent and not os.path.lexists(output),
        "new exclusive complete source-only proof")
    if args.phase == "after":
        previous = json.loads(core.stable(before_path)[0])
        core.need(previous["status"] == "PASS_COMPLETE_ORIGINAL_PARENT_SOURCE"
            and previous["complete"] == base, "every original source-only result reproduced after qualification")
    core.need(core.inputs(repository, args.expected_config_sha256)[1] == frozen,
        "all fixed source identities unchanged during complete parent proof")
    result = dict(schema="heptatorch.public-state.default270.parent-source-proof.v1",
        status="PASS_COMPLETE_ORIGINAL_PARENT_SOURCE", phase=args.phase, complete=base,
        argv=list(sys.argv), orig_argv=list(sys.orig_argv),
        native_executed=False, Torch_executed=False)
    receipt = core.put(output, core.encode(result), 0o600)
    print(json.dumps(dict(status=result["status"], kind=args.kind, phase=args.phase,
        source_count=complete["source_count"], generated_members=parent["generated_members"],
        native_executed=False, Torch_executed=False, report=receipt), sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
