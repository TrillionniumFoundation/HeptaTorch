#!/usr/bin/env python3
"""Execute one entire comparison producer or pure reader on the complete guarded2487 image after all four cold admissions."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
from types import ModuleType

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DTYPES = ("i64", "int32")
ENTRIES = ("native", "replay", "reader-controls", "native-resources", "replay-resources")
PROGRAMS = {"native": "qualify.py", "replay": "replay.py",
            "reader-controls": "controls.py", "native-resources": "resources.py",
            "replay-resources": "replay_resources.py"}


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def directory_inventory(directory, source):
    directory = Path(directory)
    need(not directory.is_symlink(), "ordinary complete native evidence root")
    directory = directory.resolve(strict=True)
    rows = []
    for path in sorted(directory.rglob("*")):
        need(not path.is_symlink(), "every original native evidence entry is ordinary")
        if path.is_file():
            need(path.resolve(strict=True).is_relative_to(directory), "bounded original evidence file")
            rows.append(dict(path=path.relative_to(directory).as_posix(), **source.identity(path.read_bytes())))
        else:
            need(path.is_dir(), "no unobserved special evidence entry")
    need(rows and len(rows) == len({row["path"] for row in rows}),
         "complete nonempty original evidence census")
    return rows


def module_census(program, source, proof):
    seen, modules, records = set(), [], {}
    def visit(value):
        if not isinstance(value, ModuleType) or id(value) in seen:
            return
        seen.add(id(value))
        location = getattr(value, "__file__", None)
        if location is None:
            return
        path = Path(location).resolve(strict=True)
        if not path.is_relative_to(ROOT):
            return
        need(str(path) in proof["complete_inputs"]
             and source.identity(path.read_bytes()) == proof["complete_inputs"][str(path)],
             "every actual loaded repository module has its complete admitted source")
        records[str(path)] = source.live_code(value, path)
        modules.append((value, path))
        for dependency in vars(value).values():
            if isinstance(dependency, ModuleType):
                visit(dependency)
    visit(program)
    need(records, "complete actual numerical and observer module census")
    return modules, records


def run_entry(dtype, entry, binary, build_path, reference, native, output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized numerical or pure-reader process")
    need(dtype in DTYPES and entry in ENTRIES, "declared complete dtype and producer entry")
    source = load(HERE / "sources.py", "comparison_complete_source_admission")
    proof = source.check()
    bridge = load(HERE / "build_binding.py", "comparison_current_source_and_cold")
    binary, build_path = Path(binary).resolve(strict=True), Path(build_path).resolve(strict=True)
    need(binary.name == "heptatorch" and binary.parent.name == "cold-a"
         and build_path == binary.parent / "build.json", "exact complete primary executable and report")
    context = bridge.context(binary.parent.parent)
    need(context["source_proof"] == proof
         and context["bind_build"](build_path, binary) == context["build"],
         "complete current source/cold proof supplies all ten original build fields")
    reference = Path(reference).resolve(strict=True)
    output = Path(output).absolute()
    need(not output.exists() and not output.is_symlink(), "fresh complete producer output")
    folder = source.I64 if dtype == "i64" else HERE
    path = folder / PROGRAMS[entry]
    program = load(path, "complete_"+dtype+"_comparison_"+entry.replace("-", "_"))
    modules, before_code = module_census(program, source, proof)
    actual_native = entry in ("native", "native-resources")
    original_inventory = None
    if actual_native:
        need(native is None, "native entry starts with fresh processes and no supplied result")
        arguments = ["--binary", binary, "--build-report", build_path,
                     "--reference", reference, "--output", output]
    else:
        need(native is not None, "complete pure-reader input evidence is required")
        native = Path(native).resolve(strict=True)
        need(not output.is_relative_to(native), "pure output is outside immutable native evidence")
        original_inventory = directory_inventory(native, source)
        report = json.loads((native / "report.json").read_bytes())
        if entry == "replay-resources":
            need(report["status"] == "PASS_NATIVE_BOOL_ALLOCATION_FAILURE_AND_RECOVERY"
                 and report["native_executed_here"] and report["source_and_build"] == context["build"]
                 and report["actual_address_limit_bytes"] == 24 << 20
                 and report["failed_actions"] == [1,2,3,4,5,6] and report["recovery_successes"] == 6
                 and report["recorder_sha256"] == source.identity((folder / "resources.py").read_bytes())["sha256"],
                 "the entire original true-allocation and recovery producer ran this image")
        else:
            tag, cases = ("I64", 2566) if dtype == "i64" else ("INT32", 2569)
            need(report["status"] == "PASS_RANKN_"+tag+"_COMPARE_NATIVE_TORCH_AND_LIFECYCLE"
                 and report["full_matrix"] and report["native_executed"]
                 and report["cases"] == cases and report["calls"] == cases*6
                 and report["identity"]["build"] == context["build"]
                 and report["identity"] == json.loads((native / "inputs.json").read_bytes())
                 and report["identity"]["sources"]["qualify.py"] ==
                     source.identity((folder / "qualify.py").read_bytes())["sha256"],
                 "the complete selected actual matrix and lifecycle producer ran this image")
        output.mkdir(parents=True, exist_ok=False)
        arguments = ["--native", native, "--reference", reference, "--output", output / "report.json"]
    previous_argv = list(sys.argv)
    try:
        sys.argv = [str(path), *map(str, arguments)]
        program.main()
    finally:
        sys.argv = previous_argv
    after_code = {str(path):source.live_code(value, path) for value, path in modules}
    need(after_code == before_code, "every complete actual function and class method unchanged after execution")
    inventory_fact = None
    if original_inventory is not None:
        need(directory_inventory(native, source) == original_inventory,
             "pure reader preserved every complete original native evidence byte")
        raw = (json.dumps(original_inventory, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()
        with (output / "input-inventory.json").open("xb") as stream:
            stream.write(raw)
        inventory_fact = source.identity(raw)
    need(source.check() == proof, "every complete original and receiving source remains unchanged")
    producer = output / "producer"
    producer.mkdir(exist_ok=False)
    for source_path, fact in proof["complete_inputs"].items():
        original = Path(source_path)
        raw = original.read_bytes()
        need(source.identity(raw) == fact, "complete retained actual producer source")
        target = producer / original.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
    raw_report = context["inputs"].read(output / "report.json")
    all_inputs = context["inputs"].recheck()
    receipt = dict(schema="heptatorch.int32-i64-compare.complete-entry.v1",
        status="PASS_COMPLETE_COMPARISON_ENTRY_ON_2487", dtype=dtype, entry=entry,
        build=context["build"], full_receiving_build=context["current"],
        complete_receiving_candidate=context["candidate"],
        complete_receiving_source_and_cold_admission=context["inverse"],
        complete_receiving_physical_admissions=context["complete_physical_admissions"],
        complete_physical_admissions_retained=True,
        physical_stat_fields_are_host_local=True,
        cold_pair=context["cold"], complete_inputs=all_inputs,
        complete_original_source_proof=proof, complete_live_modules=before_code,
        original_output_report=source.identity(raw_report), input_inventory=inventory_fact,
        complete_original_native_files_read=len(original_inventory) if original_inventory is not None else 0,
        old_fixed1421_image_admission_explicitly_replaced=True,
        all_ten_original_build_fields_preserved=True,
        original_numeric_Owner_protocol_alias_resource_and_reader_predicates_preserved=True,
        original_I64_main_only_image_guard_changed=dtype == "i64",
        whole_Int32_and_I64_producer_inverses_checked=True,
        native_executed=actual_native, actual_Torch_executed=False,
        old_image_evidence_transferred=False, full_pytorch_rewrite_complete=False)
    with (output / "comparison-entry-admission.json").open("x") as stream:
        stream.write(json.dumps(receipt, sort_keys=True, indent=2, allow_nan=False)+"\n")
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dtype", choices=DTYPES, required=True)
    parser.add_argument("--entry", choices=ENTRIES, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--native", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run_entry(args.dtype, args.entry, args.binary, args.build_report, args.reference, args.native, args.output)


if __name__ == "__main__":
    main()
