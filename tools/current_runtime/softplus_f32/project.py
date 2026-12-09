#!/usr/bin/env python3
"""Add bounded native F32 Softplus to the exact actual1009 source without changing its other functions."""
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
ROOT = RUNTIME.parents[1]
PARENT = "5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7"
FIXED858 = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BASE_PROJECT = "ae047a3ad9414f49aa48db937dfcbe70f03a5f9de5fa054e0bd0f7c57501a419"
BASE_CONTRACT = "a93348e2254e511154cb3a4e15908878ad21a5874aa6d0b2fa59b84cbfb4b8b6"
FUNCTIONS = 1017
WIRE = 65549
GRAPH = 70
KERNELS = ("unary.hepta", "forward.hepta", "backward.hepta", "words.hepta", "math.hepta")
CHANGED = {"native_parameterized_elu_unary", "partial_apply_node", "record_body", "gradient_direct",
           "to_original_incoming_describe"}
ADDED = {"softplus_previous_parameterized_unary", "softplus_previous_apply_node", "native_f32_softplus",
         "native_f32_softplus_word", "native_f32_softplus_backward", "native_f32_softplus_backward_word"}
RENAMED = {"native_parameterized_elu_unary": "softplus_previous_parameterized_unary", "partial_apply_node": "softplus_previous_apply_node"}
ENVELOPE = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
HOOKS = (
    ("record_body", b"  v378:u64 = select(shrink_activation_or_previous,v377,v363)\n", "v357",
     b"  v378:u64 = select(softplus_or_previous,v377,v363)\n"),
    ("gradient_direct", b"  direct_edge:bool = bool.or(v11,shrink_activation_or_previous)\n", "v6",
     b"  direct_edge:bool = bool.or(v11,softplus_or_previous)\n"),
    ("to_original_incoming_describe",
     b"  owned_contribution:bool = bool.or(v352,shrink_activation_or_previous)\n", "v311",
     b"  owned_contribution:bool = bool.or(v352,softplus_or_previous)\n"),
)


CHANGED.add("scalar_previous_incoming_mark_preserve_targets")
ADDED.update({"native_softplus_log1p_nonnegative", "native_softplus_atanh_log"})
EXTRA_HOOKS = (
    ("to_original_incoming_describe",
     b"  elu_graph_match:bool = compare.eq(v11,elu_graph_operation)\n",
     b'  softplus_elu_graph_match:bool = compare.eq(v11,elu_graph_operation)\n'
     b'  softplus_layout_graph:u64 = const() {"value":70}\n'
     b'  softplus_layout_selected:bool = compare.eq(v11,softplus_layout_graph)\n'
     b'  elu_graph_match:bool = bool.or(softplus_elu_graph_match,softplus_layout_selected)\n'),
    ("scalar_previous_incoming_mark_preserve_targets",
     b"  v63:bool = bool.or(elu_preserve_previous,elu_preserve_selected)\n",
     b'  softplus_preserve_graph:u64 = const() {"value":70}\n'
     b'  softplus_preserve_selected:bool = compare.eq(v61,softplus_preserve_graph)\n'
     b'  softplus_preserve_or_elu:bool = bool.or(elu_preserve_selected,softplus_preserve_selected)\n'
     b'  v63:bool = bool.or(elu_preserve_previous,softplus_preserve_or_elu)\n'),
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "canonical single-link complete input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda row:(row.st_dev, row.st_ino, row.st_mode, row.st_size, row.st_mtime_ns, row.st_ctime_ns)
    need(key(before) == key(after), "input unchanged during complete read")
    need(expected is None or sha(raw) == expected, "entire source SHA256: " + str(path))
    return raw


def module(path, digest, name):
    raw = read(path, digest)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def base():
    path = RUNTIME / "canonical1009_activations/project.py"
    read(path.with_name("source-contract.json"), BASE_CONTRACT)
    return module(path, BASE_PROJECT, "softplus_fixed_actual1009_parent")


def contract():
    need(__debug__ and not sys.flags.optimize, "enabled original source assertions")
    value = json.loads(read(HERE / "source-contract.json"))
    need(value["schema"] == "heptatorch.softplus-f32.source-contract.v1"
         and value["parent_source_sha256"] == PARENT and value["parent_functions"] == 1009
         and value["candidate_functions"] == FUNCTIONS
         and value["operation"] == {"command":3, "wire":WIRE, "graph":GRAPH}
         and set(value["kernel_files"]) == set(KERNELS), "complete fixed Softplus native contract")
    return value


def verify_inputs(repository=ROOT):
    need(repository == ROOT, "one actual repository")
    value = contract()
    watched = dict(base().verify_inputs())
    watched[RUNTIME / "canonical1009_activations/project.py"] = read(
        RUNTIME / "canonical1009_activations/project.py", BASE_PROJECT)
    watched[RUNTIME / "canonical1009_activations/source-contract.json"] = read(
        RUNTIME / "canonical1009_activations/source-contract.json", BASE_CONTRACT)
    for group in ("kernel_files", "local_inputs"):
        for name, digest in value[group].items():
            relative = PurePosixPath(name)
            need(str(relative) == name and not relative.is_absolute()
                 and not {"", ".", ".."} & set(relative.parts) and "\\" not in name,
                 "canonical local source role")
            path = HERE / name
            raw = read(path, digest)
            need(path not in watched or watched[path] == raw, "one byte identity per source role")
            watched[path] = raw
    watched[HERE / "source-contract.json"] = read(HERE / "source-contract.json")
    return watched


def bodies(raw, aggregate=True):
    matches = list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)[(]", raw))
    need(matches and raw[:matches[0].start()] == (ENVELOPE if aggregate else b""),
         "complete expected source envelope")
    result = {}
    for index, item in enumerate(matches):
        name = item[1].decode()
        value = raw[item.start():matches[index+1].start() if index+1 < len(matches) else len(raw)]
        need(name not in result and value.endswith(b"end\n"), "unique complete HIA function")
        result[name] = value
    return result


def calls(raw):
    return set(name.decode() for name in re.findall(rb'["]function["]:["]([^"]+)["]', raw))


def replace(raw, before, after):
    need(before and before != after and raw.count(before) == 1, "one complete declared source site")
    return raw.replace(before, after, 1)


def addition(operation, ending):
    return (
        '  softplus_graph:u64 = const() {"value":70}\n'
        f'  softplus_selected:bool = compare.eq({operation},softplus_graph)\n'
        '  softplus_or_previous:bool = bool.or(shrink_activation_or_previous,softplus_selected)\n'
    ).encode() + ending


def kernel_bytes():
    locked = contract()
    return b"".join(read(HERE / name, locked["kernel_files"][name]) for name in KERNELS)


def construct(parent, kernels):
    need(sha(parent) == PARENT, "entire actual1009 source fixed")
    old = bodies(parent)
    need(len(old) == 1009 and not set(old) & ADDED, "all1009 original functions and unused names")
    need(b'{"value":65549}' not in parent, "unused native unary selector")
    need(b'softplus_graph' not in parent, "unused Softplus graph integration")
    expected_kernels = {"native_parameterized_elu_unary", "partial_apply_node"} | (ADDED - set(RENAMED.values()))
    need(set(bodies(kernels, aggregate=False)) == expected_kernels, "all eight complete native kernel definitions")
    changes = {name:replace(old[name], ("fn " + name + "(").encode(),
                             ("fn " + renamed + "(").encode()) for name, renamed in RENAMED.items()}
    for name, before, operation, ending in HOOKS:
        changes[name] = replace(old[name], before, addition(operation, ending))
    for name, before, after in EXTRA_HOOKS:
        changes[name] = replace(changes.get(name, old[name]), before, after)
    source = parent
    for name, successor in changes.items():
        source = replace(source, old[name], successor)
    source += kernels
    actual = bodies(source)
    need(len(actual) == FUNCTIONS and actual.keys() == old.keys() | ADDED, "all1017 complete functions")
    need({name for name in old if actual[name] != old[name]} == CHANGED, "only six declared bodies change")
    restored = source[:-len(kernels)]
    for name, successor in changes.items():
        restored = replace(restored, successor, old[name])
    need(restored == parent, "complete actual1009 byte inverse")
    need(calls(source) - actual.keys() == calls(parent) - old.keys(), "original external call domain unchanged")
    need(all(calls(actual[name]) <= actual.keys() for name in ADDED), "all added calls resolve in native source")
    return source


def recover_parent(candidate):
    kernels = kernel_bytes()
    need(candidate.endswith(kernels), "entire fixed native suffix")
    source = candidate[:-len(kernels)]
    rows = bodies(source)
    for name, renamed in RENAMED.items():
        body = rows[renamed]
        source = replace(source, body, replace(body, ("fn " + renamed + "(").encode(),
                                              ("fn " + name + "(").encode()))
    for name, before, after in reversed(EXTRA_HOOKS):
        rows = bodies(source)
        source = replace(source, rows[name], replace(rows[name], after, before))
    for name, before, operation, ending in reversed(HOOKS):
        rows = bodies(source)
        source = replace(source, rows[name], replace(rows[name], addition(operation, ending), before))
    need(sha(source) == PARENT and construct(source, kernels) == candidate,
         "complete inverse and independent reconstruction of every original byte")
    return source


def apply_extension(parent):
    value = construct(parent, kernel_bytes())
    need(sha(value) == contract()["candidate_source_sha256"], "sealed complete candidate source")
    return value


def verify_parent(parent, candidate):
    need(candidate == apply_extension(parent) and recover_parent(candidate) == parent,
         "complete forward and inverse source equality")
    old, actual = bodies(parent), bodies(candidate)
    return dict(schema="heptatorch.softplus-f32.source-proof.v1", status="PASS_SOURCE_ONLY",
        parent_source_sha256=sha(parent), source_sha256=sha(candidate), functions=FUNCTIONS,
        parent_functions=1009, changed_functions=sorted(CHANGED), added_functions=sorted(ADDED),
        original_functions_unchanged=sum(old[name] == actual[name] for name in old),
        changed_original_function_sha256={name:sha(old[name]) for name in sorted(CHANGED)},
        complete_parent_byte_inverse=True, operation={"command":3, "wire":WIRE, "graph":GRAPH},
        source_contract_sha256=sha(read(HERE / "source-contract.json")),
        native_execution_performed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)


def project(fixed858):
    need(sha(fixed858) == FIXED858, "complete fixed858 source")
    return apply_extension(base().project(fixed858))


def verify_complete(fixed858, candidate):
    parent = recover_parent(candidate)
    inherited = base().verify_complete(fixed858, parent)
    need(inherited["complete_source_inverse_chain_verified"], "complete inherited fixed858-to1009 proof")
    result = verify_parent(parent, candidate)
    result.update(inherited1009_source_proof=inherited, complete_source_inverse_chain_verified=True)
    return result


def verify_source(candidate, bind):
    watched = verify_inputs()
    for path, raw in watched.items():
        need(bind(path, sha(raw)) == raw, "full physically bound successor source")
    parent = recover_parent(candidate)
    proof = verify_parent(parent, candidate)
    original800, inherited = base().verify_source(parent, bind)
    need(inherited["whole_actual_to_original800_source_chain_verified"]
         and inherited["source_sha256"] == PARENT, "complete exact1009-to-original800 ancestry")
    for path, raw in watched.items():
        need(read(path) == bind(path, sha(raw)) == raw, "all complete sources reread unchanged")
    proof.update(inherited1009_source_proof=inherited,
        whole_actual_to_original800_source_chain_verified=True,
        canonical800_source_sha256=sha(original800), historical_native_PASS_transferred=False)
    return original800, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "fixed858-source", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    watched = verify_inputs()
    parent = read(args.parent_source.resolve(strict=True), PARENT)
    fixed = read(args.fixed858_source.resolve(strict=True), FIXED858)
    candidate = apply_extension(parent)
    proof = verify_complete(fixed, candidate)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(candidate)
    (args.output / "projection.json").write_text(json.dumps(proof, sort_keys=True, indent=2) + "\n")
    subprocess.run([sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
        "--runtime", str(args.output / "aggregate.hepta"), "--name", "native-softplus-f32",
        "--prefix", "softplus1017", "--output", str(args.output / "source")], check=True)
    need(all(read(path) == raw for path, raw in watched.items()), "all projection sources unchanged")
    print(json.dumps(dict(status=proof["status"], source_sha256=sha(candidate), functions=FUNCTIONS)), flush=True)


if __name__ == "__main__":
    main()
