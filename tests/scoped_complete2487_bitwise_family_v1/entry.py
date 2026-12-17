#!/usr/bin/env python3
"""Execute complete bitwise matrices and full physical readers on legacy-session2487."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DTYPES = ("int32","i64")
ENTRIES = ("native","replay")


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
    need(dtype in DTYPES and entry in ENTRIES,"exact complete bitwise producer and dtype")
    source = load(ROOT / "tests/scoped_complete2487_bitwise_v1/sources.py","bitwise_entry_complete_sources")
    proof = source.check()
    bridge = load(ROOT / "tests/scoped_complete2487_bitwise_v1/build_binding.py","bitwise_entry_full2469_admission")
    binary,build_path,reference = (Path(path).resolve(strict=True) for path in (binary,build_path,reference))
    need(binary.name == "heptatorch" and binary.parent.name == "cold-a"
         and build_path == binary.parent / "build.json","entire receiving application primary build")
    context = bridge.context(binary.parent.parent)
    context["inputs"].read(Path(__file__))
    need(context["source_proof"] == proof
         and context["bind_build"](build_path,binary) == context["build"],
         "all ten original bitwise build fields bind the full actual cold pair")
    output = Path(output).absolute()
    need(not output.exists() and output == output.resolve() and not output.is_symlink(),
         "fresh canonical complete entry output")
    package = ROOT / "tests" / ("scoped_complete2487_bitwise_i64_v1" if dtype == "i64" else "scoped_complete2487_bitwise_v1")
    path = package / ("qualify.py" if entry == "native" else "replay.py")
    program = load(path,"complete_bitwise_"+dtype+"_"+entry)
    live_before = source.live_code(program,path.read_bytes(),str(path))
    inputs_before = directory_inventory(reference,source)
    inventory = None
    actual_native = entry == "native"
    if actual_native:
        arguments = ["--binary",binary,"--build-report",build_path,
                     "--reference",reference,"--output",output]
    else:
        need(native is not None,"pure entry requires the complete actual native directory")
        native = Path(native).resolve(strict=True)
        need(not output.is_relative_to(native) and not native.is_relative_to(output),
             "pure comparison is separate from immutable native evidence")
        inventory = directory_inventory(native,source)
        actual = json.loads((native / "report.json").read_bytes())
        actual_inputs = json.loads((native / "inputs.json").read_bytes())
        expected_tag = "I64" if dtype == "i64" else "INT32"
        planned = proof["populations"][dtype]
        need(actual["status"] == "PASS_RANKN_"+expected_tag+"_BITWISE_NATIVE_TORCH_AND_LIFECYCLE"
             and actual["full_matrix"] and actual["native_executed"] and actual["cases"] == 2559
             and actual["calls"] == 7677 and actual["native_processes"] == 82
             and actual["frames"] == planned["frames"]
             and actual["resource_address_limit_bytes"] == 56 << 20 and actual["resource_refusals"] == 3
             and actual["identity"] == actual_inputs and actual_inputs["build"] == context["build"],
             "all actual bitwise2559 native inputs and physical/resource records belong to the complete current image")
        arguments = ["--native",native,"--reference",reference,"--output",output / "report.json"]
        output.mkdir(parents=True,exist_ok=False)
    original_argv = list(sys.argv)
    try:
        sys.argv = [str(path),*[str(value) for value in arguments]]
        program.main()
    finally:
        sys.argv = original_argv
    need(source.live_code(program,path.read_bytes(),str(path)) == live_before,
         "every executed producer function and class method equals its complete physical CodeType")
    need(directory_inventory(reference,source) == inputs_before,
         "all complete original reference bytes remain unchanged")
    report_raw = context["inputs"].read(output / "report.json")
    report = json.loads(report_raw)
    need((report["identity"]["build"] if actual_native else context["build"]) == context["build"],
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
    receipt = dict(schema="heptatorch.int32-i64-bitwise.complete-entry.v1",
        status="PASS_COMPLETE_BITWISE_ENTRY_ON_SCOPED_COMPLETE2487",dtype=dtype,entry=entry,
        build=context["build"],full_receiving_build=context["current"],
        complete_receiving_source_and_cold_admission=context["inverse"],
        cold_pair=context["cold"],complete_inputs=context["inputs"].recheck(),
        complete_current_physical_admission=context["complete_current_physical_admission"],
        current_physical_and_historical_content_custody_distinct=True,
        complete_original_source_proof=proof,complete_live_producer=live_before,
        original_output_report=source.identity(report_raw),input_inventory=inventory_fact,
        complete_original_native_files_read=len(inventory) if inventory is not None else 0,
        reference_inventory=source.identity(reference_raw),complete_original_reference_files_read=len(inputs_before),
        original_I64_admission_explicitly_migrated=True,all_ten_original_bitwise_build_fields_preserved=True,
        original_main_numeric_Owner_protocol_alias_and_resource_predicates_preserved=True,
        original_resource_limit_bytes=56 << 20,all_original_I64_8109_frames_and_full_predicates_required=True,
        Int32_added_mixed_dtype_control_frames=21,
        native_executed=actual_native,actual_Torch_executed=False,
        old_image_evidence_transferred=False,full_pytorch_rewrite_complete=False)
    with (output / "bitwise-entry-admission.json").open("x") as stream:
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
