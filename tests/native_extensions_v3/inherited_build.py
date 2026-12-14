#!/usr/bin/env python3
"""Complete admission for the fixed 1952 image; inherited predicates stay frozen."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE_SHA = "458ba1a03ea22cc7f81da031feb2281f609d61f9054de9238b598521548e7fbb"
NATIVE_SHA = "62a2243d9ffa77859536603417c6a1c69938a130b1749849aa849f6832cde97b"
BASELINE_SHA = "3a508ab004dce02a864f64d5ec6c07dcd215d7a9c9a3c013310de8065bf998b4"
LEGACY = "tests/native_extensions_v2/inherited_fill.py"
LEGACY_SHA = "f44db1df16acab629af86c1908c5a705a010dd11610e96f53fcb12f847edfdb5"
COLD_PAIR = "tests/native_extensions_v3/cold_pair.py"
COLD_PAIR_SHA = "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
PACKAGES = ("rankn_as_strided_vjp_overlap_v1", "rankn_as_strided_vjp_geometry_v1",
            "rankn_as_strided_vjp_base_overlap_v1")
COMPOSER_PINS = (
    "e029fce18eb18143f0f479e4668f3e5eaa3872519768cae77c73548fb3c50dd8",
    "2731b54ea54d0a2cc04ad209e9cf703428738d09f54d74cf88c3644aff2faf46",
    "f4592f4ed43ef458484d0df5c3ef9e71837aa3aeb7f49f36bf563a987edcc262",
)


def fixed_module(path, name, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise AssertionError("whole frozen admission producer: " + str(path))
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


legacy = fixed_module(ROOT / LEGACY, "inherited1952_original_fill_admission", LEGACY_SHA)
need, read, identity = legacy.need, legacy.read, legacy.identity
sha, document, save, load = legacy.sha, legacy.document, legacy.save, legacy.load


def current_inventory():
    result = legacy.current_inventory()
    paths = {ROOT / LEGACY, ROOT / COLD_PAIR,
             ROOT / "tests/native_extensions_v1/inherited_decimal.py"}
    paths.update(HERE / name for name in ("inherited_build.py", "inherited_fill.py", "inherited_decimal.py"))
    for package in (*PACKAGES, "native_extensions_v3"):
        paths.update(path for path in (ROOT / "tools/current_runtime" / package).iterdir()
                     if path.is_file() and path.suffix in (".py", ".hepta"))
    result.update({str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)})
    need(result[LEGACY]["sha256"] == LEGACY_SHA and result[COLD_PAIR]["sha256"] == COLD_PAIR_SHA,
         "whole original wrapper and complete 36-unit artifact reader")
    for package, expected in zip(PACKAGES, COMPOSER_PINS):
        need(result["tools/current_runtime/" + package + "/compose.py"]["sha256"] == expected,
             "whole authored successor composer")
    return result


def composition(source):
    source = Path(source).resolve(strict=True)
    if source.name == "aggregate.hepta":
        directory = source.parent
    else:
        need(source.name == "runtime.hepta" and source.parent.name == "native",
             "declared aggregate or complete native-source copy")
        directory = source.parent.parent / "composed"
    need(read(source) == read(directory / "aggregate.hepta"), "complete composition artifact")
    return source, directory, document(read(directory / "source-admission.json"))


def original_composer(relative, proof, name):
    expected = legacy.CURRENT_PINS[relative]
    # Absolute input paths are part of older complete proof objects. Execute
    # that exact byte-pinned producer to reproduce those bindings faithfully.
    selected = [Path(path) for path, row in proof["inputs"].items()
                if Path(path).is_absolute() and Path(path).name == "compose.py"
                and row.get("sha256") == expected]
    need(len(selected) <= 1, "one original absolute composer input")
    path = selected[0] if selected else ROOT / relative
    need(read(path) == read(ROOT / relative), "recorded/current frozen composer bytes agree")
    return load(path, name, expected)


def original_ancestry(baseline):
    baseline, _, vjp_proof = composition(baseline)
    need(identity(baseline)["sha256"] == BASELINE_SHA, "entire pinned 1923 source")
    rawbool, _, rawbool_proof = composition(vjp_proof["inputs"]["parent"]["path"])
    need(identity(rawbool)["sha256"] == legacy.RAWBOOL_SHA, "entire fixed 1914 source")
    parents = [Path(path) for path, row in rawbool_proof["inputs"].items()
               if row["sha256"] == legacy.PARENT_SHA]
    need(len(parents) == 1, "one original 1907 source")
    parent, _, scalar_proof = composition(parents[0])
    need(identity(parent)["sha256"] == legacy.PARENT_SHA, "entire fixed 1907 source")
    flip, _, flip_proof = composition(scalar_proof["inputs"]["parent"]["path"])
    bases = [Path(path) for path, row in flip_proof["inputs"].items()
             if row["sha256"] == legacy.BASE_SHA]
    need(len(bases) == 1, "one original scalar1893 source")
    original = bases[0].resolve(strict=True)
    need(identity(original)["sha256"] == legacy.BASE_SHA, "entire pinned scalar1893 source")
    recipes = (
        ("rankn_flip_v1", flip_proof, flip, (original,)),
        ("scalar_float_fill_v1", scalar_proof, parent, (flip, original)),
        ("rankn_flip_rawbool_v2", rawbool_proof, rawbool, (parent,)),
        ("rankn_as_strided_vjp_v1", vjp_proof, baseline, (rawbool, parent)),
    )
    proofs = []
    for index, (package, proof, source, arguments) in enumerate(recipes):
        relative = "tools/current_runtime/" + package + "/compose.py"
        module = original_composer(relative, proof, "original_composer_" + str(index))
        actual, actual_proof = module.compose(*arguments)
        need(actual == read(source) and actual_proof == proof
             and proof["complete_parent_inverse"] is True,
             "complete original source inverse and entire proof: " + relative)
        proofs.append(proof)
    functions = module.functions
    old, frozen, current = functions(read(original)), functions(read(parent)), functions(read(baseline))
    need(len(old) == 1893 and len(frozen) == 1907 and len(current) == 1923,
         "whole original source function populations")
    need(all(current[name] == body for name, body in old.items() if name != "command")
         and all(current[name] == body for name, body in frozen.items() if name != "command"),
         "all1892 original and all1906 frozen non-dispatch bodies unchanged")
    for name, wanted in (("rankn_flip_previous_command", old["command"]),
                         ("rankn_flip_rawbool_previous_command", frozen["command"]),
                         ("rankn_as_strided_vjp_previous_command", functions(read(rawbool))["command"])):
        need(current[name].replace(("fn " + name + "(").encode(), b"fn command(", 1) == wanted,
             "whole original dispatcher remains as an exact fallback")
    return dict(baseline_source=dict(path=str(original), **identity(original)),
                frozen1907_source=dict(path=str(parent), **identity(parent)),
                rawbool1914_source=dict(path=str(rawbool), **identity(rawbool)),
                baseline1923_source=dict(path=str(baseline), **identity(baseline)),
                full_flip_source_inverse=proofs[0], full_scalar_source_inverse=proofs[1],
                full_rawbool_source_inverse=proofs[2], full_vjp_source_inverse=proofs[3])


def process_receipt(path):
    receipt = document(read(path))
    need(receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and not receipt.get("timed_out") and not receipt.get("execution_error")
         and receipt["forced_cleanup"] is False and not receipt["cleanup_errors"]
         and not receipt["running_descendants_after_cleanup"], "complete clean outer build process")
    for stream in ("stdout", "stderr"):
        need(identity(path.parent / ("runner." + stream)) ==
             dict(bytes=receipt[stream + "_bytes"], sha256=receipt[stream + "_sha256"]),
             "complete outer build process stream: " + stream)
    return dict(path=str(path), **identity(path), receipt=receipt)


def bind_current(report_path, binary):
    report_path, binary = Path(report_path).resolve(strict=True), Path(binary).resolve(strict=True)
    directory = report_path.parent
    need(report_path.name == "build.json" and binary == directory / "heptatorch",
         "one selected native build and executable")
    checker = load(ROOT / COLD_PAIR, "inherited1952_artifact_reader", COLD_PAIR_SHA)
    bound = checker.bind(directory, 1952, "hiavjp210")
    need(bound["source_sha256"] == SOURCE_SHA and bound["native_sha256"] == NATIVE_SHA
         and bound["functions"] == 1952 and bound["units"] == 36 and len(bound["artifacts"]) == 114,
         "exact pinned 1952 source, native ELF and complete 36-unit artifact population")
    native_report = document(read(report_path))
    for spelling, entry in native_report["inputs"].items():
        need(identity(Path(spelling)) == entry, "every complete native build input: " + spelling)
    final, _, proof210 = composition(directory / "runtime.hepta")
    geometry, geometry_dir, proof209 = composition(proof210["inputs"]["parent"]["path"])
    overlap, overlap_dir, proof208 = composition(proof209["inputs"]["parent"]["path"])
    baseline = Path(proof208["inputs"]["parent"]["path"]).resolve(strict=True)
    ancestry = original_ancestry(baseline)
    source_paths = (overlap, geometry, final)
    source_proofs = (proof208, proof209, proof210)
    parents = (baseline, overlap, geometry)
    for index, package in enumerate(PACKAGES):
        composer = load(ROOT / "tools/current_runtime" / package / "compose.py",
                        "successor_composer_" + str(index), COMPOSER_PINS[index])
        source, proof = composer.compose(parents[index], baseline)
        need(source == read(source_paths[index]) and proof == source_proofs[index]
             and proof["complete_parent_inverse"] is True
             and proof["functions"] == (1933, 1941, 1952)[index],
             "complete authored source inverse and entire actual admission proof")
    old, current = composer.functions(read(baseline)), composer.functions(read(final))
    need(len(old) == 1923 and len(current) == 1952
         and all(current[name] == body for name, body in old.items() if name != "command"),
         "all1922 baseline non-dispatch bodies remain byte-identical")
    outer = directory.parent.parent
    candidate_path = outer / "candidate.json"
    candidate = document(read(candidate_path))
    need(candidate["schema"] == "heptatorch.native-extensions.cold-build.v3"
         and candidate["status"] == "PASS_NATIVE_BUILD_ONLY" and candidate["functions"] == 1952
         and candidate["units"] == 36 and candidate["source_sha256"] == SOURCE_SHA
         and candidate["native_sha256"] == NATIVE_SHA and candidate["native_directory"] == str(directory)
         and candidate["baseline"] == identity(baseline)
         and candidate["source_admissions"] == list(source_proofs)
         and candidate["all_inputs_unchanged"] is True and candidate["objects_reused"] is False
         and candidate["parent_acceptance_inherited"] is False and candidate["runtime_qualified"] is False,
         "whole actual integrated build receipt, inputs and three source admissions")
    expected_inputs = {str(file.relative_to(ROOT)): identity(file)
                       for package in (*PACKAGES, "native_extensions_v3")
                       for file in (ROOT / "tools/current_runtime" / package).iterdir()
                       if file.is_file() and file.suffix in (".py", ".hepta")}
    expected_inputs["tests/current_runtime_process.py"] = identity(ROOT / "tests/current_runtime_process.py")
    need(candidate["source_files"] == expected_inputs, "every actual outer build source unchanged")
    need([row["stage"] for row in candidate["processes"]] == list(PACKAGES),
         "all three actual outer build processes")
    receipts = []
    for index, row in enumerate(candidate["processes"]):
        path = outer / "processes" / PACKAGES[index] / "runner.json"
        need(Path(row["receipt"]) == path, "process belongs to selected candidate")
        receipt = process_receipt(path)
        argv = receipt["receipt"]["argv"]
        program = ROOT / "tools/current_runtime" / PACKAGES[index] / ("build.py" if index == 2 else "compose.py")
        need(argv[1:4] == ["-I", "-S", "-B"] and argv[4] == str(program),
             "actual isolated source/build producer")
        arguments = argv[5:]
        need(len(arguments) % 2 == 0 and len(set(arguments[::2])) == len(arguments[::2]),
             "unique complete build command arguments")
        arguments = dict(zip(arguments[::2], arguments[1::2]))
        wanted = {"--parent": str(parents[index]), "--baseline": str(baseline),
                  "--output": str((overlap_dir, geometry_dir, directory.parent)[index])}
        if index == 2:
            for flag, digest in (("--compiler", checker.COMPILER_SHA), ("--linker", checker.LINKER_SHA)):
                need(flag in arguments and identity(Path(arguments[flag]))["sha256"] == digest,
                     "entire actual selected compiler/linker")
                wanted[flag] = arguments[flag]
        need(arguments == wanted, "exact source ancestry and outputs in actual build commands")
        receipts.append(receipt)
    component = document(read(directory.parent / "candidate.json"))
    need(component["status"] == "PASS_NATIVE_BUILD_ONLY" and component["functions"] == 1952
         and component["units"] == 36 and component["source_sha256"] == SOURCE_SHA
         and component["native_sha256"] == NATIVE_SHA and component["source_admission"] == proof210,
         "actual final component build and source admission")
    for spelling, entry in component["source_files"].items():
        need(identity(Path(spelling)) == entry, "complete final component build dependency")
    return dict(native_sha256=NATIVE_SHA, source_sha256=SOURCE_SHA,
                native_bytes=bound["artifacts"]["heptatorch"]["bytes"], functions=1952, units=36,
                report=bound["build_report"], manifest=bound["manifest"],
                complete_native_artifacts=bound["artifacts"], complete_build_inputs=native_report["inputs"],
                outer_build_inputs=expected_inputs, final_component_inputs=component["source_files"],
                outer_candidate=identity(candidate_path), outer_build_processes=receipts,
                all_external_build_inputs_rechecked=True, complete_build_custody_rechecked=True,
                original1893_functions=1893, unchanged_non_dispatch_functions=1892, added_functions=59,
                frozen1907_functions=1907, unchanged_frozen_non_dispatch_functions=1906,
                baseline1923_functions=1923, unchanged_baseline_non_dispatch_functions=1922,
                rawbool1914_source_sha256=legacy.RAWBOOL_SHA,
                full_successor_source_inverses=list(source_proofs),
                parent_native_acceptance_inherited=False, **ancestry)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated admission reader with assertions enabled")
    before = current_inventory()
    bound = bind_current(args.build_report, args.binary)
    need(current_inventory() == before, "all admission and source producers remain unchanged")
    save(args.output, dict(status="PASS_COMPLETE_CURRENT1952_BUILD_AND_SOURCE_ANCESTRY",
         build=bound, sources=before, native_executed=False, full_pytorch_rewrite_complete=False))
    print(json.dumps(dict(status="PASS_COMPLETE_CURRENT1952_BUILD_AND_SOURCE_ANCESTRY",
                         functions=1952, units=36, source_sha256=SOURCE_SHA, native_sha256=NATIVE_SHA)))


if __name__ == "__main__":
    main()
