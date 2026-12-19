#!/usr/bin/env python3
"""Pure complete readback of real HIA shared linking and C/C++ loader calls."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORE = ROOT / "tools/current_runtime/public_dtype_shared_linker_v1"
ORIGINAL = ROOT / "tools/current_runtime/public_dtype_sysv_v1/build.py"
ORIGINAL_SHA = "c439f8354c0c2f94f2b3d32d0f7d8590ca5047c5ee5806db47861840c8adf19f"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def same(left,right):
    return json.dumps(left,sort_keys=True,separators=(",",":"),allow_nan=False) == \
           json.dumps(right,sort_keys=True,separators=(",",":"),allow_nan=False)


def module(path,name):
    path = Path(path)
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(path.read_bytes() == raw,"whole pure-reader dependency unchanged")
    return value


def flat(directory,label,expected,inputs,image,source,capacity,workspace,fill,code,produced=None):
    directory,image = Path(directory).resolve(strict=True),Path(image).resolve(strict=True)
    request = inputs.json(directory / (label+".request.json"))
    receipt = inputs.json(directory / (label+".receipt.json"))
    child = json.loads(inputs.read(directory / (label+".stdout.log")))
    output = inputs.read(directory / (label+".output.bin"))
    need(same(receipt,expected) and inputs.read(directory / (label+".stderr.log")) == b"",
         "entire actual native child receipt and streams")
    need(all(key in receipt and same(receipt[key],value) for key,value in child.items())
         and child["status"] == "returned" and type(child["result_u64"]) is int
         and type(child["abi_status"]) is int and child["abi_status"] == 0
         and type(child["core_u32"]) is int and child["result_u64"] == child["core_u32"] == code
         and child["return_encoding"] == "zero-extended-u32"
         and child["source_unchanged"] is True and child["forbidden_compiler_modules_loaded"] == []
         and type(child["output_unchanged"]) is bool
         and child["output_unchanged"] == (output == b"\xa5"*capacity)
         and child["output_sha256"] == sha(output) and len(output) == capacity
         and type(child["native_elapsed_ns"]) is int and child["native_elapsed_ns"] >= 0
         and child["limits"] == dict(cpu_seconds=10,address_bytes=256 << 20,core_dumpable=False,
                                    stack_bytes=8 << 20,output_capacity=capacity,workspace_bytes=workspace),
         "complete actual returned value, source/output custody and unchanged original resource limits")
    need(request == dict(format="flat-x86-64",image=str(image),
        image_sha256=sha(inputs.read(image)),source=str(directory / (label+".input.bin")),
        source_sha256=sha(source),capacity=capacity,workspace_size=workspace,
        workspace_fill=fill,output=str(directory / (label+".output.bin")))
         and inputs.read(request["source"]) == source
         and receipt["input_sha256"] == child["source_sha256"] == sha(source)
         and type(receipt["input_bytes"]) is int and receipt["input_bytes"] == len(source)
         and receipt["artifact_sha256"] == child["image_sha256"] == request["image_sha256"]
         and receipt["runner_sha256"] ==
             "1d298396e97b6d362bcd51121eff1d2f411305133fadb1c974477b2dd9052c29"
         and receipt["format"] == "flat-x86-64" and receipt["case"] == label
         and type(receipt["wall_elapsed_ns"]) is int and receipt["wall_elapsed_ns"] >= 0,
         "all complete actual executable/input/request identities and original frozen loader")
    if produced is not None:
        produced = Path(produced).resolve(strict=True)
        need(0 < code <= capacity and inputs.read(produced) == output[:code]
             and receipt["produced_image"] == str(produced) and receipt["produced_bytes"] == code
             and receipt["produced_sha256"] == sha(output[:code]),
             "whole compiler output is exactly the original native returned slice")
    return output


def owned(directory,receipt,inputs,builder,argv,cwd,seconds,upstream,expected=0,environment=None):
    directory = Path(directory).resolve(strict=True)
    raw = builder.completed_owner(receipt,directory,inputs,expected)
    if environment is None:
        environment = {"PATH":"/usr/bin:/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8","TZ":"UTC"}
    request_path = directory / "owner.json.request.json"
    request = inputs.json(request_path)
    need(set(request) == {"schema","command","cwd","env","stdout_path","stderr_path","receipt_path",
                          "parent_pid","started_ns","deadline_ns","qualification_seconds",
                          "cleanup_seconds","implementation_sha256"}
         and request["schema"] == "hepta.hia.selfhost-process-owner.v1"
         and request["command"] == argv and request["cwd"] == str(cwd)
         and request["env"] == environment
         and request["qualification_seconds"] == seconds and request["cleanup_seconds"] == 3
         and request["stdout_path"] == str(directory / "stdout.raw")
         and request["stderr_path"] == str(directory / "stderr.raw")
         and request["receipt_path"] == str(directory / "owner.json")
         and type(request["started_ns"]) is int and type(request["deadline_ns"]) is int
         and request["deadline_ns"]-request["started_ns"] == seconds*1000000000,
         "exact actual owner command, environment, output paths and separate host budget")
    need(receipt["request_sha256"] == sha(inputs.read(request_path))
         and receipt["implementation_sha256"] == request["implementation_sha256"] ==
             sha(inputs.read(upstream / "tools/hia_selfhost_process_owner.py"))
         and receipt["qualification_seconds"] == seconds and receipt["cleanup_seconds"] == 3
         and receipt["platform"] == "linux" and receipt["subreaper_enabled"] is True
         and receipt["qualification_started"] is True and receipt["timed_out"] is False
         and receipt["interrupted_signals"] == [] and receipt["event_overflow"] is False
         and receipt["parent_pid"] == request["parent_pid"]
         and type(receipt["qualification_pid"]) is int and receipt["qualification_pid"] > 0
         and "owner_error" not in receipt and receipt["cleanup"]["leader_reaped"] is True
         and receipt["cleanup"]["observed_echild"] is True
         and receipt["cleanup"]["remaining_direct_children"] == []
         and receipt["cleanup"]["errors"] == [] and receipt["cleanup"]["deadline_exceeded"] is False,
         "whole original subreaper, actual child identity, deadline and final kernel ECHILD")
    need(inputs.read(directory / "owner.json.stdout.log") == b""
         and inputs.read(directory / "owner.json.stderr.log") == b"",
         "entire actual supervisor streams retained without diagnostics")
    inputs.read(Path(argv[0]))
    return raw


def cold(directory,expected,inputs,builder,cases,elf,old_elf,upstream,source):
    directory = Path(directory).resolve(strict=True)
    need(expected["directory"] == str(directory),"exact one fresh shared cold directory")
    parent = Path(expected["parent"]).resolve(strict=True)
    object_raw = inputs.read(parent / "public-dtype.o")
    source_inventory = old_elf.scalar_object(object_raw)
    linker_image = directory / "shared-linker.image.bin"
    linker_bytes = inputs.read(linker_image)
    compiled = directory / "native/shared-linker.image.bin"
    need(inputs.read(compiled) == linker_bytes,"complete independent flat/CLI compiled linker agreement")
    flat(directory / "native","shared-linker",expected["linker_compile_receipt"],inputs,
         parent / "seed/B3.image.bin",source,1 << 20,1 << 20,0,len(linker_bytes),compiled)
    packer = parent / "flat-compilation/native-filter-packer.image.bin"
    frame = b"HIAFLT01"+struct.pack("<Q",len(linker_bytes))+linker_bytes
    executable = directory / "hia-elf-shared-linker"
    executable_raw = inputs.read(executable)
    packed = expected["packed_linker"]
    all_packed = flat(directory / "native","pack-shared-linker",packed["receipt"],inputs,
                      packer,frame,1 << 20,1 << 20,0,len(executable_raw))
    need(all_packed[:len(executable_raw)] == executable_raw
         and all_packed[len(executable_raw):] == b"\xa5"*((1 << 20)-len(executable_raw))
         and packed["path"] == str(executable) and packed["bytes"] == len(executable_raw)
         and packed["sha256"] == sha(executable_raw)
         and same(packed["inspection"],old_elf.static_executable(executable_raw)),
         "entire native filter ELF is exactly the output of the original HIA packer")
    library = directory / "libheptatorch_dtype.so"
    library_raw = inputs.read(library)
    inspection = elf.shared_library(library_raw,object_raw)
    need(expected["library"]["path"] == str(library)
         and expected["library"]["bytes"] == len(library_raw)
         and expected["library"]["sha256"] == sha(library_raw)
         and expected["library"]["production_bytes_from_HIA_only"] is True
         and same(expected["library"]["inspection"],inspection)
         and same(expected["library"]["original_object"],elf.scalar_object(object_raw))
         and same(expected["library"]["original_full_scalar_inventory"],source_inventory),
         "every byte of the real shared ELF and original complete scalar export object")
    targets = [
        ("compile-shared-linker",parent / "seed/native-compiler",source,linker_bytes,0),
        ("standalone-shared-object",executable,object_raw,library_raw,0),
        ("standalone-invalid",executable,object_raw+b"\0",b"",2),
    ]
    need([row["label"] for row in expected["processes"]] == [row[0] for row in targets],
         "all actual compiler and standalone shared-linker execution stages in exact order")
    for item,(label,image,payload,output,code) in zip(expected["processes"],targets):
        process_directory = directory / label
        request = inputs.json(process_directory / "request.json")
        need(request == dict(executable=str(image),executable_sha256=sha(inputs.read(image)),
            input=str(process_directory / "stdin.raw"),input_sha256=sha(payload),
            mode="ordinary",arguments=[]),"complete actual filter request matches its exact native image")
        need(inputs.read(request["input"]) == payload,"entire actual filter input")
        argv = [sys.executable,"-I","-S","-B",
                str(upstream / "tools/hia_selfhost_cli_child.py"),"--request",
                str(process_directory / "request.json"),"--sha256",
                sha(inputs.read(process_directory / "request.json"))]
        environment = {"PATH":"/usr/bin:/bin","HOME":str(process_directory),
                       "LANG":"C.UTF-8","LC_ALL":"C.UTF-8","TZ":"UTC"}
        actual = owned(process_directory,item["receipt"],inputs,builder,argv,process_directory,
                       15,upstream,expected=code,environment=environment)
        receipt = item["receipt"]
        need(actual == output and receipt["input_sha256"] == sha(payload)
             and receipt["executable_sha256"] == request["executable_sha256"]
             and receipt["output_sha256"] == sha(actual) and receipt["output_bytes"] == len(actual)
             and receipt["stderr_hex"] == "" and receipt["stdin_mode"] == "ordinary"
             and same(receipt["executable_inspection"],old_elf.static_executable(inputs.read(image)))
             and receipt["native_execution"] ==
                 "execve of kernel ELF; Python setup replaced, not a compiler/runtime dependency",
             "complete standalone compiler/linker raw output and original exec/owner receipt")
    raw_cases = [("shared-object",object_raw,1 << 20,128,len(library_raw))]
    raw_cases += [("refuse-"+label,payload,1 << 20,128,4294967295)
                  for label,payload in cases.refused_objects(object_raw)]
    raw_cases += [(label,object_raw,capacity,workspace,4294967294)
        for label,capacity,workspace in (
            ("zero-output",0,128),("one-output",1,128),("short-output",len(library_raw)-1,128),
            ("zero-workspace",len(library_raw),0),("one-workspace",len(library_raw),1),
            ("short-workspace",len(library_raw),127))]
    raw_cases += [("exact-output-and-workspace",object_raw,len(library_raw),128,len(library_raw))]
    need([row["label"] for row in expected["native_cases"]] == [row[0] for row in raw_cases]
         and len(raw_cases) == expected["native_flat_cases"] == 49
         and expected["invalid_object_controls"] == 41 and expected["no_space_controls"] == 6
         and expected["exact_capacity_controls"] == 1,"every full actual native positive/refusal/resource case")
    for item,(label,payload,capacity,workspace,code) in zip(expected["native_cases"],raw_cases):
        raw = flat(directory / "native",label,item["receipt"],inputs,linker_image,payload,
                   capacity,workspace,0xe3,code)
        if code in (4294967294,4294967295):
            need(raw == b"\xa5"*capacity and item["receipt"]["output_unchanged"] is True,
                 "all native error paths preserve every output byte: "+label)
        else:
            need(raw[:code] == library_raw and raw[code:] == b"\xa5"*(capacity-code),
                 "entire native shared result and unchanged output suffix: "+label)
    caller_source,proof = cases.caller()
    need(inputs.read(directory / "caller.c") == inputs.read(directory / "caller.cpp") == caller_source
         and inputs.read(directory / "requests.raw") == cases.original().wire()
         and inputs.read(directory / "heptatorch_dtype.h") ==
             inputs.read(ROOT / "tools/current_runtime/public_dtype_rules_v1/heptatorch_dtype.h"),
         "whole original raw6728 requests and complete typed caller/header sources")
    need([row["language"] for row in expected["callers"]] == ["C11","C++17"],
         "both independent real foreign language callers")
    observed = []
    for row,extension in zip(expected["callers"],("c","cpp")):
        host = Path(row["foreign_compiler"]).resolve(strict=True)
        inputs.read(host)
        executable = directory / ("actual-dlopen-"+extension)
        flags = ["-std=c11"] if extension == "c" else ["-std=c++17","-fno-exceptions","-fno-rtti"]
        argv = [str(host),*flags,"-O2",str(directory / ("caller."+extension)),"-ldl","-o",str(executable)]
        need(row["foreign_argv"] == argv and owned(directory / ("foreign-"+extension),
             row["foreign_compile"],inputs,builder,argv,directory,120,upstream) == b"",
             "entire independent C/C++ harness compile and link completed without diagnostics")
        executable_raw = inputs.read(executable)
        need(row["executable"] == dict(path=str(executable),bytes=len(executable_raw),sha256=sha(executable_raw))
             and row["source"] == dict(path=str(directory / ("caller."+extension)),
                                      bytes=len(caller_source),sha256=sha(caller_source)),
             "all actual compiled harness and source bytes retained")
        runtime = directory / ("dynamic-"+extension)
        actual_argv = [str(executable),str(library),str(runtime / "loader")]
        need(row["actual_argv"] == actual_argv,"real foreign process selects the exact HIA-produced library")
        raw = owned(runtime,row["actual"],inputs,builder,actual_argv,directory,15,upstream)
        phases = cases.decode(raw)
        loader = cases.verify_loader(runtime / "loader",library,inspection,inputs)
        need(row["actual_stdout"] == dict(path=str(runtime / "stdout.raw"),bytes=len(raw),sha256=sha(raw))
             and same(row["phases"],phases) and same(row["loader"],loader)
             and row["actual_calls"] == 13456 and row["valid_calls_per_phase"] == 4418
             and row["invalid_raw_calls_per_phase"] == 2310
             and row["original_6728_loop_unchanged"] is True,
             "full original cases returned through real dynamic symbols and exact loader lifetimes")
        observed.append(phases)
    need(same(observed[0],observed[1]) and expected["actual_scalar_calls"] == 26912
         and expected["actual_dlopen_calls"] == expected["actual_dlclose_calls"] == 4,
         "all C/C++ and repeated-load result words agree with exact actual process populations")
    return dict(library=inspection,library_sha256=sha(library_raw),
        object_sha256=sha(object_raw),linker_sha256=sha(linker_bytes),
        filter_sha256=sha(inputs.read(directory / "hia-elf-shared-linker")),
        phases=observed,caller_source_inverse=proof)


def qualify(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized complete shared-library pure reader")
    upstream,first,second,reference,application = [Path(value).resolve(strict=True) for value in
        (args.upstream,args.first,args.second,args.reference,args.application)]
    output = Path(args.output).absolute()
    need(output == output.resolve() and not output.exists()
         and application != output.parent and application not in output.parents,
         "fresh final output outside the frozen producer application")
    output.parent.mkdir(parents=True,exist_ok=True)
    need(sha(ORIGINAL.read_bytes()) == ORIGINAL_SHA,"whole original source/input/process reader")
    builder = module(ORIGINAL,"shared_readback_original_builder")
    checker = module(HERE / "check.py","shared_complete_source_reader")
    checked = checker.check(upstream)
    inputs = builder.Inputs()
    inputs.read(Path(__file__))
    for path,fact in checked["inputs"].items():
        inputs.read(path,fact)
    cases = builder.module(HERE / "cases.py","shared_readback_actual_cases",inputs)
    elf = builder.module(HERE / "elf.py","shared_readback_actual_ELF",inputs)
    old_elf = builder.module(ROOT / "tests/public_dtype_sysv_v1/elf.py","shared_readback_old_ELF",inputs)
    parent = builder.module(HERE / "parent.py","shared_readback_full_parent",inputs)
    report = inputs.json(application / "report.json")
    need(report["schema"] == "heptatorch.public-dtype.native-shared-build.v1"
         and report["status"] == "PASS_COMPLETE_PUBLIC_DTYPE_SHARED_BUILD_AND_ACTUAL_CALLS"
         and report["production_shared_library_generated"] is True
         and report["production_shared_bytes_generated_by_native_HIA_only"] is True
         and report["production_shared_host_linker_used"] is False
         and report["production_shared_host_ELF_writer_used"] is False
         and report["original_B0_Python_GNU_ld_dependency_retained"] is True
         and report["host_linker_used_for_test_callers_only"] is True
         and report["whole_static_parent_gate_before_and_after"] is True
         and report["valid_expectations_from_actual_records_only"] is True
         and report["native_type_rule_oracle_generated"] is False
         and report["public_Python_API_qualified"] is report["CPython_frontend_qualified"] is False
         and report["full_PyTorch_qualified"] is False
         and report["all_complete_inputs_unchanged"] is True,
         "complete source-bound actual shared production/call report with exact bounded scope")
    counts = dict(original_static_actual_calls=26912,actual_shared_scalar_calls=53824,
        actual_dlopen_calls=8,actual_dlclose_calls=8,actual_dlsym_export_calls=16,
        actual_missing_symbol_refusals=8,cold_builds=2,valid_calls_per_phase=4418,
        invalid_raw_calls_per_phase=2310,bounded_linker_flat_calls=98,
        native_compile_and_pack_flat_calls=4,total_new_flat_native_calls=102,
        invalid_object_controls=82,no_space_controls=12,exact_capacity_controls=2,
        standalone_invalid_controls=2)
    need(all(type(report[key]) is int and report[key] == value for key,value in counts.items())
         and report["foreign_languages"] == ["C11","C++17"]
         and len(report["cold"]) == 2
         and same(report["source_preflight"],checked),
         "entire exact observed native and foreign-call populations")
    for path,fact in report["inputs"].items():
        inputs.read(path,fact)
    retained = sorted(path.relative_to(application).as_posix() for path in application.rglob("*")
        if path.is_file() and path != application / "report.json" and not path.name.endswith(".tmp"))
    need(retained == report["complete_retained_artifact_paths"],
         "every complete source, process, ELF, native child and foreign raw file retained")
    for phase in ("before","after"):
        _,proof = parent.derive(phase)
        declared = report["parent_"+phase]
        expected_path = application / ("parent-"+phase+".json")
        need(declared["report"] == str(expected_path) and same(declared["inverse"],proof),
             "whole original parent qualifier receipt-only inverse and actual location")
        original = inputs.json(expected_path)
        need(original["status"] == "PASS_COMPLETE_PUBLIC_DTYPE_SYSV_TWO_COLD_C_CPP_AND_ACTUAL30186_REFERENCE"
             and original["actual_raw_calls"] == 26912
             and original["valid_expectations_from_actual_records_only"] is True
             and original["all_complete_inputs_unchanged"] is True,
             "complete unchanged original source/native/reference private gate on both sides")
        for path,fact in original["inputs"].items():
            inputs.read(path,fact)
    source = inputs.read(CORE / "linker.hepta")
    actual = []
    for name,row,original in zip(("first","second"),report["cold"],(first,second)):
        need(row["directory"] == str(application / name) and row["parent"] == str(original),
             "two distinct fresh shared builds bound to both original complete native chains")
        actual.append(cold(application / name,row,inputs,builder,cases,elf,old_elf,upstream,source))
    need(same(actual[0]["phases"],actual[1]["phases"])
         and all(actual[0][key] == actual[1][key] for key in
                 ("library_sha256","object_sha256","linker_sha256","filter_sha256"))
         and same(actual[0]["caller_source_inverse"],report["foreign_caller_source_inverse"])
         and same(actual[1]["caller_source_inverse"],report["foreign_caller_source_inverse"]),
         "entire deterministic cold native artifacts, real output words and complete caller inverse")
    final_parent_path = output.with_name(output.stem+"-original-sysv.json")
    final_parent,final_inverse = parent.qualify("final",upstream,first,second,reference,final_parent_path)
    inputs.read(final_parent_path)
    for path,fact in final_parent["inputs"].items():
        inputs.read(path,fact)
    reference_rows = inputs.json(Path(final_parent["actual_primary_records"]))
    before_rows = inputs.read(application / "parent-before-actual-primary-records.json")
    after_rows = inputs.read(application / "parent-after-actual-primary-records.json")
    need(inputs.read(Path(final_parent["actual_primary_records"])) == before_rows == after_rows,
         "every complete actual primary Torch row remains identical through all native and pure readback")
    expected = {tuple(row["request"]):row["packed"] for row in reference_rows}
    need(len(reference_rows) == len(expected) == 4418
         and set(expected) == {(api,a,b) for api in range(2) for a in range(47) for b in range(47)},
         "all valid expectations re-read from the whole authenticated original30186 artifact")
    valid,invalid = 0,0
    for result in actual:
        for language in result["phases"]:
            for phase in language:
                for row in phase:
                    key = (row["function"],row["left"],row["right"])
                    if row["left"] < 47 and row["right"] < 47:
                        need(row["packed"] == expected[key],"actual shared native result matches original Torch: "+repr(key))
                        valid += 1
                    else:
                        need(row["packed"] == 1 << 32,"every exact invalid raw C identifier rejected")
                        invalid += 1
    need(valid == 35344 and invalid == 18480 and valid+invalid == 53824,
         "all eight complete4418+2310 native shared populations replayed")
    need(same(checker.check(upstream),checked),"all current and original source predicates stable after final readback")
    need("torch" not in sys.modules,"final shared readback executes no retained/current Torch")
    result = dict(schema="heptatorch.public-dtype.bounded-shared.qualification.v1",
        status="PASS_COMPLETE_NATIVE_HIA_SHARED_TWO_COLD_C_CPP_DLOPEN_AND_ACTUAL30186",
        **counts,actual_valid_calls=valid,actual_invalid_raw_calls=invalid,
        foreign_languages=["C11","C++17"],native_children_new_flat=102,
        native_owned_stage_invocations=14,whole_original_parent_final=final_parent,
        original_parent_receipt_inverse=final_inverse,source_preflight=checked,
        actual_cold_libraries=[{key:row[key] for key in
            ("library","library_sha256","object_sha256","linker_sha256","filter_sha256")} for row in actual],
        original_public_scalar_rules_unchanged=True,whole_original_SysV_gate_retained=True,
        production_shared_bytes_generated_by_native_HIA_only=True,
        production_shared_host_linker_used=False,production_shared_host_ELF_writer_used=False,
        original_B0_Python_GNU_ld_dependency_retained=True,host_test_callers_use_system_compilers=True,
        pure_HIA_bounded_ET_DYN_linker_qualified=True,
        actual_dlopen_dlsym_dladdr_dlclose_observed=True,actual_full_RELRO_WX_maps_observed=True,
        shared_scalar_ABI_qualified=True,pure_reader_native_executed=False,
        valid_expectations_from_actual_original_records_only=True,
        general_dynamic_linker_qualified=False,external_imports_relocations_TLS_GOT_PLT_supported=False,
        public_Python_API_qualified=False,CPython_frontend_qualified=False,
        complete_Tensor_dtype_arithmetic_qualified=False,full_PyTorch_rewrite_complete=False,
        registry_changed=False,all_complete_inputs_unchanged=True,inputs=inputs.recheck())
    builder.dump(output,result)
    print(json.dumps({key:result[key] for key in
        ("status","actual_shared_scalar_calls","actual_dlopen_calls",
         "pure_HIA_bounded_ET_DYN_linker_qualified","public_Python_API_qualified")},
         sort_keys=True),flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("upstream","first","second","reference","application","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    qualify(parser.parse_args())


if __name__ == "__main__":
    main()
