#!/usr/bin/env python3
"""Build five true SysV HIA exports and observe complete foreign/public argument calls."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import struct
import sys
import traceback

ROOT = Path(__file__).resolve().parents[3]
TESTS = ROOT / "tests/public_dtype_arguments_v1"
CORE = ROOT / "tools/current_runtime/public_dtype_arguments_v1"
BASE = ROOT / "tools/current_runtime/public_dtype_sysv_v1/build.py"
BASE_SHA = "c439f8354c0c2f94f2b3d32d0f7d8590ca5047c5ee5806db47861840c8adf19f"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def same(left,right):
    return json.dumps(left,sort_keys=True,separators=(",",":"),allow_nan=False) == \
           json.dumps(right,sort_keys=True,separators=(",",":"),allow_nan=False)


def bootstrap():
    raw = BASE.read_bytes()
    need(sha(raw) == BASE_SHA,"complete original source/input/process builder")
    spec = importlib.util.spec_from_file_location("argument_original_builder",BASE)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(BASE),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(BASE.read_bytes() == raw,"whole original builder unchanged while loading")
    return value


def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized native argument runtime producer")
    upstream,first,second,shared,reference = [Path(value).resolve(strict=True) for value in
        (args.upstream,args.first,args.second,args.shared,args.reference)]
    output = Path(args.output).absolute()
    need(output == output.resolve() and not output.exists(),"fresh canonical argument runtime application")
    output.mkdir(parents=True)
    base = bootstrap()
    inputs = base.Inputs()
    report = dict(schema="heptatorch.public-dtype.arguments.native-build.v1",
        status="FAIL_COMPLETE_PUBLIC_DTYPE_ARGUMENT_RUNTIME",cold=[],inputs={},
        native_compiler_executed=False,actual_argument_SysV_qualified=False,
        actual_thin_Python_bridge_qualified=False,pure_HIA_CPython_frontend_qualified=False,
        public_API_total_qualified=False,production_registry_changed=False)
    def save():
        report["inputs"] = dict(inputs.rows)
        base.dump(output / "report.json",report)
    try:
        inputs.read(Path(__file__))
        inputs.read(BASE,dict(sha256=BASE_SHA))
        checker = base.module(TESTS / "check.py","argument_runtime_source_check",inputs)
        checked = checker.check(upstream)
        for path,fact in checked["inputs"].items():
            inputs.read(path,fact)
        cases = base.module(TESTS / "cases.py","argument_complete_fixtures",inputs)
        controls = base.module(TESTS / "controls.py","argument_full_object_controls",inputs)
        loader = base.module(TESTS / "loader.py","argument_full_loader_reader",inputs)
        compare = base.module(TESTS / "compare.py","argument_full_bridge_reader",inputs)
        capture = base.module(TESTS / "capture.py","argument_original_capture_receiver",inputs)
        host_adapter = base.module(TESTS / "host_adapter.py","argument_host_call_infrastructure",inputs)
        parent = base.module(TESTS / "parent.py","argument_whole_shared_parent",inputs)
        elf = base.module(ROOT / "tests/public_dtype_shared_linker_v1/elf.py","argument_generic_ELF",inputs)
        old_elf = base.module(ROOT / "tests/public_dtype_sysv_v1/elf.py","argument_static_ELF",inputs)
        oracle = base.module(ROOT / "tests/public_dtype_sysv_v1/reference.py","argument_whole_actual_reference",inputs)
        before,proof = parent.qualify("before",upstream,first,second,reference,shared,
                                     output / "parent-before.json")
        inputs.read(output / "parent-before.json")
        need(before["status"] == "PASS_COMPLETE_NATIVE_HIA_SHARED_TWO_COLD_C_CPP_DLOPEN_AND_ACTUAL30186"
             and before["actual_shared_scalar_calls"] == 53824 and before["native_children_new_flat"] == 102
             and before["native_owned_stage_invocations"] == 14,
             "complete successful original shared/SysV/actual Torch gates are re-admitted before the successor")
        report["parent_before"] = dict(report=str(output / "parent-before.json"),inverse=proof)
        primary = inputs.json(Path(before["whole_original_parent_final"]["actual_primary_records"]))
        reference_before,actual_rows = oracle.read(reference,"arguments-fixture-before")
        for name in ("artifact-metadata.json","capture.json","capture-original-pure.json",
                     "arguments-fixture-before-original-pure.json"):
            inputs.read(reference / name)
        wire,requests,population = cases.fixtures(actual_rows,primary)
        need(population["raw_ABI_controls"] == 522 and population["total_native_calls_per_load"] == 67344,
             "entire fixed actual-public and independent raw argument matrix")
        (output / "requests.raw").write_bytes(wire)
        base.dump(output / "requests.json",requests)
        base.dump(output / "actual-reference-rows.json",actual_rows)
        base.dump(output / "actual-primary-rows.json",primary)
        for name in ("requests.raw","requests.json","actual-reference-rows.json","actual-primary-rows.json"):
            inputs.read(output / name)
        trace_population = compare.population(actual_rows,primary,cases)
        report.update(actual_reference_before=reference_before,population=population,
            complete_trace_population=trace_population,source_preflight=checked,
            foreign_calls_planned=len(requests)*8,
            bridge_native_calls_planned=trace_population["actual_native_calls"]*2)
        source = inputs.read(CORE / "exports.hepta")
        need(len(source) == 27326 and sha(source) ==
             "b0c506234ea05fe1b2ff0837557afe2624c3d6d71b1147cdafb444e774c32fd3",
             "whole16 native HIA functions and five real scalar export declarations")
        sys.path.insert(0,str(upstream))
        from tools import qualify_hia_selfhost as native
        from tools import hia_selfhost_process_owner as owner
        from tools import hia_selfhost_contract as contract
        need(native.NATIVE_OBSERVER is None,"entire original flat native observer remains active")
        source_contract = contract.validate_contract()
        for path,digest in source_contract["source_identity"]["files"].items():
            inputs.read(upstream / path,dict(sha256=digest))
        inputs.read(upstream / contract.CONTRACT_PATH)
        transport = base.module(ROOT / "tests/public_dtype_sysv_v1/transport.py","argument_original_exec",inputs)
        child = upstream / "tools/hia_selfhost_cli_child.py"
        environment = {"PATH":"/usr/bin:/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8","TZ":"UTC"}
        caller_source = inputs.read(TESTS / "caller.c")
        headers = {
            "heptatorch_dtype.h":inputs.read(ROOT / "tools/current_runtime/public_dtype_rules_v1/heptatorch_dtype.h"),
            "heptatorch_dtype_arguments.h":inputs.read(CORE / "heptatorch_dtype_arguments.h"),
        }
        save()
        for index,scalar_parent in enumerate((first,second)):
            name = "first" if index == 0 else "second"
            cold = output / name
            cold.mkdir()
            flat = cold / "native"
            flat.mkdir()
            shared_parent = shared / name
            compiler = scalar_parent / "seed/native-compiler"
            flat_compiler = scalar_parent / "seed/B3.image.bin"
            linker_image = shared_parent / "shared-linker.image.bin"
            linker_executable = shared_parent / "hia-elf-shared-linker"
            for path in (compiler,flat_compiler,linker_image,linker_executable):
                inputs.read(path)
            candidate = dict(directory=str(cold),scalar_parent=str(scalar_parent),
                shared_parent=str(shared_parent),processes=[],native_cases=[],callers=[])
            report["cold"].append(candidate)
            save()
            def completed(receipt,directory,expected=0):
                try:
                    return base.completed_owner(receipt,directory,inputs,expected)
                except BaseException:
                    stderr = (directory / "stderr.raw").read_bytes() if (directory / "stderr.raw").is_file() else b""
                    print(json.dumps(dict(stage=str(directory),complete_receipt=receipt,
                        saved_stderr_bytes=len(stderr),bounded_stderr=stderr[:16384].decode("utf-8","backslashreplace")),
                        sort_keys=True,allow_nan=False),flush=True)
                    raise
            def execute(label,executable,payload,expected=0):
                image = inputs.read(executable)
                receipt,raw = transport.execute(cold,label,executable,payload,
                    owner=owner,child=child,inspector=old_elf.static_executable)
                need(completed(receipt,cold / label,expected) == raw
                     and receipt["input_sha256"] == sha(payload)
                     and receipt["executable_sha256"] == sha(image)
                     and receipt["output_sha256"] == sha(raw) and receipt["output_bytes"] == len(raw),
                     "complete actual native filter source/image/Owner/raw binding")
                candidate["processes"].append(dict(label=label,receipt=receipt))
                save()
                return raw
            object_raw = execute("compile-argument-exports",compiler,source)
            inspection = elf.scalar_object(object_raw)
            need([row["name"] for row in inspection["exports"]] == list(cases.SYMBOLS),
                 "complete actual five stock SysV export wrappers in declared order")
            object_path = cold / "public-dtype-arguments.o"
            object_path.write_bytes(object_raw)
            inputs.read(object_path)
            separately_compiled,compile_receipt = native.compile_stage(flat,"argument-exports",
                flat_compiler,source,output_extension=".o")
            need(inputs.read(separately_compiled) == object_raw,
                 "whole independently executed flat and standalone stock compiler outputs agree")
            candidate["object"] = dict(path=str(object_path),**cases.identity(object_raw),
                inspection=inspection,flat_compile_receipt=compile_receipt)
            report["native_compiler_executed"] = True
            save()
            def invoke(label,payload,capacity=1<<20,workspace=128):
                receipt,raw = native.invoke(flat,label,linker_image,payload,
                    capacity=capacity,workspace_size=workspace,workspace_fill=0xe3)
                need(receipt["status"] == "returned" and receipt["abi_status"] == 0
                     and receipt["source_unchanged"] is True
                     and receipt["forbidden_compiler_modules_loaded"] == []
                     and receipt["input_sha256"] == sha(payload)
                     and receipt["artifact_sha256"] == sha(inputs.read(linker_image))
                     and receipt["runner_sha256"] == sha(inputs.read(native.CHILD))
                     and receipt["output_sha256"] == sha(raw) and len(raw) == capacity,
                     "complete original borrowed-buffer process and exact HIA linker identity")
                need(inputs.json(flat / (label+".receipt.json")) == receipt
                     and inputs.read(flat / (label+".input.bin")) == payload
                     and inputs.read(flat / (label+".output.bin")) == raw
                     and inputs.read(flat / (label+".stderr.log")) == b"",
                     "entire actual native child source/output/receipt/stderr retained")
                inputs.read(flat / (label+".request.json"))
                inputs.read(flat / (label+".stdout.log"))
                candidate["native_cases"].append(dict(label=label,receipt=receipt))
                save()
                return receipt,raw
            linked,all_output = invoke("argument-shared-object",object_raw)
            size = linked["core_u32"]
            need(0 < size <= 270784 and all_output[size:] == b"\xa5"*((1<<20)-size),
                 "whole bounded five-export ET_DYN extent and untouched output suffix")
            library_raw = all_output[:size]
            library_inspection = elf.shared_library(library_raw,object_raw)
            need(execute("standalone-argument-shared-object",linker_executable,object_raw) == library_raw,
                 "whole standalone and flat pure-HIA shared-linker bytes agree")
            library = cold / "libheptatorch_dtype_arguments.so"
            library.write_bytes(library_raw)
            inputs.read(library)
            candidate["library"] = dict(path=str(library),**cases.identity(library_raw),
                inspection=library_inspection,production_bytes_from_HIA_only=True)
            for label,payload in controls.refused_objects(object_raw):
                receipt,raw = invoke("refuse-"+label,payload)
                need(receipt["core_u32"] == 4294967295 and receipt["output_unchanged"] is True
                     and raw == b"\xa5"*(1<<20),"whole five-export invalid-object refusal: "+label)
            for label,capacity,workspace in (
                ("zero-output",0,128),("one-output",1,128),("short-output",size-1,128),
                ("zero-workspace",size,0),("one-workspace",size,1),("short-workspace",size,127)):
                receipt,raw = invoke(label,object_raw,capacity,workspace)
                need(receipt["core_u32"] == 4294967294 and receipt["output_unchanged"] is True
                     and raw == b"\xa5"*capacity,"complete no-space output atomicity: "+label)
            receipt,raw = invoke("exact-output-and-workspace",object_raw,size,128)
            need(receipt["core_u32"] == size and raw == library_raw,
                 "entire same native library at exact output/workspace capacities")
            need(execute("standalone-invalid",linker_executable,object_raw+b"\0",2) == b"",
                 "real standalone invalid object refuses publication")
            need(len(candidate["native_cases"]) == 49,"all41 refusal and eight success/capacity calls")
            candidate["object_control_inverse"] = controls.derive()[1]
            for extension in ("c","cpp"):
                (cold / ("caller."+extension)).write_bytes(caller_source)
                inputs.read(cold / ("caller."+extension))
            for name,raw in headers.items():
                (cold / name).write_bytes(raw)
                inputs.read(cold / name)
            for language,command,extension in (("C11","cc","c"),("C++17","c++","cpp")):
                host = shutil.which(command)
                need(host is not None,"real C/C++ host test compiler")
                host = Path(host).resolve(strict=True)
                inputs.read(host)
                foreign = cold / ("foreign-"+extension)
                foreign.mkdir()
                caller = cold / ("actual-arguments-"+extension)
                flags = ["-std=c11"] if extension == "c" else ["-std=c++17","-fno-exceptions","-fno-rtti"]
                argv = [str(host),*flags,"-O2",str(cold / ("caller."+extension)),"-ldl","-o",str(caller)]
                receipt = owner.run_owned(argv,cwd=str(cold),env=environment,
                    stdout_path=foreign / "stdout.raw",stderr_path=foreign / "stderr.raw",
                    receipt_path=foreign / "owner.json",qualification_seconds=120)
                need(completed(receipt,foreign) == b"","complete actual foreign test harness compilation")
                caller_raw = inputs.read(caller)
                running = cold / ("dynamic-"+extension)
                running.mkdir()
                loader_directory = running / "loader"
                loader_directory.mkdir()
                call_argv = [str(caller),str(library),str(output / "requests.raw"),str(loader_directory)]
                actual = owner.run_owned(call_argv,cwd=str(cold),env=environment,
                    stdout_path=running / "stdout.raw",stderr_path=running / "stderr.raw",
                    receipt_path=running / "owner.json",qualification_seconds=15)
                observed = completed(actual,running)
                phases = cases.decode(observed,requests)
                mapping = loader.verify_foreign(loader_directory,library,output / "requests.raw",
                    library_inspection,len(requests),inputs)
                candidate["callers"].append(dict(language=language,foreign_compiler=str(host),
                    foreign_compile=receipt,foreign_argv=argv,
                    executable=dict(path=str(caller),**cases.identity(caller_raw)),
                    source=dict(path=str(cold / ("caller."+extension)),**cases.identity(caller_source)),
                    actual=actual,actual_argv=call_argv,actual_raw=cases.identity(observed),
                    actual_calls=len(requests)*2,phases_sha256=sha(struct.pack("<"+"Q"*len(phases[0]),*phases[0])),
                    loader=mapping))
                save()
            candidate["call_adapter"] = host_adapter.build(cold,inputs,base,owner,environment,completed)
            adapter = candidate["call_adapter"]["binary"]
            save()
            running = cold / "bridge-process"
            running.mkdir()
            bridge_output = cold / "bridge"
            python = Path(sys.executable).resolve(strict=True)
            inputs.read(python)
            argv = [str(python),"-I","-S","-B",str(TESTS / "capture.py"),"--library",str(library),
                    "--sha256",sha(library_raw),"--call-adapter",adapter["path"],
                    "--call-adapter-sha256",adapter["sha256"],"--output",str(bridge_output)]
            receipt = owner.run_owned(argv,cwd=str(cold),env=environment,
                stdout_path=running / "stdout.raw",stderr_path=running / "stderr.raw",
                receipt_path=running / "owner.json",qualification_seconds=180)
            observed = completed(receipt,running)
            conclusion = compare.bridge(bridge_output,library,library_inspection,
                actual_rows,primary,cases,loader,capture,inputs,adapter)
            need(conclusion["observed_report"]["pid"] == receipt["qualification_pid"],
                 "actual full public observation is bound to its complete owned child")
            candidate["bridge"] = dict(actual=receipt,actual_argv=argv,
                actual_stdout=cases.identity(observed),qualification=conclusion)
            save()
        left,right = report["cold"]
        need(inputs.read(left["call_adapter"]["binary"]["path"]) ==
             inputs.read(right["call_adapter"]["binary"]["path"])
             and inputs.read(left["call_adapter"]["source"]["path"]) ==
                 inputs.read(right["call_adapter"]["source"]["path"])
             and left["call_adapter"]["profile"] == right["call_adapter"]["profile"],
             "both independently host-compiled call adapters have equal complete bytes and profiles")
        for name in ("public-dtype-arguments.o","libheptatorch_dtype_arguments.so",
                     "caller.c","caller.cpp","heptatorch_dtype.h","heptatorch_dtype_arguments.h",
                     "bridge/native-calls.raw"):
            need(inputs.read(Path(left["directory"]) / name) == inputs.read(Path(right["directory"]) / name),
                 "every complete independent cold native artifact and scalar trace agrees: "+name)
        for cold in report["cold"]:
            need(len(cold["processes"]) == 3 and len(cold["native_cases"]) == 49
                 and len(cold["callers"]) == 2
                 and cold["callers"][0]["phases_sha256"] == cold["callers"][1]["phases_sha256"]
                 and cold["bridge"]["qualification"]["actual_native_calls"] == 361866
                 and cold["call_adapter"]["actual_host_compile_processes"] == 1
                 and cold["bridge"]["qualification"]["actual_host_adapter_controls"] == 6,
                 "entire two-language/raw-object/native-bridge population per cold")
        need(left["callers"][0]["phases_sha256"] == right["callers"][0]["phases_sha256"],
             "all real foreign result words equal across complete independent cold chains")
        after,proof = parent.qualify("after",upstream,first,second,reference,shared,
                                    output / "parent-after.json")
        report["parent_after"] = dict(report=str(output / "parent-after.json"),inverse=proof)
        inputs.read(output / "parent-after.json")
        final_primary = inputs.read(Path(after["whole_original_parent_final"]["actual_primary_records"]))
        need(final_primary == inputs.read(output / "actual-primary-rows.json"),
             "every actual primary row retained byte-for-byte through all native successor execution")
        reference_after,after_rows = oracle.read(reference,"arguments-fixture-after")
        inputs.read(reference / "arguments-fixture-after-original-pure.json")
        need(same(reference_after,reference_before) and same(after_rows,actual_rows),
             "full original ZIP/TAR/private/process/source and all30186 raw rows re-admitted after native calls")
        report["actual_reference_after"] = reference_after
        need(contract.validate_contract() == source_contract
             and same(checker.check(upstream),checked),
             "whole stock compiler and current/native receiving sources unchanged after execution")
        retained = []
        for path in sorted(output.rglob("*")):
            if path.is_file() and path != output / "report.json" and not path.name.endswith(".tmp"):
                inputs.read(path)
                retained.append(path.relative_to(output).as_posix())
        report["complete_retained_artifact_paths"] = retained
        report.update(status="PASS_COMPLETE_NATIVE_DTYPE_ARGUMENT_RUNTIME_AND_BOUNDED_PUBLIC_BRIDGE",
            native_compiler_executed=True,actual_argument_SysV_qualified=True,
            actual_thin_Python_bridge_qualified=True,actual_foreign_scalar_calls=538752,
            actual_bridge_native_calls=723732,actual_public_bridge_cases=60372,
            actual_plain_before_after_calls=120744,actual_foreign_dlopen_calls=8,
            actual_bridge_dlopen_calls=2,actual_foreign_dlclose_calls=8,actual_bridge_dlclose_calls=2,
            actual_foreign_dlsym_export_calls=40,actual_bridge_dlsym_export_calls=10,
            actual_missing_symbol_refusals=8,cold_builds=2,foreign_languages=["C11","C++17"],
            actual_flat_native_calls=100,actual_owned_stage_invocations=18,
            actual_host_adapter_compile_processes=2,actual_host_adapter_controls=12,
            actual_invalid_object_controls=82,actual_no_space_controls=12,actual_exact_capacity_controls=2,
            original_shared53824_and_scalar26912_gates_before_and_after=True,
            original_actual_reference30186_whole_archive_requalified=True,
            host_assisted_C_API_infrastructure=True,host_call_adapters_use_system_compilers=True,
            production_shared_scope="HIA five-export dtype library only",
            native_loader_counter_scope="HIA five-export dtype library only",
            production_shared_bytes_from_HIA_only=True,production_host_ELF_writer_used=False,
            production_host_linker_used_after_B0=False,host_test_callers_use_system_compilers=True,
            B0_Python_GNU_ld_dependency_retained=True,Python_object_callback_layer_explicit=True,
            wheel_internal_assert_build_pathname_reproduced=False,
            complete_dtype_property_API_qualified=False,pure_HIA_CPython_frontend_qualified=False,
            public_API_total_qualified=False,full_PyTorch_qualified=False,
            production_registry_changed=False,all_complete_inputs_unchanged=True,inputs=inputs.recheck())
        save()
        print(json.dumps({key:report[key] for key in ("status","actual_foreign_scalar_calls",
             "actual_bridge_native_calls","actual_public_bridge_cases","pure_HIA_CPython_frontend_qualified")},
             sort_keys=True),flush=True)
        return report
    except BaseException:
        report["traceback"] = traceback.format_exc()
        save()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("upstream","first","second","shared","reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
