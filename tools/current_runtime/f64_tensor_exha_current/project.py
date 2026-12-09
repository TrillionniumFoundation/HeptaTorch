#!/usr/bin/env python3
"""Compose public F64 sqrt on the exact current933 source under an explicit Ryzen profile."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10"
IMAGE = "955800948b326b5457cc9b2e2b30cbeaa5d136799a4bb669c6c0675462a02284"
BUILD = "f66caa7e62d22c01b0e5cfeaf1dbbf36401ab939310b76b44fe3f84020c22df5"
CANDIDATE = "eb15a8f36dc5b14298266d7fb928b39019e57a909ad19afd09ef3500e7c9c48d"
CONTRACT = "67f8da292924187d60f5ada9adaf53c292c2ab4bcd4a5029263f4db76bc8817b"
EXHA_PROJECT = "e0fb1cba1fafd0d8e78299563ad49a27f9c9c97e50ca24ee65e6a71e767d3b56"
CORE_PROJECT = "717317286d89a275818cdef80154cb4517ff0f506a360746aa5b6de90c62ec66"
PROFILE_ADMISSION = "c8ad01e8dbec9e8db1cb63532db9b60a98b58631c4f218a9f0da4c6740db8492"
sha = lambda raw: hashlib.sha256(raw).hexdigest()

def need(ok, message):
    if not ok:
        raise ValueError(message)

def physical(path):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "regular complete source input: " + str(path))
    return path.read_bytes()

def load(path, expected, name):
    raw = physical(path)
    need(sha(raw) == expected, "whole source module identity: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def bodies(raw):
    rows = re.findall(rb"^(fn (\w+)\([^\n]*\n.*?^end\n)", raw, re.M | re.S)
    result = {name.decode(): body for body, name in rows}
    need(result and len(result) == len(rows), "unique complete HIA body inventory")
    return result

def verify_inputs(repository=ROOT):
    need(Path(repository).resolve(strict=True) == ROOT, "one physical source repository")
    exha = HERE.parent / "f64_sqrt_exha_amd"
    core = HERE.parent / "f64_sqrt"
    selected = HERE.parent / "f64_packet_exha_amd"
    contract_raw = physical(HERE / "source-contract.json")
    need(sha(contract_raw) == CONTRACT, "complete selected current Tensor contract")
    contract = json.loads(contract_raw)
    need(contract["parent_source_sha256"] == PARENT and contract["candidate_source_sha256"] == CANDIDATE
         and contract["parent_native_sha256"] == IMAGE and contract["parent_build_sha256"] == BUILD
         and contract["parent_functions"] == 933 and contract["functions"] == 967,
         "the declared exact current933 parent and public967 successor")
    pins = {
        HERE / "source-contract.json": CONTRACT,
        exha / "project.py": EXHA_PROJECT,
        exha / "source-contract.json": "a62949d84eca866e6b82e54d9dedbd249ac0a5e6e952aa1fa59d4daab901e1fc",
        core / "project.py": CORE_PROJECT,
        core / "source-contract.json": "cbb782f9e48a305315d89ff11f06d21a3c97bcdde0b400de4f28921f55d02648",
        ROOT / "tools/dtype-f64/f64.hepta": "44a6ff00413829d3cf8f7fbd91fb96a6baf090c3c754882d4361f49ed85a2e56",
        selected / "profile_guard.py": "2e2c8e73eb1a75c20b5fc786cd90bcc001799b8a34603cbf1161a35d0dad9b78",
        selected / "profile_admission.py": PROFILE_ADMISSION,
        selected / "measured-profile-contract.json": "feede39370b9563575d8fa971ec33e6fbcb0479da53ce99f8c55d4be79aa27b1",
    }
    original_contract = json.loads(physical(exha / "source-contract.json"))
    core_contract = json.loads(physical(core / "source-contract.json"))
    for name, digest in original_contract["kernel_files"].items():
        pins[exha / name] = digest
    for name, digest in original_contract["rne_component_files"].items():
        pins[core / name] = digest
    for name, digest in core_contract["kernel_files"].items():
        pins[core / name] = digest
    pins[exha / "rsqrt-seeds.bin"] = original_contract["primitive_sha256"]
    pins[exha / "generate_table.py"] = original_contract["table_generator_sha256"]
    observed = {path: physical(path) for path in pins}
    for path, raw in observed.items():
        need(sha(raw) == pins[path], "every complete pinned component input: " + str(path))
    profile = load(selected / "profile_admission.py", PROFILE_ADMISSION,
                   "current_tensor_explicit_ryzen_profile_source").admit()
    need(profile["validation_predicates_removed"] == 0
         and profile["native_numerical_source_changed"] is False
         and profile["original_profile_refusal_reclassified"] is False,
         "explicit host successor retains every original profile refusal predicate")
    observed[HERE / "project.py"] = physical(HERE / "project.py")
    return observed

def apply_extension(parent):
    need(__debug__ and sha(parent) == PARENT, "the exact current933 source is required")
    verify_inputs()
    original = load(HERE.parent / "f64_sqrt_exha_amd/project.py", EXHA_PROJECT,
                    "current_tensor_unchanged_exha_projector")
    candidate = original.apply_extension(parent)
    need(sha(candidate) == CANDIDATE, "one complete declared public967 source")
    return candidate

def verify(parent, candidate):
    expected = apply_extension(parent)
    need(candidate == expected, "exact projected current public F64 Tensor program")
    before, after = bodies(parent), bodies(candidate)
    need(len(before) == 933 and len(after) == 967, "full current parent and successor function counts")
    need(all(after[n] == b for n, b in before.items() if n != "unary"),
         "all 932 unrelated parent functions remain byte identical")
    old_unary = before["unary"]
    renamed = old_unary.replace(b"fn unary(", b"fn f64_sqrt_previous_unary(", 1)
    need(after["f64_sqrt_previous_unary"] == renamed, "whole original unary dispatcher inverse")
    core = HERE.parent / "f64_sqrt"
    exha = HERE.parent / "f64_sqrt_exha_amd"
    tensor = physical(core / "sqrt_tensor.hepta")
    old_call = b'{"function":"native_f64_sqrt_word"}'
    new_call = b'{"function":"exha_amd_f64_sqrt_word"}'
    need(tensor.count(old_call) == 1, "one original RNE Tensor scalar call")
    suffix = physical(core / "unary.hepta") + tensor.replace(old_call, new_call, 1)
    suffix += physical(core / "sqrt_word.hepta")
    suffix += b"".join(physical(exha / name) for name in sorted(("word.hepta", "rare_seed.hepta", "seed_table.hepta")))
    need(candidate.endswith(suffix) and candidate[:-len(suffix)].count(renamed) == 1,
         "the complete unchanged extension body suffix and one dispatcher rename")
    inverse = candidate[:-len(suffix)].replace(renamed, old_unary, 1)
    need(inverse == parent, "complete public967 source restores the exact current933 parent")
    calls = {v.decode() for v in re.findall(rb'call\([^\n]*\)\s+\{"function":"([^"]+)"\}', candidate)}
    inherited_external = {"cg_putw", "rng_next", "rng_next64", "rng_restore", "rng_seed",
                          "rng_unit32", "rng_unit64", "round_bf16", "round_f16"}
    parent_calls = {v.decode() for v in re.findall(rb'call\([^\n]*\)\s+\{"function":"([^"]+)"\}', parent)}
    need(parent_calls - before.keys() == calls - after.keys() == inherited_external,
         "the complete original external support domain is unchanged")
    added_calls = {v.decode() for name in after.keys() - before.keys()
                   for v in re.findall(rb'call\([^\n]*\)\s+\{"function":"([^"]+)"\}', after[name])}
    need(added_calls <= after.keys(), "all added HIA calls resolve within the application")
    need(after["native_f64_sqrt_word"] == physical(core / "sqrt_word.hepta"),
         "the original exact-RNE helper remains byte identical")
    return dict(schema="heptatorch.current933-public-f64-sqrt-exha-source.v1",
        status="PASS_SOURCE_ONLY", parent_source_sha256=PARENT, parent_native_sha256=IMAGE,
        parent_build_sha256=BUILD, source_sha256=sha(candidate), parent_functions=933, functions=967,
        added_functions=sorted(after.keys() - before.keys()), unchanged_parent_bodies=932,
        whole_source_inverse_exact=True, whole_original_unary_body_retained=True,
        original_RNE_helper_unchanged=True, all_added_calls_resolve=True,
        inherited_external_symbols=sorted(inherited_external), external_support_domain_unchanged=True,
        profile="amd-ryzen-ai-max-plus-395-mkl2024.2-exha-ha",
        profile_contract_sha256="feede39370b9563575d8fa971ec33e6fbcb0479da53ce99f8c55d4be79aa27b1",
        profile_guard_required_before_reference_and_native_matrix=True,
        old_epyc_qualification_transferred=False, old_packet_qualification_transferred=False,
        native_execution_performed=False, Torch_execution_performed=False,
        canonical_credit=False, full_pytorch_rewrite_complete=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    parent = physical(args.parent_source)
    candidate = apply_extension(parent)
    proof = verify(parent, candidate)
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(candidate)
    (args.output / "projection.json").write_text(json.dumps(proof, indent=2, sort_keys=True) + "\n")
    subprocess.run([sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
        "--runtime", str(aggregate), "--name", "native-current933-f64-exha-ryzen",
        "--prefix", "exha967", "--output", str(args.output / "source")], check=True)
    print(json.dumps(proof, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
