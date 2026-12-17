#!/usr/bin/env python3
"""Independent whole native-byte and actual-C10 readback; executes no HIA or Torch."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
CORE=ROOT/"tools/current_runtime/inference_mode_state_v1"
TESTS=Path(__file__).resolve().parent
BASE=ROOT/"tools/current_runtime/public_dtype_sysv_v1/build.py"
BASE_SHA="c439f8354c0c2f94f2b3d32d0f7d8590ca5047c5ee5806db47861840c8adf19f"


def need(ok,reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def same(left,right):
    return json.dumps(left,sort_keys=True,separators=(",",":"),allow_nan=False)== \
           json.dumps(right,sort_keys=True,separators=(",",":"),allow_nan=False)


def bootstrap():
    raw=BASE.read_bytes()
    need(sha(raw)==BASE_SHA,"complete original independent input/process reader")
    spec=importlib.util.spec_from_file_location("grad_pure_original_builder",BASE)
    value=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(BASE),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(BASE.read_bytes()==raw,"whole original pure-reader input module")
    return value


def executions(directory,expected,targets,inputs,builder,old_elf,upstream,shared_reader):
    owned = shared_reader.owned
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



def cold(directory,expected,inputs,builder,cases,controls,elf,old_elf,support,upstream,source,request,actual_words):
    directory=Path(directory).resolve(strict=True)
    scalar_parent=Path(expected["scalar_parent"]).resolve(strict=True)
    shared_parent=Path(expected["shared_parent"]).resolve(strict=True)
    need(expected["directory"]==str(directory),"exact independent native cold directory")
    shared_reader=builder.module(ROOT/"tests/public_dtype_shared_linker_v1/readback.py",
                                  "grad_original_complete_native_process_reader",inputs)
    object_path=directory/"inference-mode-state.o"
    object_raw=inputs.read(object_path)
    inventory=elf.scalar_object(object_raw)
    declared=expected["object"]
    need(declared["path"]==str(object_path) and declared["bytes"]==len(object_raw)
         and declared["sha256"]==sha(object_raw) and same(declared["inspection"],inventory)
         and [row["name"] for row in inventory["exports"]]==list(cases.SYMBOLS),
         "all actual stock object bytes and exactly nine native exports")
    compiled=directory/"native/inference-mode-state-exports.o"
    need(inputs.read(compiled)==object_raw,"complete independent flat compiler result")
    shared_reader.flat(directory/"native","inference-mode-state-exports",declared["flat_compile_receipt"],
        inputs,scalar_parent/"seed/B3.image.bin",source,1<<20,1<<20,0,len(object_raw),compiled)
    library=directory/"libheptatorch_inference_mode_state.so"
    library_raw=inputs.read(library)
    inspection=elf.shared_library(library_raw,object_raw)
    declared=expected["library"]
    need(declared["path"]==str(library) and declared["bytes"]==len(library_raw)
         and declared["sha256"]==sha(library_raw) and same(declared["inspection"],inspection)
         and declared["production_bytes_from_HIA_only"] is True,
         "whole actual native library and original W xor X / relocation / symbol predicates")
    targets=[
        ("compile-inference-mode-state-exports",scalar_parent/"seed/native-compiler",source,object_raw,0),
        ("standalone-inference-mode-state-shared-object",shared_parent/"hia-elf-shared-linker",object_raw,library_raw,0),
        ("standalone-invalid",shared_parent/"hia-elf-shared-linker",object_raw+b"\0",b"",2),
    ]
    executions(directory,expected,targets,inputs,builder,old_elf,upstream,shared_reader)
    size=len(library_raw)
    planned=[("inference-mode-state-shared-object",object_raw,1<<20,128,size,library_raw+b"\xa5"*((1<<20)-size))]
    planned.extend(("refuse-"+name,payload,1<<20,128,4294967295,b"\xa5"*(1<<20))
                   for name,payload in controls.refused_objects(object_raw))
    planned.extend((name,object_raw,capacity,workspace,4294967294,b"\xa5"*capacity)
                   for name,capacity,workspace in (
                       ("zero-output",0,128),("one-output",1,128),("short-output",size-1,128),
                       ("zero-workspace",size,0),("one-workspace",size,1),("short-workspace",size,127)))
    planned.append(("exact-output-and-workspace",object_raw,size,128,size,library_raw))
    need(len(planned)==len(expected["native_cases"])==49
         and [row["label"] for row in expected["native_cases"]]==[row[0] for row in planned],
         "all41 malformed objects and all eight success/capacity requests remain ordered and complete")
    flat_rows=[]
    for item,(label,payload,capacity,workspace,code,wanted) in zip(expected["native_cases"],planned):
        raw=shared_reader.flat(directory/"native",label,item["receipt"],inputs,
            shared_parent/"shared-linker.image.bin",payload,capacity,workspace,0xe3,code)
        need(raw==wanted,"every actual shared-linker output/sentinel byte: "+label)
        flat_rows.append(dict(label=label,source=cases.identity(payload),output=cases.identity(raw),
                              capacity=capacity,workspace=workspace,code=code))
    need(same(expected["object_control_inverse"],controls.derive()[1]),
         "complete original41-control source specialization inverse")
    need(len(expected["callers"])==2,"both actual independent C and C++ foreign callers")
    caller_source=inputs.read(TESTS/"caller.c")
    header=inputs.read(CORE/"heptatorch_inference_mode_state.h")
    need(inputs.read(directory/"heptatorch_inference_mode_state.h")==header,"exact actual HIA declaration header")
    request_path=directory.parent/"requests.bin"
    need(inputs.read(request_path)==request,"entire canonical result-free input stream")
    result=[]
    for item,(language,extension) in zip(expected["callers"],(("C11","c"),("C++17","cpp"))):
        need(item["language"]==language and item["extension"]==extension,"exact C/C++ order")
        compiler=Path(item["foreign_compiler"]).resolve(strict=True)
        caller=directory/("native-caller-"+extension)
        source_path=directory/("caller."+extension)
        need(inputs.read(source_path)==caller_source
             and item["source"]==dict(path=str(source_path),**cases.identity(caller_source))
             and item["executable"]==dict(path=str(caller),**cases.identity(inputs.read(caller))),
             "complete independent host caller source and executable")
        flags=["-std=c11"] if extension=="c" else ["-std=c++17","-fno-exceptions","-fno-rtti"]
        argv=[str(compiler),*flags,"-O2","-I",str(directory),str(source_path),"-ldl","-o",str(caller)]
        need(item["foreign_argv"]==argv,"exact original host-only compiler arguments")
        need(shared_reader.owned(directory/("compile-caller-"+extension),item["foreign_compile"],
             inputs,builder,argv,directory,120,upstream,environment=support.ENVIRONMENT)==b"",
             "actual caller compilation has complete successful Owner and empty streams")
        observed=directory/("observed-"+extension)
        argv=[str(caller),str(library),str(request_path),str(observed)]
        need(item["actual_argv"]==argv,"actual native caller input and library paths")
        raw=shared_reader.owned(directory/("run-caller-"+extension),item["actual"],
             inputs,builder,argv,directory,15,upstream,environment=support.ENVIRONMENT)
        need(raw==inputs.read(observed/"report.json") and item["actual_stdout"]==cases.identity(raw),
             "complete native report matches actual owned stdout")
        loader=support.maps(observed,library,caller,inspection,inputs)
        need(loader["actual_report"]["pid"]==item["actual"]["qualification_pid"],
             "actual mappings and function lookups belong to the original supervised child")
        phases=[]
        for phase in range(2):
            answers=inputs.read(observed/("answers-"+str(phase)+".bin"))
            comparison=support.answers(answers,actual_words,cases)
            negatives=support.negative_answer_controls(answers,actual_words,cases)
            phases.append(dict(phase=phase,comparison=comparison,corruption_controls=negatives))
        result.append(dict(language=language,complete_loader=loader,complete_phases=phases))
    return dict(status="PASS_COMPLETE_SINGLE_COLD_INFERENCE_MODE_STATE_NATIVE_BYTES_AND_C10",
        object=cases.identity(object_raw),library=cases.identity(library_raw),flat_cases=flat_rows,
        complete_callers=result,actual_foreign_export_calls=cases.NATIVE_EXPORT_CALLS*4,
        actual_native_requests=cases.REQUESTS*4,actual_native_response_words=cases.RESPONSE_WORDS*4,
        actual_dlopen=4,actual_dlclose=4,actual_dlsym=36,native_or_Torch_executed_by_reader=False)


def qualify(args):
    output=Path(args.output).absolute()
    need(output==output.resolve() and not output.exists(),"fresh independent pure-readback report")
    output.parent.mkdir(parents=True,exist_ok=True)
    application=Path(args.application).resolve(strict=True)
    arguments={name:str(Path(getattr(args,name)).resolve(strict=True))
               for name in ("upstream","first","second","shared","reference","c10_reference")}
    upstream=Path(arguments["upstream"])
    base=bootstrap()
    inputs=base.Inputs()
    inputs.read(BASE,dict(sha256=BASE_SHA))
    inputs.read(Path(__file__))
    support=base.module(TESTS/"native_support.py","grad_pure_native_support",inputs)
    contract=support.admit(inputs)
    def module(path,name):
        return base.module(ROOT/path,name,inputs,contract["sources"][path])
    cases=module("tests/inference_mode_state_v1/cases.py","grad_pure_input_requests")
    controls=module("tests/inference_mode_state_v1/controls.py","inference_pure_original41_object_controls")
    parent=module("tests/public_dtype_arguments_v1/parent.py","grad_pure_complete_shared_parent")
    elf=module("tests/public_dtype_shared_linker_v1/elf.py","grad_pure_dynamic_ELF")
    old_elf=module("tests/public_dtype_sysv_v1/elf.py","grad_pure_static_ELF")
    actual_reader=module("tests/inference_mode_state_v1/reference_readback.py","grad_pure_actual_C10_reader")
    report=inputs.json(application/"report.json")
    need(report["schema"]=="heptatorch.inference-mode-state.native-build.v1"
         and report["status"]=="PASS_COMPLETE_INFERENCE_MODE_STATE_TWO_COLD_C_CPP_AND_ACTUAL_C10"
         and report["original_arguments"]==arguments
         and report["native_compiler_executed"] is True and report["public_acceptance"]=="HOLD"
         and not report["Tensor_consumers_qualified"]
         and not report["Python_context_managers_qualified"]
         and not report["production_thread_storage_qualified"],
         "whole actual complete native producer and exact bounded scope")
    for path,fact in report["inputs"].items():
        inputs.read(Path(path),fact)
    need(report["parent_before"]["proof"]==inputs.json(application/"parent-before.json")
         and report["parent_after"]["proof"]==inputs.json(application/"parent-after.json")
         and report["parent_before"]["proof"]["status"]==
             report["parent_after"]["proof"]["status"]==
             "PASS_COMPLETE_NATIVE_HIA_SHARED_TWO_COLD_C_CPP_DLOPEN_AND_ACTUAL30186",
         "both entire original parent qualification reports remain intact")
    actual_proof,actual_words=actual_reader.read(Path(arguments["c10_reference"]),inputs)
    need(same(actual_proof,report["actual_reference_before"])
         and same(actual_proof,report["actual_reference_after"]),
         "every original actual reference and private-source custody unchanged")
    request,population=cases.encoded()
    need(inputs.read(application/"requests.bin")==request
         and report["request_population"]==population and report["request_identity"]==cases.identity(request),
         "entire result-free request matrix regenerated independently")
    source,source_proof=support.source_binding(inputs,contract)
    parent_source=inputs.read(ROOT/"tools/current_runtime/autograd_boolean_state_v1/exports.hepta")
    need(inputs.read(application/"composed/parent.hepta")==parent_source
         and inputs.read(application/"composed/aggregate.hepta")==source
         and same(inputs.json(application/"composed/source-admission.json"),source_proof)
         and same(report["complete_source_admission"],source_proof)
         and report["complete_source_admission_file"]==
             cases.identity(inputs.read(application/"composed/source-admission.json")),
         "the current pure reader reconstructs all nine functions and both complete source inverses")
    need(len(report["cold"])==2,"exactly two independent completed native cold builds")
    readings=[]
    for index,name in enumerate(("first","second")):
        expected=report["cold"][index]
        scalar=Path(arguments["first"] if index==0 else arguments["second"])
        shared=Path(arguments["shared"])/name
        need(expected["directory"]==str(application/name)
             and expected["scalar_parent"]==str(scalar) and expected["shared_parent"]==str(shared),
             "each actual new cold binds its distinct full original toolchain directory")
        proof=cold(application/name,expected,inputs,base,cases,controls,elf,old_elf,support,
                   upstream,source,request,actual_words)
        need(same(proof,expected["independent_readback"]),
             "whole independent current raw readback equals its retained original readback")
        readings.append(proof)
    need(readings[0]["object"]==readings[1]["object"]
         and readings[0]["library"]==readings[1]["library"],
         "every object and library byte agrees across both actual cold toolchains")
    final_parent,final_inverse=parent.qualify("final",upstream,Path(arguments["first"]),
        Path(arguments["second"]),Path(arguments["reference"]),Path(arguments["shared"]),
        output.with_suffix(".parent.json"))
    inputs.read(output.with_suffix(".parent.json"))
    need(final_parent["status"]=="PASS_COMPLETE_NATIVE_HIA_SHARED_TWO_COLD_C_CPP_DLOPEN_AND_ACTUAL30186"
         and final_parent["actual_shared_scalar_calls"]==53824
         and final_parent["native_children_new_flat"]==102 and final_parent["native_owned_stage_invocations"]==14,
         "the entire original shared/scalar/native/reference gate passes independently again")
    totals=dict(actual_native_requests=cases.REQUESTS*8,actual_native_response_words=cases.RESPONSE_WORDS*8,
                actual_foreign_export_calls=cases.NATIVE_EXPORT_CALLS*8,actual_dlopen=8,actual_dlclose=8,
                actual_dlsym=72,actual_object_malformed_controls=82,actual_linker_capacity_controls=12,
                original_dtype_calls_not_recounted=53824)
    need(all(report[key]==value for key,value in totals.items()),"every total follows complete physical rows")
    original_totals=dict(requests=272389*8,response_words=364549*8,
        native_export_calls=346117*8,included_in_current_totals=True,additional_execution_count=0)
    need(report["complete_original_boolean_native_totals"]==original_totals
         and report["bounded_InferenceMode_flags_and_keyset_state_qualified"] is True
         and report["InferenceMode_Tensor_dispatch_consumers_qualified"] is False,
         "the complete old suite is a preserved subset of current calls, never an added execution")
    for path,fact in report["inputs"].items():
        inputs.read(Path(path),fact)
    result=dict(schema="heptatorch.inference-mode-state.native-readback.v1",
        status="PASS_COMPLETE_INFERENCE_MODE_STATE_TWO_COLD_C_CPP_AND_ACTUAL_C10",
        actual_reference=actual_proof,cold=readings,complete_final_parent=final_parent,
        whole_parent_receipt_inverse=final_inverse,**totals,
        input_population=population,complete_source_admission=source_proof,
        complete_original_boolean_native_totals=original_totals,
        original_complete_recorded_inputs=len(report["inputs"]),
        complete_readback_inputs=inputs.recheck(),native_or_Torch_executed_by_reader=False,
        actual_invalid_u64_reference_rows_are_wrapper_contract_checks=True,
        actual_C10_bool_and_AutoGradMode_AutoFwGradMode_rows_are_real_reference_calls=True,
        host_scope_unwind_is_explicit=True,public_acceptance="HOLD",Tensor_consumers_qualified=False,
        Python_context_managers_qualified=False,production_thread_storage_qualified=False,
        graph_execution_group_qualified=False,
        bounded_InferenceMode_flags_and_keyset_state_qualified=True,
        InferenceMode_Tensor_dispatch_consumers_qualified=False)
    base.dump(output,result)
    print(json.dumps({key:result[key] for key in ("status","actual_native_requests",
        "actual_native_response_words","actual_foreign_export_calls","actual_dlopen","actual_dlclose",
        "actual_dlsym","actual_object_malformed_controls","actual_linker_capacity_controls",
        "native_or_Torch_executed_by_reader","public_acceptance")},sort_keys=True),flush=True)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("upstream","first","second","shared","reference","c10-reference","application","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    qualify(parser.parse_args())


if __name__=="__main__":
    main()
