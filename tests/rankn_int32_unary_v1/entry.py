#!/usr/bin/env python3
"""Execute one complete original or fully reversed Int32 unary producer on admitted2371."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DTYPES = ("i64","int32")
ENTRIES = ("native","replay","reader-controls")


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
    need(not directory.is_symlink(), "original complete evidence directory is ordinary")
    directory = directory.resolve(strict=True)
    rows = []
    for path in sorted(directory.rglob("*")):
        need(not path.is_symlink(), "all original evidence entries are ordinary")
        if path.is_file():
            resolved = path.resolve(strict=True)
            need(resolved.is_relative_to(directory), "bounded original evidence file")
            rows.append(dict(path=path.relative_to(directory).as_posix(),
                             **source.identity(path.read_bytes())))
        else:
            need(path.is_dir(), "no unobserved special evidence files")
    need(rows and len({row["path"] for row in rows}) == len(rows),
         "nonempty complete original evidence file census")
    return rows


def run_entry(dtype, entry, binary, build_path, reference, native, output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "complete isolated unoptimized numerical and pure-reader entry")
    need(dtype in DTYPES and entry in ENTRIES, "exact declared dtype and entire producer entry")
    source = load(HERE / "sources.py","unary_entry_whole_source_proof")
    proof = source.check()
    bridge = load(HERE / "build_binding.py","unary_entry_complete2371_bridge")
    binary = Path(binary).resolve(strict=True)
    build_path = Path(build_path).resolve(strict=True)
    need(binary.name == "heptatorch" and binary.parent.name == "native"
         and build_path == binary.parent / "build.json", "explicit full receiving build paths")
    context = bridge.context(binary.parent.parent)
    need(context["source_proof"] == proof
         and context["bind_build"](build_path,binary) == context["build"],
         "the complete cold/source admission supplies all ten original build fields")
    reference = Path(reference).resolve(strict=True)
    output = Path(output).absolute()
    need(not output.exists() and not output.is_symlink(),
         "a fresh independent complete entry output directory")
    folder = ROOT / "tests/rankn_i64_unary" if dtype == "i64" else HERE
    name = {"native":"run.py","replay":"replay.py","reader-controls":"reader_controls.py"}[entry]
    path = folder / name
    program = load(path,"complete_"+dtype+"_unary_"+entry.replace("-","_"))
    live_before = source.live_code(program,path)
    live_dependencies = {}
    if entry == "native":
        live_dependencies["support"] = source.live_code(program.support,Path(program.support.__file__))
        need(program.Run is program.support.Run, "the complete original Run class is the actual native observer")
        # Only the image-binding dependency is replaced. Every producer function stays unchanged.
        program.binding = SimpleNamespace(bind_build=context["bind_build"])
        arguments = ["--binary",binary,"--build-report",build_path,
                     "--reference",reference,"--output",output]
        inventory = None
    else:
        need(native is not None, "pure entries require complete original native evidence")
        native = Path(native).resolve(strict=True)
        need(not output.is_relative_to(native), "pure readback cannot write inside original native evidence")
        inventory = directory_inventory(native,source)
        native_report = json.loads((native / "report.json").read_bytes())
        native_inputs = json.loads((native / "inputs.json").read_bytes())
        expected_status = "PASS_RANKN_I64_UNARY_NATIVE" if dtype == "i64" else "PASS_RANKN_INT32_UNARY_NATIVE"
        need(native_report["status"] == expected_status and native_report["full_matrix"]
             and native_report["cases"] == 1295 and native_report["unary_calls"] == 5180
             and native_report["native_executed"]
             and native_report["identity"] == native_inputs
             and native_inputs["build"] == context["build"]
             and native_inputs["producer_sha256"] == source.identity((folder / "run.py").read_bytes())["sha256"],
             "the actual complete selected producer ran against this fully admitted receiving source and ELF")
        output.mkdir(parents=True,exist_ok=False)
        arguments = ["--native",native,"--reference",reference,"--output",output / "report.json"]
        if entry == "replay":
            live_dependencies["wire"] = source.live_code(program.wire,Path(program.wire.__file__))
    previous_argv = list(sys.argv)
    try:
        sys.argv = [str(path),*[str(value) for value in arguments]]
        program.main()
    finally:
        sys.argv = previous_argv
    need(source.live_code(program,path) == live_before,
         "every actual producer callable still equals its entire physical CodeType")
    if entry == "native":
        need(source.live_code(program.support,Path(program.support.__file__)) == live_dependencies["support"],
             "complete original live observer methods unchanged after all native transactions")
    elif entry == "replay":
        need(source.live_code(program.wire,Path(program.wire.__file__)) == live_dependencies["wire"],
             "complete original live wire decoder unchanged after all recorded transactions")
    inventory_fact = None
    if inventory is not None:
        need(directory_inventory(native,source) == inventory,
             "every original native evidence byte unchanged through the pure reader")
        inventory_raw = (json.dumps(inventory,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
        with (output / "input-inventory.json").open("xb") as stream:
            stream.write(inventory_raw)
        inventory_fact = source.identity(inventory_raw)
    need(source.check() == proof, "every complete original and derived source unchanged after the entire entry")
    producer_directory = output / "producer"
    producer_directory.mkdir(exist_ok=False)
    for source_path,fact in proof["complete_inputs"].items():
        original_path = Path(source_path)
        relative = original_path.relative_to(ROOT)
        raw = original_path.read_bytes()
        need(source.identity(raw) == fact, "each complete retained original or derived producer matches")
        target = producer_directory / relative
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
    raw_report = context["inputs"].read(output / "report.json")
    all_inputs = context["inputs"].recheck()
    receipt = dict(schema="heptatorch.int32-i64-unary.complete-entry.v1",
        status="PASS_COMPLETE_UNARY_ENTRY_ON_2371", dtype=dtype, entry=entry,
        build=context["build"], full_receiving_build=context["current"],
        complete_receiving_source_and_cold_admission=context["inverse"],
        cold_pair=context["cold"], complete_inputs=all_inputs,
        complete_original_source_proof=proof, complete_live_producer=live_before,
        complete_live_dependencies=live_dependencies,
        original_output_report=source.identity(raw_report),
        input_inventory=inventory_fact,
        complete_original_native_files_read=len(inventory) if inventory is not None else 0,
        old_I64_image_binding_explicitly_replaced=True,
        all_ten_original_build_fields_preserved=True,
        original_numeric_Owner_protocol_alias_resource_and_reader_predicates_preserved=True,
        native_executed=entry == "native", actual_Torch_executed=False,
        original_I64_active_producer_bytes_unchanged=dtype == "i64",
        entire_Int32_producer_inverse_checked=dtype == "int32",
        old_image_evidence_transferred=False, full_pytorch_rewrite_complete=False)
    with (output / "unary-entry-admission.json").open("x") as stream:
        stream.write(json.dumps(receipt,sort_keys=True,indent=2,allow_nan=False)+"\n")
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dtype",choices=DTYPES,required=True)
    parser.add_argument("--entry",choices=ENTRIES,required=True)
    parser.add_argument("--binary",type=Path,required=True)
    parser.add_argument("--build-report",type=Path,required=True)
    parser.add_argument("--reference",type=Path,required=True)
    parser.add_argument("--native",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    run_entry(args.dtype,args.entry,args.binary,args.build_report,args.reference,args.native,args.output)


if __name__ == "__main__":
    main()
