#!/usr/bin/env python3
"""Read both complete1007 builds and real recorded child exits without execution."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
ROOT = RUNTIME.parents[1]
COMMON = "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
BUILDER = "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


class Inputs:
    def __init__(self):
        self.bytes = {}
        self.identities = {}
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path)
        need(path.is_absolute() and path.resolve(strict=True) == path, "canonical physical input")
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link physical input")
        raw = path.read_bytes()
        after = path.lstat()
        need(identity(before) == identity(after), "input changed during physical read")
        need(expected is None or sha(raw) == expected, "complete expected input SHA256: " + str(path))
        if path in self.bytes:
            need(raw == self.bytes[path] and identity(after) == self.identities[path], "input changed since first bind")
        self.bytes[path] = raw
        self.identities[path] = identity(after)
        self.records[str(path)] = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode))
        return raw

    def recheck(self):
        for path, raw in list(self.bytes.items()):
            need(self.bind(path) == raw, "complete final original-byte recheck")


def load(path, name, inputs, expected=None):
    raw = inputs.bind(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def run(args):
    need(sys.flags.isolated and not sys.flags.optimize, "isolated unoptimized physical reader")
    inputs = Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(RUNTIME / "build.py", BUILDER)
    p = load(HERE / "project.py", "canonical1007_readback_projection", inputs)
    locked = p.contract()
    for path, raw in p.verify_inputs().items():
        need(inputs.bind(path, sha(raw)) == raw, "all complete integration inputs bound")
    directory = args.directory.resolve(strict=True)
    report = json.loads(inputs.bind(directory / "report.json", args.expected_report_sha256))
    need(report["schema"] == "heptatorch.canonical1007-activations.two-cold.v1"
         and report["status"] == "PASS_TWO_COLD_BUILDS_ONLY"
         and report["functions"] == 1007 and report["source_sha256"] == locked["source_sha256"]
         and report["objects_reused"] is False
         and report["native_runtime_executed"] is False and report["Torch_executed"] is False,
         "original source-bound successful cold-build report")
    need([row["name"] for row in report["processes"]] ==
         ["source-controls", "complete-source-projection", "cold-build-1", "cold-build-2"],
         "all four actual producer stages")
    for row in report["processes"]:
        name = row["name"]
        receipt = json.loads(inputs.bind(directory / "logs" / (name + ".process.json")))
        need(receipt == row and row["exit_code"] == 0 and row["timed_out"] is False
             and row["stdout_EOF"] is True and row["stderr_EOF"] is True,
             "original real successful child exit and both output EOFs")
        for stream in ("stdout", "stderr"):
            raw = inputs.bind(directory / "logs" / (name + "." + stream), row[stream + "_sha256"])
            need(len(raw) == row[stream + "_bytes"], "complete actual child output stream")
    need(report["cold_directories"] == [str(directory / name) for name in ("native-1", "native-2")],
         "exact two independently created build directories")
    common = load(RUNTIME / "unified_cpu/qualify.py", "canonical1007_original_build_reader", inputs, COMMON)
    builds = []
    for index, name in enumerate(("native-1", "native-2")):
        path = directory / name
        raw = inputs.bind(path / "build.json", report["build_sha256"][index])
        built, physical = common.admit_build(ROOT, path)
        need(built == json.loads(raw), "complete unchanged generic build admission")
        need(built["status"] == "PASS_NATIVE_BUILD_ONLY" and built["source_sha256"] == locked["source_sha256"]
             and built["native_sha256"] == report["native_sha256"]
             and built["functions"] == built["complete_core_bodies_matched"] == 1007
             and built["units_planned"] == len(built["units"])
             and len(built["processes"]) == len(built["units"]) + 1
             and built["objects_reused"] is False and built["all_inputs_unchanged"] is True
             and built["result_executable_executed"] is False and built["torch_executed"] is False,
             "each full source partition actually compiled and linked")
        for physical_path, content in physical.items():
            need(inputs.bind(physical_path, sha(content)) == content, "all generic-reader physical entities")
        for physical_path, entity in built["inputs"].items():
            content = inputs.bind(Path(physical_path), entity["sha256"])
            need(len(content) == entity["bytes"], "all original compiler input bytes")
        builds.append(built)
    need(builds[0]["units"] == builds[1]["units"], "complete ordered unit source/object identities")
    names = ["runtime.hepta", "heptatorch"]
    for unit in builds[0]["units"]:
        names.extend((unit["name"] + ".hepta", unit["name"] + ".o"))
    need(len(names) == len(set(names)) == 2 + 2 * len(builds[0]["units"]), "full physical output census")
    comparisons = []
    for name in names:
        first, second = [directory / label / name for label in ("native-1", "native-2")]
        left, right = inputs.bind(first), inputs.bind(second)
        need(left == right, "every actual source/object/ELF byte agrees: " + name)
        x, y = first.stat(), second.stat()
        need((x.st_dev, x.st_ino) != (y.st_dev, y.st_ino), "independent physical output identity")
        comparisons.append(dict(name=name, bytes=len(left), sha256=sha(left),
                                 complete_bytes_equal=True, independent_file_identity=True))
    need(comparisons == report["full_byte_comparisons"], "original complete physical-output records replayed")
    parent = inputs.bind(args.parent_source.resolve(strict=True), p.PARENT)
    fixed = inputs.bind(args.fixed858_source.resolve(strict=True), p.FIXED858)
    candidate = inputs.bind(directory / "native-1/runtime.hepta", locked["source_sha256"])
    proof = p.verify_complete(fixed, candidate)
    need(p.recover_parent(candidate) == parent and proof["unchanged_parent_functions"] == 1005
         and proof["all_hard_numeric_bodies_match979"]
         and proof["complete_source_inverse_chain_verified"], "complete actual1007 source ancestry")
    original972 = p.parent_module().recover_parent(parent)
    ancestry_path = args.ancestry_reader.resolve(strict=True)
    need(ancestry_path.parent == RUNTIME / "portable_ancestry", "portable repository source-only ancestry reader")
    ancestor = load(ancestry_path, "canonical1007_parent_ancestry", inputs, args.expected_ancestry_sha256)
    _, ancestry = ancestor.verify(original972, inputs.bind)
    need(ancestry["whole_actual972_to_original800_source_chain_verified"]
         and ancestry["numerical_qualification_transferred"] is False, "original972-to800 source-only ancestry")
    need(report["units"] == len(builds[0]["units"])
         and report["native_tool_processes"] == sum(len(build["processes"]) for build in builds),
         "actual full compilation/link counts")
    inputs.recheck()
    result = dict(schema="heptatorch.canonical1007-activations.two-cold-physical-readback.v1",
        status="PASS_TWO_INDEPENDENT_1007_COLD_BUILDS", functions=1007, units=report["units"],
        native_tool_processes=report["native_tool_processes"], source_sha256=locked["source_sha256"],
        native_sha256=report["native_sha256"], build_report_sha256=args.expected_report_sha256,
        build_sha256=report["build_sha256"], full_byte_comparisons=comparisons,
        actual_producer_process_receipts_verified=True, complete_source_projection=proof,
        complete_parent_source_ancestry=ancestry, inputs=inputs.records, all_inputs_unchanged=True,
        original_generic_reader_sha256=COMMON, original_generic_reader_modified=False,
        native_runtime_executed_by_this_reader=False, Torch_executed=False,
        compiler_executed_by_this_reader=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "source_sha256", "native_sha256",
        "functions", "units", "native_tool_processes")}, sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("directory", "parent-source", "fixed858-source", "ancestry-reader", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-report-sha256", required=True)
    parser.add_argument("--expected-ancestry-sha256", required=True)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
