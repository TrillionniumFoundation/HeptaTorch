#!/usr/bin/env python3
"""Apply the exact five checked HIA word helpers to integrated activation1027."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
ROOT = RUNTIME.parents[1]
PARENT = "43ac7a862950364431fa48dac5147676fdb6288b46a213d805499672dc45b5e4"
CANDIDATE = "65f8b2f975581e1b20cf33541051829b0303a2c724c72c337b58e7bfc426bf89"
FUNCTIONS = 1027
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
CHANGED = frozenset(("getr", "getw", "putw", "so_uget", "so_uput"))
PINS = {
    "owner_word_io/project.py": "383bffa7a1e88ee8163523dc223b6932edc97cba35ca4fe9c20ce9c2559d5058",
    "owner_word_io/original-words.hepta": "5ac8d9dfee60e86841dc555bccf4786cadf6a2d4c5d15a886f6e395215b73e90",
    "owner_word_io/words.hepta": "b6178ecaa4d2ef2b5b8fe266b72c91e35a45f6b8a5042e3458c36e127f977402",
    "integrated_activation_f32/project.py": "ef1eed66c574a5ba55185081c94b3fe208f03891aaf7d1e5e88c702abd2d41be",
    "integrated_activation_f32/source-contract.json": "acbf06618a69f67ffbe24206c067881f76f037c5b7434f4ac15ed015ab672d57",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("integrated word helpers: " + message)


def regular(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "complete regular source " + str(path))
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    identity = lambda state: (state.st_dev, state.st_ino, state.st_size,
                              state.st_mtime_ns, state.st_ctime_ns)
    need(identity(before) == identity(after), "input unchanged while reading")
    return raw


def module(relative, name):
    path = RUNTIME / relative
    raw = regular(path)
    need(sha(raw) == PINS[relative], "complete original producer " + relative)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def inputs():
    need(__debug__ and not sys.flags.optimize, "unoptimized source admission")
    watched = {RUNTIME / path: regular(RUNTIME / path) for path in PINS}
    for relative, digest in PINS.items():
        need(sha(watched[RUNTIME / relative]) == digest, "immutable inherited input " + relative)
    watched[Path(__file__).resolve()] = regular(Path(__file__).resolve())
    watched[HERE / "source-contract.json"] = regular(HERE / "source-contract.json")
    contract = json.loads(watched[HERE / "source-contract.json"])
    need(contract["parent_source_sha256"] == PARENT
         and contract["source_sha256"] == CANDIDATE
         and contract["functions"] == FUNCTIONS
         and contract["changed_functions"] == sorted(CHANGED)
         and contract["inherited_inputs"] == PINS,
         "complete fixed integration contract")
    return watched


def bodies(raw):
    return module("owner_word_io/project.py", "integrated_words_original_project").bodies(raw)


def helpers():
    watched = inputs()
    old = bodies(watched[RUNTIME / "owner_word_io/original-words.hepta"])
    new = bodies(watched[RUNTIME / "owner_word_io/words.hepta"])
    need(old.keys() == new.keys() == CHANGED, "exact complete five helper definitions")
    return old, new


def apply_extension(parent):
    need(sha(parent) == PARENT, "exact complete integrated activation1027 parent")
    old, new = helpers()
    before = bodies(parent)
    need(len(before) == FUNCTIONS, "complete parent function inventory")
    rows = dict(before)
    for name in CHANGED:
        need(rows[name] == old[name], "all original helper bytes " + name)
        need(old[name].splitlines()[0] == new[name].splitlines()[0],
             "unchanged complete helper signature " + name)
        rows[name] = new[name]
    candidate = HEADER + b"".join(rows.values())
    need(sha(candidate) == CANDIDATE and len(bodies(candidate)) == FUNCTIONS,
         "sealed full candidate source and census")
    return candidate


def recover_parent(candidate):
    need(sha(candidate) == CANDIDATE, "exact complete word-unrolled1027 candidate")
    old, new = helpers()
    rows = bodies(candidate)
    need(len(rows) == FUNCTIONS, "complete candidate function census")
    for name in CHANGED:
        need(rows[name] == new[name], "all replacement helper bytes " + name)
        rows[name] = old[name]
    parent = HEADER + b"".join(rows.values())
    need(sha(parent) == PARENT and apply_extension(parent) == candidate,
         "all parent bytes restored with independent forward reconstruction")
    return parent


def verify(parent, candidate):
    watched = inputs()
    need(candidate == apply_extension(parent) and recover_parent(candidate) == parent,
         "complete forward and reverse source derivation")
    before, after = bodies(parent), bodies(candidate)
    need(list(before) == list(after)
         and {name for name in before if before[name] != after[name]} == CHANGED,
         "whole function order and every unrelated definition unchanged")
    need(all(regular(path) == raw for path, raw in watched.items()), "all projection inputs unchanged")
    return dict(schema="heptatorch.integrated-owner-word-io.source-proof.v1",
        status="PASS_SOURCE_ONLY", parent_source_sha256=PARENT,
        source_sha256=CANDIDATE, functions=FUNCTIONS, changed_functions=sorted(CHANGED),
        added_functions=[], unchanged_parent_functions=FUNCTIONS-len(CHANGED),
        complete_source_inverse_verified=True, complete_definition_order_preserved=True,
        unchanged_numerical_graph_lifetime_and_allocator_bodies=True,
        ordered_checked_byte_accesses_preserved=True,
        original_helper_sha256={name: sha(before[name]) for name in sorted(CHANGED)},
        candidate_helper_sha256={name: sha(after[name]) for name in sorted(CHANGED)},
        all_inputs_unchanged=True, native_execution_performed=False,
        historical_numerical_qualification_transferred=False,
        canonical_credit=False, full_pytorch_rewrite_complete=False)


def verify_complete(fixed858, candidate):
    parent = recover_parent(candidate)
    inherited = module("integrated_activation_f32/project.py", "integrated_words_1027_parent")
    inherited_inputs = inherited.verify_inputs()
    inherited_proof = inherited.verify_complete(fixed858, parent)
    need(inherited_proof["source_sha256"] == PARENT
         and inherited_proof["complete_source_inverse_chain_verified"],
         "complete original1027-to-fixed858 source derivation")
    result = verify(parent, candidate)
    need(all(regular(path) == raw for path, raw in inherited_inputs.items()),
         "all inherited source inputs unchanged")
    result.update(inherited_source_proof=inherited_proof,
                  complete_source_inverse_chain_verified=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "fixed858-source", "output"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    candidate = apply_extension(regular(args.parent_source))
    proof = verify_complete(regular(args.fixed858_source), candidate)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(candidate)
    (args.output/"projection.json").write_text(json.dumps(proof, indent=2, sort_keys=True)+"\n")
    subprocess.run([sys.executable, "-I", "-S", "-B", str(RUNTIME/"partition.py"),
        "--runtime", str(args.output/"aggregate.hepta"), "--name", "integrated-owner-word-io",
        "--prefix", "ownerword1027", "--output", str(args.output/"source")], check=True)
    print(json.dumps({key: proof[key] for key in ("status", "source_sha256", "functions")}), flush=True)


if __name__ == "__main__":
    main()
