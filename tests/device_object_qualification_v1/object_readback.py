"""Independent entire public-device object, callback, process and lifetime readback."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
ENVIRONMENT = dict(PATH="/usr/bin:/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8",TZ="UTC")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)


def arguments(directory, library, library_sha, adapter):
    return [str(Path(sys.executable).resolve(strict=True)),"-I","-S","-B",str(HERE / "capture.py"),
            "--library",str(library),"--library-sha256",library_sha,
            "--object-adapter",adapter["path"],"--object-adapter-sha256",adapter["sha256"],
            "--output",str(Path(directory) / "observed")]


def read(directory, record, library, inspection, adapter, actual, reference_proof,
         inputs, builder, shared_reader, upstream, modules):
    directory = Path(directory).resolve(strict=True)
    library = Path(library).resolve(strict=True)
    output = directory / "observed"
    library_fact = identity(inputs.read(library))
    argv = arguments(directory,library,library_fact["sha256"],adapter)
    need(record["directory"] == str(directory) and record["argv"] == argv
         and record["library"] == dict(path=str(library),**library_fact)
         and record["object_adapter"] == adapter,
         "complete actual object caller library, C-API image and command binding")
    stdout = shared_reader.owned(directory,record["receipt"],inputs,builder,
                                  argv,directory.parent,180,upstream)
    report = inputs.json(output / "device-object-report.json")
    need(report["schema"] == "heptatorch.public-device-object.actual-observation.v1"
         and report["status"] == "OBSERVED_COMPLETE43688_ACTUAL_HIA_DEVICE_OBJECT_CALLS"
         and report["actual_HIA_called"] is True
         and report["actual_Torch_imported"] is report["actual_Torch_executed"] is False
         and report["HIA_source_or_reference_results_read"] is False
         and report["primary_requests"] == report["observations_written"] ==
             report["actual_primary_attempted"] == 43688
         and report["original43688_request_population_not_filtered"] is True
         and report["original1670_frontend_only_population_executed_here"] is True
         and report["expectation_or_reference_results_available_to_producer"] is False,
         "the complete physically executed public caller completed every original request")
    for key in ("old_image_qualification_transferred","full_torch_device_API_qualified",
                "pure_HIA_CPython_frontend_qualified","tensor_factory_context_dispatch_qualified",
                "accelerator_execution_qualified","private_backend_rename_qualified",
                "warning_origin_cpp_path_fabricated"):
        need(report[key] is False,"explicit limited public scope: "+key)
    need(report["public_qualification"] == "HOLD" and report["ordinary_host_CPython_object_transport"] is True
         and report["library"] == dict(path=str(library),**library_fact)
         and report["object_adapter"] == adapter,
         "the separate real host object transport does not change the production HIA image scope")
    source_paths = {
        "producer_source":HERE / "capture.py",
        "bridge_source":ROOT / "tools/public_device_object_v1/bridge.py",
        "dispatch_source":ROOT / "tools/public_device_object_v1/dispatch.py",
        "adapter_source":ROOT / "tools/public_device_object_v1/object_adapter.c",
        "original_complete_observer_source":ROOT / "tests/device_value_reference_v1/reference.py",
    }
    source_bytes = {}
    for name,path in source_paths.items():
        raw = inputs.read(path)
        need(report[name] == identity(raw),"every complete actual producer source identity: "+name)
        source_bytes[str(path)] = raw
    python = Path(argv[0]).resolve(strict=True)
    process = report["process"]
    need(process["argv"] == argv and process["executable"] == str(python)
         and process["python"] == identity(inputs.read(python))
         and process["cwd"] == str(directory.parent)
         and process["pid"] == record["receipt"]["qualification_pid"]
         and type(process["ppid"]) is int and process["ppid"] > 0
         and process["initial_environment"] == process["final_environment"] == ENVIRONMENT
         and process["flags"] == dict(isolated=1,no_site=1,no_user_site=1,
                                      ignore_environment=1,dont_write_bytecode=1,optimize=0)
         and process["implementation"] == "cpython" and process["version"][:2] == [3,12]
         and process["platform"] == dict(sys_platform="linux",machine="x86_64"),
         "full real isolated process, interpreter, physical argv, environment and Owner PID")
    expected_outputs = {
        "device-object-rows.jsonl","device-object-extents.jsonl","device-object-bindings.json",
        "device-object-lifetime.json","native/native-close.json","native/device-calls.raw",
        "native/state-events.jsonl","native/maps-before.txt","native/maps-loaded.txt",
        "native/maps-after.txt",
    }
    actual_outputs = {path.relative_to(output).as_posix()
                      for path in output.rglob("*") if path.is_file()}
    need(actual_outputs == expected_outputs | {"device-object-report.json"}
         and set(report["complete_retained_outputs"]) == expected_outputs,
         "the entire real public output inventory, without a selective manifest")
    for name in sorted(expected_outputs):
        need(identity(inputs.read(output / name)) == report["complete_retained_outputs"][name],
             "all complete actual public output bytes: "+name)
    for path,expected in report["all_inputs"].items():
        inputs.read(path,expected)
    reference_report = reference_proof["complete_python_custody"]["complete_actual_observation_report"]
    need(report["device_python_type"] == reference_report["device_python_type"]
         and report["requests_sha256"] == reference_report["requests_sha256"]
         and report["request_census"] == reference_report["request_census"],
         "whole actual public constructor type and all original request/census identities")
    rows = modules["object_rows"].compare(
        inputs.read(output / "device-object-rows.jsonl"),actual["python_rows"],
        inputs.read(output / "device-object-bindings.json"),
        (str(source_paths["original_complete_observer_source"]),
         source_bytes[str(source_paths["original_complete_observer_source"])]),
        (str(source_paths["producer_source"]),source_bytes[str(source_paths["producer_source"])]),
        (str(source_paths["dispatch_source"]),source_bytes[str(source_paths["dispatch_source"])]),
        (str(source_paths["bridge_source"]),source_bytes[str(source_paths["bridge_source"])]))
    names,registered,registration = modules["metadata"].registration(actual)
    callbacks = modules["protocol"].replay(inputs.read(output / "native/device-calls.raw"),
        inputs.read(output / "native/state-events.jsonl"),
        inputs.read(output / "device-object-extents.jsonl"),actual,names,registered)
    for name in ("actual_device_objects","successful_device_results","actual_snapshot_calls",
                 "operation_counts","snapshot_counts"):
        need(report[name] == rows[name] == reference_report[name],
             "whole public observation census independently reconstructed: "+name)
    need(report["actual_total_python_device_calls"] == 43688+rows["actual_snapshot_calls"]
         and report["actual_native_calls"] == callbacks["actual_native_calls"]
         and report["actual_state_events"] == callbacks["actual_state_events"]
         and report["actual_initialization_native_calls"] == callbacks["actual_initialization_calls"] == 1
         and report["actual_initialization_state_events"] == 0,
         "every public attempt, property snapshot, native callback and live state query is accounted")
    close = inputs.json(output / "native/native-close.json")
    names = [item["name"] for item in inspection["exports"]]
    need(len(names) == 16 and close == report["complete_native_close"]
         and close["schema"] == "heptatorch.public-device-object.native-lifetime.v1"
         and close["status"] == "CLOSED_COMPLETE_REAL_NATIVE_DEVICE_HANDLE"
         and close["library"] == str(library) and close["library_identity"] == library_fact
         and close["directory"] == str(output / "native")
         and close["trace"] == str(output / "native/device-calls.raw")
         and close["state_events"] == str(output / "native/state-events.jsonl")
         and close["actual_native_calls"] == callbacks["actual_native_calls"]
         and close["actual_state_events"] == callbacks["actual_state_events"]
         and close["by_export"] == dict(zip(names,[0]*8+callbacks["actual_callbacks_by_selector"]))
         and close["actual_dlopen_calls"] == close["actual_dlclose_calls"] == 1
         and close["actual_dlsym_export_calls"] == 16
         and close["actual_accelerator_backends_installed"] == 0
         and close["tensor_factory_context_dispatch_qualified"] is False
         and close["private_backend_rename_qualified"] is False
         and close["adapter_shared_object_lifetime_is_separate"] is True,
         "whole actual native lifetime, all sixteen exports, counts and real final close")
    need(close["complete_maps"] == {name:identity(inputs.read(output / "native" / ("maps-"+name+".txt")))
                                    for name in ("before","loaded","after")},
         "all original process-map bytes agree with the real close receipt")
    mapping = modules["loader"].verify_bridge(output / "native",library,inspection,close,inputs)
    lifetime = inputs.json(output / "device-object-lifetime.json")
    need(lifetime["actual_context_released"] is lifetime["actual_backend_released"] is True
         and lifetime["actual_bare_type_survived"] is True
         and lifetime["explicit_close_used_on_success"] is False
         and lifetime["native_close"] == close and len(lifetime["collections"]) == 3
         and lifetime["collections"][-1]["native_released"] is True
         and lifetime["collections"][-1]["context_released"] is True
         and all(type(item["collected"]) is int and item["collected"] >= 0
                 and type(item["native_released"]) is type(item["context_released"]) is bool
                 for item in lifetime["collections"]),
         "ordinary GC releases every real retained instance/context/backend; bare type has no owner")
    absent = lifetime["no_active_backend_exception"]
    need(absent["python_type"] == dict(module="builtins",name="RuntimeError",qualname="RuntimeError")
         and absent["message"] == "no active HIA device context"
         and absent["message_utf8_hex"] == absent["message"].encode().hex()
         and absent["repr"] == repr(RuntimeError(absent["message"]))
         and absent["args_repr"] == repr((absent["message"],))
         and absent["attributes_repr"] == "{}",
         "a real surviving static type refuses construction without an installed backend")
    absent_origin = modules["object_rows"].trace(absent,
        modules["object_rows"].source_index({path:raw for path,raw in source_bytes.items()
                                           if Path(path).suffix == ".py"}))
    summary = {key:report[key] for key in ("status","primary_requests","actual_snapshot_calls",
               "actual_native_calls","actual_state_events","actual_device_objects","successful_device_results")}
    need(stdout == (canonical(summary)+"\n").encode("ascii"),
         "entire actual public caller stdout and complete saved outcome agree")
    return dict(schema="heptatorch.public-device-object.complete-capture-readback.v1",
        status="PASS_ALL43688_PUBLIC_OBJECTS_CALLBACKS_AND_REAL_NATIVE_LIFETIME",
        complete_actual_report=report,complete_public_outcomes=rows,
        complete_native_callbacks=callbacks,complete_actual_registration=registration,
        complete_native_lifetime=close,complete_native_mappings=mapping,
        complete_object_lifetime=lifetime,complete_no_active_exception_origin=absent_origin,
        complete_original_process_receipt=record["receipt"],
        complete_stdout=identity(stdout),complete_original_reference_custody=reference_proof,
        reader_native_executed=False,reader_Torch_executed=False,
        original43688_requests_not_selected_or_removed=True,
        public_qualification="HOLD",full_torch_device_API_qualified=False)
