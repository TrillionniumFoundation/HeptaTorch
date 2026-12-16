#!/usr/bin/env python3
"""Produce bounded ET_DYN libraries entirely through actual HIA execution."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import traceback

ROOT = Path(__file__).resolve().parents[3]
TESTS = ROOT / "tests/public_dtype_shared_linker_v1"
CORE = Path(__file__).resolve().parent
BASE_BUILD = ROOT / "tools/current_runtime/public_dtype_sysv_v1/build.py"
BASE_SHA = "c439f8354c0c2f94f2b3d32d0f7d8590ca5047c5ee5806db47861840c8adf19f"
SOURCE_SHA = "458b174010db1108cafcf7ec546c8ba8a7c30de2a81724246eb2ca4332ba5a11"
CONTRACT_SHA = "9738691e7cf695171218cab1f1a617e1e097b12f6d228bfca43aa175dc88afe8"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def same(left,right):
    return json.dumps(left,sort_keys=True,separators=(",",":"),allow_nan=False) == \
           json.dumps(right,sort_keys=True,separators=(",",":"),allow_nan=False)


def load(path,name,expected=None):
    path = Path(path)
    raw = path.read_bytes()
    need(expected is None or sha(raw) == expected,"complete source: "+str(path))
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(path.read_bytes() == raw,"whole source unchanged while importing")
    return value


def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized native shared producer")
    upstream,first,second,reference = [Path(value).resolve(strict=True) for value in
         (args.upstream,args.first,args.second,args.reference)]
    output = Path(args.output).absolute()
    need(output == output.resolve() and not output.exists(),"fresh canonical shared application")
    output.mkdir(parents=True)
    base = load(BASE_BUILD,"shared_original_scalar_builder",BASE_SHA)
    inputs = base.Inputs()
    report = dict(schema="heptatorch.public-dtype.native-shared-build.v1",
        status="FAIL_COMPLETE_PUBLIC_DTYPE_SHARED_BUILD",cold=[],inputs={},
        production_shared_library_generated=False,public_Python_API_qualified=False,
        CPython_frontend_qualified=False,full_PyTorch_qualified=False)
    def save():
        report["inputs"] = dict(inputs.rows)
        base.dump(output / "report.json",report)
    try:
        inputs.read(Path(__file__))
        inputs.read(BASE_BUILD,dict(sha256=BASE_SHA))
        checker = base.module(TESTS / "check.py","shared_source_check",inputs)
        checked = checker.check(upstream)
        for path,fact in checked["inputs"].items():
            inputs.read(path,fact)
        source = inputs.read(CORE / "linker.hepta",dict(sha256=SOURCE_SHA))
        inputs.read(CORE / "source-contract.json",dict(sha256=CONTRACT_SHA))
        elf = base.module(TESTS / "elf.py","shared_complete_ELF_reader",inputs)
        cases = base.module(TESTS / "cases.py","shared_complete_foreign_calls",inputs)
        parent = base.module(TESTS / "parent.py","shared_complete_parent_gate",inputs)
        before,proof = parent.qualify("before",upstream,first,second,reference,
                                     output / "parent-before.json")
        report["parent_before"] = dict(report=str(output / "parent-before.json"),inverse=proof)
        inputs.read(output / "parent-before.json")
        inputs.read(Path(before["actual_primary_records"]))
        need(before["status"] == "PASS_COMPLETE_PUBLIC_DTYPE_SYSV_TWO_COLD_C_CPP_AND_ACTUAL30186_REFERENCE"
             and before["actual_raw_calls"] == 26912 and before["actual_reference_primary_pairs"] == 4418,
             "complete original actual cold scalar and reference gate admitted")
        sys.path.insert(0,str(upstream))
        from tools import qualify_hia_selfhost as native
        from tools import hia_selfhost_process_owner as owner
        from tools import hia_selfhost_contract as contract
        need(native.NATIVE_OBSERVER is None,"entire original standalone borrowed-buffer observer")
        source_contract = contract.validate_contract()
        for path,digest in source_contract["source_identity"]["files"].items():
            inputs.read(upstream / path,dict(sha256=digest))
        inputs.read(upstream / contract.CONTRACT_PATH)
        transport = base.module(ROOT / "tests/public_dtype_sysv_v1/transport.py",
                                "shared_original_exec_transport",inputs)
        old_elf = base.module(ROOT / "tests/public_dtype_sysv_v1/elf.py",
                              "shared_original_static_ELF_reader",inputs)
        child = upstream / "tools/hia_selfhost_cli_child.py"
        caller_source,caller_proof = cases.caller()
        report["foreign_caller_source_inverse"] = caller_proof
        header = inputs.read(ROOT / "tools/current_runtime/public_dtype_rules_v1/heptatorch_dtype.h")
        for index,cold_parent in enumerate((first,second)):
            cold = output / ("first" if index == 0 else "second")
            cold.mkdir()
            flat = cold / "native"
            flat.mkdir()
            candidate = dict(parent=str(cold_parent),directory=str(cold),processes=[],native_cases=[])
            report["cold"].append(candidate)
            save()
            compiler = cold_parent / "seed/native-compiler"
            flat_compiler = cold_parent / "seed/B3.image.bin"
            object_path = cold_parent / "public-dtype.o"
            object_bytes = inputs.read(object_path)
            original_inspection = old_elf.scalar_object(object_bytes)
            object_inspection = elf.scalar_object(object_bytes)
            inputs.read(compiler)
            inputs.read(flat_compiler)
            def execute(label,executable,payload,expected=0):
                image = inputs.read(executable)
                receipt,raw = transport.execute(cold,label,executable,payload,
                    owner=owner,child=child,inspector=old_elf.static_executable)
                need(base.completed_owner(receipt,cold / label,inputs,expected) == raw
                     and receipt["input_sha256"] == sha(payload)
                     and receipt["executable_sha256"] == sha(image)
                     and receipt["output_sha256"] == sha(raw)
                     and receipt["output_bytes"] == len(raw),"complete actual native filter process")
                candidate["processes"].append(dict(label=label,receipt=receipt))
                save()
                return raw
            linker_bytes = execute("compile-shared-linker",compiler,source)
            linker_image = cold / "shared-linker.image.bin"
            linker_image.write_bytes(linker_bytes)
            inputs.read(linker_image)
            independently_compiled,compile_receipt = native.compile_stage(
                flat,"shared-linker",flat_compiler,source)
            need(inputs.read(independently_compiled) == linker_bytes,
                 "whole stock CLI and independent flat compiler shared-linker bytes equal")
            candidate["linker_compile_receipt"] = compile_receipt
            packer = cold_parent / "flat-compilation/native-filter-packer.image.bin"
            inputs.read(packer)
            frame = b"HIAFLT01"+struct.pack("<Q",len(linker_bytes))+linker_bytes
            packed_receipt,packed_output = native.invoke(flat,"pack-shared-linker",packer,frame)
            need(packed_receipt["status"] == "returned" and packed_receipt["abi_status"] == 0
                 and 176 < packed_receipt["core_u32"] <= len(packed_output)
                 and packed_receipt["source_unchanged"] is True
                 and packed_receipt["forbidden_compiler_modules_loaded"] == [],
                 "actual original HIA packer emits the new native filter")
            executable_bytes = packed_output[:packed_receipt["core_u32"]]
            executable = cold / "hia-elf-shared-linker"
            executable.write_bytes(executable_bytes)
            executable.chmod(0o700)
            candidate["packed_linker"] = dict(path=str(executable),bytes=len(executable_bytes),
                sha256=sha(executable_bytes),inspection=old_elf.static_executable(executable_bytes),
                receipt=packed_receipt)
            inputs.read(executable)
            def invoke(label,payload,capacity=1<<20,workspace=128):
                receipt,raw = native.invoke(flat,label,linker_image,payload,
                    capacity=capacity,workspace_size=workspace,workspace_fill=0xe3)
                need(receipt["status"] == "returned" and receipt["abi_status"] == 0
                     and receipt["source_unchanged"] is True
                     and receipt["forbidden_compiler_modules_loaded"] == []
                     and receipt["input_sha256"] == sha(payload)
                     and receipt["artifact_sha256"] == sha(linker_bytes)
                     and receipt["runner_sha256"] == sha(inputs.read(native.CHILD))
                     and receipt["output_sha256"] == sha(raw) and len(raw) == capacity,
                     "entire actual bounded borrowed-buffer native call")
                need(inputs.json(flat / (label+".receipt.json")) == receipt
                     and inputs.read(flat / (label+".input.bin")) == payload
                     and inputs.read(flat / (label+".output.bin")) == raw
                     and inputs.read(flat / (label+".stderr.log")) == b"",
                     "complete original native child streams, request and receipt")
                inputs.read(flat / (label+".request.json"))
                inputs.read(flat / (label+".stdout.log"))
                candidate["native_cases"].append(dict(label=label,receipt=receipt))
                save()
                return receipt,raw
            linked,all_output = invoke("shared-object",object_bytes)
            size = linked["core_u32"]
            need(0 < size <= 270784 and all_output[size:] == b"\xa5"*((1<<20)-size),
                 "entire shared output extent and unchanged output suffix")
            library_bytes = all_output[:size]
            inspection = elf.shared_library(library_bytes,object_bytes)
            standalone = execute("standalone-shared-object",executable,object_bytes)
            need(standalone == library_bytes,"whole native flat and actual standalone HIA ET_DYN bytes equal")
            library = cold / "libheptatorch_dtype.so"
            library.write_bytes(library_bytes)
            inputs.read(library)
            candidate["library"] = dict(path=str(library),bytes=size,sha256=sha(library_bytes),
                inspection=inspection,original_object=object_inspection,
                original_full_scalar_inventory=original_inspection,
                production_bytes_from_HIA_only=True)
            for label,bad_source in cases.refused_objects(object_bytes):
                receipt,raw = invoke("refuse-"+label,bad_source)
                need(receipt["core_u32"] == 4294967295 and receipt["output_unchanged"] is True
                     and raw == b"\xa5"*(1<<20),"complete native invalid-object output atomicity: "+label)
            for label,capacity,workspace in (
                ("zero-output",0,128),("one-output",1,128),("short-output",size-1,128),
                ("zero-workspace",size,0),("one-workspace",size,1),("short-workspace",size,127)):
                receipt,raw = invoke(label,object_bytes,capacity,workspace)
                need(receipt["core_u32"] == 4294967294 and receipt["output_unchanged"] is True
                     and raw == b"\xa5"*capacity,"complete native no-space output atomicity: "+label)
            receipt,raw = invoke("exact-output-and-workspace",object_bytes,size,128)
            need(receipt["core_u32"] == size and raw == library_bytes,
                 "exact minimum output and workspace produce the entire identical shared library")
            need(execute("standalone-invalid",executable,object_bytes+b"\0",2) == b"",
                 "actual standalone filter refuses invalid object without publication")
            candidate["invalid_object_controls"] = 41
            candidate["no_space_controls"] = 6
            candidate["exact_capacity_controls"] = 1
            candidate["native_flat_cases"] = len(candidate["native_cases"])
            need(candidate["native_flat_cases"] == 49,"all actual success/refusal/capacity cases")
            save()
            (cold / "caller.c").write_bytes(caller_source)
            (cold / "caller.cpp").write_bytes(caller_source)
            (cold / "heptatorch_dtype.h").write_bytes(header)
            (cold / "requests.raw").write_bytes(cases.original().wire())
            for name in ("caller.c","caller.cpp","heptatorch_dtype.h","requests.raw"):
                inputs.read(cold / name)
            candidate["callers"] = []
            for language,command,extension in (("C11","cc","c"),("C++17","c++","cpp")):
                host = shutil.which(command)
                need(host is not None,"independent real C/C++ test compiler available")
                host = Path(host).resolve(strict=True)
                inputs.read(host)
                foreign_directory = cold / ("foreign-"+extension)
                foreign_directory.mkdir()
                caller = cold / ("actual-dlopen-"+extension)
                flags = ["-std=c11"] if extension == "c" else ["-std=c++17","-fno-exceptions","-fno-rtti"]
                argv = [str(host),*flags,"-O2",str(cold / ("caller."+extension)),
                        "-ldl","-o",str(caller)]
                environment = {"PATH":"/usr/bin:/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8","TZ":"UTC"}
                foreign = owner.run_owned(argv,cwd=str(cold),env=environment,
                    stdout_path=foreign_directory / "stdout.raw",
                    stderr_path=foreign_directory / "stderr.raw",
                    receipt_path=foreign_directory / "owner.json",qualification_seconds=120)
                need(base.completed_owner(foreign,foreign_directory,inputs) == b"",
                     "entire real foreign compiler completed only the test harness")
                caller_bytes = inputs.read(caller)
                runtime_directory = cold / ("dynamic-"+extension)
                runtime_directory.mkdir()
                loader_directory = runtime_directory / "loader"
                loader_directory.mkdir()
                actual_argv = [str(caller),str(library),str(loader_directory)]
                actual = owner.run_owned(actual_argv,cwd=str(cold),env=environment,
                    stdout_path=runtime_directory / "stdout.raw",
                    stderr_path=runtime_directory / "stderr.raw",
                    receipt_path=runtime_directory / "owner.json",qualification_seconds=15)
                observed = base.completed_owner(actual,runtime_directory,inputs)
                phases = cases.decode(observed)
                loader = cases.verify_loader(loader_directory,library,inspection,inputs)
                row = dict(language=language,foreign_compiler=str(host),
                    foreign_compile=foreign,foreign_argv=argv,
                    executable=dict(path=str(caller),bytes=len(caller_bytes),sha256=sha(caller_bytes)),
                    source=dict(path=str(cold / ("caller."+extension)),
                                bytes=len(caller_source),sha256=sha(caller_source)),
                    actual=actual,actual_argv=actual_argv,
                    actual_stdout=dict(path=str(runtime_directory / "stdout.raw"),
                                       bytes=len(observed),sha256=sha(observed)),
                    loader=loader,actual_calls=13456,phases=phases,
                    valid_calls_per_phase=4418,invalid_raw_calls_per_phase=2310,
                    original_6728_loop_unchanged=True)
                candidate["callers"].append(row)
                save()
            need(same(candidate["callers"][0]["phases"],candidate["callers"][1]["phases"]),
                 "every actual C and C++ word agrees across both real load/unload phases")
            candidate["actual_scalar_calls"] = 26912
            candidate["actual_dlopen_calls"] = candidate["actual_dlclose_calls"] = 4
            save()
        left,right = report["cold"]
        for name in ("shared-linker.image.bin","hia-elf-shared-linker","libheptatorch_dtype.so",
                     "caller.c","caller.cpp","heptatorch_dtype.h","requests.raw"):
            need(inputs.read(Path(left["directory"]) / name) ==
                 inputs.read(Path(right["directory"]) / name),
                 "complete independent cold artifact equality: "+name)
        need(same(left["callers"][0]["phases"],right["callers"][0]["phases"]),
             "every actual dynamic result word agrees across two independent cold native chains")
        after,proof = parent.qualify("after",upstream,first,second,reference,
                                    output / "parent-after.json")
        report["parent_after"] = dict(report=str(output / "parent-after.json"),inverse=proof)
        inputs.read(output / "parent-after.json")
        actual_records = inputs.json(Path(after["actual_primary_records"]))
        need(inputs.read(Path(before["actual_primary_records"])) ==
             inputs.read(Path(after["actual_primary_records"])),
             "all complete original actual primary rows unchanged across shared execution")
        expected = {tuple(row["request"]):row["packed"] for row in actual_records}
        need(len(actual_records) == len(expected) == 4418
             and set(expected) == {(api,a,b) for api in range(2) for a in range(47) for b in range(47)},
             "all valid shared ABI expectations originate in actual independently authenticated Torch rows")
        total = 0
        for candidate in report["cold"]:
            for caller in candidate["callers"]:
                for phase in caller["phases"]:
                    valid,invalid = 0,0
                    for row in phase:
                        key = (row["function"],row["left"],row["right"])
                        if row["left"] < 47 and row["right"] < 47:
                            need(row["packed"] == expected[key],
                                 "real loaded C/C++ result differs from original actual Torch: "+repr(key))
                            valid += 1
                        else:
                            need(row["packed"] == 1 << 32,
                                 "raw invalid identifier follows the independent public C ABI contract")
                            invalid += 1
                    need(valid == 4418 and invalid == 2310,"complete shared valid and raw-invalid populations")
                    total += valid+invalid
        need(total == 53824,"all two-cold, two-language, two-load actual shared calls")
        need(contract.validate_contract() == source_contract,"complete original stock sources unchanged")
        need(same(checker.check(upstream),checked),"whole shared-source preflight unchanged after execution")
        retained = []
        for path in sorted(output.rglob("*")):
            if path.is_file() and path != output / "report.json" and not path.name.endswith(".tmp"):
                inputs.read(path)
                retained.append(path.relative_to(output).as_posix())
        report["complete_retained_artifact_paths"] = sorted(retained)
        report.update(status="PASS_COMPLETE_PUBLIC_DTYPE_SHARED_BUILD_AND_ACTUAL_CALLS",
            production_shared_library_generated=True,
            production_shared_bytes_generated_by_native_HIA_only=True,
            production_shared_host_linker_used=False,production_shared_host_ELF_writer_used=False,
            original_B0_Python_GNU_ld_dependency_retained=True,host_linker_used_for_test_callers_only=True,
            whole_static_parent_gate_before_and_after=True,original_static_actual_calls=26912,
            actual_shared_scalar_calls=53824,actual_dlopen_calls=8,actual_dlclose_calls=8,
            actual_dlsym_export_calls=16,actual_missing_symbol_refusals=8,
            cold_builds=2,foreign_languages=["C11","C++17"],valid_calls_per_phase=4418,
            invalid_raw_calls_per_phase=2310,bounded_linker_flat_calls=98,
            native_compile_and_pack_flat_calls=4,total_new_flat_native_calls=102,
            invalid_object_controls=82,no_space_controls=12,exact_capacity_controls=2,
            standalone_invalid_controls=2,valid_expectations_from_actual_records_only=True,
            native_type_rule_oracle_generated=False,all_complete_inputs_unchanged=True,
            source_preflight=checked,inputs=inputs.recheck())
        save()
        print(json.dumps({key:report[key] for key in
            ("status","actual_shared_scalar_calls","actual_dlopen_calls",
             "production_shared_bytes_generated_by_native_HIA_only","public_Python_API_qualified")},
            sort_keys=True),flush=True)
        return report
    except BaseException:
        report["traceback"] = traceback.format_exc()
        save()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("upstream","first","second","reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
