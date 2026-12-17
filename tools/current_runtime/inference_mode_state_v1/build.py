#!/usr/bin/env python3
"""Compile all nine HIA state exports and execute every old Boolean/new InferenceMode request on two cold toolchains."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import traceback

ROOT = Path(__file__).resolve().parents[3]
CORE = Path(__file__).resolve().parent
TESTS = ROOT / "tests/inference_mode_state_v1"
BASE = ROOT / "tools/current_runtime/public_dtype_sysv_v1/build.py"
BASE_SHA = "c439f8354c0c2f94f2b3d32d0f7d8590ca5047c5ee5806db47861840c8adf19f"


def need(ok,reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def bootstrap():
    raw=BASE.read_bytes()
    need(sha(raw)==BASE_SHA,"complete original source/input/process builder")
    spec=importlib.util.spec_from_file_location("grad_original_scalar_builder",BASE)
    value=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(BASE),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(BASE.read_bytes()==raw,"original builder remains whole")
    return value


def run(args):
    upstream,first,second,shared,reference,c10_reference = [Path(value).resolve(strict=True) for value in
        (args.upstream,args.first,args.second,args.shared,args.reference,args.c10_reference)]
    output=Path(args.output).absolute()
    need(output==output.resolve() and not output.exists(),"fresh canonical native state application")
    output.mkdir(parents=True)
    base=bootstrap()
    inputs=base.Inputs()
    inputs.read(BASE,dict(sha256=BASE_SHA))
    inputs.read(Path(__file__))
    support=base.module(TESTS/"native_support.py","grad_native_support",inputs)
    contract=support.admit(inputs)
    report=dict(schema="heptatorch.inference-mode-state.native-build.v1",
        status="FAIL_INCOMPLETE_INFERENCE_MODE_STATE_NATIVE_BUILD",cold=[],inputs={},
        original_arguments={name:str(Path(getattr(args,name)).resolve(strict=True))
                            for name in ("upstream","first","second","shared","reference","c10_reference")},
        native_compiler_executed=False,public_acceptance="HOLD",Tensor_consumers_qualified=False,
        Python_context_managers_qualified=False,production_thread_storage_qualified=False)
    def save():
        report["inputs"]=dict(inputs.rows)
        base.dump(output/"report.json",report)
    try:
        def module(path,name):
            return base.module(ROOT/path,name,inputs,contract["sources"][path])
        cases=module("tests/inference_mode_state_v1/cases.py","grad_input_requests")
        controls=module("tests/inference_mode_state_v1/controls.py","inference_original41_nine_export_controls")
        parent=module("tests/public_dtype_arguments_v1/parent.py","grad_original_full_shared_parent")
        elf=module("tests/public_dtype_shared_linker_v1/elf.py","grad_whole_dynamic_ELF")
        old_elf=module("tests/public_dtype_sysv_v1/elf.py","grad_whole_static_ELF")
        transport=module("tests/public_dtype_sysv_v1/transport.py","grad_original_exec_transport")
        reader=module("tests/inference_mode_state_v1/readback.py","grad_independent_native_reader")
        actual_reader=module("tests/inference_mode_state_v1/reference_readback.py","grad_complete_actual_C10_reader")
        before,inverse=parent.qualify("before",upstream,first,second,reference,shared,output/"parent-before.json")
        need(before["status"]=="PASS_COMPLETE_NATIVE_HIA_SHARED_TWO_COLD_C_CPP_DLOPEN_AND_ACTUAL30186"
             and before["actual_shared_scalar_calls"]==53824
             and before["native_children_new_flat"]==102 and before["native_owned_stage_invocations"]==14,
             "every complete original scalar/shared/reference gate remains required")
        inputs.read(output/"parent-before.json")
        report["parent_before"]=dict(proof=before,inverse=inverse)
        actual_proof,actual_words=actual_reader.read(c10_reference,inputs)
        need(len(actual_words)==cases.RESPONSE_WORDS*8,"complete actual C10 response stream")
        report["actual_reference_before"]=actual_proof
        request,population=cases.encoded()
        request_path=output/"requests.bin"
        request_path.write_bytes(request)
        inputs.read(request_path)
        report["request_population"]=population
        report["request_identity"]=cases.identity(request)
        source,source_proof=support.source_binding(inputs,contract)
        composed=output/"composed"
        composed.mkdir()
        parent_source=inputs.read(ROOT/"tools/current_runtime/autograd_boolean_state_v1/exports.hepta")
        for filename,payload in (("parent.hepta",parent_source),("aggregate.hepta",source)):
            with (composed/filename).open("xb") as stream:
                stream.write(payload)
            need(inputs.read(composed/filename)==payload,"every full composed source output is exact")
        base.dump(composed/"source-admission.json",source_proof)
        inputs.read(composed/"source-admission.json")
        report["complete_source_admission"]=source_proof
        report["complete_source_admission_file"]=cases.identity(inputs.read(composed/"source-admission.json"))
        save()
        caller_source=inputs.read(TESTS/"caller.c")
        header=inputs.read(CORE/"heptatorch_inference_mode_state.h")
        sys.path.insert(0,str(upstream))
        from tools import qualify_hia_selfhost as native
        from tools import hia_selfhost_process_owner as owner
        from tools import hia_selfhost_contract as native_contract
        need(native.NATIVE_OBSERVER is None,"entire original flat native observer")
        fixed=native_contract.validate_contract()
        for path,digest in fixed["source_identity"]["files"].items():
            inputs.read(upstream/path,dict(sha256=digest))
        inputs.read(upstream/native_contract.CONTRACT_PATH)
        child=upstream/"tools/hia_selfhost_cli_child.py"
        for index,scalar_parent in enumerate((first,second)):
            name="first" if index==0 else "second"
            cold=output/name
            cold.mkdir()
            flat=cold/"native"
            flat.mkdir()
            shared_parent=shared/name
            compiler=scalar_parent/"seed/native-compiler"
            flat_compiler=scalar_parent/"seed/B3.image.bin"
            linker_image=shared_parent/"shared-linker.image.bin"
            linker_executable=shared_parent/"hia-elf-shared-linker"
            for path in (compiler,flat_compiler,linker_image,linker_executable):
                inputs.read(path)
            candidate=dict(directory=str(cold),scalar_parent=str(scalar_parent),shared_parent=str(shared_parent),
                           processes=[],native_cases=[],callers=[])
            report["cold"].append(candidate)
            save()
            def completed(receipt,directory,expected=0):
                try:
                    return base.completed_owner(receipt,directory,inputs,expected)
                except BaseException:
                    error_path=directory/"stderr.raw"
                    print(json.dumps(dict(stage=str(directory),complete_receipt=receipt,
                        complete_stderr=error_path.read_bytes().decode("utf-8","backslashreplace")
                                        if error_path.is_file() else None),sort_keys=True),flush=True)
                    raise
            def execute(label,executable,payload,expected=0):
                image=inputs.read(executable)
                receipt,raw=transport.execute(cold,label,executable,payload,
                    owner=owner,child=child,inspector=old_elf.static_executable)
                need(completed(receipt,cold/label,expected)==raw
                     and receipt["input_sha256"]==sha(payload)
                     and receipt["executable_sha256"]==sha(image)
                     and receipt["output_sha256"]==sha(raw) and receipt["output_bytes"]==len(raw),
                     "whole actual standalone native source/image/Owner/output")
                candidate["processes"].append(dict(label=label,receipt=receipt))
                save()
                return raw
            report["native_compiler_executed"]=None
            save()
            object_raw=execute("compile-inference-mode-state-exports",compiler,source)
            report["native_compiler_executed"]=True
            inspection=elf.scalar_object(object_raw)
            need([row["name"] for row in inspection["exports"]]==list(cases.SYMBOLS),
                 "the exact actual nine stock SysV wrappers in declared order")
            object_path=cold/"inference-mode-state.o"
            object_path.write_bytes(object_raw)
            inputs.read(object_path)
            separately_compiled,compile_receipt=native.compile_stage(flat,"inference-mode-state-exports",
                flat_compiler,source,output_extension=".o")
            need(inputs.read(separately_compiled)==object_raw,"whole independent flat/standalone compiler equality")
            candidate["object"]=dict(path=str(object_path),**cases.identity(object_raw),
                inspection=inspection,flat_compile_receipt=compile_receipt)
            save()
            def invoke(label,payload,capacity=1<<20,workspace=128):
                receipt,raw=native.invoke(flat,label,linker_image,payload,
                    capacity=capacity,workspace_size=workspace,workspace_fill=0xe3)
                need(receipt["status"]=="returned" and receipt["abi_status"]==0
                     and receipt["source_unchanged"] is True
                     and receipt["forbidden_compiler_modules_loaded"]==[]
                     and receipt["input_sha256"]==sha(payload)
                     and receipt["artifact_sha256"]==sha(inputs.read(linker_image))
                     and receipt["runner_sha256"]==sha(inputs.read(native.CHILD))
                     and receipt["output_sha256"]==sha(raw) and len(raw)==capacity,
                     "whole actual borrowed-buffer HIA linker invocation")
                need(inputs.json(flat/(label+".receipt.json"))==receipt
                     and inputs.read(flat/(label+".input.bin"))==payload
                     and inputs.read(flat/(label+".output.bin"))==raw
                     and inputs.read(flat/(label+".stderr.log"))==b"",
                     "all actual native linker request/receipt/raw files")
                inputs.read(flat/(label+".request.json"))
                inputs.read(flat/(label+".stdout.log"))
                candidate["native_cases"].append(dict(label=label,receipt=receipt))
                save()
                return receipt,raw
            linked,all_output=invoke("inference-mode-state-shared-object",object_raw)
            size=linked["core_u32"]
            need(0<size<=270784 and all_output[size:]==b"\xa5"*((1<<20)-size),
                 "exact bounded native shared extent and untouched full output suffix")
            library_raw=all_output[:size]
            library_inspection=elf.shared_library(library_raw,object_raw)
            need(execute("standalone-inference-mode-state-shared-object",linker_executable,object_raw)==library_raw,
                 "every standalone and flat native HIA shared-linker byte agrees")
            library=cold/"libheptatorch_inference_mode_state.so"
            library.write_bytes(library_raw)
            inputs.read(library)
            candidate["library"]=dict(path=str(library),**cases.identity(library_raw),
                inspection=library_inspection,production_bytes_from_HIA_only=True)
            for label,payload in controls.refused_objects(object_raw):
                receipt,raw=invoke("refuse-"+label,payload)
                need(receipt["core_u32"]==4294967295 and receipt["output_unchanged"] is True
                     and raw==b"\xa5"*(1<<20),"whole original malformed-object refusal: "+label)
            for label,capacity,workspace in (
                ("zero-output",0,128),("one-output",1,128),("short-output",size-1,128),
                ("zero-workspace",size,0),("one-workspace",size,1),("short-workspace",size,127)):
                receipt,raw=invoke(label,object_raw,capacity,workspace)
                need(receipt["core_u32"]==4294967294 and receipt["output_unchanged"] is True
                     and raw==b"\xa5"*capacity,"whole native no-space output atomicity: "+label)
            receipt,raw=invoke("exact-output-and-workspace",object_raw,size,128)
            need(receipt["core_u32"]==size and raw==library_raw,
                 "whole same native image at exact output/workspace capacity")
            need(execute("standalone-invalid",linker_executable,object_raw+b"\0",2)==b"",
                 "actual malformed standalone object cannot publish bytes")
            need(len(candidate["native_cases"])==49,"all41 malformed and eight capacity/success calls")
            candidate["object_control_inverse"]=controls.derive()[1]
            for extension in ("c","cpp"):
                (cold/("caller."+extension)).write_bytes(caller_source)
                inputs.read(cold/("caller."+extension))
            (cold/"heptatorch_inference_mode_state.h").write_bytes(header)
            inputs.read(cold/"heptatorch_inference_mode_state.h")
            for language,command,extension in (("C11","cc","c"),("C++17","c++","cpp")):
                found=shutil.which(command)
                need(found is not None,"actual foreign host test compiler")
                host=Path(found).resolve(strict=True)
                inputs.read(host)
                compile_directory=cold/("compile-caller-"+extension)
                compile_directory.mkdir()
                caller=cold/("native-caller-"+extension)
                flags=["-std=c11"] if extension=="c" else ["-std=c++17","-fno-exceptions","-fno-rtti"]
                argv=[str(host),*flags,"-O2","-I",str(cold),str(cold/("caller."+extension)),
                      "-ldl","-o",str(caller)]
                receipt=owner.run_owned(argv,cwd=str(cold),env=support.ENVIRONMENT,
                    stdout_path=compile_directory/"stdout.raw",stderr_path=compile_directory/"stderr.raw",
                    receipt_path=compile_directory/"owner.json",qualification_seconds=120)
                need(completed(receipt,compile_directory)==b"","whole actual foreign harness compilation")
                caller_raw=inputs.read(caller)
                running=cold/("run-caller-"+extension)
                observed=cold/("observed-"+extension)
                running.mkdir()
                observed.mkdir()
                call_argv=[str(caller),str(library),str(request_path),str(observed)]
                actual=owner.run_owned(call_argv,cwd=str(cold),env=support.ENVIRONMENT,
                    stdout_path=running/"stdout.raw",stderr_path=running/"stderr.raw",
                    receipt_path=running/"owner.json",qualification_seconds=15)
                stdout=completed(actual,running)
                need(inputs.read(observed/"report.json")==stdout
                     and inputs.json(observed/"report.json")["pid"]==actual["qualification_pid"],
                     "complete actual caller report belongs to its original owned child")
                for phase in range(2):
                    support.answers(inputs.read(observed/("answers-"+str(phase)+".bin")),actual_words,cases)
                candidate["callers"].append(dict(language=language,extension=extension,
                    foreign_compiler=str(host),foreign_compile=receipt,foreign_argv=argv,
                    executable=dict(path=str(caller),**cases.identity(caller_raw)),
                    source=dict(path=str(cold/("caller."+extension)),**cases.identity(caller_source)),
                    actual=actual,actual_argv=call_argv,actual_stdout=cases.identity(stdout)))
                save()
            candidate["independent_readback"]=reader.cold(cold,candidate,inputs,base,cases,controls,
                elf,old_elf,support,upstream,source,request,actual_words)
            save()
        left,right=report["cold"]
        need(inputs.read(Path(left["object"]["path"]))==inputs.read(Path(right["object"]["path"]))
             and inputs.read(Path(left["library"]["path"]))==inputs.read(Path(right["library"]["path"])),
             "both complete independent cold HIA objects and libraries match byte for byte")
        after,after_inverse=parent.qualify("after",upstream,first,second,reference,shared,output/"parent-after.json")
        need(after["status"]==before["status"],"complete original parent gate passes again after all new calls")
        inputs.read(output/"parent-after.json")
        reference_after,words_after=actual_reader.read(c10_reference,inputs)
        need(words_after==actual_words and support.same(reference_after,actual_proof),
             "every original actual C10 record and all private/source custody remain unchanged")
        report.update(status="PASS_COMPLETE_INFERENCE_MODE_STATE_TWO_COLD_C_CPP_AND_ACTUAL_C10",
            parent_after=dict(proof=after,inverse=after_inverse),actual_reference_after=reference_after,
            actual_native_requests=cases.REQUESTS*8,actual_native_response_words=cases.RESPONSE_WORDS*8,
            actual_foreign_export_calls=cases.NATIVE_EXPORT_CALLS*8,
            actual_dlopen=8,actual_dlclose=8,actual_dlsym=72,
            actual_object_malformed_controls=82,actual_linker_capacity_controls=12,
            original_dtype_calls_not_recounted=53824,
            complete_original_boolean_native_totals=dict(requests=272389*8,
                response_words=364549*8,native_export_calls=346117*8,
                included_in_current_totals=True,additional_execution_count=0),
            bounded_InferenceMode_flags_and_keyset_state_qualified=True,
            InferenceMode_Tensor_dispatch_consumers_qualified=False,inputs=inputs.recheck())
        save()
        print(json.dumps({key:report[key] for key in ("status","actual_native_requests",
              "actual_native_response_words","actual_foreign_export_calls","actual_dlopen","actual_dlclose",
              "actual_dlsym","actual_object_malformed_controls","actual_linker_capacity_controls",
              "public_acceptance","Tensor_consumers_qualified","Python_context_managers_qualified",
              "production_thread_storage_qualified")},sort_keys=True),flush=True)
        return report
    except BaseException as error:
        report["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        save()
        raise


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("upstream","first","second","shared","reference","c10-reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    run(parser.parse_args())


if __name__=="__main__":
    main()
