#!/usr/bin/env python3
"""Rebuild frozen2925 and the readonly2929 successor from the exact public2849 capsule."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

PARENT_COLD = "tools/ci/typed_leaf_four_axis2904_v1/cold.py"
PARENT_COLD_ID = dict(bytes=16838, sha256="a59a1680412ff9fdc9c549c0330499d9498d8c2fd46297570ba518dd011f8bea")
OLD_BUILDER = "tools/current_runtime/typed_leaf_general2912_v1/build.py"
NEW_BUILDER = "tools/current_runtime/typed_leaf_readonly2925_v1/build.py"
OLD_BINDING = "tests/typed_leaf_general2912_v1/binding.py"
DERIVER = "tests/typed_leaf_readonly2925_v1/derive_binding.py"
CONTROL_BINDER = "tests/typed_leaf_readonly2925_v1/bind_control_sources.py"
CONTROL_CLOSURE = "tests/typed_leaf_readonly2925_v1/expected-control-closure8.hepta"
SOURCE2925 = dict(bytes=9657236, sha256="9f9cdc6de97a79bb2a21fe39bea8eca2b719080346826ca79c9c619c8440ef06")
ELF2925 = dict(bytes=11067392, sha256="1f271b6f1e19c2f084739e2601dd0a0386b59d295ee94aac17f18d254f5a9d7f")
SOURCE2929 = dict(bytes=9679306, sha256="b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5")
EXTRA_CHAIN = [
    ("typed_leaf_four_axis2895_v1", 2904, 9536677, "07f82086b6c68b4617fb8a1bdb686331438f8306f71a4542a8bc66abe1e89da6"),
    ("typed_leaf_five_axis2904_v1", 2912, 9621655, "d902d868cd0676d6877b9cdfd6f791c38a3934be195bda9b932505112562e033"),
]

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(path):
    path = Path(path)
    before = path.stat()
    with path.open("rb") as handle:
        result = dict(bytes=before.st_size, sha256=hashlib.file_digest(handle, "sha256").hexdigest())
    after = path.stat()
    need((before.st_dev, before.st_ino, before.st_size, before.st_mode, before.st_mtime_ns) ==
         (after.st_dev, after.st_ino, after.st_size, after.st_mode, after.st_mtime_ns),
         "whole unchanged physical input")
    return result

def save(path, value):
    with Path(path).open("x") as handle:
        json.dump(value, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")

def load(repo, name, pins, label):
    path = repo / name
    need(pin(path) == pins[name], "whole fixed source before import: " + name)
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(pin(path) == pins[name], "whole fixed source after import: " + name)
    return module

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "source-lock", "capsule", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source-lock-sha256", required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "all original assertions under -I -S -B")
    repo = args.repository.resolve(strict=True)
    lock_path = args.source_lock.resolve(strict=True)
    need(pin(lock_path)["sha256"] == args.source_lock_sha256, "whole explicitly fixed source lock")
    lock = json.loads(lock_path.read_bytes())
    need(lock["schema"] == "heptatorch.readonly2929.native4-source-lock.v1", "explicit source scope")
    pins = lock["files"]
    before = {name: pin(repo / name) for name in pins}
    need(before == pins, "every complete fixed source before execution")
    need(pin(repo / PARENT_COLD) == PARENT_COLD_ID, "entire original public capsule restorer")
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    save(out / "source-inputs-before.json", before)
    capture = load(repo, OLD_BUILDER, pins, "readonly2929_original_complete_process_capture")
    original = load(repo, PARENT_COLD, pins, "readonly2929_original_public_capsule_restorer")
    need(all(pins[name] == value for name, value in original.SOURCE_PINS.items()),
         "all original45 producer, reader and support pins remain exact")
    processes = []
    failure = None
    try:
        restoration = original.restore(args.capsule.resolve(strict=True), out / "restored")
        save(out / "restoration.json", restoration)
        parent = out / "restored/parent2849/aggregate.hepta"
        chain = []
        for folder, count, size, digest in [*original.CHAIN, *EXTRA_CHAIN]:
            relative = "tools/current_runtime/" + folder + "/compose.py"
            target = out / "source-chain" / str(count)
            terminal = capture.run([sys.executable, "-I", "-S", "-B", str(repo / relative),
                "--parent", str(parent), "--output", str(target)],
                out / "processes" / ("source-" + str(count)), 1200)
            processes.append(terminal)
            raw = (target / "aggregate.hepta").read_bytes()
            admission = json.loads((target / "source-admission.json").read_bytes())
            expected = dict(bytes=size, sha256=digest)
            need(pin(target / "aggregate.hepta") == expected and admission["source"] == expected
                 and admission["functions"] == count and admission["complete_parent_source_inverse"] is True,
                 "whole fixed source and complete parent inverse at every source-only stage")
            composer = load(repo, relative, pins, "readonly2929_entire_source_recomposition_" + str(count))
            rebuilt, independent = composer.compose(parent)
            need(rebuilt == raw and independent == admission,
                 "independent full source and all saved admission fields")
            chain.append(dict(functions=count, source=expected, complete_admission=admission,
                              parent=pin(parent), terminal=terminal))
            parent = target / "aggregate.hepta"
        save(out / "source-chain.json", chain)
        compiler = out / "restored/toolchain/stack-module-compiler"
        linker = out / "restored/toolchain/stack-linker-session"
        old = out / "cold2925"
        processes.append(capture.run([sys.executable, "-I", "-S", "-B", str(repo / OLD_BUILDER),
            "--parent", str(parent), "--compiler", str(compiler), "--linker-image16", str(linker),
            "--repo-root", str(repo), "--output", str(old)],
            out / "processes/actual-cold2925", 2400))
        need(pin(old / "aggregate.hepta") == SOURCE2925 and pin(old / "native/heptatorch") == ELF2925,
             "new actual cold reproduces the entire frozen2925 source and ELF")
        old_reader = load(repo, OLD_BINDING, pins, "readonly2929_frozen2925_complete_reader")
        old_binding = old_reader.bind(old / "build.json", old / "native/heptatorch")
        need(old_binding["functions"] == 2925 and old_binding["objects"] == 55
             and old_binding["native_processes"] == 56
             and old_binding["complete_outer_build"]["inputs"] == 17
             and old_binding["complete_outer_build"]["all_three_outer_processes_read_completely"],
             "entire actual frozen parent cold, all objects, inputs and processes")
        save(out / "complete2925-build-binding.json", old_binding)
        new = out / "cold2929"
        processes.append(capture.run([sys.executable, "-I", "-S", "-B", str(repo / NEW_BUILDER),
            "--parent", str(old / "aggregate.hepta"), "--compiler", str(compiler),
            "--linker-image16", str(linker), "--repo-root", str(repo), "--output", str(new)],
            out / "processes/actual-cold2929", 2400))
        need(pin(new / "aggregate.hepta") == SOURCE2929, "whole frozen readonly2929 source")
        generated = repo / "tests/typed_leaf_readonly2929_generated_v1"
        need(not generated.exists(), "new separately derived full reader directory")
        processes.append(capture.run([sys.executable, "-I", "-S", "-B", str(repo / DERIVER),
            "--repository", str(repo), "--build", str(new), "--output", str(generated)],
            out / "processes/derive-complete2929-reader", 300))
        for path in generated.glob("*.py"):
            ast.parse(path.read_bytes(), filename=str(path))
        spec = importlib.util.spec_from_file_location("readonly2929_new_complete_reader", generated / "binding.py")
        reader = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(reader)
        bound = reader.bind(new / "build.json", new / "native/heptatorch")
        top = json.loads((new / "build.json").read_bytes())
        need(bound["functions"] == 2929 and bound["source_sha256"] == SOURCE2929["sha256"]
             and bound["native_sha256"] == pin(new / "native/heptatorch")["sha256"]
             and bound["objects"] == top["units"] and bound["native_processes"] == top["native_processes"]
             and top["native_processes"] == top["units"] + 1
             and bound["exact_full_artifact_reader"] and bound["exact_source_reconstructed"]
             and bound["independent_complete_parent_byte_inverse"]
             and bound["independent_complete_2912_ancestor_byte_inverse"]
             and bound["independent_complete_2904_ancestor_byte_inverse"]
             and bound["independent_complete_2895_ancestor_byte_inverse"]
             and bound["complete_outer_build"]["inputs"] == 17
             and bound["complete_outer_build"]["all_three_outer_processes_read_completely"],
             "every actual current object and all source/outer-process predicates")
        save(out / "complete2929-build-binding.json", bound)
        processes.append(capture.run([sys.executable, "-I", "-S", "-B", str(repo / CONTROL_BINDER),
            "--aggregate", str(new / "aggregate.hepta"), "--closure", str(repo / CONTROL_CLOSURE),
            "--output", str(out / "complete-eight-control-bodies.json")],
            out / "processes/bind-entire-eight-control-bodies", 300))
        controls = json.loads((out / "complete-eight-control-bodies.json").read_bytes())
        need(controls["complete_body_bytes_compared"] and len(controls["functions"]) == 8,
             "each complete independent source-control body equals the actual cold source")
        result = dict(status="PASS_ACTUAL2925_AND2929_COLD_AND_COMPLETE_READERS_ONLY",
            actual_cold_builds=2, baseline_source=SOURCE2925, baseline_native=ELF2925,
            candidate_source=SOURCE2929, candidate_native=pin(new / "native/heptatorch"),
            candidate_functions=2929, candidate_objects=top["units"],
            candidate_native_processes=top["native_processes"],
            outer_inputs_per_build=17, outer_processes_per_build=3,
            generated_binding_path=str(generated / "binding.py"),
            generated_binding=pin(generated / "binding.py"),
            generated_native_supervisor_path=str(generated / "run-native.py"),
            generated_native_supervisor=pin(generated / "run-native.py"),
            complete_original_reader_and_supervisor_inverses=True,
            all_eight_source_control_bodies_bound=True, processes=processes,
            source_only_ancestors=[2849, 2873, 2876, 2885, 2894, 2895, 2904, 2912],
            numerical_qualification_transferred=False, native_application_executed=False,
            Torch_executed=False, full_pytorch_rewrite_complete=False)
        save(out / "report.json", result)
        print(json.dumps({key: result[key] for key in ("status", "actual_cold_builds",
            "candidate_source", "candidate_native", "candidate_objects")}), flush=True)
    except BaseException:
        failure = traceback.format_exc()
        save(out / "failure.json", dict(status="FAIL_READONLY2929_COLD_CHAIN_RETAINED",
            error=failure, complete_returned_processes=processes))
        raise
    finally:
        after = {name: pin(repo / name) for name in pins}
        save(out / "source-inputs-after.json", after)
        need(before == after and pin(lock_path)["sha256"] == args.source_lock_sha256,
             "all fixed original and new source inputs remain completely unchanged")

if __name__ == "__main__":
    main()
