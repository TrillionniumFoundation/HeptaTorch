#!/usr/bin/env python3
"""Compose the explicitly pinned AMD EXHA binary64 sqrt numerical profile."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
DEPENDENCIES = {"add64", "sub64", "mul64", "widen32"}
KERNEL_FILES = {"word.hepta", "rare_seed.hepta", "seed_table.hepta"}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError(message)


def bodies(raw):
    return load(HERE.parent / "f64_sqrt/project.py", "exha_amd_rne_index").bodies(raw)


def apply_extension(parent):
    contract = json.loads((HERE / "source-contract.json").read_bytes())
    need(set(contract["native_dependencies"]) == DEPENDENCIES, "EXHA dependency inventory differs")
    need(set(contract["kernel_files"]) == KERNEL_FILES, "EXHA source inventory differs")
    original = bodies(parent)
    for name, digest in contract["native_dependencies"].items():
        need(name in original and sha(original[name]) == digest, "EXHA native dependency differs: " + name)
    for name, digest in contract["rne_component_files"].items():
        need(sha((HERE.parent / "f64_sqrt" / name).read_bytes()) == digest, "frozen RNE component differs: " + name)
    primitive = (HERE / "rsqrt-seeds.bin").read_bytes()
    need(sha(primitive) == contract["primitive_sha256"], "independent RSQRT profile differs")
    generator_raw = (HERE / "generate_table.py").read_bytes()
    need(sha(generator_raw) == contract["table_generator_sha256"], "RSQRT HIA generator differs")
    generated = load(HERE / "generate_table.py", "exha_amd_table_generator").table_source(primitive)
    need(generated == (HERE / "seed_table.hepta").read_bytes(), "RSQRT HIA table generation differs")
    sources = []
    for name in sorted(KERNEL_FILES):
        raw = (HERE / name).read_bytes()
        need(sha(raw) == contract["kernel_files"][name], "EXHA HIA source differs: " + name)
        sources.append(raw)
    core_project = load(HERE.parent / "f64_sqrt/project.py", "exha_amd_rne_project")
    core = core_project.apply_extension(parent)
    before = bodies(core)
    old_tensor = before["native_f64_sqrt"]
    old_call = b'{"function":"native_f64_sqrt_word"}'
    new_call = b'{"function":"exha_amd_f64_sqrt_word"}'
    need(old_tensor.count(old_call) == 1, "RNE tensor call site differs")
    new_tensor = old_tensor.replace(old_call, new_call)
    suffix = b"".join(sources)
    extra = bodies(suffix)
    need(not (before.keys() & extra.keys()), "EXHA extension already present")
    need(set(extra) == set(contract["new_profile_functions"]), "EXHA function inventory differs")
    candidate = core.replace(old_tensor, new_tensor, 1) + suffix
    after = bodies(candidate)
    need(after.keys() == before.keys() | extra.keys(), "unexpected EXHA function inventory")
    need(all(after[name] == body for name, body in before.items() if name != "native_f64_sqrt"),
         "unrelated core or RNE function changed")
    inverse = candidate[:-len(suffix)].replace(new_tensor, old_tensor, 1)
    need(inverse == core, "whole-source EXHA inverse failed")
    return candidate


def project(parent):
    need(sha(parent) == PARENT, "the exact fixed858 parent is required")
    return apply_extension(parent)


def verify(parent, candidate):
    expected = apply_extension(parent)
    need(candidate == expected, "native source differs from EXHA AMD projection")
    before, after = bodies(parent), bodies(candidate)
    return {"schema": "heptatorch.f64-sqrt-exha-amd-source.v1", "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
            "parent_sha256": sha(parent), "source_sha256": sha(candidate),
            "parent_functions": len(before), "functions": len(after),
            "new_functions": sorted(after.keys() - before.keys()), "whole_source_inverse_verified": True,
            "original_rne_helper_retained": True, "profile": "amd-epyc-9v74-mkl2024.2-exha-ha",
            "native_execution_performed_here": False, "canonical_credit": False,
            "full_pytorch_rewrite_complete": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    args = parser.parse_args()
    need(not sys.flags.optimize, "assertions must remain enabled")
    parent = args.parent_source.read_bytes()
    candidate = project(parent)
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(candidate)
    report = verify(parent, candidate)
    (args.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    argv = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
            "--runtime", str(aggregate), "--name", "native-f64-sqrt-exha-amd", "--prefix", "exhaamd",
            "--output", str(args.output / "source")]
    if args.expected_build:
        argv += ["--expected-build", str(args.expected_build)]
    subprocess.run(argv, check=True)
    print(json.dumps(report, sort_keys=True))
