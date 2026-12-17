#!/usr/bin/env python3
"""Two distinct short-output caller images; production units, Owner step and every native limit stay whole."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import stat
import struct
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ADMISSION_PATH = ROOT / "tests/typed_view_coexistence_v1/admission.py"
ADMISSION_SHA = "c24bf466031539deeaff4d6be40c85184a8de044061c2c871b21f9bf503419ca"
_raw = ADMISSION_PATH.read_bytes()
if hashlib.sha256(_raw).hexdigest() != ADMISSION_SHA:
    raise AssertionError("whole explicit2492 four-cold admission")
_spec = importlib.util.spec_from_file_location("coexist_short_full_admission", ADMISSION_PATH)
ADMISSION = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(ADMISSION_PATH), "exec", dont_inherit=True, optimize=0), ADMISSION.__dict__)
if ADMISSION_PATH.read_bytes() != _raw:
    raise AssertionError("admission unchanged on import")
common, BUILDER = ADMISSION.common, ADMISSION.BUILDER
need, identity = common.need, common.identity
write_json = BUILDER.write_json
PINS = {
    "short_portable.py": {
        "bytes": 5233,
        "sha256": "869db9221d30df09269d19c28b189b3a672441847dd72d95c4f9128d37f8bc4b"
    },
    "short32.hepta": {
        "bytes": 1638,
        "sha256": "e1af39e9c38d1df5cdc8e5e2f1ecdcf572a954d4a16c1e6bf8a676feeb563acb"
    },
    "short63.hepta": {
        "bytes": 1638,
        "sha256": "0d7b6b7ca1a244493691a2470548885e40f23593700eaf55dd45a7fee1c0d83b"
    }
}


def short_cold(inputs, root, label, manifest, source, implementation, inspector, image_proof, function_count, short_proof):
    directory = root / label
    report_raw = inputs.read(directory / "build.json")
    report = json.loads(report_raw)
    need(report["schema"] == "heptatorch.complete-runtime-build.v1"
         and report["status"] == "PASS_NATIVE_BUILD_ONLY"
         and report["all_inputs_unchanged"] is True and report["objects_reused"] is False
         and report["result_executable_executed"] is False and report["torch_executed"] is False
         and report["historical_runtime_executed"] is False
         and report["runtime_qualified"] is False and report["full_pytorch_rewrite_complete"] is False
         and report["compiler_sha256"] == BUILDER.COMPILER
         and report["linker_sha256"] == BUILDER.LINKER
         and report["limits"] == implementation.LIMITS
         and report["linker_image16_derivation"] == image_proof
         and report["functions"] == function_count and report["units_planned"] == 45
         and report["source_sha256"] == identity(source)["sha256"]
         and report["profile"] == "typed-view-coexistence-short" + str(short_proof["capacity"]) + "-v1"
         and report["short_output_companion_derivation"] == short_proof
         and report["manifest_sha256"] == identity(inputs.read(root / "source/manifest.json"))["sha256"]
         and len(report["units"]) == 45 and len(report["processes"]) == 46
         and report["link_exit"] == 0, "all original complete cold-build predicates")
    need(inputs.read(directory / "manifest.json") == inputs.read(root / "source/manifest.json")
         and inputs.read(directory / "runtime.hepta") == source,
         "entire original cold source and manifest copies")
    checked_source, checked_units, summary = implementation.check_sources(manifest, root / "source", inputs.read)
    need(checked_source == source and all(report[key] == value for key,value in summary.items()),
         "entire original source/module/ABI/limits reader replayed")
    objects, views, units = [], [], []
    for (entry, raw_source, parsed), actual, process in zip(checked_units, report["units"], report["processes"][:-1]):
        name = entry["name"]
        obj = inputs.read(directory / (name + ".o"))
        need(inputs.read(directory / (name + ".hepta")) == raw_source
             and actual == dict(name=name, source_sha256=identity(raw_source)["sha256"],
                 object_sha256=identity(obj)["sha256"], object_bytes=len(obj),
                 functions=parsed["functions"], blocks=parsed["blocks"], instructions=parsed["instructions"],
                 compiler_exit=0, compiler_stderr_bytes=0),
             "every whole original unit, parsed body count and actual compiled object")
        need(len(obj) <= implementation.LIMITS["object_bytes"] and len(obj) >= 64
             and obj[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<H",obj,16)[0] == 1
             and struct.unpack_from("<H",obj,18)[0] == 62, "complete actual relocatable x86-64 object")
        need(process["name"] == name and process["input_sha256"] == identity(raw_source)["sha256"]
             and process["input_bytes"] == len(raw_source)
             and process["stdout_sha256"] == identity(obj)["sha256"] and process["stdout_bytes"] == len(obj),
             "actual native compiler input and complete output")
        objects.append(obj)
        views.append(inspector.inspect(raw_source,obj))
        units.append(dict(name=name,source=identity(raw_source),object=identity(obj)))
    budget = inspector.longest(views)
    need(budget["maximum_path_bytes"] <= implementation.LIMITS["stack_path_bytes"]
         and report["stack"] == {key:value for key,value in budget.items() if key != "per_function_path_bytes"},
         "entire original native stack-path reader independently replayed")
    entry_name = short_proof["actual_link_entry"].encode("ascii")
    request = b"HIACGS01" + struct.pack("<3Q",len(objects),len(entry_name),0) + entry_name
    request += b"".join(struct.pack("<Q",len(obj)) + obj for obj in objects)
    need(inputs.read(directory / "link.request.bin") == request
         and len(request) <= implementation.LIMITS["link_bytes"], "complete actual original native link input")
    image = inputs.read(directory / "heptatorch")
    need(identity(image) == dict(bytes=report["native_bytes"],sha256=report["native_sha256"])
         and stat.S_IMODE((directory / "heptatorch").stat().st_mode) == 0o500
         and len(image) <= implementation.LIMITS["image_bytes"] and image[:6] == b"\x7fELF\x02\x01"
         and struct.unpack_from("<H",image,16)[0] == 2
         and struct.unpack_from("<H",image,18)[0] == 62, "complete actual executable and original mode/size gates")
    link = report["processes"][-1]
    need(link["name"] == "link" and link["input_sha256"] == identity(request)["sha256"]
         and link["input_bytes"] == len(request)
         and link["stdout_bytes"] == len(image) and link["stdout_sha256"] == identity(image)["sha256"],
         "actual complete native link output equals admitted ELF")
    for process in report["processes"]:
        need(process["started"] is True and process["exit_code"] == 0
             and process["stdout_EOF"] is process["stderr_EOF"] is True
             and process["stderr_bytes"] == 0 and process["stderr_sha256"] == identity(b"")["sha256"]
             and not process.get("timed_out",False)
             and inputs.read(directory / (process["name"] + ".stderr")) == b"",
             "all46 complete actual native compiler/link receipts retain original deadlines and EOF")
    for path, fact in report["inputs"].items():
        inputs.read(Path(path), fact)
    need(inputs.read(directory / "toolchain/stack-module-compiler",BUILDER.COMPILER)
         and inputs.read(directory / "toolchain/stack-linker-session",BUILDER.LINKER),
         "complete exact native tool copies")
    return dict(report=identity(report_raw), native=identity(image), units=units,
                stack=report["stack"], limits=report["limits"],
                native_compile_link_processes=46), objects, image, report



def sources(inputs, candidate_build, capacity):
    need(type(capacity) is int and capacity in (32,63), "exact two fixed companion extents")
    parent = inputs.read(candidate_build / "source/runtime.hepta", BUILDER.CURRENT)
    old_manifest = json.loads(inputs.read(candidate_build / "source/manifest.json"))
    old_implementation, _, _ = common.load(
        ROOT / "tools/current_runtime/linker_image16_v1/portable.py", "short_original_portable",
        BUILDER.PINS["tools/current_runtime/linker_image16_v1/portable.py"]).module()
    checked, units, summary = old_implementation.check_sources(old_manifest, candidate_build / "source", inputs.read)
    need(checked == parent and summary["functions"] == 2492 and len(units) == 44,
         "all44 original production unit bodies passed unchanged original source reader")
    module = inputs.read(HERE / ("short" + str(capacity) + ".hepta"), PINS["short" + str(capacity) + ".hepta"])
    parsed = old_implementation.parse_source(module, unit=True)
    entry_name = "coexist60028_short" + str(capacity) + "_step"
    need(list(parsed["definitions"]) == [entry_name] and parsed["exports"] == [entry_name]
         and set(parsed["imports"]) == {"step","coexist60028_record"}
         and parsed["calls"][entry_name] == {"step","coexist60028_record"},
         "one separately linked caller imports the whole actual Owner step and exact activation classifier")
    addition = parsed["definitions"][entry_name]
    source = parent + addition
    need(source[:-len(addition)] == parent, "complete production aggregate restored by removing only added caller")
    record = old_implementation.parse_source(source)
    need(record["functions"] == 2493 and all(record["definitions"][name] == body
         for name,body in old_implementation.parse_source(parent)["definitions"].items()),
         "all2492 production function bodies remain byte-identical")
    manifest = json.loads(json.dumps(old_manifest))
    manifest["name"] = "typed-view-coexistence-short" + str(capacity) + "-v1"
    manifest["runtime"] = dict(path="runtime.hepta", sha256=identity(source)["sha256"],
        functions=record["functions"], blocks=record["blocks"], instructions=record["instructions"])
    unit_name = "coexist_short" + str(capacity)
    entry = dict(name=unit_name,path=unit_name + ".hepta",sha256=identity(module)["sha256"])
    manifest["units"].insert(-1,entry)
    files = {"runtime.hepta":source}
    for item,raw,_ in units:
        need(item["path"] not in files, "distinct original production source paths")
        files[item["path"]] = raw
    files[entry["path"]] = module
    need(len(files) == 46 and len(manifest["units"]) == 45
         and [row for row in manifest["units"] if row["name"] != unit_name] == old_manifest["units"],
         "every original44 module remains whole and ordered; one explicit diagnostic module is added")
    return manifest,files,dict(schema="heptatorch.typed-view-coexistence.short-caller-source.v1",
        capacity=capacity,actual_link_entry=entry_name,production_source=identity(parent),
        source=identity(source),caller_module=identity(module),caller_body=identity(addition),
        original_complete_functions_preserved=2492,complete_production_units_preserved=44,
        original_manifest=identity(inputs.read(candidate_build / "source/manifest.json")),
        original_source_reader=summary,whole_production_inverse=True,
        actual_returned_Owner_forwarded=True,actual_returned_response_length_forwarded=True,
        no_status_or_response_rewriting=True,no_forced_previous_Owner=True,
        caller_allocation_bytes=capacity,caller_allocation_failure_output_bytes=0,
        caller_buffer_dropped_after_output_copy=True,
        production_ELF_used_by_ordinary_numerical_tests=True,
        runtime_qualified=False,public_qualification="HOLD")


def read(directory, parent_build, candidate_build):
    directory,parent_build,candidate_build = (Path(p).resolve(strict=True) for p in
        (directory,parent_build,candidate_build))
    before = common.inventory(directory)
    paired_before = ADMISSION.admit(parent_build,candidate_build)
    inputs = common.Inputs()
    inputs.read(Path(__file__).resolve())
    inputs.read(ADMISSION_PATH,ADMISSION_SHA)
    for name,pin in PINS.items():
        inputs.read(HERE / name,pin)
    report = json.loads(inputs.read(directory / "report.json"))
    need(report["schema"] == "heptatorch.typed-view-coexistence.short-callers-build.v1"
         and report["status"] == "PASS_COMPLETE_TWO_SEPARATE_SHORT_CALLER_BUILDS_ONLY"
         and report["paired_before"] == report["paired_after"] == paired_before,
         "complete actual local four-cold admission remains whole before and after both companion builds")
    wrapper = common.load(HERE / "short_portable.py","short_actual_portable",PINS["short_portable.py"])
    inspector = common.load(ROOT / "tools/stack_budget/inspect_stack.py","short_actual_stack",
                            BUILDER.PINS["tools/stack_budget/inspect_stack.py"])
    records,images = {},[]
    need(len(report["processes"]) == 2 and set(report["companions"]) == {"32","63"},
         "both separately counted actual caller compilation/link stages")
    for index,capacity in enumerate((32,63)):
        root = directory / ("short" + str(capacity))
        manifest,files,source_proof = sources(inputs,candidate_build,capacity)
        manifest_raw = inputs.read(root / "source/manifest.json")
        need(json.loads(manifest_raw) == manifest, "complete regenerated companion manifest")
        for path,raw in files.items():
            need(inputs.read(root / "source" / path) == raw, "every whole companion source")
        need(json.loads(inputs.read(root / "source-proof.json")) == source_proof,
             "complete companion source proof independently regenerated")
        implementation,_,portable_proof = wrapper.module(capacity)
        row,objects,image,actual = short_cold(inputs,root,"cold",manifest,files["runtime.hepta"],
            implementation,inspector,portable_proof["complete_original_image16_derivation"],2493,portable_proof)
        production_units = json.loads(inputs.read(candidate_build / "source/manifest.json"))["units"]
        compiled = dict(zip([unit["name"] for unit in manifest["units"]],objects))
        for unit in production_units:
            need(compiled[unit["name"]] == inputs.read(candidate_build / "cold-a" / (unit["name"] + ".o")),
                 "every original production object is actually recompiled and byte-identical")
        need(image != inputs.read(candidate_build / "cold-a/heptatorch"),
             "companion is a separate actual executable, never the production image")
        stage = report["processes"][index]
        expected = [stage["argv"][0],"-I","-S","-B",str(HERE / "short_portable.py"),
            "--short-capacity",str(capacity),"--manifest",str(root / "source/manifest.json"),
            "--source-root",str(root / "source"),"--compiler",report["compiler"],
            "--linker",report["linker"],"--output",str(root / "cold")]
        process_dir = directory / "processes" / ("short" + str(capacity))
        need(stage == json.loads(inputs.read(process_dir / "process.json"))
             and stage["label"] == "short" + str(capacity) and stage["argv"] == expected
             and stage["cwd"] == str(ROOT) and stage["timeout_seconds"] == 7200
             and stage["started"] is True and stage["pid"] > 0 and stage["exit_code"] == 0
             and stage["timed_out"] is False and stage["stdout_EOF"] is stage["stderr_EOF"] is True
             and stage["stdout"] == identity(inputs.read(process_dir / "stdout.bin"))
             and stage["stderr"] == identity(inputs.read(process_dir / "stderr.bin")) == identity(b""),
             "both whole actual supervised caller builds, original7200 budget, full pipes and EOF")
        inputs.read(Path(stage["argv"][0]))
        records[str(capacity)] = dict(source_proof=source_proof,build=row,
            complete_portable_derivation=portable_proof,actual_process=stage,
            all44_actual_recompiled_production_objects_equal=True)
        need(report["companions"][str(capacity)] == records[str(capacity)],
             "every declared companion receipt equals independently replayed actual artifacts")
        images.append(image)
    need(images[0] != images[1], "32-byte and63-byte actual caller images are distinct")
    for path,pin in report["complete_input_bindings"].items():
        current=inputs.read(Path(path),{key:pin[key] for key in ("bytes","sha256")})
        need(current is not None and inputs.facts[str(Path(path))] == pin,
             "every original complete companion input retains exact bytes, mode and local stat receipt")
    complete_inputs = inputs.finish()
    paired_after = ADMISSION.admit(parent_build,candidate_build)
    need(paired_before == paired_after and before == common.inventory(directory),
         "all original four-cold and companion artifacts remain physically unchanged during pure admission")
    return dict(schema="heptatorch.typed-view-coexistence.short-callers-admission.v1",
        status="PASS_COMPLETE_TWO_SHORT_CALLER_IMAGES_AND_UNCHANGED_PRODUCTION_UNITS",
        companions=records,complete_input_bindings=complete_inputs,complete_inventory=before,
        complete_paired_build_admission=paired_after,
        actual_native_tool_processes=92,original_stack_limits_unchanged=True,
        actual_returned_Owner_is_required=True,native_executed_by_reader=False,
        Torch_executed_by_reader=False,runtime_qualified=False,public_qualification="HOLD")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-build","candidate-build","compiler","linker","output"):
        parser.add_argument("--" + name,type=Path,required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal -I -S -B with assertions")
    parent,candidate,compiler,linker = (p.resolve(strict=True) for p in
        (args.parent_build,args.candidate_build,args.compiler,args.linker))
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh complete companion evidence directory")
    output.mkdir(parents=True,exist_ok=False)
    (output / "processes").mkdir()
    inputs = common.Inputs()
    inputs.read(Path(__file__).resolve())
    inputs.read(ADMISSION_PATH,ADMISSION_SHA)
    for name,pin in PINS.items():
        inputs.read(HERE/name,pin)
    inputs.read(compiler,BUILDER.COMPILER)
    inputs.read(linker,BUILDER.LINKER)
    processes=[]
    report=dict(schema="heptatorch.typed-view-coexistence.short-callers-build.v1",
        status="FAIL",paired_before=ADMISSION.admit(parent,candidate),processes=processes,
        compiler=str(compiler),linker=str(linker),companions={},objects_reused=False,
        native_application_executed=False,Torch_executed=False,runtime_qualified=False,
        public_qualification="HOLD")

    def save():
        BUILDER.write_json(output / "report.json",report)

    def execute(label, argv, timeout):
        destination = output / "processes" / label
        destination.mkdir(exist_ok=False)
        row = dict(label=label, argv=list(map(str, argv)), cwd=str(ROOT),
                   timeout_seconds=timeout, started=False, stdout_EOF=False, stderr_EOF=False)
        processes.append(row)
        save()
        started = time.monotonic_ns()
        process = None
        stdout, stderr = b"", b""
        try:
            process = subprocess.Popen(row["argv"], cwd=ROOT, stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
            row.update(started=True, pid=process.pid)
            try:
                stdout, stderr = process.communicate(timeout=timeout)
                row["timed_out"] = False
            except subprocess.TimeoutExpired:
                row["timed_out"] = True
                os.killpg(process.pid, signal.SIGKILL)
                stdout, stderr = process.communicate()
            row.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
        finally:
            row.update(elapsed_ns=time.monotonic_ns() - started,
                       stdout=identity(stdout), stderr=identity(stderr))
            (destination / "stdout.bin").write_bytes(stdout)
            (destination / "stderr.bin").write_bytes(stderr)
            write_json(destination / "process.json", row)
            save()
        need(row.get("exit_code") == 0 and not row.get("timed_out") and not stderr,
             "complete supervised build stage: " + label)
        print(json.dumps(dict(stage=label, status="PASS_COMPLETE_BUILD_PROCESS",
                              elapsed_ns=row["elapsed_ns"]), sort_keys=True), flush=True)


    try:
        save()
        wrapper = common.load(HERE / "short_portable.py","short_native_portable",PINS["short_portable.py"])
        inspector = common.load(ROOT / "tools/stack_budget/inspect_stack.py","short_native_stack",
                                BUILDER.PINS["tools/stack_budget/inspect_stack.py"])
        for index,capacity in enumerate((32,63)):
            root = output / ("short" + str(capacity))
            (root / "source").mkdir(parents=True,exist_ok=False)
            manifest,files,source_proof = sources(inputs,candidate,capacity)
            for path,raw in files.items():
                target = root / "source" / path
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(raw)
            BUILDER.write_json(root / "source/manifest.json",manifest)
            BUILDER.write_json(root / "source-proof.json",source_proof)
            execute("short" + str(capacity),[sys.executable,"-I","-S","-B",HERE / "short_portable.py",
                "--short-capacity",str(capacity),"--manifest",root / "source/manifest.json",
                "--source-root",root / "source","--compiler",compiler,"--linker",linker,
                "--output",root / "cold"],7200)
            implementation,_,portable_proof = wrapper.module(capacity)
            row,objects,image,actual = short_cold(inputs,root,"cold",manifest,files["runtime.hepta"],
                implementation,inspector,portable_proof["complete_original_image16_derivation"],2493,portable_proof)
            production_units = json.loads(inputs.read(candidate / "source/manifest.json"))["units"]
            compiled = dict(zip([unit["name"] for unit in manifest["units"]],objects))
            for unit in production_units:
                need(compiled[unit["name"]] == inputs.read(candidate / "cold-a" / (unit["name"] + ".o")),
                     "whole actual original44 recompiled production objects retained")
            need(image != inputs.read(candidate / "cold-a/heptatorch"),
                 "companion executable distinct from production executable")
            report["companions"][str(capacity)] = dict(source_proof=source_proof,build=row,
                complete_portable_derivation=portable_proof,actual_process=processes[index],
                all44_actual_recompiled_production_objects_equal=True)
            save()
        need(inputs.read(output / "short32/cold/heptatorch") != inputs.read(output / "short63/cold/heptatorch"),
             "two actually distinct short-output caller executables")
        report["complete_input_bindings"] = inputs.finish()
        report["paired_after"] = ADMISSION.admit(parent,candidate)
        need(report["paired_before"] == report["paired_after"], "whole four-cold physical admission unchanged")
        report["status"] = "PASS_COMPLETE_TWO_SEPARATE_SHORT_CALLER_BUILDS_ONLY"
    except BaseException:
        report["traceback"] = traceback.format_exc()
        raise
    finally:
        save()
    proof=read(output,parent,candidate)
    print(json.dumps(dict(status=proof["status"],native_tool_processes=92,
        native_application_executed=False,runtime_qualified=False,public_qualification="HOLD"),sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
