#!/usr/bin/env python3
"""Pure full-image/raw-call readback and actual pinned public Torch comparison."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def same(left,right):
    return json.dumps(left,sort_keys=True,separators=(",",":"),allow_nan=False) == \
           json.dumps(right,sort_keys=True,separators=(",",":"),allow_nan=False)


def module(path,name):
    raw = Path(path).read_bytes()
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(Path(path).read_bytes() == raw,"complete pure-reader source unchanged")
    return value


def public_word(recipe,outcome,domain):
    """Map actual return values or actual rejection families to this C ABI."""
    function = recipe["function"]
    left,right = recipe["left_id"],recipe["right_id"]
    if outcome["kind"] == "returned":
        value = outcome["value"]
        if function == "can_cast":
            need(value["kind"] == "bool" and type(value["value"]) is bool,
                 "actual public can_cast returns a literal bool")
            return int(value["value"])
        need(value["kind"] == "dtype" and type(value["id"]) is int
             and 0 <= value["id"] < 47,"actual public promote_types returns an admitted singleton")
        return value["id"]
    need(function == "promote_types","actual public can_cast has no valid-dtype refusal")
    error = outcome["exception"]
    need(error["module"] == "builtins" and error["name"] == "RuntimeError"
         and error["args"] == [{"kind":"str","value":error["message"]}],
         "complete literal actual promotion RuntimeError without normalized text")
    a,b = domain["types"][left]["name"],domain["types"][right]["name"]
    exact = {
        2:"promoteTypes with quantized numbers is not handled yet; figure out what the correct rules should be, offending types: "+a+" "+b,
        3:"Promotion from "+a+" and "+b+" is unsupported.",
        4:"Promotion for Float8 Types is not supported, attempted to promote "+a+" and "+b,
        5:"Promotion for uint16, uint32, uint64 types is not supported, attempted to promote "+a+" and "+b,
    }
    matches = [kind for kind,message in exact.items() if error["message"] == message]
    if not matches:
        # The native C ABI reports the assertion side; it does not claim to
        # reproduce a wheel-build pathname in a Python exception. The complete
        # actual unmodified exception remains in every retained reference row.
        for kind,index in ((6,"a"),(7,"b")):
            pattern = r"ix_"+index+r" != -1 INTERNAL ASSERT FAILED at .+ScalarType\.cpp.+please report a bug to PyTorch\..*"
            if re.fullmatch(pattern,error["message"],flags=re.S):
                matches.append(kind)
    need(len(matches) == 1,"one exact source rejection family for the full actual exception")
    return matches[0] << 32


def cold(directory,inputs,builder,cases,elf,transport):
    directory = Path(directory).resolve(strict=True)
    report = inputs.json(directory / "report.json")
    need(report["schema"] == "heptatorch.public-dtype.scalar-sysv.cold.v1"
         and report["status"] == "PASS_COMPLETE_PUBLIC_DTYPE_SCALAR_SYSV_COLD_BUILD_AND_CALLS"
         and report["native_executed"] is True and report["all_inputs_unchanged"] is True
         and report["true_SysV_object"] is True and report["pure_HIA_scalar_exports"] is True
         and report["native_linking_executed"] is True
         and report["total_actual_calls"] == 13456 and report["C_calls"] == report["CPP_calls"] == 6728
         and report["valid_calls_per_language"] == 4418 and report["invalid_raw_calls_per_language"] == 2310
         and report["compile_refusals"] == 4 and report["link_refusals"] == 1
         and report["public_API_qualified"] is False and report["production_shared_linker_qualified"] is False,
         "complete actual source-bound scalar ABI cold report")
    for path,fact in report["inputs"].items():
        inputs.read(path,fact)
    retained = sorted(path.relative_to(directory).as_posix() for path in directory.rglob("*")
        if path.is_file() and path != directory / "report.json" and not path.name.endswith(".tmp"))
    need(retained == report["complete_retained_artifact_paths"],
         "all original source/cold/process/object/ELF/stream files retained")
    seed = inputs.json(directory / "seed/seed-build.json")
    need(same(seed,report["seed"]),"full original seed compiler report")
    builder.seed_receipt(report["bootstrap_process"],directory / "seed-process",inputs)
    object_raw = inputs.read(directory / "public-dtype.o")
    need(report["scalar_object"]["path"] == str(directory / "public-dtype.o")
         and report["scalar_object"]["sha256"] == sha(object_raw)
         and report["scalar_object"]["bytes"] == len(object_raw)
         and same(report["scalar_object"]["inventory"],elf.scalar_object(object_raw)),
         "complete actual scalar ELF64 object independently parsed again")
    need(inputs.read(directory / "flat-compilation/scalar-exports.o") == object_raw,
         "complete original native flat and standalone compiler outputs remain identical")
    need(inputs.read(directory / "requests.raw") == cases.wire()
         and inputs.read(directory / "caller.c") == inputs.read(directory / "caller.cpp") == cases.caller(),
         "complete typed caller inputs/source contain all original raw cases")
    required = ["compile-scalar-exports","compile-native-static-linker",
        "control-duplicate-export","control-missing-export","control-borrowed-export",
        "control-reserved-loader-export","native-link-c","actual-sysv-c",
        "native-link-cpp","actual-sysv-cpp","control-duplicate-global-symbol"]
    need([item["label"] for item in report["processes"]] == required,
         "all original native compiler/linker and true scalar execution stages retained")
    for item in report["processes"]:
        label,receipt = item["label"],item["receipt"]
        expected = 2 if label.startswith("control-") else 0
        raw = builder.completed_owner(receipt,directory / label,inputs,expected)
        need(receipt["output_sha256"] == sha(raw) and receipt["output_bytes"] == len(raw),
             "entire actual process raw output exactly matches its receipt")
        request = inputs.json(directory / label / "request.json")
        need(receipt["input_sha256"] == request["input_sha256"]
             and receipt["executable_sha256"] == request["executable_sha256"]
             and sha(inputs.read(request["input"])) == request["input_sha256"]
             and sha(inputs.read(request["executable"])) == request["executable_sha256"]
             and same(receipt["executable_inspection"],elf.static_executable(inputs.read(request["executable"]))),
             "full actual executable/input request and static ELF join")
        if expected:
            need(raw == b"","no partial publication from original compile/link refusals")
    need([row["language"] for row in report["callers"]] == ["C11","C++17"],"both genuine foreign typed callers")
    observed = []
    for caller,extension in zip(report["callers"],("c","cpp")):
        builder.completed_owner(caller["foreign_compile"],directory / ("foreign-"+extension),inputs)
        binary = inputs.read(directory / ("public-dtype-"+extension))
        need(caller["executable"]["path"] == str(directory / ("public-dtype-"+extension))
             and caller["executable"]["bytes"] == len(binary)
             and caller["executable"]["sha256"] == sha(binary)
             and same(caller["executable"]["inspection"],elf.static_executable(binary)),
             "all bytes and load extents of each actually executed HIA-linked foreign caller")
        raw = inputs.read(directory / ("actual-sysv-"+extension) / "stdout.raw")
        rows = cases.decode(raw)
        need(same(rows,caller["rows"]) and caller["actual_stdout"]["sha256"] == sha(raw)
             and caller["actual_stdout"]["bytes"] == len(raw) and caller["actual_calls"] == 6728
             and caller["valid_calls"] == 4418 and caller["invalid_raw_calls"] == 2310,
             "every literal native result and original ABI domain predicate reproduced")
        observed.append(rows)
    need(observed[0] == observed[1],"entire C and C++ actual results agree")
    return report,observed[0]


def flat_receipt(directory,label,expected,inputs,image,source,produced=None):
    request = inputs.json(directory / (label+".request.json"))
    receipt = inputs.json(directory / (label+".receipt.json"))
    raw_stdout = inputs.read(directory / (label+".stdout.log"))
    child = json.loads(raw_stdout)
    output = inputs.read(directory / (label+".output.bin"))
    need(same(receipt,expected) and inputs.read(directory / (label+".stderr.log")) == b"",
         "complete actual flat-child receipt and streams remain unchanged")
    need(all(key in receipt and same(receipt[key],value) for key,value in child.items())
         and child["status"] == "returned" and type(child["abi_status"]) is int
         and child["abi_status"] == 0 and type(child["core_u32"]) is int
         and 0 < child["core_u32"] <= len(output) == 1048576
         and child["source_unchanged"] is True and child["forbidden_compiler_modules_loaded"] == []
         and child["output_sha256"] == sha(output),
         "all original actual child fields and complete mapped output buffer")
    need(request == dict(format="flat-x86-64",image=str(image),
        image_sha256=sha(inputs.read(image)),source=str(directory / (label+".input.bin")),
        source_sha256=sha(source),capacity=1048576,workspace_size=1048576,
        workspace_fill=0,output=str(directory / (label+".output.bin")))
         and inputs.read(request["source"]) == source
         and receipt["input_sha256"] == child["source_sha256"] == sha(source)
         and receipt["input_bytes"] == len(source)
         and receipt["artifact_sha256"] == child["image_sha256"] == request["image_sha256"]
         and receipt["runner_sha256"] ==
             "1d298396e97b6d362bcd51121eff1d2f411305133fadb1c974477b2dd9052c29",
         "complete original mapped-native child request, actual source/image and frozen loader")
    actual = output[:child["core_u32"]]
    if produced is not None:
        need(inputs.read(produced) == actual and receipt["produced_image"] == str(produced)
             and receipt["produced_bytes"] == len(actual)
             and receipt["produced_sha256"] == sha(actual),
             "whole native compiled result equals the actual returned buffer slice")
    return actual


def qualify(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated full native/actual-reference pure reader")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(),"fresh canonical final output")
    output.parent.mkdir(parents=True,exist_ok=True)
    checker = module(HERE / "check.py","public_dtype_sysv_checker")
    preflight = checker.check(args.upstream)
    builder = module(ROOT / "tools/current_runtime/public_dtype_sysv_v1/build.py","public_dtype_sysv_builder")
    cases = module(HERE / "cases.py","public_dtype_sysv_cases")
    elf = module(HERE / "elf.py","public_dtype_sysv_elf")
    transport = module(HERE / "transport.py","public_dtype_sysv_transport")
    reference = module(HERE / "reference.py","public_dtype_sysv_original_reference")
    inputs = builder.Inputs()
    for path,fact in preflight["inputs"].items():
        inputs.read(path,fact)
    baseline,raw_rows = cold(args.first,inputs,builder,cases,elf,transport)
    successor,second_rows = cold(args.second,inputs,builder,cases,elf,transport)
    need(raw_rows == second_rows,"all6728 actual result words identical through both independent cold builds")
    roots = [args.first.resolve(strict=True),args.second.resolve(strict=True)]
    for name in ("seed/native-compiler","seed/B3.image.bin","public-dtype.o",
                 "static-linker.image.bin","hia-elf-static-linker",
                 "caller-c.o","caller-cpp.o","public-dtype-c","public-dtype-cpp"):
        need(inputs.read(roots[0] / name) == inputs.read(roots[1] / name),
             "complete deterministic cold artifact bytes: "+name)
    for directory,report in zip(roots,(baseline,successor)):
        flat = directory / "flat-compilation"
        compiler = directory / "seed/B3.image.bin"
        source = inputs.read(ROOT / "tools/current_runtime/public_dtype_rules_v1/exports.hepta")
        flat_receipt(flat,"scalar-exports",report["scalar_object"]["flat_compile_receipt"],
                     inputs,compiler,source,directory / "flat-compilation/scalar-exports.o")
        native_linker = report["native_static_linker"]
        packer_source_path = Path("examples/hia_bootstrap/native_filter_packer.hepta")
        upstream = Path(next(path for path in report["inputs"]
            if path.endswith("/examples/hia_bootstrap/selfhost.hepta"))).parents[2]
        packer = flat / "native-filter-packer.image.bin"
        flat_receipt(flat,"native-filter-packer",native_linker["packer_compilation"],
                     inputs,compiler,inputs.read(upstream / packer_source_path),packer)
        frame = inputs.read(flat / "pack-native-static-linker.input.bin")
        import struct
        linker_flat = inputs.read(directory / "static-linker.image.bin")
        need(frame == b"HIAFLT01"+struct.pack("<Q",len(linker_flat))+linker_flat,
             "actual native packer consumed complete compiled HIA linker bytes")
        packed = flat_receipt(flat,"pack-native-static-linker",native_linker["native_pack"],
                              inputs,packer,frame)
        need(packed == inputs.read(directory / "hia-elf-static-linker")
             and same(native_linker["inspection"],elf.static_executable(packed)),
             "actual HIA-only static-linker publication")
    original,observations = reference.read(args.reference,"after-native")
    for name in ("artifact-metadata.json","capture.json","capture-original-pure.json",
                 "after-native-original-pure.json"):
        inputs.read(args.reference.resolve(strict=True) / name)
    # The complete ZIP is streamed and independently authenticated by reference;
    # do not load a nearly half-gigabyte transport into this in-memory reader.
    domain = inputs.json(ROOT / "tools/current_runtime/public_dtype_rules_v1/domain.json")
    expected = {}
    primary_records = []
    for row in observations:
        recipe = row["recipe"]
        if recipe["kind"] != "pair" or recipe["form"] != "positional":
            continue
        if (recipe["left"] != "dtype:"+domain["types"][recipe["left_id"]]["primary"]
            or recipe["right"] != "dtype:"+domain["types"][recipe["right_id"]]["primary"]):
            continue
        api = ("can_cast","promote_types").index(recipe["function"])
        key = (api,recipe["left_id"],recipe["right_id"])
        need(key not in expected,"one actual primary-positional public call for each valid native tuple")
        expected[key] = public_word(recipe,row["outcome"],domain)
        primary_records.append(dict(actual_index=recipe["index"],request=list(key),
                                    packed=expected[key],complete_actual_row=row))
    need(len(expected) == len(primary_records) == 4418
         and set(expected) == {(api,a,b) for api in range(2) for a in range(47) for b in range(47)},
         "all4418 valid C expectations originate in complete actual artifact records")
    valid,invalid,classes = 0,0,{}
    for row in raw_rows:
        key = (row["function"],row["left"],row["right"])
        if row["left"] < 47 and row["right"] < 47:
            need(row["packed"] == expected[key],
                 "actual C/C++ scalar result differs from original public Torch: "+repr(key))
            valid += 1
        else:
            need(row["packed"] == 1 << 32,
                 "raw identifier boundary has no Torch counterpart and obeys the explicit C contract")
            invalid += 1
        classes[str(row["error"])] = classes.get(str(row["error"]),0)+1
    need(valid == 4418 and invalid == 2310,"complete valid and invalid raw ABI populations")
    actual_pairs = 0
    for row in observations:
        recipe = row["recipe"]
        if recipe["kind"] == "pair":
            api = ("can_cast","promote_types").index(recipe["function"])
            key = (api,recipe["left_id"],recipe["right_id"])
            need(public_word(recipe,row["outcome"],domain) == expected[key],
                 "every actual dtype alias/builtin/form result agrees with its exact primary result")
            actual_pairs += 1
    need(actual_pairs == 29768 and len(observations)-actual_pairs == 418,
         "all actual argument forms and parser/dispatch/mode observations retained separately")
    reference_path = output.with_name(output.stem+"-actual-primary-records.json")
    with reference_path.open("x") as stream:
        stream.write(json.dumps(primary_records,sort_keys=True,allow_nan=False)+"\n")
    inputs.read(reference_path)
    need(same(checker.check(args.upstream),preflight),"complete source preflight reruns unchanged after all readback")
    need("torch" not in sys.modules,"pure final reader does not execute retained or current Torch")
    result = dict(schema="heptatorch.public-dtype.scalar-sysv.qualification.v1",
        status="PASS_COMPLETE_PUBLIC_DTYPE_SYSV_TWO_COLD_C_CPP_AND_ACTUAL30186_REFERENCE",
        native_executed=True,pure_reader_native_executed=False,
        actual_raw_calls=26912,cold_builds=2,foreign_languages=["C11","C++17"],
        valid_calls_per_language_per_cold=4418,invalid_raw_calls_per_language_per_cold=2310,
        complete_actual_reference_cases=30186,actual_reference_primary_pairs=4418,
        actual_reference_all_pair_forms=29768,parser_dispatch_observations_retained=418,
        original_plain_mode_restoration_calls=60372,
        rejection_classes=classes,reference_artifact=reference.ARTIFACT,
        reference_archive=original["archive"],actual_primary_records=str(reference_path),
        actual_primary_records_identity=inputs.rows[str(reference_path)],
        source_preflight=preflight,
        cold_reports=[str(root / "report.json") for root in roots],
        native_objects=[report["scalar_object"] for report in (baseline,successor)],
        original_private_and_full_process_predicates_retained=True,
        valid_expectations_from_actual_records_only=True,
        native_math_oracle_generated=False,retained_reference_code_executed=False,
        pure_HIA_scalar_rule_ABI_qualified=True,
        public_Python_arguments_or_dispatch_implemented=False,
        public_Python_API_qualified=False,complete_Tensor_dtype_arithmetic_qualified=False,
        production_shared_linker_qualified=False,CPython_frontend_qualified=False,
        full_PyTorch_rewrite_complete=False,registry_changed=False,
        all_complete_inputs_unchanged=True,inputs=inputs.recheck())
    builder.dump(output,result)
    print(json.dumps({key:result[key] for key in
        ("status","actual_raw_calls","actual_reference_primary_pairs",
         "pure_HIA_scalar_rule_ABI_qualified","public_Python_API_qualified")},sort_keys=True),flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream",type=Path,required=True)
    parser.add_argument("--first",type=Path,required=True)
    parser.add_argument("--second",type=Path,required=True)
    parser.add_argument("--reference",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    qualify(parser.parse_args())


if __name__ == "__main__":
    main()
