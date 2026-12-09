#!/usr/bin/env python3
"""Read two actual978 builds and all original bytes; execute no native tools."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
EXTENSION = HERE.parent
ROOT = HERE.parents[3]
SOURCE = "3eaee2fc7653afa2b36b67a8cfd90c1b98d1324074dbadd8b05fc9966f9a4d54"
IMAGE = "23257b8d53a6e8d94a282636d859539ab815746ca0e9814c8a3d05adb5a2f5db"
PARENT = "4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
FIRST_BUILD = "14c1f807c61a33368c01f10eb1ca1dc0439078b3661d7d9374c7984e8468661d"
SECOND_BUILD = "9b619f852c76ab051c0efdefade031706e6af49c5be31d31cb7e60ef447e1622"
JOB = "1a259619aab-e37d-20eb4"
COMMON = "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
BUILDER = "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PROJECT = "36d38c101eac8598ac2573849a77dd5248c3e0721d02c04d0478df2566ee28c6"
CONTRACT = "9cde30500493760d59d4a852f787187bf73ceeb140bf441c7e77279ee7dfa499"
ANCESTRY = "7763070f7f0992e4fec0af6095b0378d51141aeacebe8d5230fd40ec3589b6fa"
TERMINAL = "251a1ff439eb629421c8b70d97e11f3a5f67f3278053f595229d97154eb416c5"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError("shrink activation double cold admission: " + message)


def identity(value):
    return (value.st_dev, value.st_ino, value.st_mode, value.st_size,
            value.st_mtime_ns, value.st_ctime_ns)


class Inputs:
    def __init__(self):
        self.bytes = {}
        self.identities = {}
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path)
        need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
             "canonical ordinary input path: " + str(path))
        before = path.stat()
        need(stat.S_ISREG(before.st_mode), "regular input file: " + str(path))
        raw = path.read_bytes()
        after = path.stat()
        need(identity(before) == identity(after), "input changed while reading: " + str(path))
        need(expected is None or sha(raw) == expected, "full input SHA256: " + str(path))
        if path in self.bytes:
            need(raw == self.bytes[path] and identity(after) == self.identities[path],
                 "original input bytes and physical identity changed: " + str(path))
        self.bytes[path] = raw
        self.identities[path] = identity(after)
        self.records[str(path)] = dict(bytes=len(raw), sha256=sha(raw),
                                      mode=stat.S_IMODE(after.st_mode))
        return raw

    def recheck(self):
        for path, raw in list(self.bytes.items()):
            need(self.bind(path) == raw, "complete final input recheck")
        return True


def load(path, name, inputs, expected):
    raw = inputs.bind(path, expected)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def run(args):
    need(sys.flags.isolated and not sys.flags.optimize, "isolated unoptimized interpreter")
    inputs = Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(ROOT / "tools/current_runtime/build.py", BUILDER)
    inputs.bind(EXTENSION / "source-contract.json", CONTRACT)
    common = load(ROOT / "tools/current_runtime/unified_cpu/qualify.py",
                  "shrink_activation_original_generic_admission", inputs, COMMON)
    project = load(EXTENSION / "project.py", "shrink_activation_complete_projection", inputs, PROJECT)
    first, second = args.first.resolve(strict=True), args.second.resolve(strict=True)
    need(first != second and not first.is_relative_to(second) and not second.is_relative_to(first),
         "separate independent cold build directories")
    terminal = json.loads(inputs.bind(args.terminal.resolve(strict=True), TERMINAL))
    need(terminal["job_id"] == JOB and terminal["state"] == "succeeded"
         and terminal["exit_code"] == 0 and terminal["output_complete"] is True
         and terminal["output_durable"] is True and terminal["timed_out"] is False
         and terminal["log_bytes"]["stderr"]["seen"] == 0
         and terminal["log_bytes"]["stderr"]["stored"] == 0,
         "both actual cold builds finished under their original durable job")
    built = []
    for directory, digest in ((first, FIRST_BUILD), (second, SECOND_BUILD)):
        raw = inputs.bind(directory / "build.json", digest)
        report, original_inputs = common.admit_build(ROOT, directory)
        need(report == json.loads(raw), "complete original generic build admission")
        for path, content in original_inputs.items():
            need(inputs.bind(path, sha(content)) == content, "every original physical build input")
        for path, record in report["inputs"].items():
            bound = inputs.bind(Path(path), record["sha256"])
            need(len(bound) == record["bytes"], "all actual original builder input bytes")
        need(report["status"] == "PASS_NATIVE_BUILD_ONLY"
             and report["source_sha256"] == SOURCE and report["native_sha256"] == IMAGE
             and report["functions"] == report["complete_core_bodies_matched"] == 978
             and report["units_planned"] == len(report["units"]) == 21
             and len(report["processes"]) == 22
             and report["objects_reused"] is False and report["all_inputs_unchanged"] is True,
             "each actual build independently compiled all21 objects and linked the978 image")
        built.append(report)
    need(built[0]["units"] == built[1]["units"], "full exact ordered compilation-unit records")
    paths = ["runtime.hepta", "heptatorch"]
    for unit in built[0]["units"]:
        paths.extend((unit["name"] + ".hepta", unit["name"] + ".o"))
    need(len(paths) == len(set(paths)) == 44, "all aggregate/ELF and21 source/object pairs")
    comparisons = []
    for name in paths:
        left, right = first / name, second / name
        a, b = inputs.bind(left), inputs.bind(right)
        need(a == b, "all original cold output bytes: " + name)
        sa, sb = left.stat(), right.stat()
        need((sa.st_dev, sa.st_ino) != (sb.st_dev, sb.st_ino),
             "independent physical output identity: " + name)
        comparisons.append(dict(name=name, bytes=len(a), sha256=sha(a),
                                complete_bytes_equal=True, independent_file_identity=True))
    parent = inputs.bind(args.parent_source.resolve(strict=True), PARENT)
    actual = inputs.bind(first / "runtime.hepta", SOURCE)
    for path, raw in project.verify_inputs(ROOT).items():
        need(inputs.bind(path, sha(raw)) == raw, "all393 original and added projection inputs")
    projection = project.verify(parent, actual)
    need(projection["whole_source_inverse_verified"] is True
         and projection["unchanged_predecessor_functions"] == 967
         and projection["original972_numerical_qualification_transferred"] is False,
         "complete978-to972 inverse and unchanged numerical scope")
    ancestry = load(ROOT / "tools/current_runtime/canonical972_admission/runtime.py",
                    "shrink_activation_original972_ancestry", inputs, ANCESTRY)
    _, parent_inverse = ancestry.source_ancestry(parent, inputs)
    need(parent_inverse["whole_actual972_to_original800_source_chain_verified"] is True
         and parent_inverse["numerical_qualification_transferred"] is False,
         "complete original972-to800 source ancestry")
    inputs.recheck()
    result = dict(schema="heptatorch.shrink-activation-two-independent-cold-builds.v1",
        status="PASS_TWO_INDEPENDENT_978_COLD_BUILDS", functions=978, units=21,
        native_tool_processes=44, source_sha256=SOURCE, native_sha256=IMAGE,
        first_build_sha256=FIRST_BUILD, second_build_sha256=SECOND_BUILD,
        first_directory=str(first), second_directory=str(second), terminal=terminal,
        original_generic_admission_sha256=COMMON, original_generic_admission_modified=False,
        all21_unit_records_identical=True, objects_reused=False,
        full_byte_comparisons=comparisons, complete_extension_projection=projection,
        complete_parent_source_ancestry=parent_inverse, inputs=inputs.records,
        all_inputs_unchanged=True, native_runtime_executed_by_this_reader=False,
        Torch_executed=False, compiler_executed_by_this_reader=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({key: result[key] for key in
        ("status", "functions", "units", "native_tool_processes", "source_sha256", "native_sha256")},
        sort_keys=True), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first", type=Path, required=True)
    parser.add_argument("--second", type=Path, required=True)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--terminal", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
