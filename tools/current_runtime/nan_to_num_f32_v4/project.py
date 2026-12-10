#!/usr/bin/env python3
"""Add bounded native F32 NanToNum to the exact actual1063 source while preserving every other original function."""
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
PARENT = "272307f55c8176591fa72ab28c6281107c499c5f9272d905faa454c319b30a14"
FIXED858 = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BASE_PROJECT = "a7493178b36970c88b364b29959b45c8d52471a0d656e963a71e868e7b2a6cbb"
BASE_CONTRACT = "7e3b2e4588f2edda5ceb53451d5fb50a83226eaac00f77349075703e9d8cb286"
FUNCTIONS = 1080
WIRE = 65557
GRAPH = 78
KERNELS = ('dispatch.hepta', 'forward.hepta', 'backward.hepta', 'words.hepta', 'layout-helpers.hepta', 'layout-derived.hepta')
PARENT_DIRECTORY = "integrated_activation1063"
PARENT_BUILD = "fcf574e225ebd68d3e15b9d640f44c0b12e50188aa7f5e2412216a2575fba914"
LOCAL = ('project.py', 'source_controls.py', 'seal.py', 'build_pair.py', 'build-driver-derivation.json', 'derive_layout.py', 'layout-derivation.json', 'check_source_abi.py', 'derive_mask_normalization.py', 'mask-normalization-derivation.json', 'revision-derivation.json', 'v3-revision-derivation.json', 'v4-sealer-derivation.json')
BUILD_REPLACEMENTS = [
    ["integrated_activation1063_cold_projection", "nan_to_num_f32_cold_projection"],
    ["integrated_activation1063_original_build_admission", "nan_to_num_f32_original_build_admission"],
    ["heptatorch.integrated-activation1063.two-cold.v1", "heptatorch.nan_to_num-f32.two-cold.v1"]
]
CHANGED = {'gradient_direct', 'native_incoming_mark_merge_preserve_targets', 'native_parameterized_elu_unary', 'partial_apply_node', 'record_body', 'to_original_incoming_describe'}
ADDED = {'nan_to_num_previous_apply_node', 'nan_to_num_previous_parameterized_unary', 'native_f32_nan_to_num', 'native_f32_nan_to_num_backward', 'native_f32_nan_to_num_gradient_word', 'native_f32_nan_to_num_word', 'native_nan_to_num_c_order', 'native_nan_to_num_gradient_axis_order', 'native_nan_to_num_gradient_compare_axes', 'native_nan_to_num_incoming_layout', 'native_nan_to_num_intermediate_contiguous', 'native_nan_to_num_mask_contiguous', 'native_nan_to_num_mask_initial_stride', 'native_nan_to_num_mask_stride', 'native_nan_to_num_operand_stride', 'native_nan_to_num_order_stride', 'native_nan_to_num_parameter'}
RENAMED = {'native_parameterized_elu_unary': 'nan_to_num_previous_parameterized_unary', 'partial_apply_node': 'nan_to_num_previous_apply_node'}
ENVELOPE = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
HOOKS = ()
EXTRA_HOOKS = (('record_body', b'  v378:u64 = select(mish_or_previous,v377,v363)\n', b'  nan_to_num_graph:u64 = const() {"value":78}\n  nan_to_num_selected:bool = compare.eq(v357,nan_to_num_graph)\n  nan_to_num_save_input:bool = bool.or(mish_or_previous,nan_to_num_selected)\n  v378:u64 = select(nan_to_num_save_input,v377,v363)\n'), ('gradient_direct', b'  direct_edge:bool = bool.or(v11,mish_or_previous)\n', b'  nan_to_num_graph:u64 = const() {"value":78}\n  nan_to_num_selected:bool = compare.eq(v6,nan_to_num_graph)\n  nan_to_num_or_previous:bool = bool.or(mish_or_previous,nan_to_num_selected)\n  direct_edge:bool = bool.or(v11,nan_to_num_or_previous)\n'), ('to_original_incoming_describe', b'  branch f32_mul_selected f32_mul_candidate(v0,v1,v2,v3) f32_mul_existing(v0,v1,v2,v3,v6,v8,v11,v33)\n', b'  nan_to_num_graph:u64 = const() {"value":78}\n  nan_to_num_selected:bool = compare.eq(v11,nan_to_num_graph)\n  branch nan_to_num_selected nan_to_num_layout(v0,v1) nan_to_num_previous(v0,v1,v2,v3,v6,v8,v11,v33,f32_mul_selected)\nblock nan_to_num_previous(ns:mutbuf,ny:u64,nt:u64,ne:u64,nz:u64,nd:u64,no:u64,nr:bool,nm:bool)\n  branch nm f32_mul_candidate(ns,ny,nt,ne) f32_mul_existing(ns,ny,nt,ne,nz,nd,no,nr)\nblock nan_to_num_layout(ls:mutbuf,ly:u64)\n  destination:u64 = const() {"value":3856}\n  result:u64 = call(ls,ly,destination) {"function":"native_nan_to_num_incoming_layout"}\n  ret(result)\n'), ('native_incoming_mark_merge_preserve_targets', b'  mul_preserve:bool = compare.ne(select_other,zero_select)\n', b'  previous_mul_preserve:bool = compare.ne(select_other,zero_select)\n  nan_to_num_descriptor:u64 = call(select_s,select_node) {"function":"dptr"}\n  nan_to_num_operation_offset:u64 = const() {"value":40}\n  nan_to_num_operation_at:u64 = int.add.wrap(nan_to_num_descriptor,nan_to_num_operation_offset)\n  nan_to_num_operation:u64 = call(select_s,nan_to_num_operation_at) {"function":"getw"}\n  nan_to_num_graph:u64 = const() {"value":78}\n  nan_to_num_preserve:bool = compare.eq(nan_to_num_operation,nan_to_num_graph)\n  mul_preserve:bool = bool.or(previous_mul_preserve,nan_to_num_preserve)\n'))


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
    path = RUNTIME / "integrated_activation1063/project.py"
    read(path.with_name("source-contract.json"), BASE_CONTRACT)
    return module(path, BASE_PROJECT, "nan_to_num_fixed_actual1063_parent")


def function_count():
    return FUNCTIONS


def functions(raw):
    return bodies(raw)


def source_sha256():
    return contract()["candidate_source_sha256"]


def parent_module():
    return base()


def verify_layout_derivation(parent_rows, kernels):
    driver = module(HERE / "derive_layout.py", "855360d099d2dd756419a8d1a2b8c45c4377485537f6a16a8c69e82053f8a330", "nan_to_num_readonly_layout_derivation")
    derived, record = driver.derive(parent_rows)
    actual = bodies(derived, aggregate=False)
    need(all(kernels[name] == body for name, body in actual.items()), "complete original layout bodies with explicit virtual-mask changes")
    need(record == json.loads(read(HERE / "layout-derivation.json")), "complete layout derivation receipt")
    revision = module(HERE / "derive_mask_normalization.py", "ac992870a7f6920b28d3ab6e54d362b5fa54b8cd384c48d0e61509ad1c8e0e48", "nan_to_num_virtual_mask_normalization")
    previous = read(RUNTIME / "nan_to_num_f32/layout-helpers.hepta", "0bf184473428443885144a2c0dc6ac33bf444ce44f3a6cb96a7f795f196af33e")
    normalized, normalization_record = revision.derive(previous)
    need(normalized == read(HERE / "layout-helpers.hepta"), "complete derived repeated isfinite layout normalization")
    need(normalization_record == json.loads(read(HERE / "mask-normalization-derivation.json")), "complete previous helper inverse receipt")


def verify_build_driver(watched):
    original = read(RUNTIME / PARENT_DIRECTORY / "build_pair.py", PARENT_BUILD)
    watched[RUNTIME / PARENT_DIRECTORY / "build_pair.py"] = original
    derived = watched[HERE / "build_pair.py"]
    record = json.loads(watched[HERE / "build-driver-derivation.json"])
    expected = original
    for before, after in BUILD_REPLACEMENTS:
        expected = replace(expected, before.encode(), after.encode())
    need(expected == derived and record["original_sha256"] == sha(original)
         and record["derived_sha256"] == sha(derived)
         and record["replacements"] == [dict(before=x, after=y) for x, y in BUILD_REPLACEMENTS],
         "entire frozen1063 two-cold driver except three identity labels")
    for before, after in reversed(BUILD_REPLACEMENTS):
        derived = replace(derived, after.encode(), before.encode())
    need(derived == original, "complete original two-cold driver inverse")


def contract():
    need(__debug__ and not sys.flags.optimize, "enabled original source assertions")
    value = json.loads(read(HERE / "source-contract.json"))
    need(value["schema"] == "heptatorch.nan_to_num-f32.source-contract.v4"
         and value["parent_source_sha256"] == PARENT and value["parent_functions"] == 1063
         and value["candidate_functions"] == value["functions"] == FUNCTIONS
         and value["source_sha256"] == value["candidate_source_sha256"]
         and value["parent_project_sha256"] == BASE_PROJECT
         and value["parent_contract_sha256"] == BASE_CONTRACT
         and value["changed_functions"] == sorted(CHANGED)
         and value["added_functions"] == sorted(ADDED)
         and set(value["local_inputs"]) == set(LOCAL)
         and value["operation"] == {"command":3, "wire":WIRE, "graph":GRAPH}
         and set(value["kernel_files"]) == set(KERNELS), "complete fixed NanToNum native contract")
    return value


def verify_inputs(repository=ROOT):
    need(repository == ROOT, "one actual repository")
    value = contract()
    watched = dict(base().verify_inputs())
    watched[RUNTIME / "nan_to_num_f32/layout-helpers.hepta"] = read(RUNTIME / "nan_to_num_f32/layout-helpers.hepta", "0bf184473428443885144a2c0dc6ac33bf444ce44f3a6cb96a7f795f196af33e")
    watched[RUNTIME / "integrated_activation1063/project.py"] = read(
        RUNTIME / "integrated_activation1063/project.py", BASE_PROJECT)
    watched[RUNTIME / "integrated_activation1063/source-contract.json"] = read(
        RUNTIME / "integrated_activation1063/source-contract.json", BASE_CONTRACT)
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
    verify_build_driver(watched)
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




def kernel_bytes():
    locked = contract()
    return b"".join(read(HERE / name, locked["kernel_files"][name]) for name in KERNELS)


def construct(parent, kernels):
    need(sha(parent) == PARENT, "entire actual1063 source fixed")
    old = bodies(parent)
    need(len(old) == 1063 and not set(old) & ADDED, "all1063 original functions and unused names")
    need(b'{"value":65557}' not in parent, "unused native unary selector")
    need(b'nan_to_num_graph' not in parent, "unused NanToNum graph integration")
    expected_kernels = set(RENAMED) | (ADDED - set(RENAMED.values()))
    need(set(bodies(kernels, aggregate=False)) == expected_kernels, "all complete native kernel definitions")
    verify_layout_derivation(old, bodies(kernels, aggregate=False))
    changes = {name:replace(old[name], ("fn " + name + "(").encode(),
                             ("fn " + renamed + "(").encode()) for name, renamed in RENAMED.items()}
    for name, before, after in EXTRA_HOOKS:
        changes[name] = replace(changes.get(name, old[name]), before, after)
    source = parent
    for name, successor in changes.items():
        source = replace(source, old[name], successor)
    source += kernels
    current_helpers = read(HERE / "layout-helpers.hepta")
    previous_helpers = read(RUNTIME / "nan_to_num_f32/layout-helpers.hepta", "0bf184473428443885144a2c0dc6ac33bf444ce44f3a6cb96a7f795f196af33e")
    previous_candidate = replace(source, current_helpers, previous_helpers)
    need(sha(previous_candidate) == "9f8876b7a5b53f39b4dbb568648b4218dd8b0cd9a6b845776af12b6472265448", "all complete prior1078 source bytes recovered")
    actual = bodies(source)
    need(len(actual) == FUNCTIONS and actual.keys() == old.keys() | ADDED, "all1080 complete functions")
    need({name for name in old if actual[name] != old[name]} == CHANGED, "only six declared integration bodies change")
    restored = source[:-len(kernels)]
    for name, successor in changes.items():
        restored = replace(restored, successor, old[name])
    need(restored == parent, "complete actual1063 byte inverse")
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
    return dict(schema="heptatorch.nan_to_num-f32.source-proof.v1", status="PASS_SOURCE_ONLY",
        parent_source_sha256=sha(parent), source_sha256=sha(candidate), functions=FUNCTIONS,
        parent_functions=1063, changed_functions=sorted(CHANGED), added_functions=sorted(ADDED),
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
    need(inherited["complete_source_inverse_chain_verified"], "complete inherited fixed858-to1063 proof")
    result = verify_parent(parent, candidate)
    result.update(inherited1063_source_proof=inherited, complete_source_inverse_chain_verified=True)
    return result


def verify_source(candidate, bind):
    watched = verify_inputs()
    for path, raw in watched.items():
        need(bind(path, sha(raw)) == raw, "full physically bound successor source")
    parent = recover_parent(candidate)
    proof = verify_parent(parent, candidate)
    original800, inherited = base().verify_source(parent, bind)
    need(inherited["whole_actual_to_original800_source_chain_verified"]
         and inherited["source_sha256"] == PARENT, "complete exact1063-to-original800 ancestry")
    for path, raw in watched.items():
        need(read(path) == bind(path, sha(raw)) == raw, "all complete sources reread unchanged")
    proof.update(inherited1063_source_proof=inherited,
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
        "--runtime", str(args.output / "aggregate.hepta"), "--name", "native-nan_to_num-f32",
        "--prefix", "nan_to_num1080_v4", "--output", str(args.output / "source")], check=True)
    need(all(read(path) == raw for path, raw in watched.items()), "all projection sources unchanged")
    print(json.dumps(dict(status=proof["status"], source_sha256=sha(candidate), functions=FUNCTIONS)), flush=True)


if __name__ == "__main__":
    main()
