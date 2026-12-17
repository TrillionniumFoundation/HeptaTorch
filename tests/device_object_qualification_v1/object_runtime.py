"""Owned ordinary host-object compilation/calls and independent complete pure replay."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def need(ok,reason):
    if not ok:
        raise ValueError(reason)


def same(left,right):
    return json.dumps(left,sort_keys=True,separators=(",",":"),allow_nan=False) == \
           json.dumps(right,sort_keys=True,separators=(",",":"),allow_nan=False)


def modules(inputs,builder):
    result = {name:builder.module(HERE / (name+".py"),"device_object_complete_"+name,inputs)
              for name in ("host_adapter","object_readback","lifecycle_readback",
                           "object_rows","protocol","metadata","loader")}
    result["shared"] = builder.module(ROOT / "tests/public_dtype_shared_linker_v1/readback.py",
                                      "device_object_unchanged_whole_process_helpers",inputs)
    return result


def verify_collection(application,collection,cold,actual,reference_proof,inputs,builder,upstream,loaded):
    application = Path(application).resolve(strict=True)
    need(collection["schema"] == "heptatorch.public-device-object.actual-collection.v1"
         and collection["status"] == "COMPLETE_ALL43688_TWICE_AND_TWO_CONTEXT_CONTROLS"
         and collection["application"] == str(application)
         and collection["actual_host_compile_processes"] == 1
         and collection["actual_object_child_processes"] == 3
         and collection["primary_requests"] == 2*43688 and len(collection["captures"]) == 2,
         "all complete actual public object child processes and full original populations")
    adapter = collection["object_adapter"]
    adapter_proof = loaded["host_adapter"].verify(application,adapter,inputs,builder,
                                                   loaded["shared"],upstream)
    libraries = [Path(item["library"]["path"]).resolve(strict=True) for item in cold]
    inspections = [item["library"]["inspection"] for item in cold]
    need(libraries == [application / name / "libheptatorch_device_value.so"
                       for name in ("first","second")]
         and inputs.read(libraries[0]) == inputs.read(libraries[1]),
         "the same complete two independent cold libraries supply every object callback")
    captures = []
    for index,(record,library,inspection) in enumerate(zip(collection["captures"],libraries,inspections)):
        name = "first" if index == 0 else "second"
        directory = application / ("public-capture-"+name)
        need(record["label"] == name,"ordered first and second complete public capture")
        captures.append(loaded["object_readback"].read(directory,record,library,inspection,
            adapter["binary"],actual,reference_proof,inputs,builder,loaded["shared"],upstream,loaded))
    first,second = captures
    for name in ("device-object-bindings.json","device-object-extents.jsonl",
                 "native/device-calls.raw","native/state-events.jsonl"):
        need(inputs.read(application / "public-capture-first/observed" / name) ==
             inputs.read(application / "public-capture-second/observed" / name),
             "every complete public row, identity, callback and state event agrees across cold images: "+name)
    cross_cold = loaded["object_rows"].cold_rows(
        inputs.read(application / "public-capture-first/observed/device-object-rows.jsonl"),
        inputs.read(application / "public-capture-second/observed/device-object-rows.jsonl"))
    left,right = first["complete_public_outcomes"],second["complete_public_outcomes"]
    variable = {"complete_rows","complete_process_local_argument_origins"}
    need(set(left) == set(right) and variable <= set(left)
         and same({key:value for key,value in left.items() if key not in variable},
                  {key:value for key,value in right.items() if key not in variable})
         and left["complete_rows"] == cross_cold["complete_first"]
         and right["complete_rows"] == cross_cold["complete_second"]
         and same(first["complete_native_callbacks"],second["complete_native_callbacks"]),
         "every complete stable public proof, whole row identity and raw native callback agrees")
    left_origins,right_origins = [row["complete_process_local_argument_origins"] for row in (left,right)]
    paired = cross_cold["complete_process_local_argument_origins"]
    need(len(left_origins) == len(right_origins) == len(paired) == 28,
         "all28 pointer-origin records occur in both complete captures and their independent comparison")
    for a,b,pair in zip(left_origins,right_origins,paired):
        need(a["index"] == b["index"] == pair["index"] and a["where"] == b["where"] == pair["where"]
             and a["request"] == b["request"] == pair["request"]
             and a["actual_reference"] == b["actual_reference"]
             and a["reference_process_address"] == b["reference_process_address"]
             and a["actual_receiving"] == pair["actual_reference"]
             and b["actual_receiving"] == pair["actual_receiving"]
             and a["receiving_process_address"] == pair["reference_process_address"]
             and b["receiving_process_address"] == pair["receiving_process_address"],
             "every original/first/second process address and complete memoryview field is joined exactly")
    lifecycle = loaded["lifecycle_readback"].read(application / "public-lifecycle",
        collection["lifecycle"],*libraries,inspections,adapter["binary"],actual,inputs,builder,
        loaded["shared"],upstream,loaded)
    receipts = [adapter["compile_receipt"],*[row["receipt"] for row in collection["captures"]],
                collection["lifecycle"]["receipt"]]
    need(len({row["qualification_pid"] for row in receipts}) == 4,"all four genuinely distinct host compile/object child PIDs")
    return dict(schema="heptatorch.public-device-object.complete-runtime-readback.v1",
        status="PASS_ALL87376_PUBLIC_REQUESTS_ALL_CALLBACKS_AND39_OPERATIONAL_CONTROLS",
        complete_host_adapter=adapter_proof,complete_public_captures=captures,
        complete_operational_lifetimes=lifecycle,
        actual_host_compile_processes=1,actual_object_child_processes=3,
        primary_public_requests=2*43688,original_frontend_only_requests=2*1670,
        actual_public_snapshot_calls=sum(row["complete_public_outcomes"]["actual_snapshot_calls"]
                                         for row in captures),
        actual_public_native_callbacks=sum(row["complete_native_callbacks"]["actual_native_calls"]
                                           for row in captures),
        actual_public_state_queries=sum(row["complete_native_callbacks"]["actual_state_events"]
                                        for row in captures),
        actual_operational_controls=39,actual_partial_context_failures=6,actual_constructor_controls=4,
        original_reference_complete_and_unchanged=True,all_two_cold_public_raw_bytes_identical=False,
        complete_cross_cold_public_rows=cross_cold,
        all_non_address_two_cold_public_fields_identical=True,
        all_two_cold_process_local_memoryview_addresses_retained=True,
        real_host_C_API_transport_qualified_for_this_population=True,
        pure_HIA_CPython_frontend_qualified=False,
        actual_pickle_operational_controls=True,independent_Torch_pickle_reference_added=False,
        tensor_factory_context_dispatch_qualified=False,accelerator_execution_qualified=False,
        private_backend_rename_qualified=False,full_torch_device_API_qualified=False,
        byte_identical_warning_diagnostic_origin_qualified=False,
        native_executed_by_reader=False,Torch_executed_by_reader=False,public_qualification="HOLD")


def produce(application,cold,actual,reference_proof,inputs,builder,owner,environment,upstream):
    application = Path(application).resolve(strict=True)
    need(environment == dict(PATH="/usr/bin:/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8",TZ="UTC"),
         "whole unchanged ordinary process environment")
    loaded = modules(inputs,builder)
    def completed(receipt,directory,expected=0):
        return builder.completed_owner(receipt,directory,inputs,expected)
    adapter = loaded["host_adapter"].build(application,inputs,builder,owner,environment,completed)
    collection = dict(schema="heptatorch.public-device-object.actual-collection.v1",
        status="FAIL_INCOMPLETE_PUBLIC_OBJECT_COLLECTION",application=str(application),
        object_adapter=adapter,captures=[],actual_host_compile_processes=1,
        actual_object_child_processes=0,primary_requests=0)
    libraries = [Path(item["library"]["path"]).resolve(strict=True) for item in cold]
    for name,library in zip(("first","second"),libraries):
        directory = application / ("public-capture-"+name)
        directory.mkdir()
        argv = loaded["object_readback"].arguments(directory,library,
            loaded["object_readback"].identity(inputs.read(library))["sha256"],adapter["binary"])
        receipt = owner.run_owned(argv,cwd=str(application),env=environment,
            stdout_path=directory / "stdout.raw",stderr_path=directory / "stderr.raw",
            receipt_path=directory / "owner.json",qualification_seconds=180)
        stdout = completed(receipt,directory)
        report = inputs.json(directory / "observed/device-object-report.json")
        need(report["status"] == "OBSERVED_COMPLETE43688_ACTUAL_HIA_DEVICE_OBJECT_CALLS",
             "actual complete public capture must finish before the next child")
        collection["captures"].append(dict(label=name,directory=str(directory),argv=argv,receipt=receipt,
            library=dict(path=str(library),**loaded["object_readback"].identity(inputs.read(library))),
            object_adapter=adapter["binary"],stdout=loaded["object_readback"].identity(stdout)))
        collection["actual_object_child_processes"] += 1
        collection["primary_requests"] += 43688
    directory = application / "public-lifecycle"
    directory.mkdir()
    argv = loaded["lifecycle_readback"].arguments(directory,*libraries,
        loaded["object_readback"].identity(inputs.read(libraries[0]))["sha256"],adapter["binary"])
    receipt = owner.run_owned(argv,cwd=str(application),env=environment,
        stdout_path=directory / "stdout.raw",stderr_path=directory / "stderr.raw",
        receipt_path=directory / "owner.json",qualification_seconds=180)
    stdout = completed(receipt,directory)
    collection["lifecycle"] = dict(directory=str(directory),argv=argv,receipt=receipt,
                                  stdout=loaded["object_readback"].identity(stdout))
    collection["actual_object_child_processes"] += 1
    collection["status"] = "COMPLETE_ALL43688_TWICE_AND_TWO_CONTEXT_CONTROLS"
    collection_path = application / "public-object-collection.json"
    builder.dump(collection_path,collection)
    inputs.read(collection_path)
    proof = verify_collection(application,collection,cold,actual,reference_proof,
                              inputs,builder,upstream,loaded)
    readback_path = application / "public-object-readback.json"
    builder.dump(readback_path,proof)
    inputs.read(readback_path)
    return dict(schema="heptatorch.public-device-object.retained-runtime.v1",
        collection_path=str(collection_path),complete_collection=collection,
        readback_path=str(readback_path),complete_readback=proof)


def verify(application,declared,cold,actual,reference_proof,inputs,builder,upstream):
    application = Path(application).resolve(strict=True)
    collection_path = application / "public-object-collection.json"
    readback_path = application / "public-object-readback.json"
    need(declared["schema"] == "heptatorch.public-device-object.retained-runtime.v1"
         and declared["collection_path"] == str(collection_path)
         and declared["readback_path"] == str(readback_path)
         and same(inputs.json(collection_path),declared["complete_collection"])
         and same(inputs.json(readback_path),declared["complete_readback"]),
         "whole actual public collection and complete producer-time pure proof retained")
    loaded = modules(inputs,builder)
    proof = verify_collection(application,declared["complete_collection"],cold,actual,reference_proof,
                              inputs,builder,upstream,loaded)
    need(same(proof,declared["complete_readback"]),
         "entire independent final public object and lifecycle proof equals the producer-time proof")
    return proof
