#!/usr/bin/env python3
"""Compose the exact Mish v2 native bodies onto frozen ownership/layout1056."""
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
PARENT = "01c20e8721ed19e1d27f04533df1187d2834b3326a4572aaddaed8c92e3ac566"
PARENT_DIRECTORY = "integrated_activation1052_ownership_layout"
FIXED858 = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BASE_PROJECT = "57cc28641af29754d0dc552aa1c15918c92929b0515cc8a7dc6ed5f282474670"
BASE_CONTRACT = "65d071e16b3dac054f0277a1c65df4634324dfde1a0baaaac74e4b94f2ba6680"
PARENT_BUILD = "ad265e17b391a0849e31cc5a8ac4b77aaa0f363f3994dce8dcc6e08785a3771d"
MISH_PROJECT = "2d692a2baa7f8a8a5f1a3a375a010292fca01d6e801a6f0562432c8c7fda2d87"
MISH_CONTRACT = "8b9c218d9742bf5cda90c901d5f2aa80518a300c4c18956a905c06e551313b1b"
MISH_SOURCE = "d20cd6c982eb3baefe7987592c51a31e9df51b4812cee0e6894313e407fcee4b"
FUNCTIONS = 1063
LOCAL = ("project.py", "source_controls.py", "seal.py", "build_pair.py",
         "build-driver-derivation.json")
BUILD_REPLACEMENTS = (
    ("integrated_ownership_layout1056_cold_projection", "integrated_activation1063_cold_projection"),
    ("integrated_ownership_layout1056_original_build_admission", "integrated_activation1063_original_build_admission"),
    ("heptatorch.integrated-activation1052-ownership-layout.two-cold.v1",
     "heptatorch.integrated-activation1063.two-cold.v1"),
    ("\"--fixed858-source\",args.fixed858_source,\"--output\",args.output/\"source-controls.json\"],1800)",
     "\"--fixed858-source\",args.fixed858_source,\"--output\",args.output/\"source-controls.json\"],7200)"),
)
_MODULES = {}
WIRE = 65553
GRAPH = 74
KERNELS = ("unary.hepta", "forward.hepta", "backward.hepta", "words.hepta")
CHANGED = {"unary", "partial_apply_node", "record_body", "gradient_direct",
           "to_original_incoming_describe", "scalar_previous_incoming_mark_preserve_targets"}
ADDED = {"mish_previous_unary", "mish_previous_apply_node", "native_f32_mish",
         "native_f32_mish_word", "native_f32_mish_backward", "native_f32_mish_backward_word", "native_f32_mish_tanh_word"}
RENAMED = {"unary": "mish_previous_unary", "partial_apply_node": "mish_previous_apply_node"}
ENVELOPE = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
HOOKS = (
    ("record_body", b"  v378:u64 = select(softsign_or_previous,v377,v363)\n", "v357",
     "softsign_or_previous", b"  v378:u64 = select(mish_or_previous,v377,v363)\n"),
    ("gradient_direct", b"  direct_edge:bool = bool.or(v11,tanhshrink_or_previous)\n", "v6",
     "tanhshrink_or_previous", b"  direct_edge:bool = bool.or(v11,mish_or_previous)\n"),
    ("to_original_incoming_describe",
     b"  owned_contribution:bool = bool.or(v352,tanhshrink_or_previous)\n", "v311",
     "tanhshrink_or_previous", b"  owned_contribution:bool = bool.or(v352,mish_or_previous)\n"),
)
EXTRA_HOOKS = (
    ("to_original_incoming_describe",
     b"  silu_or_elu_layout:bool = bool.or(elu_graph_match,tanhshrink_or_silu_layout)\n",
     b'  mish_layout_graph:u64 = const() {"value":74}\n'
     b'  mish_layout_selected:bool = compare.eq(lgo,mish_layout_graph)\n'
     b'  mish_or_tanhshrink_layout:bool = bool.or(tanhshrink_or_silu_layout,mish_layout_selected)\n'
     b'  silu_or_elu_layout:bool = bool.or(elu_graph_match,mish_or_tanhshrink_layout)\n'),
    ("scalar_previous_incoming_mark_preserve_targets",
     b"  v63:bool = bool.or(tanhshrink_preserve_previous,tanhshrink_preserve_selected)\n",
     b'  mish_preserve_previous:bool = bool.or(tanhshrink_preserve_previous,tanhshrink_preserve_selected)\n'
     b'  mish_preserve_graph:u64 = const() {"value":74}\n'
     b'  mish_preserve_selected:bool = compare.eq(v61,mish_preserve_graph)\n'
     b'  v63:bool = bool.or(mish_preserve_previous,mish_preserve_selected)\n'),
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
    path = RUNTIME / PARENT_DIRECTORY / "project.py"
    read(path.with_name("source-contract.json"), BASE_CONTRACT)
    if "parent" not in _MODULES:
        _MODULES["parent"] = module(path, BASE_PROJECT, "mish1063_frozen_ownership_layout1056")
    return _MODULES["parent"]


def mish_component():
    path = RUNTIME / "mish_f32/project.py"
    read(path.with_name("source-contract.json"), MISH_CONTRACT)
    if "mish" not in _MODULES:
        _MODULES["mish"] = module(path, MISH_PROJECT, "mish1063_frozen_mish_v2")
    need(_MODULES["mish"].contract()["candidate_source_sha256"] == MISH_SOURCE,
         "entire frozen standalone Mish v2 source contract")
    return _MODULES["mish"]


def function_count():
    return FUNCTIONS


def source_sha256():
    return contract()["candidate_source_sha256"]


def contract():
    need(__debug__ and not sys.flags.optimize and sys.version_info[:2] == (3, 12),
         "fixed unoptimized CPython3.12 source driver")
    value = json.loads(read(HERE / "source-contract.json"))
    need(value["schema"] == "heptatorch.integrated-activation1063.source-contract.v1"
         and value["parent_source_sha256"] == PARENT and value["parent_functions"] == 1056
         and value["candidate_functions"] == FUNCTIONS
         and value["operation"] == {"command":3, "wire":WIRE, "graph":GRAPH}
         and value["parent_project_sha256"] == BASE_PROJECT
         and value["parent_contract_sha256"] == BASE_CONTRACT
         and value["mish_project_sha256"] == MISH_PROJECT
         and value["mish_contract_sha256"] == MISH_CONTRACT
         and value["mish_standalone_source_sha256"] == MISH_SOURCE
         and value["changed_functions"] == sorted(CHANGED)
         and value["added_functions"] == sorted(ADDED)
         and set(value["kernel_files"]) == set(KERNELS)
         and set(value["local_inputs"]) == set(LOCAL),
         "complete fixed integrated1063 native source contract")
    return value


def verify_build_driver(watched):
    path = RUNTIME / PARENT_DIRECTORY / "build_pair.py"
    original = read(path, PARENT_BUILD)
    watched[path] = original
    derived = watched[HERE / "build_pair.py"]
    record = json.loads(watched[HERE / "build-driver-derivation.json"])
    expected = original
    for before, after in BUILD_REPLACEMENTS:
        expected = replace(expected, before.encode(), after.encode())
    need(expected == derived and record["original_sha256"] == sha(original)
         and record["derived_sha256"] == sha(derived)
         and record["replacements"] == [dict(before=x, after=y) for x, y in BUILD_REPLACEMENTS],
         "entire original two-cold driver preserved except three labels and source-only deadline")
    for before, after in reversed(BUILD_REPLACEMENTS):
        derived = replace(derived, after.encode(), before.encode())
    need(derived == original, "entire original two-cold driver inverse")


def verify_inputs(repository=ROOT):
    need(repository == ROOT, "one actual repository")
    value = contract()
    watched = dict(base().verify_inputs())
    for path, raw in mish_component().verify_inputs().items():
        need(path not in watched or watched[path] == raw, "one complete component input identity")
        watched[path] = raw
    for directory, name, digest in (
        (PARENT_DIRECTORY, "project.py", BASE_PROJECT),
        (PARENT_DIRECTORY, "source-contract.json", BASE_CONTRACT),
        ("mish_f32", "project.py", MISH_PROJECT),
        ("mish_f32", "source-contract.json", MISH_CONTRACT),
    ):
        path = RUNTIME / directory / name
        watched[path] = read(path, digest)
    for group in ("kernel_files", "local_inputs"):
        for name, digest in value[group].items():
            relative = PurePosixPath(name)
            need(str(relative) == name and not relative.is_absolute()
                 and not {"", ".", ".."} & set(relative.parts) and "\\\\" not in name,
                 "canonical local source role")
            path = HERE / name
            raw = read(path, digest)
            need(path not in watched or watched[path] == raw, "one byte identity per source role")
            watched[path] = raw
    watched[HERE / "source-contract.json"] = read(HERE / "source-contract.json")
    verify_build_driver(watched)
    need(kernel_bytes() == mish_component().kernel_bytes(),
         "entire four source files identical to frozen Mish v2")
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


def addition(operation, previous, ending):
    return (
        '  mish_graph:u64 = const() {"value":74}\n'
        f'  mish_selected:bool = compare.eq({operation},mish_graph)\n'
        f'  mish_or_previous:bool = bool.or({previous},mish_selected)\n'
    ).encode() + ending


def kernel_bytes():
    locked = mish_component().contract()
    return b"".join(read(HERE / name, locked["kernel_files"][name]) for name in KERNELS)


def construct(parent, kernels):
    need(sha(parent) == PARENT, "entire ownership/layout1056 source fixed")
    need(kernels == kernel_bytes(), "entire unchanged frozen Mish v2 kernel bytes")
    old = bodies(parent)
    need(len(old) == 1056 and not set(old) & ADDED, "all1056 original functions and unused names")
    need(b'{"value":65553}' not in parent, "unused native unary selector")
    need(b'mish_graph' not in parent, "unused Mish graph integration")
    expected_kernels = {"unary", "partial_apply_node"} | (ADDED - set(RENAMED.values()))
    need(set(bodies(kernels, aggregate=False)) == expected_kernels, "all seven complete native kernel definitions")
    changes = {name:replace(old[name], ("fn " + name + "(").encode(),
                             ("fn " + renamed + "(").encode()) for name, renamed in RENAMED.items()}
    for name, before, operation, previous, ending in HOOKS:
        changes[name] = replace(old[name], before, addition(operation, previous, ending))
    for name, before, after in EXTRA_HOOKS:
        changes[name] = replace(changes.get(name, old[name]), before, after)
    source = parent
    for name, successor in changes.items():
        source = replace(source, old[name], successor)
    source += kernels
    actual = bodies(source)
    need(len(actual) == FUNCTIONS and actual.keys() == old.keys() | ADDED, "all1063 complete functions")
    need({name for name in old if actual[name] != old[name]} == CHANGED, "only six declared bodies change")
    restored = source[:-len(kernels)]
    for name, successor in changes.items():
        restored = replace(restored, successor, old[name])
    need(restored == parent, "complete ownership/layout1056 byte inverse")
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
    for name, before, operation, previous, ending in reversed(HOOKS):
        rows = bodies(source)
        source = replace(source, rows[name], replace(rows[name], addition(operation, previous, ending), before))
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
    return dict(schema="heptatorch.integrated-activation1063.source-proof.v1", status="PASS_SOURCE_ONLY",
        parent_source_sha256=sha(parent), source_sha256=sha(candidate), functions=FUNCTIONS,
        parent_functions=1056, changed_functions=sorted(CHANGED), added_functions=sorted(ADDED),
        original_functions_unchanged=sum(old[name] == actual[name] for name in old),
        changed_original_function_sha256={name:sha(old[name]) for name in sorted(CHANGED)},
        complete_parent_byte_inverse=True, operation={"command":3, "wire":WIRE, "graph":GRAPH},
        source_contract_sha256=sha(read(HERE / "source-contract.json")),
        mish_component_source_sha256=MISH_SOURCE, mish_component_contract_sha256=MISH_CONTRACT,
        complete_mish_v2_kernel_bytes_preserved=True,
        mish_kernel_body_sha256={name:sha(actual[name]) for name in sorted(ADDED-set(RENAMED.values()))},
        parent_dispatch_bodies_preserved_under_aliases=True,
        ownership_and_mul_layout_helper_bodies_unchanged=True,
        native_execution_performed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)


def project(fixed858):
    need(sha(fixed858) == FIXED858, "complete fixed858 source")
    return apply_extension(base().project(fixed858))


def verify_complete(fixed858, candidate):
    parent = recover_parent(candidate)
    inherited = base().verify_complete(fixed858, parent)
    need(inherited["complete_source_inverse_chain_verified"], "complete inherited fixed858-to1056 proof")
    result = verify_parent(parent, candidate)
    result.update(inherited1056_source_proof=inherited, complete_source_inverse_chain_verified=True)
    return result


def verify_source(candidate, bind):
    watched = verify_inputs()
    for path, raw in watched.items():
        need(bind(path, sha(raw)) == raw, "full physically bound successor source")
    parent = recover_parent(candidate)
    proof = verify_parent(parent, candidate)
    original800, inherited = base().verify_source(parent, bind)
    need(inherited["whole_actual_to_original800_source_chain_verified"]
         and inherited["source_sha256"] == PARENT, "complete exact1056-to-original800 ancestry")
    for path, raw in watched.items():
        need(read(path) == bind(path, sha(raw)) == raw, "all complete sources reread unchanged")
    proof.update(inherited1056_source_proof=inherited,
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
        "--runtime", str(args.output / "aggregate.hepta"), "--name", "integrated-activation1063",
        "--prefix", "activation1063", "--output", str(args.output / "source")], check=True)
    need(all(read(path) == raw for path, raw in watched.items()), "all projection sources unchanged")
    print(json.dumps(dict(status=proof["status"], source_sha256=sha(candidate), functions=FUNCTIONS)), flush=True)


if __name__ == "__main__":
    main()
