#!/usr/bin/env python3
"""Integrate the frozen Hard979 layout repair into the complete1006 runtime."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
REPOSITORY = RUNTIME.parents[1]
ENVELOPE = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
PARENT = "7e9961fa00b91ce3af717c1b06765623dea308bc106d3f3a7ee0c5bf76e74648"
ANCESTOR972 = "4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
FIXED858 = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
HARD979 = "96df054b083da006fee88bf0a81d9d5f02c2171b8583c12a788ec489826453d8"
PARENT_PROJECT = "7fdb221e4dce95f0514ab3bb9b98fd07df1a3edafeb931ce612a28c9dbe26d62"
HARD_PROJECT = "745d12fffafc6231fa9f0907831dbb5f1faa00c14a1c26aeddcaa03126528a8a"
HARD_CONTRACT = "e88de9aa89c19a08e2e98ba6947f970f79623c743fe5bc9c9fe93d2f467605a7"
FORWARD = "native_f32_hard_sigmoid_swish"
LAYOUT = "native_hard_activation_output_layout"
NUMERICAL_BODIES = (
    FORWARD, "native_f32_hard_sigmoid_swish_backward",
    "native_f32_hard_sigmoid_swish_word", "native_f32_hard_sigmoid_swish_backward_word",
)
FUNCTIONS = 1007


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def read(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path,
         "canonical physical input required: " + str(path))
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary single-link input required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(identity(before) == identity(after), "input changed while read: " + str(path))
    need(expected is None or sha(raw) == expected, "input SHA256 changed: " + str(path))
    return raw


def module(path, expected, role):
    raw = read(path, expected)
    spec = importlib.util.spec_from_file_location("canonical1007_" + role, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def parent_module():
    return module(RUNTIME / "canonical1006_activations/project.py", PARENT_PROJECT, "parent")


def hard_module():
    read(RUNTIME / "hard_sigmoid_swish_layout_f32/source-contract.json", HARD_CONTRACT)
    return module(RUNTIME / "hard_sigmoid_swish_layout_f32/project.py", HARD_PROJECT, "hard979")


def bodies(raw):
    matches = list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw))
    need(matches and raw[:matches[0].start()] == ENVELOPE, "complete exact aggregate envelope")
    result = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(raw)
        name = match[1].decode("ascii")
        terminator = raw.find(b"\nend\n", match.start())
        need(name not in result and terminator >= 0 and terminator + 5 == end,
             "complete unique function body: " + name)
        result[name] = raw[match.start():end]
    return result


def calls(raw):
    return {match[1].decode("ascii") for match in re.finditer(
        rb'call\([^\n]*\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}', raw)}


def contract():
    need(__debug__ and not sys.flags.optimize, "unoptimized source admission required")
    result = json.loads(read(HERE / "source-contract.json"))
    need(result["schema"] == "heptatorch.canonical1007-activations.source-contract.v1"
         and result["parent_sha256"] == PARENT and result["parent_functions"] == 1006
         and result["functions"] == FUNCTIONS and result["hard979_source_sha256"] == HARD979
         and result["changed_functions"] == [FORWARD] and result["added_functions"] == [LAYOUT]
         and result["parent_project_sha256"] == PARENT_PROJECT
         and result["hard_project_sha256"] == HARD_PROJECT
         and result["hard_contract_sha256"] == HARD_CONTRACT,
         "complete immutable1007 layout successor contract")
    return result


def input_inventory():
    locked = contract()
    result = {}
    for producer in (parent_module(), hard_module()):
        for path, digest in producer.input_inventory().items():
            need(path not in result or result[path] == digest, "conflicting inherited source identity")
            result[path] = sha(read(Path(path), digest))
    for relative, digest in locked["repository_inputs"].items():
        parsed = PurePosixPath(relative)
        need(not parsed.is_absolute() and str(parsed) == relative
             and parsed.parts and not {".", ".."} & set(parsed.parts), "canonical repository input path")
        path = REPOSITORY / relative
        result[str(path)] = sha(read(path, digest))
    for relative, digest in locked["local_inputs"].items():
        parsed = PurePosixPath(relative)
        need(not parsed.is_absolute() and str(parsed) == relative
             and parsed.parts and not {".", ".."} & set(parsed.parts), "canonical local input path")
        path = HERE / relative
        result[str(path)] = sha(read(path, digest))
    result[str(HERE / "source-contract.json")] = sha(read(HERE / "source-contract.json"))
    return dict(sorted(result.items()))


def verify_inputs(repository=REPOSITORY):
    need(repository == REPOSITORY, "exact current repository required")
    return {Path(path): read(Path(path), digest) for path, digest in input_inventory().items()}


def _assemble(parent, repaired_hard):
    """Pure complete-source composition; no execution qualification is transferred."""
    need(sha(parent) == PARENT and sha(repaired_hard) == HARD979,
         "exact complete1006 parent and original979 layout component")
    previous, hard = bodies(parent), bodies(repaired_hard)
    need(len(previous) == 1006 and len(hard) == 979 and LAYOUT not in previous,
         "complete parent/component inventories")
    old_route = b'call(sl,yl,xl) {"function":"native_clamp_empty_layout"}'
    new_route = b'call(sl,yl,xl) {"function":"native_hard_activation_output_layout"}'
    need(previous[FORWARD].count(old_route) == 1
         and previous[FORWARD].replace(old_route, new_route, 1) == hard[FORWARD],
         "Hard979 changes only the one declared native layout call")
    for name in NUMERICAL_BODIES[1:]:
        need(previous[name] == hard[name], "original Hard numerical/backward body must be identical: " + name)
    rows = dict(previous)
    rows[FORWARD] = hard[FORWARD]
    rows[LAYOUT] = hard[LAYOUT]
    candidate = ENVELOPE + b"".join(rows.values())
    need(len(rows) == FUNCTIONS and list(rows)[:-1] == list(previous)
         and list(rows)[-1] == LAYOUT, "all1006 names/order retained plus one layout function")
    need({name for name in previous if rows[name] != previous[name]} == {FORWARD},
         "exactly one parent function changes;1005 remain byte identical")
    need(calls(candidate) - rows.keys() == calls(parent) - previous.keys()
         and calls(rows[LAYOUT]) <= rows.keys(), "native call domain and internal layout dependencies")
    restored = dict(rows)
    del restored[LAYOUT]
    restored[FORWARD] = previous[FORWARD]
    need(ENVELOPE + b"".join(restored.values()) == parent, "complete1007-to1006 byte inverse")
    return candidate, dict(
        schema="heptatorch.canonical1007-activations.source.v1",
        status="SOURCE_CHECKED_NATIVE_NOT_RUN", parent_sha256=PARENT,
        source_sha256=sha(candidate), functions=FUNCTIONS, parent_functions=1006,
        changed_functions=[FORWARD], added_functions=[LAYOUT], unchanged_parent_functions=1005,
        function_change=dict(before_sha256=sha(previous[FORWARD]), after_sha256=sha(rows[FORWARD])),
        layout_sha256=sha(rows[LAYOUT]), hard979_source_sha256=HARD979,
        all_hard_numeric_bodies_match979=True, hard_numeric_body_sha256={name: sha(rows[name]) for name in NUMERICAL_BODIES},
        inherited_external_calls=sorted(calls(parent) - previous.keys()),
        all_added_calls_internal=True, whole_source_inverse_verified=True,
        native_execution_performed=False, compiler_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False,
        existing_elu_overlap_backward_failure_repaired=False,
    )


def recover_parent(candidate):
    locked = contract()
    need(sha(candidate) == locked["source_sha256"], "complete sealed1007 aggregate required")
    rows = bodies(candidate)
    need(len(rows) == FUNCTIONS and list(rows)[-1] == LAYOUT
         and sha(rows[LAYOUT]) == locked["layout_sha256"]
         and sha(rows[FORWARD]) == locked["forward_sha256"], "exact successor body identities/order")
    old_forward = read(RUNTIME / "hard_sigmoid_swish_f32/forward.hepta", locked["original_forward_sha256"])
    del rows[LAYOUT]
    rows[FORWARD] = old_forward
    parent = ENVELOPE + b"".join(rows.values())
    need(sha(parent) == PARENT, "every original1006 byte must be recovered")
    return parent


def apply_extension(parent):
    watched = verify_inputs()
    previous = parent_module()
    ancestor = previous.recover_parent(parent)
    need(sha(ancestor) == ANCESTOR972 and previous.apply_extension(ancestor) == parent,
         "complete actual1006 component reconstruction")
    hard = hard_module().apply_extension(ancestor)
    candidate, proof = _assemble(parent, hard)
    locked = contract()
    need(proof["source_sha256"] == locked["source_sha256"]
         and proof["layout_sha256"] == locked["layout_sha256"]
         and proof["function_change"]["after_sha256"] == locked["forward_sha256"],
         "complete sealed1007 source")
    need(recover_parent(candidate) == parent, "public complete1007 inverse")
    need(all(read(path) == raw for path, raw in watched.items()), "all original inputs remain unchanged")
    return candidate


def verify(parent, candidate):
    need(candidate == apply_extension(parent), "actual1007 aggregate differs from complete source projection")
    ancestor = parent_module().recover_parent(parent)
    _, proof = _assemble(parent, hard_module().apply_extension(ancestor))
    proof.update(source_inputs=input_inventory(), source_contract_sha256=sha(read(HERE / "source-contract.json")))
    return proof


def predecessor(parent972):
    """The original Hard1044 refusal controls execute the unextended972 image."""
    need(sha(parent972) == ANCESTOR972, "original actual972 Hard refusal predecessor")
    return parent972


def verify_hard_gate(parent972, candidate):
    """Adapt source admission only; the original1044 numerical assertions remain."""
    predecessor(parent972)
    parent1006 = recover_parent(candidate)
    need(parent_module().recover_parent(parent1006) == parent972,
         "Hard1044 uses the exact972 ancestor of the complete1007 image")
    return verify(parent1006, candidate)


def project(fixed858):
    need(sha(fixed858) == FIXED858, "exact complete fixed858 source")
    return apply_extension(parent_module().project(fixed858))


def verify_complete(fixed858, candidate):
    parent = recover_parent(candidate)
    inherited = parent_module().verify_complete(fixed858, parent)
    proof = verify(parent, candidate)
    need(inherited["complete_source_inverse_chain_verified"], "complete fixed858-to1006 ancestry")
    proof.update(inherited1006_source_proof=inherited, complete_source_inverse_chain_verified=True,
                 complete_fixed858_to1007_source_chain_verified=True)
    return proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=lambda x: Path(x).resolve(strict=True), required=True)
    parser.add_argument("--fixed858-source", type=lambda x: Path(x).resolve(strict=True), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    parent, fixed = read(args.parent_source, PARENT), read(args.fixed858_source, FIXED858)
    candidate = apply_extension(parent)
    proof = verify_complete(fixed, candidate)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(candidate)
    (args.output / "projection.json").write_text(json.dumps(proof, sort_keys=True, indent=2) + "\n")
    subprocess.run([sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
        "--runtime", str(args.output / "aggregate.hepta"), "--name", "canonical1007-activations",
        "--prefix", "canonical1007", "--output", str(args.output / "source")], check=True)
    need(read(args.parent_source, PARENT) == parent and read(args.fixed858_source, FIXED858) == fixed,
         "complete original parent artifacts unchanged")
    input_inventory()
    print(json.dumps({key: proof[key] for key in ("status", "source_sha256", "functions",
        "whole_source_inverse_verified", "complete_source_inverse_chain_verified")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
