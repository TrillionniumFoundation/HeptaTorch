#!/usr/bin/env python3
"""Execute complete original binary matrices and geometry gates on fully admitted2487."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DTYPES = ("int32","i64")
ENTRIES = ("native","replay","geometry","huge-comparison")


def need(ok,reason):
    if not ok:
        raise AssertionError(reason)


def load(path,name):
    spec = importlib.util.spec_from_file_location(name,path)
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



def run_entry(dtype,entry,binary,build_path,reference,native,output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized complete producer entry")
    need(dtype in DTYPES and entry in ENTRIES,"exact complete binary producer and dtype")
    source = load(HERE / "sources.py","binary_entry_complete_sources")
    proof = source.check()
    bridge = load(HERE / "build_binding.py","binary_entry_full2487_admission")
    binary,build_path,reference = (Path(path).resolve(strict=True) for path in (binary,build_path,reference))
    need(binary.name == "heptatorch" and binary.parent.name == "cold-a"
         and build_path == binary.parent / "build.json","entire receiving application primary build")
    context = bridge.context(binary.parent.parent)
    need(context["source_proof"] == proof
         and context["bind_build"](build_path,binary) == context["build"],
         "all twelve original binary build fields bind the full actual cold pair")
    output = Path(output).absolute()
    need(not output.exists() and output == output.resolve() and not output.is_symlink(),
         "fresh canonical complete entry output")
    original = dtype == "i64"
    prefix = "i64_" if original else ""
    if entry == "replay":
        path = ROOT / "tests/rankn_i64_default_binary/replay.py" if original else HERE / "replay.py"
    else:
        name = {"native":"qualify.py","geometry":"geometry_control.py",
                "huge-comparison":"compare_huge_empty.py"}[entry]
        path = HERE / (prefix+name)
    program = load(path,"complete_binary_"+dtype+"_"+entry.replace("-","_"))
    live_before = source.live_code(program,path)
    inputs_before = directory_inventory(reference,source)
    inventory = None
    actual_native = entry in ("native","geometry")
    if entry == "native":
        arguments = ["--binary",binary,"--build-report",build_path,
                     "--reference",reference,"--output",output]
    elif entry == "geometry":
        arguments = ["--binary",binary,"--build-report",build_path,"--output",output]
    else:
        need(native is not None,"pure entry requires the complete actual native directory")
        native = Path(native).resolve(strict=True)
        need(not output.is_relative_to(native) and not native.is_relative_to(output),
             "pure comparison is separate from immutable native evidence")
        inventory = directory_inventory(native,source)
        actual = json.loads((native / "report.json").read_bytes())
        expected_tag = "I64" if original else "INT32"
        if entry == "replay":
            actual_inputs = json.loads((native / "inputs.json").read_bytes())
            need(actual["status"] == "PASS_RANKN_"+expected_tag+"_DEFAULT_BINARY_NATIVE_TORCH_AND_LIFECYCLE"
                 and actual["full_matrix"] and actual["native_executed"] and actual["cases"] == 2559
                 and actual["calls"] == 7677 and actual["native_processes"] == 82
                 and actual["identity"] == actual_inputs and actual_inputs["build"] == context["build"],
                 "complete main2559 native execution belongs to the fully admitted current binary")
            arguments = ["--native",native,"--reference",reference,"--output",output / "report.json"]
        else:
            need(actual["status"] == "PASS_GEOMETRY_BOUNDARIES"
                 and actual["native_executed"] and not actual["torch_executed"]
                 and actual["inputs_unchanged"] and len(actual["cases"]) == 7
                 and actual["input_construction_refusals"] == 1 and actual["executed_operator_actions"] == 18
                 and actual["current_constructor_prefix_overflow_refusal_checked"]
                 and actual["build"] == context["build"],
                 "all seven original geometry controls ran on the same complete receiving source and ELF")
            arguments = ["--reference",reference,"--native-control",native / "report.json",
                         "--binary",binary,"--build-report",build_path,"--output",output / "report.json"]
        output.mkdir(parents=True,exist_ok=False)
    original_argv = list(sys.argv)
    try:
        sys.argv = [str(path),*[str(value) for value in arguments]]
        program.main()
    finally:
        sys.argv = original_argv
    need(source.live_code(program,path) == live_before,
         "every executed producer function and class method equals its complete physical CodeType")
    need(directory_inventory(reference,source) == inputs_before,
         "all complete original reference bytes remain unchanged")
    report_raw = context["inputs"].read(output / "report.json")
    report = json.loads(report_raw)
    need((report["identity"]["build"] if entry == "native" else
          report["build"] if entry == "geometry" else context["build"]) == context["build"],
         "actual native results carry the full current build facts")
    inventory_fact = None
    if inventory is not None:
        need(directory_inventory(native,source) == inventory,
             "every original native evidence byte remains unchanged through complete pure readback")
        raw = (json.dumps(inventory,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
        with (output / "input-inventory.json").open("xb") as stream:
            stream.write(raw)
        inventory_fact = source.identity(raw)
    reference_raw = (json.dumps(inputs_before,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with (output / "reference-inventory.json").open("xb") as stream:
        stream.write(reference_raw)
    need(source.check() == proof,"all complete original/derived producers remain byte-identical")
    producer_directory = output / "producer"
    producer_directory.mkdir(exist_ok=False)
    for producer_path,fact in proof["complete_inputs"].items():
        producer = Path(producer_path)
        raw = producer.read_bytes()
        need(source.identity(raw) == fact,"whole executed producer retained at its exact admitted identity")
        target = producer_directory / producer.relative_to(ROOT)
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
    receipt = dict(schema="heptatorch.int32-i64-binary.complete-entry.v1",
        status="PASS_COMPLETE_BINARY_ENTRY_ON_2487",dtype=dtype,entry=entry,
        build=context["build"],full_receiving_build=context["current"],
        complete_receiving_source_and_cold_admission=context["inverse"],
        complete_receiving_physical_admissions=context["complete_physical_admissions"],
        complete_physical_admissions_retained=True,physical_stat_fields_are_host_local=True,
        cold_pair=context["cold"],complete_inputs=context["inputs"].recheck(),
        complete_original_source_proof=proof,complete_live_producer=live_before,
        original_output_report=source.identity(report_raw),input_inventory=inventory_fact,
        complete_original_native_files_read=len(inventory) if inventory is not None else 0,
        reference_inventory=source.identity(reference_raw),complete_original_reference_files_read=len(inputs_before),
        original_I64_admission_explicitly_migrated=True,all_twelve_original_binary_build_fields_preserved=True,
        original_main_numeric_Owner_protocol_alias_and_resource_predicates_preserved=True,
        current_constructor_policy=proof["current_constructor_policy"],
        empty_layout_contract_migration=proof["empty_layout_contract_migration"],
        original_I64_B_C_expectations_explicitly_migrated=True,
        native_executed=actual_native,actual_Torch_executed=False,
        geometry_comparison_is_receipt_comparison=entry == "huge-comparison",
        geometry_transport_independently_replayed_here=False,
        old_image_evidence_transferred=False,full_pytorch_rewrite_complete=False)
    with (output / "binary-entry-admission.json").open("x") as stream:
        stream.write(json.dumps(receipt,sort_keys=True,indent=2,allow_nan=False)+"\n")
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dtype",choices=DTYPES,required=True)
    parser.add_argument("--entry",choices=ENTRIES,required=True)
    for name in ("binary","build-report","reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--native",type=Path)
    args = parser.parse_args()
    run_entry(args.dtype,args.entry,args.binary,args.build_report,args.reference,args.native,args.output)


if __name__ == "__main__":
    main()
