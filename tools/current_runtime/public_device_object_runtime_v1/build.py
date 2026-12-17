#!/usr/bin/env python3
"""Build sixteen real HIA exports and complete public device objects with all original gates."""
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
TESTS = ROOT / "tests/device_object_qualification_v1"
CORE = ROOT / "tools/current_runtime/public_device_object_v1"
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
         "isolated unoptimized native-domain runtime producer")
    upstream,first,second,shared,reference,native_reference,property_reference,device_reference = [Path(value).resolve(strict=True) for value in
        (args.upstream,args.first,args.second,args.shared,args.reference,args.native_reference,
         args.property_reference,args.device_reference)]
    output = Path(args.output).absolute()
    need(output == output.resolve() and not output.exists(),"fresh canonical native-domain runtime application")
    output.mkdir(parents=True)
    base = bootstrap()
    inputs = base.Inputs()
    report = dict(schema="heptatorch.public-device-object.native-build.v1",
        status="FAIL_COMPLETE_PUBLIC_DEVICE_OBJECT_RUNTIME",cold=[],inputs={},
        native_compiler_executed=False,standalone_native_compiler_attempts=0,actual_native_domain_SysV_qualified=False,
        actual_dtype_property_SysV_qualified=False,actual_device_value_SysV_qualified=False,
        old_image_qualification_transferred=False,public_qualification="HOLD",
        current_builder_starts_Torch_reference=False,actual_thin_Python_bridge_qualified=False,
        pure_HIA_CPython_frontend_qualified=False,native_schema_promoted=False,
        complete_device_API_qualified=False,complete_device_python_argument_dispatch_qualified=False,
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
        native_reference_reader = base.module(ROOT / "tests/dtype_properties_qualification_v1/native_reference.py",
                                             "device_value_complete_native_reference_readback",inputs)
        property_reference_reader = base.module(ROOT / "tests/dtype_properties_qualification_v1/property_reference.py",
                                               "device_value_complete_property_reference_readback",inputs)
        device_reference_reader = base.module(ROOT / "tests/device_value_reference_v1/readback.py",
                                             "device_value_independent_reference_readback",inputs)
        parent = base.module(TESTS / "parent.py","device_value_whole_shared_parent",inputs)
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
        reference_before,actual_rows = oracle.read(reference,"public-device-object-fixture-before")
        for name in ("artifact-metadata.json","capture.json","capture-original-pure.json",
                     "public-device-object-fixture-before-original-pure.json"):
            inputs.read(reference / name)
        native_before,packed = native_reference_reader.read(native_reference,inputs,primary)
        need(native_before["status"] == "PASS_COMPLETE_NATIVE_CPP_REFERENCE_CUSTODY_4608",
             "all4608 independent official-ATen calls and complete compiler/private/library custody are required")
        base.dump(output / "native-reference-before.json",native_before)
        inputs.read(output / "native-reference-before.json")
        property_before,property_packed = property_reference_reader.read(property_reference,inputs)
        need(property_before["status"] == "READ_COMPLETE329_PROPERTIES_WITH_ORIGINAL_PURE_MAIN",
             "all329 actual public outcomes and complete original private/process/source custody are required")
        base.dump(output / "property-reference-before.json",property_before)
        inputs.read(output / "property-reference-before.json")
        device_before,device_actual = device_reference_reader.read(device_reference,inputs)
        need(device_before["schema"] == "heptatorch.device-value.reference-readback.v1"
             and device_before["status"] == "PASS_COMPLETE_DEVICE_VALUE_REFERENCE_CUSTODY"
             and set(device_actual) == {"cpp_descriptors","cpp_parser","python_rows"}
             and len(device_actual["cpp_descriptors"]) == 5376
             and len(device_actual["cpp_parser"]) == 1784
             and len(device_actual["python_rows"]) == 43688,
             "complete independent C10 and Python device reference with original private/process/source custody")
        base.dump(output / "device-reference-before.json",device_before)
        inputs.read(output / "device-reference-before.json")
        wire,requests,population = cases.fixtures(actual_rows,primary,packed,property_packed,
                                                  property_before["population"],device_actual)
        need(population["original_native_calls_per_load"] == 67344
             and population["native_domain_semantic_calls_per_load"] == 4608
             and population["native_domain_raw_ABI_controls_per_load"] == 2120
             and population["original_seven_export_calls_per_load"] == 74072
             and population["property_public_observations"] == 329
             and population["property_raw_ABI_controls_per_load"] == 11500
             and population["original_eight_export_calls_per_load"] == 86122
             and population["original_eight_export_foreign_calls"] == 688976
             and population["device_calls_per_load"] ==
                 population["device_semantic_calls_per_load"] + population["device_raw_ABI_controls_per_load"]
             and population["device_semantic_foreign_calls"] == population["device_semantic_calls_per_load"]*8
             and population["device_raw_ABI_foreign_calls"] == population["device_raw_ABI_controls_per_load"]*8
             and population["device_foreign_calls"] == population["device_calls_per_load"]*8
             and population["original_fifteen_export_calls_per_load"] ==
                 population["original_eight_export_calls_per_load"] + population["device_calls_per_load"]
             and population["total_native_calls_per_load"] == len(requests) ==
                 population["original_fifteen_export_calls_per_load"] + population["registration_calls_per_load"]
             and population["registration_foreign_calls"] == population["registration_calls_per_load"]*8
             and population["total_foreign_calls"] == len(requests)*8,
             "all original eight-export calls plus every declared actual device semantic case and separate raw controls")
        (output / "requests.raw").write_bytes(wire)
        (output / "actual-native-reference-packed.raw").write_bytes(packed)
        (output / "actual-property-reference-packed.raw").write_bytes(property_packed)
        base.dump(output / "requests.json",requests)
        base.dump(output / "actual-reference-rows.json",actual_rows)
        base.dump(output / "actual-primary-rows.json",primary)
        base.dump(output / "actual-device-reference-rows.json",device_actual)
        for name in ("requests.raw","requests.json","actual-reference-rows.json","actual-primary-rows.json",
                     "actual-native-reference-packed.raw","actual-property-reference-packed.raw",
                     "actual-device-reference-rows.json"):
            inputs.read(output / name)
        report.update(actual_reference_before=reference_before,population=population,
            source_preflight=checked,native_reference_directory=str(native_reference),
            native_reference_before=dict(path=str(output / "native-reference-before.json"),
                **cases.identity(inputs.read(output / "native-reference-before.json"))),
            foreign_calls_planned=len(requests)*8,original_five_export_calls_planned=538752,
            native_domain_calls_planned=53824,native_domain_semantic_calls_planned=36864,
            native_domain_raw_ABI_calls_planned=16960,
            original_seven_export_calls_planned=592576,property_reference_directory=str(property_reference),
            property_reference_before=dict(path=str(output / "property-reference-before.json"),
                **cases.identity(inputs.read(output / "property-reference-before.json"))),
            property_calls_planned=population["property_foreign_calls"],
            property_semantic_calls_planned=population["property_semantic_foreign_calls"],
            property_raw_ABI_calls_planned=population["property_raw_ABI_foreign_calls"],
            original_eight_export_calls_planned=688976,device_reference_directory=str(device_reference),
            device_reference_before=dict(path=str(output / "device-reference-before.json"),
                **cases.identity(inputs.read(output / "device-reference-before.json"))),
            device_calls_planned=population["device_foreign_calls"],
            device_semantic_calls_planned=population["device_semantic_foreign_calls"],
            device_raw_ABI_calls_planned=population["device_raw_ABI_foreign_calls"])
        source = inputs.read(CORE / "exports.hepta")
        need(len(source) == 116453 and sha(source) ==
             "6fd6d8d7482aa00a7bb26e3ad55c1eeb50069f1536f2e797af8a5ac27d3be970",
             "all47 original HIA bodies plus one metadata function and sixteen real export declarations")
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
            "heptatorch_dtype_arguments.h":inputs.read(ROOT / "tools/current_runtime/public_dtype_arguments_v1/heptatorch_dtype_arguments.h"),
            "heptatorch_dtype_native.h":inputs.read(ROOT / "tools/current_runtime/dtype_native_domain_v1/heptatorch_dtype_native.h"),
            "dtype_native_domain_v1/heptatorch_dtype_native.h":inputs.read(ROOT / "tools/current_runtime/dtype_native_domain_v1/heptatorch_dtype_native.h"),
            "dtype_properties_v1/heptatorch_dtype_properties.h":inputs.read(ROOT / "tools/current_runtime/dtype_properties_v1/heptatorch_dtype_properties.h"),
            "device_value_v1/heptatorch_device_value.h":inputs.read(ROOT / "tools/current_runtime/device_value_v1/heptatorch_device_value.h"),
            "public_device_object_v1/heptatorch_public_device_object.h":inputs.read(CORE / "heptatorch_public_device_object.h"),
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
            report["standalone_native_compiler_attempts"] += 1
            if report["native_compiler_executed"] is False:
                report["native_compiler_executed"] = None
            save()
            object_raw = execute("compile-device-value-exports",compiler,source)
            report["native_compiler_executed"] = True
            save()
            inspection = elf.scalar_object(object_raw)
            need([row["name"] for row in inspection["exports"]] == list(cases.SYMBOLS),
                 "complete actual sixteen stock SysV export wrappers in declared order")
            object_path = cold / "public-device-value.o"
            object_path.write_bytes(object_raw)
            inputs.read(object_path)
            separately_compiled,compile_receipt = native.compile_stage(flat,"device-value-exports",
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
            linked,all_output = invoke("device-value-shared-object",object_raw)
            size = linked["core_u32"]
            need(0 < size <= 270784 and all_output[size:] == b"\xa5"*((1<<20)-size),
                 "whole bounded sixteen-export ET_DYN extent and untouched output suffix")
            library_raw = all_output[:size]
            library_inspection = elf.shared_library(library_raw,object_raw)
            need(execute("standalone-device-value-shared-object",linker_executable,object_raw) == library_raw,
                 "whole standalone and flat pure-HIA shared-linker bytes agree")
            library = cold / "libheptatorch_device_value.so"
            library.write_bytes(library_raw)
            inputs.read(library)
            candidate["library"] = dict(path=str(library),**cases.identity(library_raw),
                inspection=library_inspection,production_bytes_from_HIA_only=True)
            for label,payload in controls.refused_objects(object_raw):
                receipt,raw = invoke("refuse-"+label,payload)
                need(receipt["core_u32"] == 4294967295 and receipt["output_unchanged"] is True
                     and raw == b"\xa5"*(1<<20),"whole sixteen-export invalid-object refusal: "+label)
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
                (cold / name).parent.mkdir(parents=True,exist_ok=True)
                (cold / name).write_bytes(raw)
                inputs.read(cold / name)
            for language,command,extension in (("C11","cc","c"),("C++17","c++","cpp")):
                host = shutil.which(command)
                need(host is not None,"real C/C++ host test compiler")
                host = Path(host).resolve(strict=True)
                inputs.read(host)
                foreign = cold / ("foreign-"+extension)
                foreign.mkdir()
                caller = cold / ("actual-device-value-"+extension)
                flags = ["-std=c11"] if extension == "c" else ["-std=c++17","-fno-exceptions","-fno-rtti"]
                argv = [str(host),*flags,"-O2","-I",str(cold / "public_device_object_v1"),"-I",str(cold),
                        str(cold / ("caller."+extension)),"-ldl","-o",str(caller)]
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
        left,right = report["cold"]
        for name in ("public-device-value.o","libheptatorch_device_value.so",
                     "caller.c","caller.cpp","heptatorch_dtype.h","heptatorch_dtype_arguments.h",
                     "heptatorch_dtype_native.h","dtype_native_domain_v1/heptatorch_dtype_native.h",
                     "dtype_properties_v1/heptatorch_dtype_properties.h",
                     "device_value_v1/heptatorch_device_value.h",
                     "public_device_object_v1/heptatorch_public_device_object.h"):
            need(inputs.read(Path(left["directory"]) / name) == inputs.read(Path(right["directory"]) / name),
                 "every complete independent cold native artifact and header agrees: "+name)
        for cold in report["cold"]:
            need(len(cold["processes"]) == 3 and len(cold["native_cases"]) == 49
                 and len(cold["callers"]) == 2
                 and cold["callers"][0]["phases_sha256"] == cold["callers"][1]["phases_sha256"]
                 and all(caller["actual_calls"] == len(requests)*2 for caller in cold["callers"]),
                 "the entire two-language/sixteen-export/native-domain/property/device-value population per cold")
        need(left["callers"][0]["phases_sha256"] == right["callers"][0]["phases_sha256"],
             "all real foreign result words equal across complete independent cold chains")
        object_runtime = base.module(TESTS / "object_runtime.py","complete_real_device_object_runtime",inputs)
        report["public_objects"] = object_runtime.produce(output,report["cold"],device_actual,device_before,
            inputs,base,owner,environment,upstream)
        save()
        after,proof = parent.qualify("after",upstream,first,second,reference,shared,
                                    output / "parent-after.json")
        report["parent_after"] = dict(report=str(output / "parent-after.json"),inverse=proof)
        inputs.read(output / "parent-after.json")
        final_primary = inputs.read(Path(after["whole_original_parent_final"]["actual_primary_records"]))
        need(final_primary == inputs.read(output / "actual-primary-rows.json"),
             "every actual primary row retained byte-for-byte through all native successor execution")
        reference_after,after_rows = oracle.read(reference,"public-device-object-fixture-after")
        inputs.read(reference / "public-device-object-fixture-after-original-pure.json")
        need(same(reference_after,reference_before) and same(after_rows,actual_rows),
             "full original ZIP/TAR/private/process/source and all30186 raw rows re-admitted after native calls")
        report["actual_reference_after"] = reference_after
        native_after,after_packed = native_reference_reader.read(native_reference,inputs,primary)
        need(same(native_after,native_before) and after_packed == packed
             and inputs.read(output / "actual-native-reference-packed.raw") == packed,
             "the complete independent C++ source/private/receipts/headers/libraries and all4608 words remain unchanged")
        base.dump(output / "native-reference-after.json",native_after)
        report["native_reference_after"] = dict(path=str(output / "native-reference-after.json"),
            **cases.identity(inputs.read(output / "native-reference-after.json")))
        property_after,after_property_packed = property_reference_reader.read(property_reference,inputs)
        need(same(property_after,property_before) and after_property_packed == property_packed
             and inputs.read(output / "actual-property-reference-packed.raw") == property_packed,
             "complete independent329 property outcomes, private/source/process custody and every ABI byte remain unchanged")
        base.dump(output / "property-reference-after.json",property_after)
        report["property_reference_after"] = dict(path=str(output / "property-reference-after.json"),
            **cases.identity(inputs.read(output / "property-reference-after.json")))
        device_after,after_device_actual = device_reference_reader.read(device_reference,inputs)
        need(same(device_after,device_before) and same(after_device_actual,device_actual)
             and same(inputs.json(output / "actual-device-reference-rows.json"),device_actual),
             "complete independent device sources, private identities, receipts and every actual record remain unchanged")
        base.dump(output / "device-reference-after.json",device_after)
        report["device_reference_after"] = dict(path=str(output / "device-reference-after.json"),
            **cases.identity(inputs.read(output / "device-reference-after.json")))
        need(contract.validate_contract() == source_contract
             and same(checker.check(upstream),checked),
             "whole stock compiler and current/native receiving sources unchanged after execution")
        retained = []
        for path in sorted(output.rglob("*")):
            if path.is_file() and path != output / "report.json" and not path.name.endswith(".tmp"):
                inputs.read(path)
                retained.append(path.relative_to(output).as_posix())
        report["complete_retained_artifact_paths"] = retained
        report.update(status="PASS_COMPLETE_PUBLIC_DEVICE_OBJECT_TWO_COLD_AND_ALL43688",
            native_compiler_executed=True,actual_native_domain_SysV_qualified=True,
            actual_dtype_property_SysV_qualified=True,actual_device_value_SysV_qualified=True,
            actual_thin_Python_bridge_qualified=False,actual_foreign_scalar_calls=population["total_foreign_calls"],
            actual_original_seven_export_calls=592576,actual_property_calls=population["property_foreign_calls"],
            actual_property_semantic_calls=population["property_semantic_foreign_calls"],
            actual_property_raw_ABI_calls=population["property_raw_ABI_foreign_calls"],
            actual_independent_property_reference_observations=329,actual_property_reference_owned_processes=1,
            complete_public_property_reference_before_and_after=True,property_raw_ABI_controls_per_load=11500,
            actual_original_fifteen_export_calls=population["original_fifteen_export_foreign_calls"],
            actual_registration_calls=population["registration_foreign_calls"],
            actual_registration_semantic_calls=population["registration_actual_foreign_calls"],
            actual_registration_raw_calls=population["registration_raw_foreign_calls"],
            actual_public_object_requests=2*43688,actual_public_object_context_controls=39,
            actual_object_host_compile_processes=1,actual_object_caller_processes=3,
            complete_original_fifteen_export_prefix_reexecuted=True,
            actual_original_eight_export_calls=688976,actual_device_calls=population["device_foreign_calls"],
            actual_device_semantic_calls=population["device_semantic_foreign_calls"],
            actual_device_raw_ABI_calls=population["device_raw_ABI_foreign_calls"],
            actual_device_reference_CPP_descriptors=5376,actual_device_reference_CPP_parser_calls=1784,
            actual_device_reference_Python_observations=43688,actual_device_reference_owned_processes=4,
            complete_device_reference_before_and_after=True,
            device_opaque_intermediate_states_compared_to_model=False,
            device_raw_ABI_controls_per_load=population["device_raw_ABI_controls_per_load"],
            actual_original_five_export_calls=538752,actual_added_native_domain_calls=53824,
            actual_native_domain_semantic_calls=36864,actual_native_domain_raw_ABI_calls=16960,
            actual_independent_CPP_reference_calls=4608,actual_CPP_reference_owned_processes=3,
            complete_original_public_reference_rows=30186,shared_materialized_reference_pairs=4418,
            additional_undefined_reference_pairs=190,native_raw_ABI_controls_per_load=2120,
            actual_foreign_dlopen_calls=8,actual_foreign_dlclose_calls=8,
            actual_foreign_dlsym_export_calls=128,actual_missing_symbol_refusals=8,
            cold_builds=2,foreign_languages=["C11","C++17"],actual_export_arities=[2,2,7,2,3,2,2,3,2,1,3,3,2,3,3,2],
            actual_flat_native_calls=100,actual_owned_stage_invocations=14,
            actual_invalid_object_controls=82,actual_no_space_controls=12,actual_exact_capacity_controls=2,
            original_shared53824_and_scalar26912_gates_before_and_after=True,
            original_actual_reference30186_whole_archive_requalified=True,
            complete_CPP_reference_before_and_after=True,
            original_public47_ABI_preserved=True,original_public_bridge_runtime_invoked=False,
            host_assisted_C_API_infrastructure=True,production_shared_scope="HIA sixteen-export dtype/property/device-value/registration library only",
            native_loader_counter_scope="HIA sixteen-export dtype/property/device-value/registration library only",
            production_shared_bytes_from_HIA_only=True,production_host_ELF_writer_used=False,
            production_host_linker_used_after_B0=False,host_test_callers_use_system_compilers=True,
            B0_Python_GNU_ld_dependency_retained=True,
            complete_dtype_property_API_qualified=False,complete_device_API_qualified=False,
            complete_device_python_argument_dispatch_qualified=False,pure_HIA_CPython_frontend_qualified=False,
            public_API_total_qualified=False,full_PyTorch_qualified=False,native_schema_promoted=False,
            production_registry_changed=False,all_complete_inputs_unchanged=True,inputs=inputs.recheck())
        save()
        print(json.dumps({key:report[key] for key in ("status","actual_foreign_scalar_calls",
             "actual_property_calls","actual_device_calls","actual_device_semantic_calls",
             "actual_device_raw_ABI_calls","actual_device_reference_CPP_descriptors",
             "actual_device_reference_CPP_parser_calls","actual_device_reference_Python_observations",
             "actual_independent_property_reference_observations","native_schema_promoted")},
             sort_keys=True),flush=True)
        return report
    except BaseException:
        report["traceback"] = traceback.format_exc()
        save()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("upstream","first","second","shared","reference","native-reference","property-reference","device-reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
