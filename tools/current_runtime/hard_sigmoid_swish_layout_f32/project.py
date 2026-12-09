#!/usr/bin/env python3
"""Project native F32 Hardsigmoid/Hardswish over the complete frozen972 source."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
REPOSITORY = RUNTIME.parents[1]
PREDECESSOR = "4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
FUNCTIONS = 979
CHANGED = {"unary", "partial_apply_node", "record_body", "gradient_direct",
           "to_original_incoming_describe"}
ADDED = {"hard_sigmoid_swish_previous_unary", "hard_sigmoid_swish_previous_apply_node",
         "native_f32_hard_sigmoid_swish", "native_f32_hard_sigmoid_swish_word",
         "native_f32_hard_sigmoid_swish_backward", "native_f32_hard_sigmoid_swish_backward_word",
         "native_hard_activation_output_layout"}
KERNELS = ("unary.hepta", "forward.hepta", "backward.hepta", "words.hepta", "layout.hepta")
OPERATIONS = {"hardsigmoid": {"wire": 65543, "graph": 64},
              "hardswish": {"wire": 65544, "graph": 65}}
ENVELOPE = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary source file: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(identity(before) == identity(after), "source changed while read: " + str(path))
    need(expected is None or sha(raw) == expected, "source SHA256 changed: " + str(path))
    return raw


def pinned_file(root, relative, digest):
    need(type(relative) is str and "\\" not in relative, "canonical relative input path")
    parsed = PurePosixPath(relative)
    need(not parsed.is_absolute() and parsed.parts and str(parsed) == relative
         and not {".", ".."} & set(parsed.parts), "canonical relative input path")
    need(root.is_absolute() and root.resolve() == root and not root.is_symlink(), "canonical input root")
    path = root
    for part in parsed.parts:
        path /= part
        need(not path.is_symlink(), "source symlink refused: " + relative)
    return path, read(path, digest)


def contract():
    locked = json.loads(read(HERE / "source-contract.json"))
    need(not sys.flags.optimize, "unoptimized source admission required")
    need(locked["schema"] == "heptatorch.hard-sigmoid-swish-f32-layout-source-contract.v1"
         and locked["predecessor_sha256"] == PREDECESSOR
         and locked["predecessor_functions"] == 972
         and locked["candidate_functions"] == FUNCTIONS
         and locked["operations"] == OPERATIONS, "complete frozen972 successor contract")
    need(set(locked["kernel_files"]) == set(KERNELS), "all native kernel files must be pinned")
    need(len(locked["inherited_source_inputs"]) == 393, "all original393 native source inputs are retained")
    need(locked["target_upstream_commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
         and locked["oracle_build_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
         "target declaration source and actual reference build retain their distinct pins")
    return locked


def input_inventory():
    locked = contract()
    result = {}
    for root, key in ((REPOSITORY, "inherited_source_inputs"), (REPOSITORY, "additional_repository_inputs"),
                      (HERE, "local_inputs"), (HERE, "kernel_files")):
        for relative, digest in locked[key].items():
            path, raw = pinned_file(root, relative, digest)
            need(str(path) not in result or result[str(path)] == digest, "conflicting input role")
            result[str(path)] = sha(raw)
    result[str(HERE / "source-contract.json")] = sha(read(HERE / "source-contract.json"))
    return dict(sorted(result.items()))


def verify_inputs(repository):
    need(repository == REPOSITORY, "exact current repository root required")
    return {Path(path): read(Path(path), digest) for path, digest in input_inventory().items()}


def predecessor(parent):
    need(sha(parent) == PREDECESSOR, "exact complete972 source is the actual predecessor")
    input_inventory()
    return parent


def bodies(raw, aggregate=True):
    markers = list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw))
    need(markers and raw[:markers[0].start()] == (ENVELOPE if aggregate else b""),
         "exact complete HIA source envelope")
    result = {}
    for i, match in enumerate(markers):
        name = match[1].decode("ascii")
        end = raw.find(b"\nend\n", match.start())
        stop = markers[i + 1].start() if i + 1 < len(markers) else len(raw)
        need(end >= 0 and end + 5 == stop and name not in result,
             "complete unique function body: " + name)
        result[name] = raw[match.start():stop]
    return result


def replace(raw, before, after):
    need(before and raw.count(before) == 1, "one exact native transition anchor required")
    return raw.replace(before, after, 1)


def calls(raw):
    return {m[1].decode("ascii") for m in re.finditer(rb'call\([^\n]*\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}', raw)}


def _construct(parent, kernels):
    need(sha(parent) == PREDECESSOR, "exact complete972 predecessor source")
    old = bodies(parent)
    need(len(old) == 972 and not old.keys() & ADDED, "unextended complete972 inventory")
    for selector in (65543, 65544):
        need(('{"value":%d}' % selector).encode() not in parent, "wire selector already assigned")
    need(set(bodies(kernels, aggregate=False)) == {"unary", "partial_apply_node"} | (ADDED - {
        "hard_sigmoid_swish_previous_unary", "hard_sigmoid_swish_previous_apply_node"}),
        "complete seven-function native kernel inventory")
    changes = {
        "unary": replace(old["unary"], b"fn unary(", b"fn hard_sigmoid_swish_previous_unary("),
        "partial_apply_node": replace(old["partial_apply_node"], b"fn partial_apply_node(",
                                      b"fn hard_sigmoid_swish_previous_apply_node("),
    }
    hooks = (
        ("record_body", b"  v378:u64 = select(threshold_or_previous,v377,v363)\n", "v357",
         b"  v378:u64 = select(hard_activation_or_previous,v377,v363)\n"),
        ("gradient_direct", b"  direct_edge:bool = bool.or(v11,threshold_or_previous)\n", "v6",
         b"  direct_edge:bool = bool.or(v11,hard_activation_or_previous)\n"),
        ("to_original_incoming_describe",
         b"  owned_contribution:bool = bool.or(v352,threshold_or_previous)\n", "v311",
         b"  owned_contribution:bool = bool.or(v352,hard_activation_or_previous)\n"),
    )
    for name, before, operation, ending in hooks:
        addition = (
            '  hard_sigmoid_graph:u64 = const() {"value":64}\n'
            '  hard_swish_graph:u64 = const() {"value":65}\n'
            f'  hard_sigmoid_selected:bool = compare.eq({operation},hard_sigmoid_graph)\n'
            f'  hard_swish_selected:bool = compare.eq({operation},hard_swish_graph)\n'
            '  hard_activation_selected:bool = bool.or(hard_sigmoid_selected,hard_swish_selected)\n'
            '  hard_activation_or_previous:bool = bool.or(threshold_or_previous,hard_activation_selected)\n'
        ).encode() + ending
        changes[name] = replace(old[name], before, addition)
    source = parent
    for name, successor in changes.items():
        source = replace(source, old[name], successor)
    source += kernels
    new = bodies(source)
    need(len(new) == FUNCTIONS and new.keys() == old.keys() | ADDED, "exact complete979 inventory")
    need({name for name in old if old[name] != new[name]} == CHANGED, "only five declared native bodies change")
    inverse = source[:-len(kernels)]
    for name, successor in changes.items():
        inverse = replace(inverse, successor, old[name])
    need(inverse == parent, "complete979-to972 byte inverse")
    need(calls(source) - new.keys() == calls(parent) - old.keys(), "inherited external call domain unchanged")
    need(all(calls(new[name]) <= new.keys() for name in ADDED), "all added native calls resolve internally")
    return source


def apply_extension(parent):
    before = input_inventory()
    locked = contract()
    old = bodies(parent)
    for name, digest in locked["native_dependencies"].items():
        need(name in old and sha(old[name]) == digest, "native dependency changed: " + name)
    kernels = b"".join(read(HERE / name, locked["kernel_files"][name]) for name in KERNELS)
    source = _construct(parent, kernels)
    need(sha(source) == locked["candidate_sha256"], "sealed complete979 native source")
    need(before == input_inventory(), "all inherited and new source inputs remain unchanged")
    return source


def verify(parent, candidate):
    need(candidate == apply_extension(parent), "actual successor differs from complete source projection")
    old, new = bodies(parent), bodies(candidate)
    return dict(schema="heptatorch.hard-sigmoid-swish-f32-layout-source.v1", status="SOURCE_CHECKED_NATIVE_NOT_RUN",
                predecessor_sha256=sha(parent), source_sha256=sha(candidate), functions=FUNCTIONS,
                predecessor_functions=972, changed_functions=sorted(CHANGED), added_functions=sorted(ADDED),
                unchanged_predecessor_functions=967, whole_source_inverse_verified=True,
                function_changes={name: dict(before_sha256=sha(old[name]), after_sha256=sha(new[name]))
                                  for name in sorted(CHANGED)},
                added_function_sha256={name: sha(new[name]) for name in sorted(ADDED)},
                inherited_external_functions=sorted(calls(parent) - old.keys()),
                added_calls_resolve_internally=True, operations=OPERATIONS, dtype="F32", rank=[0, 4],
                derivative_order=1, source_inputs=input_inventory(),
                source_contract_sha256=sha(read(HERE / "source-contract.json")),
                original972_numerical_qualification_transferred=False, native_execution_performed=False,
                compiler_executed=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--expected-build", type=Path)
    args = parser.parse_args()
    parent = read(args.parent_source, PREDECESSOR)
    candidate = apply_extension(parent)
    proof = verify(parent, candidate)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(candidate)
    (args.output / "projection.json").write_text(json.dumps(proof, indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
               "--runtime", str(args.output / "aggregate.hepta"), "--name", "native-f32-hard-sigmoid-swish",
               "--prefix", "hardsigmoidswish979", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    need(read(args.parent_source, PREDECESSOR) == parent, "parent source changed")
    input_inventory()
    print(json.dumps(dict(status=proof["status"], source_sha256=sha(candidate), functions=FUNCTIONS,
                          whole_source_inverse_verified=True, native_execution_performed=False,
                          output=str(args.output)), sort_keys=True))


if __name__ == "__main__":
    main()
