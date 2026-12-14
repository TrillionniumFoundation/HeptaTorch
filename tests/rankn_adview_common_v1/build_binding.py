#!/usr/bin/env python3
"""Read back the entire common1972 build, source derivation and actual 1952 ancestry."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE_SHA = "958c40ceb7b00375969383b07f8d493b83082687b0a1926989bd3376f91f834a"
NATIVE_SHA = "e14f453f038d1eefac99f7f2f0ed2260a622b1ae782400106e6a5943743e5ae9"
PARENT = "tests/native_extensions_v3/inherited_build.py"
ARTIFACTS = "tests/native_extensions_v3/cold_pair.py"
COMPOSER = "tools/current_runtime/rankn_adview_common_v1/compose.py"
BUILDER = "tools/current_runtime/rankn_adview_common_v1/build.py"
PINS = {
    PARENT: "fc49213b0dc0283d92d8e1862e13ee36038d78f5779cb0f6b6fe18e0f3561ccd",
    ARTIFACTS: "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58",
    COMPOSER: "058fc3ad248776f3e1ff44a72898d6e37022949ac6c8fd2ea57568af7542390f",
    BUILDER: "ef84c59f27129bc4111b05d0aedeb07e2e54c418c6a42d9abf7773ef0e49b6cf",
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def signature(value):
    return (value.st_dev, value.st_ino, value.st_mode, value.st_size,
            value.st_mtime_ns, value.st_ctime_ns)


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete input: " + str(path))
    raw = path.read_bytes()
    need(signature(before) == signature(path.lstat()) and len(raw) == before.st_size,
         "complete input changed during read: " + str(path))
    return raw


def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def document(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "duplicate JSON member")
            result[key] = value
        return result
    return json.loads(read(path), object_pairs_hook=unique)


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def load(relative, name):
    path = ROOT / relative
    raw = read(path)
    need(hashlib.sha256(raw).hexdigest() == PINS[relative], "whole admission producer: " + relative)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def current_inventory():
    parent = load(PARENT, "common1972_parent_inventory")
    result = parent.current_inventory()
    for name, expected in PINS.items():
        result[name] = identity(ROOT / name)
        need(result[name]["sha256"] == expected, "entire fixed admission producer: " + name)
    result[str(Path(__file__).resolve().relative_to(ROOT))] = identity(Path(__file__))
    return result


def bind_current(report_path, binary):
    report_path, binary = Path(report_path).resolve(strict=True), Path(binary).resolve(strict=True)
    directory = report_path.parent
    need(report_path.name == "build.json" and directory.name == "native"
         and binary == directory / "heptatorch", "one complete selected native build")
    producers = current_inventory()
    checker = load(ARTIFACTS, "common1972_complete_artifact_reader")
    bound = checker.bind(directory, 1972, "hiadview211")
    need(bound["source_sha256"] == SOURCE_SHA and bound["native_sha256"] == NATIVE_SHA
         and bound["functions"] == 1972 and bound["units"] == 36 and len(bound["artifacts"]) == 114,
         "exact complete 1972-function source and ELF, all 36 native units")
    native_report = document(report_path)
    for spelling, entry in native_report["inputs"].items():
        need(identity(Path(spelling)) == entry, "every complete actual build input: " + spelling)
    candidate_path = directory.parent / "candidate.json"
    candidate = document(candidate_path)
    need(candidate["schema"] == "heptatorch.common-adview.cold-build.v1"
         and candidate["status"] == "PASS_NATIVE_BUILD_ONLY" and candidate["functions"] == 1972
         and candidate["units"] == 36 and candidate["source_sha256"] == SOURCE_SHA
         and candidate["native_sha256"] == NATIVE_SHA and candidate["complete_native_artifacts"] == bound
         and candidate["parent_native_acceptance_inherited"] is False
         and candidate["runtime_qualified"] is False and candidate["full_pytorch_rewrite_complete"] is False,
         "complete actual common-runtime build receipt")
    builder = load(BUILDER, "common1972_current_builder_inventory")
    paths = ({p for p in builder.HERE.rglob("*")
              if p.is_file() and p.suffix in (".py", ".hepta", ".json")}
             | set(builder.PINS) | {builder.PARTITION / "build_portable.py", ROOT / PARENT})
    expected_inputs = {str(p): identity(p) for p in sorted(paths)}
    need(candidate["source_files"] == expected_inputs, "every complete declared outer build source")
    for path, expected in builder.PINS.items():
        need(expected_inputs[str(path)]["sha256"] == expected, "fixed complete build dependency")
    parent_dir = Path(candidate["parent_build_directory"]).resolve(strict=True)
    parent = load(PARENT, "common1972_complete_actual_parent")
    parent_binding = parent.bind_current(parent_dir / "build.json", parent_dir / "heptatorch")
    need(parent_binding == candidate["parent_binding"], "entire actual 1952 parent build and source ancestry")
    composer = load(COMPOSER, "common1972_complete_source_derivation")
    source, proof = composer.compose(parent_dir / "runtime.hepta")
    need(source == read(directory / "runtime.hepta")
         == read(directory.parent / "composed/aggregate.hepta"), "complete authored common source bytes")
    need(proof == candidate["source_admission"]
         == document(directory.parent / "composed/source-admission.json")
         and proof["complete_parent_inverse"] is True
         and proof["complete_original1542_reconstruction"] is True,
         "whole authored source inverse and original closure reconstruction")
    need(current_inventory() == producers, "all admission producers remain unchanged")
    return dict(native_sha256=NATIVE_SHA, source_sha256=SOURCE_SHA,
        native_bytes=bound["artifacts"]["heptatorch"]["bytes"], functions=1972, units=36,
        report=bound["build_report"], manifest=bound["manifest"],
        complete_native_artifacts=bound["artifacts"], complete_build_inputs=native_report["inputs"],
        candidate=identity(candidate_path), outer_build_inputs=expected_inputs,
        parent_build=parent_binding, source_admission=proof, admission_producers=producers,
        all_external_build_inputs_rechecked=True, complete_build_custody_rechecked=True,
        parent_native_acceptance_inherited=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated complete admission with assertions enabled")
    bound = bind_current(args.build_report, args.binary)
    status = "PASS_COMPLETE_CURRENT1972_BUILD_AND_SOURCE_ANCESTRY"
    save(args.output, dict(status=status, build=bound, native_executed=False,
                          runtime_qualified=False, full_pytorch_rewrite_complete=False))
    print(json.dumps(dict(status=status, functions=1972, units=36,
                         source_sha256=SOURCE_SHA, native_sha256=NATIVE_SHA), sort_keys=True))


if __name__ == "__main__":
    main()
