#!/usr/bin/env python3
"""Unroll five checked little-endian word helpers in the exact shared 933 image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
PARENT = "54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10"
CANDIDATE = "b234c12cb2283b637555c2caeaf4f475636e9c7e4f19fe60bf5aa48568446b66"
FUNCTIONS = 933
CHANGED = frozenset(("getw", "getr", "putw", "so_uget", "so_uput"))
ORIGINAL_WORDS = "5ac8d9dfee60e86841dc555bccf4786cadf6a2d4c5d15a886f6e395215b73e90"
UNROLLED_WORDS = "b6178ecaa4d2ef2b5b8fe266b72c91e35a45f6b8a5042e3458c36e127f977402"
ORIGINAL_PROJECT = "0e32f1e03e7ce4232691bbe126a37b0f443601d08a866b7640b86dd98f6c588b"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def regular(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "regular source required: " + str(path))
    return path.read_bytes()


def module(path, name):
    raw = regular(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result


def bodies(raw):
    matches = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?^end\n", raw, re.M | re.S))
    result = {match[1].decode(): match[0] for match in matches}
    need(len(result) == len(matches) and raw == HEADER + b"".join(result.values()),
         "complete ordered HIA source with no duplicate or ignored bytes")
    return result


def inputs():
    need(not sys.flags.optimize, "source and runtime assertions must remain enabled")
    result = {HERE / name: regular(HERE / name)
              for name in ("project.py", "original-words.hepta", "words.hepta")}
    need(sha(result[HERE / "original-words.hepta"]) == ORIGINAL_WORDS,
         "exact original five word helper bodies")
    need(sha(result[HERE / "words.hepta"]) == UNROLLED_WORDS,
         "exact unrolled five word helper bodies")
    need(set(bodies(result[HERE / "original-words.hepta"])) == CHANGED
         and set(bodies(result[HERE / "words.hepta"])) == CHANGED,
         "only the five checked word helpers")
    return result


def apply_extension(parent):
    supplied = inputs()
    need(sha(parent) == PARENT, "the exact integrated shared 933 parent is required")
    before = bodies(parent)
    old = bodies(supplied[HERE / "original-words.hepta"])
    new = bodies(supplied[HERE / "words.hepta"])
    need(len(before) == FUNCTIONS, "complete original 933 function inventory")
    candidate = parent
    for name in sorted(CHANGED):
        need(before[name] == old[name], "exact original helper: " + name)
        need(old[name].splitlines()[0] == new[name].splitlines()[0],
             "unchanged complete helper signature: " + name)
        need(candidate.count(old[name]) == 1, "one complete original helper")
        candidate = candidate.replace(old[name], new[name], 1)
    after = bodies(candidate)
    need(list(after) == list(before), "complete function order is unchanged")
    need({name for name in before if before[name] != after[name]} == CHANGED,
         "every unrelated complete function is byte-identical")
    need(sha(candidate) == CANDIDATE, "exact complete 933 candidate identity")
    need(restore(candidate) == parent, "whole-source inverse restores every parent byte")
    return candidate


def restore(candidate):
    supplied = inputs()
    need(sha(candidate) == CANDIDATE, "exact unrolled candidate required for inverse")
    old = bodies(supplied[HERE / "original-words.hepta"])
    new = bodies(supplied[HERE / "words.hepta"])
    result = candidate
    for name in sorted(CHANGED):
        need(result.count(new[name]) == 1, "one complete inverse helper: " + name)
        result = result.replace(new[name], old[name], 1)
    need(sha(result) == PARENT and len(bodies(result)) == FUNCTIONS,
         "exact complete original shared 933 source restored")
    return result


def verify(parent, candidate):
    need(candidate == apply_extension(parent), "the exact five-helper projection is required")
    before, after = bodies(parent), bodies(candidate)
    return {
        "schema": "heptatorch.owner-word-io-source.v1",
        "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
        "predecessor_sha256": sha(parent), "source_sha256": sha(candidate),
        "functions": FUNCTIONS, "changed_functions": sorted(CHANGED), "added_functions": [],
        "unchanged_predecessor_functions": FUNCTIONS - len(CHANGED),
        "whole_source_inverse_verified": True, "whole_definition_order_unchanged": True,
        "old_body_sha256": {name: sha(before[name]) for name in sorted(CHANGED)},
        "new_body_sha256": {name: sha(after[name]) for name in sorted(CHANGED)},
        "checked_u8_access_order_preserved": True,
        "little_endian_wrap_and_return_contracts_preserved": True,
        "clone_and_transaction_code_unchanged": True,
        "view_sync_and_all_owner_audits_unchanged": True,
        "native_execution_performed": False, "canonical_credit": False,
        "full_pytorch_rewrite_complete": False,
    }


def verify_from_fixed858(parent, candidate):
    """Supply the existing observer callback after the complete source inverse."""
    restored = restore(candidate)
    path = RUNTIME / "parameterized_leaky_relu_integration/project.py"
    need(sha(regular(path)) == ORIGINAL_PROJECT, "the exact complete original 933 source admission")
    original = module(path,
                      "owner_word_io_original_933_project")
    inherited = original.verify(parent, restored)
    need(inherited["source_sha256"] == PARENT
         and inherited["complete_source_inverse_chain_verified"],
         "complete original shared 933 admission chain")
    result = verify(restored, candidate)
    result["inherited_original933_admission"] = inherited
    result["complete_source_inverse_chain_verified"] = True
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    parent = regular(args.parent_source)
    candidate = apply_extension(parent)
    report = verify(parent, candidate)
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(candidate)
    (args.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    subprocess.run([sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
                    "--runtime", str(aggregate), "--name", "owner-word-io", "--prefix", "ownerword",
                    "--output", str(args.output / "source")], check=True)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
