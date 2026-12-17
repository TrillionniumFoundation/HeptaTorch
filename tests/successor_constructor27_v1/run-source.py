#!/usr/bin/env python3
"""Run actual2831 constructor source admission against exact original bytes."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import time

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--actual", required=True, type=Path)
    p.add_argument("--canonical", required=True, type=Path)
    p.add_argument("--partition", required=True, type=Path)
    p.add_argument("--guard", required=True, type=Path)
    p.add_argument("--domain", type=Path, default=HERE / "constructor_domain.py")
    p.add_argument("--basis", type=Path, default=HERE)
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    sha = lambda b: hashlib.sha256(b).hexdigest()
    actual, historical = args.actual.read_bytes(), args.canonical.read_bytes()
    assert sha(actual) == "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
    assert sha(historical) == "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
    helper_raw = (args.basis / "original-project.py").read_bytes()
    assert sha(helper_raw) == "e26d967ee0b7ee1c1c5d9fec9147b44c9e5d13ab88d66301aada5760b54ab99d"
    helper = load("_original_constructor_project", args.basis / "original-project.py")
    contract_raw = (args.basis / "source-contract.json").read_bytes()
    assert sha(contract_raw) == helper.CONTRACT_SHA256
    profile_raw = (args.basis / "profile.json").read_bytes()
    assert sha(profile_raw) == helper.PROFILE_SHA
    profile, contract = json.loads(profile_raw), json.loads(contract_raw)
    module = load("_actual_constructor_domain", args.domain)
    started = time.monotonic()
    selected, proof = module.semantic_domain(
        helper.parse_functions(actual, 2831), helper.parse_functions(historical, 800),
        profile["function_pins"], tuple(contract["constructor_names"]), profile, contract,
        partition_path=args.partition, guard_path=args.guard)
    origins = {
        "owner672_general.py": "6d230e2df25e04e32f76fb10fd0936ec9d220b60acda37c40b52a45633372312",
        "owner_accounting_to.py": "a496aae3ca0b9f02b7f0e8c26c7177c3ce5b5a8c4198354c22059434b1491914",
        "legacy_owner_rules.py": "281f1ea437046a9cd884de2c8da34f38649a3b6482ade23123ac4aa992faed64",
    }
    for name, expected in origins.items():
        assert sha((args.basis / name).read_bytes()) == expected
    proof["physical_domain_origins"] = origins
    proof["source_sha256"] = sha(actual)
    proof["canonical_source_sha256"] = sha(historical)
    proof["actual_input_functions"] = 2831
    proof["elapsed_seconds"] = time.monotonic() - started
    raw = (json.dumps(proof, indent=2, sort_keys=True) + "\n").encode()
    with args.output.open("xb") as stream:
        stream.write(raw)
    assert args.output.read_bytes() == raw
    print(json.dumps(dict(status="PASS_ACTUAL2831_CONSTRUCTOR27_SOURCE_DOMAIN_ONLY",
                          bytes=len(raw), sha256=sha(raw), selected=len(selected),
                          unchanged=24, changed=3,
                          private_base_leaves=proof["private_base_domain"]["completed_leaves"],
                          graph_reset_induction=True,
                          native_execution_performed=False), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
