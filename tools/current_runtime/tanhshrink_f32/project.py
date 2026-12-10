#!/usr/bin/env python3
"""Add bounded native F32 Tanhshrink to the exact actual1027 source while preserving every other original function."""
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
PARENT = "43ac7a862950364431fa48dac5147676fdb6288b46a213d805499672dc45b5e4"
FIXED858 = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BASE_PROJECT = "ef1eed66c574a5ba55185081c94b3fe208f03891aaf7d1e5e88c702abd2d41be"
BASE_CONTRACT = "acbf06618a69f67ffbe24206c067881f76f037c5b7434f4ac15ed015ab672d57"
FUNCTIONS = 1036
WIRE = 65552
GRAPH = 73
KERNELS = ("unary.hepta", "forward.hepta", "backward.hepta", "words.hepta", "merge.hepta")
CHANGED = {"unary", "partial_apply_node", "gradient_direct",
           "to_original_incoming_describe", "scalar_previous_incoming_mark_preserve_targets", "incoming_merge_edge"}
ADDED = {"tanhshrink_previous_unary", "tanhshrink_previous_apply_node", "native_f32_tanhshrink",
         "native_f32_tanhshrink_tanh_word", "native_f32_tanhshrink_backward", "native_f32_tanhshrink_backward_word",
         "tanhshrink_previous_incoming_merge_edge", "native_tanhshrink_merge_layout",
         "native_tanhshrink_incoming_channels_last"}
RENAMED = {"unary": "tanhshrink_previous_unary", "partial_apply_node": "tanhshrink_previous_apply_node",
           "incoming_merge_edge": "tanhshrink_previous_incoming_merge_edge"}
ENVELOPE = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
HOOKS = (
    ("gradient_direct", b"  direct_edge:bool = bool.or(v11,silu_or_previous)\n", "v6",
     b"  direct_edge:bool = bool.or(v11,tanhshrink_or_previous)\n"),
    ("to_original_incoming_describe",
     b"  owned_contribution:bool = bool.or(v352,silu_or_previous)\n", "v311",
     b"  owned_contribution:bool = bool.or(v352,tanhshrink_or_previous)\n"),
)

EXTRA_HOOKS = (
    ("to_original_incoming_describe",
     b"  v24:bool = bool.or(v20,v23)\n",
     b'  tanhshrink_alias_graph:u64 = const() {"value":73}\n'
     b'  tanhshrink_alias_selected:bool = compare.eq(v11,tanhshrink_alias_graph)\n'
     b'  tanhshrink_first_edge:bool = bool.and(tanhshrink_alias_selected,v22)\n'
     b'  tanhshrink_previous_alias:bool = bool.or(v20,v23)\n'
     b'  v24:bool = bool.or(tanhshrink_previous_alias,tanhshrink_first_edge)\n'),
    ("to_original_incoming_describe",
     b"  silu_or_elu_layout:bool = bool.or(elu_graph_match,silu_layout_match)\n",
     b'  tanhshrink_layout_graph:u64 = const() {"value":73}\n'
     b'  tanhshrink_layout_match:bool = compare.eq(v11,tanhshrink_layout_graph)\n'
     b'  tanhshrink_secondary:bool = compare.ne(v3,v6)\n'
     b'  tanhshrink_layout_selected:bool = bool.and(tanhshrink_layout_match,tanhshrink_secondary)\n'
     b'  tanhshrink_or_silu_layout:bool = bool.or(silu_layout_match,tanhshrink_layout_selected)\n'
     b'  silu_or_elu_layout:bool = bool.or(elu_graph_match,tanhshrink_or_silu_layout)\n'),
    ("scalar_previous_incoming_mark_preserve_targets",
     b"  v63:bool = bool.or(leaky_preserve_previous,leaky_preserve_selected)\n",
     b'  tanhshrink_preserve_previous:bool = bool.or(leaky_preserve_previous,leaky_preserve_selected)\n'
     b'  tanhshrink_preserve_graph:u64 = const() {"value":73}\n'
     b'  tanhshrink_preserve_selected:bool = compare.eq(v61,tanhshrink_preserve_graph)\n'
     b'  v63:bool = bool.or(tanhshrink_preserve_previous,tanhshrink_preserve_selected)\n'),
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
    path = RUNTIME / "integrated_activation_f32/project.py"
    read(path.with_name("source-contract.json"), BASE_CONTRACT)
    return module(path, BASE_PROJECT, "tanhshrink_fixed_actual1027_parent")


def contract():
    need(__debug__ and not sys.flags.optimize, "enabled original source assertions")
    value = json.loads(read(HERE / "source-contract.json"))
    need(value["schema"] == "heptatorch.tanhshrink-f32.source-contract.v1"
         and value["parent_source_sha256"] == PARENT and value["parent_functions"] == 1027
         and value["candidate_functions"] == FUNCTIONS
         and value["operation"] == {"command":3, "wire":WIRE, "graph":GRAPH}
         and set(value["kernel_files"]) == set(KERNELS), "complete fixed Tanhshrink native contract")
    return value


def verify_inputs(repository=ROOT):
    need(repository == ROOT, "one actual repository")
    value = contract()
    watched = dict(base().verify_inputs())
    watched[RUNTIME / "integrated_activation_f32/project.py"] = read(
        RUNTIME / "integrated_activation_f32/project.py", BASE_PROJECT)
    watched[RUNTIME / "integrated_activation_f32/source-contract.json"] = read(
        RUNTIME / "integrated_activation_f32/source-contract.json", BASE_CONTRACT)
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
        '  tanhshrink_graph:u64 = const() {"value":73}\n'
        f'  tanhshrink_selected:bool = compare.eq({operation},tanhshrink_graph)\n'
        '  tanhshrink_or_previous:bool = bool.or(silu_or_previous,tanhshrink_selected)\n'
    ).encode() + ending


def kernel_bytes():
    locked = contract()
    return b"".join(read(HERE / name, locked["kernel_files"][name]) for name in KERNELS)


def construct(parent, kernels):
    need(sha(parent) == PARENT, "entire actual1027 source fixed")
    old = bodies(parent)
    need(len(old) == 1027 and not set(old) & ADDED, "all1027 original functions and unused names")
    need(b'{"value":65552}' not in parent, "unused native unary selector")
    need(b'tanhshrink_graph' not in parent, "unused Tanhshrink graph integration")
    expected_kernels = set(RENAMED) | (ADDED - set(RENAMED.values()))
    need(set(bodies(kernels, aggregate=False)) == expected_kernels, "all nine complete native kernel definitions")
    for name, body in bodies(kernels, aggregate=False).items():
        header = re.fullmatch(rb"fn [A-Za-z_][A-Za-z_0-9]*[(]([^)]*)[)].* entry[(]([^)]*)[)]", body.splitlines()[0])
        need(header is not None, "complete native function entry signature: " + name)
        entries = re.findall(rb"(?m)^block " + re.escape(header[2]) + rb"[(]([^)]*)[)]\n", body)
        need(entries == [header[1]], "native entry parameters exactly match function signature: " + name)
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
    need(len(actual) == FUNCTIONS and actual.keys() == old.keys() | ADDED, "all1036 complete functions")
    need({name for name in old if actual[name] != old[name]} == CHANGED, "only six declared bodies change")
    restored = source[:-len(kernels)]
    for name, successor in changes.items():
        restored = replace(restored, successor, old[name])
    need(restored == parent, "complete actual1027 byte inverse")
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
    return dict(schema="heptatorch.tanhshrink-f32.source-proof.v1", status="PASS_SOURCE_ONLY",
        parent_source_sha256=sha(parent), source_sha256=sha(candidate), functions=FUNCTIONS,
        parent_functions=1027, changed_functions=sorted(CHANGED), added_functions=sorted(ADDED),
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
    need(inherited["complete_source_inverse_chain_verified"], "complete inherited fixed858-to1027 proof")
    result = verify_parent(parent, candidate)
    result.update(inherited1027_source_proof=inherited, complete_source_inverse_chain_verified=True)
    return result


def verify_source(candidate, bind):
    watched = verify_inputs()
    for path, raw in watched.items():
        need(bind(path, sha(raw)) == raw, "full physically bound successor source")
    parent = recover_parent(candidate)
    proof = verify_parent(parent, candidate)
    original800, inherited = base().verify_source(parent, bind)
    need(inherited["whole_actual_to_original800_source_chain_verified"]
         and inherited["source_sha256"] == PARENT, "complete exact1027-to-original800 ancestry")
    for path, raw in watched.items():
        need(read(path) == bind(path, sha(raw)) == raw, "all complete sources reread unchanged")
    proof.update(inherited1027_source_proof=inherited,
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
        "--runtime", str(args.output / "aggregate.hepta"), "--name", "native-tanhshrink-f32",
        "--prefix", "tanhshrink" + str(FUNCTIONS), "--output", str(args.output / "source")], check=True)
    need(all(read(path) == raw for path, raw in watched.items()), "all projection sources unchanged")
    print(json.dumps(dict(status=proof["status"], source_sha256=sha(candidate), functions=FUNCTIONS)), flush=True)


if __name__ == "__main__":
    main()
