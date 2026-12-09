#!/usr/bin/env python3
"""Read both actual972 cold builds, their original process receipts and all bytes."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ADMISSION = ROOT / "tools/current_runtime/canonical972_admission"
RUNTIME_SHA = "7763070f7f0992e4fec0af6095b0378d51141aeacebe8d5230fd40ec3589b6fa"
SOURCE = "4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
IMAGE = "ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5"
SECOND_BUILD = "aa145f29266e27f6efb6922e23342ce0518e2944fcd1ca0b9f79104942b03f10"
SECOND_JOB = "1a258fa4ad8-e37d-2018c"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError("actual972 double cold admission: " + message)


def run(args):
    need(sys.flags.isolated and not sys.flags.optimize, "isolated interpreter with enabled assertions")
    runtime_path = ADMISSION / "runtime.py"
    raw = runtime_path.read_bytes()
    need(sha(raw) == RUNTIME_SHA, "frozen actual972 physical build/source reader")
    runtime = types.ModuleType("actual972_two_cold_physical_runtime")
    runtime.__file__ = str(runtime_path)
    exec(compile(raw, str(runtime_path), "exec", dont_inherit=True, optimize=0), runtime.__dict__)
    inputs = runtime.Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(runtime_path, RUNTIME_SHA)
    contract = runtime.configuration(inputs.bind)
    profile = runtime.profile(inputs.bind)
    first = Path(profile["build_directory"])
    second = args.second.resolve(strict=True)
    need(second != first and not second.is_relative_to(first) and not first.is_relative_to(second),
         "separate cold build directories, without replacing the original build")
    terminal = json.loads(inputs.bind(args.second_terminal))
    need(terminal["job_id"] == SECOND_JOB and terminal["state"] == "succeeded"
         and terminal["exit_code"] == 0 and terminal["output_complete"] is True
         and terminal["output_durable"] is True and terminal["timed_out"] is False,
         "the second actual durable compiler job completed successfully with both EOF streams")
    built1, reader_derivation = runtime.bind_actual_build(first, inputs)
    # The same explicitly derived complete21-object reader accepts a separate
    # physical directory. Its SOURCE/IMAGE/object identities are unchanged.
    reader = runtime.load(ADMISSION / "qualification.py", "actual972_second_cold_original_reader",
                          inputs.bind, contract["derived_qualification_sha256"])
    second_raw = inputs.bind(second / "build.json", SECOND_BUILD)
    built2 = reader.admit_build(second, inputs.bind, SECOND_BUILD)
    need(built2 == json.loads(second_raw), "complete actual second build metadata")
    for built in (built1, built2):
        need(built["status"] == "PASS_NATIVE_BUILD_ONLY"
             and built["source_sha256"] == SOURCE and built["native_sha256"] == IMAGE
             and built["functions"] == built["complete_core_bodies_matched"] == 972
             and built["units_planned"] == len(built["units"]) == 21
             and len(built["processes"]) == 22 and built["objects_reused"] is False
             and built["all_inputs_unchanged"] is True,
             "each build independently compiled all21 objects and linked the complete972 image")
    need(built1["units"] == built2["units"], "every complete compilation-unit record is identical")
    need([row["name"] for row in built2["units"]] == profile["object_order"]
         and {row["name"]: row["object_sha256"] for row in built2["units"]} == profile["object_sha256"],
         "exact original972 object order and full object identities")
    compared = []
    paths = ["runtime.hepta", "heptatorch"]
    for row in built1["units"]:
        paths.extend((row["name"] + ".hepta", row["name"] + ".o"))
    need(len(paths) == len(set(paths)) == 44, "aggregate, executable and all21 source/object pairs")
    for name in paths:
        a, b = first / name, second / name
        raw1, raw2 = inputs.bind(a), inputs.bind(b)
        need(raw1 == raw2, "every original byte matches between actual cold builds: " + name)
        sa, sb = a.stat(), b.stat()
        need((sa.st_dev, sa.st_ino) != (sb.st_dev, sb.st_ino),
             "independent physical output files, not hard-linked objects: " + name)
        compared.append(dict(name=name, bytes=len(raw1), sha256=sha(raw1),
                             complete_bytes_equal=True, independent_file_identity=True))
    actual = inputs.bind(first / "runtime.hepta", SOURCE)
    canonical, inverse = runtime.source_ancestry(actual, inputs)
    need(inverse["whole_actual972_to_original800_source_chain_verified"] is True
         and inverse["numerical_qualification_transferred"] is False,
         "full actual source ancestry without historical numerical transfer")
    need(inputs.recheck(), "all build, source, tool, ELF, object and process-receipt bytes remain exact")
    result = dict(schema="heptatorch.canonical972.two-independent-cold-builds.v1",
        status="PASS_TWO_INDEPENDENT_972_COLD_BUILDS", functions=972, units=21,
        native_tool_processes=44, source_sha256=SOURCE, native_sha256=IMAGE,
        first_build_sha256=profile["build_sha256"], second_build_sha256=SECOND_BUILD,
        first_directory=str(first), second_directory=str(second), second_terminal=terminal,
        original_complete_reader_derivation=reader_derivation,
        all21_unit_records_identical=True, objects_reused=False,
        full_byte_comparisons=compared, complete_source_ancestry=inverse,
        inputs=inputs.records, all_inputs_unchanged=True,
        native_runtime_executed_by_this_reader=False, Torch_executed=False,
        compiler_executed_by_this_reader=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({key: result[key] for key in
        ("status", "functions", "units", "native_tool_processes", "source_sha256", "native_sha256")}), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--second", type=Path, required=True)
    parser.add_argument("--second-terminal", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args)


if __name__ == "__main__":
    main()
