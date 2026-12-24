#!/usr/bin/env python3
"""Same-image original183 and new52 gates, each under original600s supervision."""
import argparse
import contextlib
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/i64_heaviside_v1/"
FIXED = json.loads("{\"original\":{\"input\":{\"path\":\"continuation/i64_signed_divrem_v1/input.json\",\"blob_sha\":\"6a248d9b82ed125cf8f4996f9c36176ec92ef839\",\"bytes\":23802,\"sha256\":\"1afd5c20fd6829b66f559c7b3839f5b659df840533e2ccdd9dcebb4713aa1493\"},\"worker\":{\"path\":\"continuation/i64_signed_divrem_v1/native_worker.py\",\"blob_sha\":\"042b1f8a71410e06c2c304e14c2d21a3ff8e0b2f\",\"bytes\":18505,\"sha256\":\"784a8b6ebe3119dd003b13d7b75703ee1f0492149676e5d0f1b3a7a0b4de9478\"},\"reader\":{\"path\":\"continuation/i64_signed_divrem_v1/stopped-readback-v1/read_native.py\",\"blob_sha\":\"205922635d796324bd4e00a6c4ed8c2e813318e2\",\"bytes\":22588,\"sha256\":\"955f34ac5d61ac3c2bdc521e0ee199bf2f04859ad0fa220914ddc50efd0b2dd4\"},\"read_status\":\"PASS_COMPLETE_ORIGINAL_I64_DIVREM_NATIVE_READBACK\",\"cases\":50,\"comparisons\":183,\"processes\":5},\"heaviside\":{\"input\":{\"path\":\"continuation/i64_heaviside_v1/native-input.json\",\"blob_sha\":\"ea7b5c92d533ebc8cd9b6676d346fc87d15bf0c8\",\"bytes\":36347,\"sha256\":\"562f52eef46808092949828c2040b227212787d2221558fdf3affd7ab51c59fd\"},\"worker\":{\"path\":\"continuation/i64_heaviside_v1/native_worker.py\",\"blob_sha\":\"407daa8406ebc7e8d26b1af7bbc4e4ecbb966ca4\",\"bytes\":19194,\"sha256\":\"ac9f466e61df9702ea9da51f15a1beb20c91a7e0174440876de4f7f64923f5c5\"},\"reader\":{\"path\":\"continuation/i64_heaviside_v1/read_native.py\",\"blob_sha\":\"2744b116e677be80b710bff1e446d804e996927a\",\"bytes\":22863,\"sha256\":\"0e46a86b04aae71168327066ec8ef2209b4056edfd0c853e51ad71f4197ed781\"},\"read_status\":\"PASS_COMPLETE_I64_HEAVISIDE_STOPPED_NATIVE_READBACK\",\"cases\":52,\"comparisons\":52,\"processes\":6}}")
SUPERVISOR = json.loads("{\"path\":\"tests/current_runtime_process.py\",\"blob_sha\":\"d4341ebeaea9423433f92b1ea19807445a843724\",\"bytes\":9586,\"sha256\":\"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\"}")
UTILITY = json.loads("{\"blob_sha\":\"3d0f44437b30adc5f003eb1629a8df5137d9e7fd\",\"bytes\":20321,\"path\":\"continuation/source33_r45_geometry_postcondition_v1/apply_repair.py\",\"sha256\":\"6ce2279c9ffd2d3307d391b63a6b5785f15494e82b9d84a2882da1f4ce194b7b\"}")
BASE_ENV = {"PATH":"/bin:/usr/bin", "LANG":"C.UTF-8", "LC_ALL":"C.UTF-8"}


def modules(A, custody, repository, role):
    contract = FIXED[role]
    input_path = repository / contract["input"]["path"]
    I = A.decode(custody.read(input_path, contract["input"], 1 << 20))
    loaded = {}
    for name in ("worker", "reader"):
        pin = contract[name]
        path = repository / pin["path"]
        loaded[name] = A.load_module(custody.read(path, pin, 1 << 20), path,
                                    "heaviside_pair_" + role + "_" + name)
    return I, loaded["worker"], loaded["reader"]


def freeze(A, value):
    return A.decode(A.encode(value))


def local_fact(A, custody, path):
    return freeze(A, custody.files[str(Path(path).absolute())])


def validate_reader(A, role, readback):
    selected = FIXED[role]
    A.need(readback["status"] == selected["read_status"]
           and readback["cases"] == selected["cases"]
           and readback["comparisons"] == selected["comparisons"]
           and readback["original_processes"] == selected["processes"]
           and readback["native_reexecuted"] is False
           and readback["Torch_reexecuted"] is False
           and readback["all_complete_frames_and_Owner_rows_consumed"] is True
           and readback["all_original_native_Torch_comparisons_replayed"] is True
           and readback["all_original_output_files_wholly_read"] is True
           and readback["before_after_all_files_equal"] is True,
           "all original and new complete native evidence independently replayed")


def full_terminal(A, custody, directory, returned, argv, seconds):
    directory = Path(directory)
    raw = custody.read(directory / "runner.json")
    saved = A.decode(raw)
    intent = A.decode(custody.read(directory / "intent.json"))
    A.need(A.same(saved, returned) and saved["argv"] == list(map(str, argv))
           and type(saved["timeout_seconds"]) is int and saved["timeout_seconds"] == seconds
           and A.same(intent, dict(argv=list(map(str, argv)), cwd=str(Path.cwd()),
                                  timeout_seconds=seconds, environment=BASE_ENV)),
           "whole original receipt and exact pre-spawn intent")
    streams = {}
    for channel in ("stdout", "stderr"):
        path = directory / ("runner." + channel)
        custody.read(path, dict(bytes=saved[channel + "_bytes"],
                                sha256=saved[channel + "_sha256"]), 32 << 20)
        streams[channel] = dict(fact=custody.files[str(path)], complete_bytes_retained=True)
    A.need(saved["stdout_EOF"] is True and saved["stderr_EOF"] is True
           and saved.get("running_descendants_after_cleanup") == []
           and saved.get("cleanup_errors") == [], "both complete streams closed and process tree stopped")
    return dict(receipt=saved, receipt_fact=custody.files[str(directory / "runner.json")],
                intent=intent, intent_fact=custody.files[str(directory / "intent.json")], streams=streams)


def execution(A, custody, root, pin):
    A.need(pin["path"] == PREFIX + "execution-input.json", "exact paired execution input path")
    I = A.decode(custody.read(root / pin["path"], pin, 2 << 20))
    A.need(I["schema"] == "heptatorch.i64-heaviside.execution-input.v1"
           and A.same(I["fixed_native_pair"], FIXED), "complete original and new native gate table")
    own = I["programs"]["native_pair"]
    A.need(root / own["path"] == Path(__file__).absolute(), "fixed complete paired native program")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    custody.read(root / SUPERVISOR["path"], SUPERVISOR, 1 << 20)
    return I


def bootstrap(args):
    root = Path(args.repository).absolute()
    path = root / UTILITY["path"]
    raw = path.read_bytes()
    identity = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                    bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if identity != {key:UTILITY[key] for key in identity}:
        raise ValueError("whole fixed physical-custody utility")
    A = types.ModuleType("heaviside_pair_original_utilities")
    A.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    A.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
           and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
           and sys.flags.optimize == 0 and __debug__ and Path.cwd() == root,
           "actual canonical -I -S -B CPython3.12")
    A.no_links(root)
    custody = A.Custody()
    custody.read(path, UTILITY, 1 << 20)
    input_path = Path(args.input).absolute()
    A.need(input_path == root / PREFIX / "execution-input.json", "exact execution input")
    body = custody.read(input_path, limit=2 << 20)
    A.need(A.identity(body)["sha256"] == args.input_sha256, "whole execution input SHA")
    pin = dict(path=PREFIX + "execution-input.json", **A.identity(body))
    I = execution(A,custody,root,pin)
    return A,custody,I,root,pin


def family(args):
    A,custody,E,root,input_pin = bootstrap(args)
    A.need(dict(__import__("os").environ) == BASE_ENV and args.family in FIXED,
           "unchanged original BASE3 native child and fixed family")
    request_path = Path(args.request).absolute()
    raw = custody.read(request_path, limit=1 << 20)
    A.need(A.identity(raw)["sha256"] == args.request_sha256, "whole before-spawn request")
    request = A.decode(raw)
    output = Path(args.output).absolute()
    A.need(set(request) == {"schema","family","binary","expected_binary_pin","reference","output","execution_input"}
           and request["schema"] == "heptatorch.i64-heaviside.native-family-request.v1"
           and request["family"] == args.family and request["output"] == str(output)
           and A.same(request["execution_input"],input_pin)
           and request_path == output.parent / (args.family + "-request.json")
           and output.name == args.family, "entire fixed family request and physical path")
    I,worker,reader = modules(A,custody,root,args.family)
    reference = request["reference"]
    returned = worker.run_native(A,custody,I,root,Path(request["binary"]),request["expected_binary_pin"],
                                  Path(reference["path"]),reference["pin"],output)
    returned = freeze(A,returned)
    path = output / "report.json"
    raw = custody.read(path,limit=32 << 20)
    A.need(raw == A.encode(returned), "immediate frozen native return equals whole report")
    custody.stable()
    print(json.dumps(dict(status=returned["status"],report=dict(path=str(path),**A.identity(raw))),
                     sort_keys=True),flush=True)
    return returned


def process_arguments(root, own, input_pin, request_path, request_pin, role, directory, executable):
    return [executable,"-I","-S","-B",str(root / own["path"]),"family",
            "--repository",str(root),"--input",str(root / input_pin["path"]),
            "--input-sha256",input_pin["sha256"],"--family",role,
            "--request",str(request_path),"--request-sha256",request_pin["sha256"],
            "--output",str(directory)]


def request_value(role,binary,binary_pin,reference,directory,input_pin):
    return dict(schema="heptatorch.i64-heaviside.native-family-request.v1",family=role,
                binary=str(binary),expected_binary_pin=binary_pin,reference=reference,
                output=str(directory),execution_input=input_pin)


def run_native_pair(A,custody,repository,binary,expected_binary_pin,reference_files,output,*,execution_input_pin):
    A.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
           and sys.flags.optimize == 0 and sys.version_info[:2] == (3,12),
           "actual -I -S -B paired native parent")
    repository,binary,output = (Path(x).absolute() for x in (repository,binary,output))
    A.need(Path.cwd() == repository and set(reference_files) == set(FIXED),
           "exact original and new reference roles and cwd")
    E = execution(A,custody,repository,execution_input_pin)
    for path in (repository,binary,output.parent):
        A.no_links(path)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink(), "fresh pair evidence")
    for other in (repository,binary.parent):
        A.need(output != other and output not in other.parents and other not in output.parents,
               "separate pair evidence root")
    for reference in reference_files.values():
        A.need(type(reference) is dict and set(reference) == {"path","pin"},"whole actual reference file")
        path = Path(reference["path"]).absolute()
        A.no_links(path)
        A.need(output != path.parent and output not in path.parent.parents and path.parent not in output.parents,
               "reference output remains separate")
        custody.read(path,reference["pin"],16 << 20)
    custody.read(binary,expected_binary_pin,16 << 20)
    binary_before = local_fact(A,custody,binary)
    executable = str(Path(sys.executable).resolve(strict=True))
    custody.read(Path(executable),limit=32 << 20)
    producer_python = dict(path=executable,fact=local_fact(A,custody,executable))
    pin=SUPERVISOR
    S=A.load_module(custody.read(repository / pin["path"],pin,1 << 20),
                    repository / pin["path"],"heaviside_original_complete_process_supervisor")
    output.mkdir(mode=0o700)
    completed,active = [],None
    try:
        for role in ("original","heaviside"):
            active=role
            directory=output / role
            process=output / (role + "-process")
            process.mkdir(mode=0o700)
            reference=reference_files[role]
            req=request_value(role,binary,expected_binary_pin,freeze(A,reference),directory,execution_input_pin)
            request_path=output / (role + "-request.json")
            request_pin=A.put(request_path,A.encode(req))
            argv=process_arguments(repository,E["programs"]["native_pair"],execution_input_pin,
                                   request_path,request_pin,role,directory,executable)
            A.put(process / "intent.json",A.encode(dict(argv=argv,cwd=str(repository),timeout_seconds=600,environment=BASE_ENV)))
            with (process / "parent-mirror.stdout").open("x") as mirror:
                with contextlib.redirect_stdout(mirror):
                    returned=S.execute(argv,process,600,cwd=repository,mirror_stderr=False)
            terminal=full_terminal(A,custody,process,returned,argv,600)
            A.need(returned["exit_code"] == 0 and returned["forced_cleanup"] is False
                   and "timed_out" not in returned and returned["terminated_process_groups"] == [],
                   "each original/native family stops normally within original600s")
            I,worker,reader=modules(A,custody,repository,role)
            report_path=directory / "report.json"
            raw=custody.read(report_path,limit=32 << 20)
            original=A.decode(raw)
            stdout=A.decode(custody.read(process / "runner.stdout"))
            A.need(A.same(stdout,dict(status=original["status"],report=dict(path=str(report_path),**A.identity(raw)))),
                   "entire child stdout binds complete native report")
            readback=reader.read_complete_native(A,custody,I,repository,binary,expected_binary_pin,
                Path(reference["path"]).absolute(),reference["pin"],directory)
            validate_reader(A,role,readback)
            A.need(A.same(readback["complete_original_native_report"]["value"],original),
                   "whole stopped reader and actual producer report agree")
            custody.read(request_path,request_pin,1 << 20)
            custody.read(binary,expected_binary_pin,16 << 20)
            A.need(A.same(local_fact(A,custody,binary),binary_before),"one exact immutable image for both gates")
            completed.append(dict(role=role,fixed=FIXED[role],output=str(directory),reference=freeze(A,reference),
                request=dict(pin=request_pin,fact=local_fact(A,custody,request_path)),process=terminal,
                complete_report=local_fact(A,custody,report_path),
                complete_stopped_readback_identity=A.identity(A.encode(readback)),
                readback_reconstruction="fixed reader over all retained original files",
                cases=FIXED[role]["cases"],comparisons=FIXED[role]["comparisons"],
                stopped_native_processes=FIXED[role]["processes"]))
        custody.stable()
        A.need(len(completed)==2 and sum(x["comparisons"] for x in completed)==235
               and sum(x["stopped_native_processes"] for x in completed)==11,
               "all original183 and new52 comparisons with eleven stopped native processes")
        report=dict(schema="heptatorch.i64-heaviside.complete-paired-native.v1",
            status="PASS_COMPLETE_ORIGINAL_DIVREM183_AND_HEAVISIDE52_NATIVE",
            binary=expected_binary_pin,binary_fact=binary_before,execution_input=execution_input_pin,
            producer_python=producer_python,
            reference_files=freeze(A,reference_files),complete_families=completed,
            cases=102,comparisons=235,original_divrem_comparisons=183,new_heaviside_comparisons=52,
            stopped_native_processes=11,supervised_family_children=2,each_family_seconds=600,
            same_binary_complete_original_and_new_comparisons=True,actual_HIA=True,actual_fixed_Torch_compared=True,
            new_Torch_execution=False,source_or_two_cold_admission=False,full_PyTorch_qualification=False)
        A.put(output / "pair-report.json",A.encode(report))
        return freeze(A,report)
    except BaseException:
        A.put(output / "pair-failure.json",A.encode(dict(schema="heptatorch.i64-heaviside.complete-paired-native.v1",
            status="FAIL_COMPLETE_PAIRED_NATIVE",active_family=active,completed_families=completed,
            traceback=traceback.format_exc(),qualification=False,all_existing_worker_evidence_retained=True)))
        raise


def read_native_pair(A,custody,repository,binary,expected_binary_pin,reference_files,output,*,execution_input_pin):
    repository,binary,output=(Path(x).absolute() for x in (repository,binary,output))
    E=execution(A,custody,repository,execution_input_pin)
    for path in (repository,binary,output):
        A.no_links(path)
    names={"original","heaviside","original-process","heaviside-process",
           "original-request.json","heaviside-request.json","pair-report.json"}
    A.need(Path.cwd()==repository and set(reference_files)==set(FIXED)
           and {p.name for p in output.iterdir()}==names,"exact complete paired success roots")
    path=output / "pair-report.json"
    raw=custody.read(path,limit=32 << 20)
    report=A.decode(raw)
    A.need(raw==A.encode(report) and report["schema"]=="heptatorch.i64-heaviside.complete-paired-native.v1"
           and report["status"]=="PASS_COMPLETE_ORIGINAL_DIVREM183_AND_HEAVISIDE52_NATIVE"
           and A.same(report["binary"],expected_binary_pin) and A.same(report["execution_input"],execution_input_pin)
           and A.same(report["reference_files"],reference_files)
           and [r["role"] for r in report["complete_families"]]==["original","heaviside"]
           and (report["cases"],report["comparisons"],report["original_divrem_comparisons"],
                report["new_heaviside_comparisons"],report["stopped_native_processes"],
                report["supervised_family_children"],report["each_family_seconds"])==(102,235,183,52,11,2,600)
           and report["same_binary_complete_original_and_new_comparisons"] is True
           and report["actual_HIA"] is True and report["actual_fixed_Torch_compared"] is True
           and report["new_Torch_execution"] is False and report["source_or_two_cold_admission"] is False
           and report["full_PyTorch_qualification"] is False,"complete original bounded pair success")
    producer=report["producer_python"]
    A.need(type(producer) is dict and set(producer)=={"path","fact"}
           and Path(producer["path"]).is_absolute(),"whole original producer interpreter record")
    custody.read(Path(producer["path"]),producer["fact"]["identity"],32 << 20)
    A.need(A.same(local_fact(A,custody,producer["path"]),producer["fact"]),
           "original producer interpreter bytes and nine physical fields, independent of current consumer")
    observed=[]
    for role,saved in zip(("original","heaviside"),report["complete_families"]):
        I,worker,reader=modules(A,custody,repository,role)
        reference=reference_files[role]
        directory=output / role
        request_path=output / (role + "-request.json")
        req=request_value(role,binary,expected_binary_pin,reference,directory,execution_input_pin)
        request_raw=custody.read(request_path,saved["request"]["pin"],1 << 20)
        A.need(request_raw==A.encode(req),"complete original before-spawn family request")
        process=output / (role + "-process")
        A.need({p.name for p in process.iterdir()}==
               {"intent.json","runner.json","runner.stdout","runner.stderr","parent-mirror.stdout"},
               "entire retained original process file population")
        argv=process_arguments(repository,E["programs"]["native_pair"],execution_input_pin,
            request_path,saved["request"]["pin"],role,directory,producer["path"])
        terminal=full_terminal(A,custody,process,saved["process"]["receipt"],argv,600)
        receipt=terminal["receipt"]
        A.need(receipt["exit_code"]==0 and receipt["forced_cleanup"] is False
               and "timed_out" not in receipt and receipt["terminated_process_groups"]==[],
               "all original family child processes stopped normally")
        mirror=custody.read(process / "parent-mirror.stdout",limit=32 << 20)
        A.need(mirror==custody.read(process / "runner.stdout",limit=32 << 20),
               "complete original stdout mirror matches retained stream")
        value=reader.read_complete_native(A,custody,I,repository,binary,expected_binary_pin,
            Path(reference["path"]).absolute(),reference["pin"],directory)
        validate_reader(A,role,value)
        report_path=directory / "report.json"
        original=value["complete_original_native_report"]["value"]
        native_raw=custody.read(report_path,limit=32 << 20)
        summary=A.decode(custody.read(process / "runner.stdout"))
        A.need(native_raw==A.encode(original) and A.same(summary,dict(status=original["status"],
            report=dict(path=str(report_path),**A.identity(native_raw)))),"all native report/stdout fields bound")
        wanted=dict(role=role,fixed=FIXED[role],output=str(directory),reference=freeze(A,reference),
            request=dict(pin=saved["request"]["pin"],fact=local_fact(A,custody,request_path)),process=terminal,
            complete_report=local_fact(A,custody,report_path),
            complete_stopped_readback_identity=A.identity(A.encode(value)),
            readback_reconstruction="fixed reader over all retained original files",
            cases=FIXED[role]["cases"],comparisons=FIXED[role]["comparisons"],
            stopped_native_processes=FIXED[role]["processes"])
        A.need(A.same(saved,wanted),"complete original receipt and reader identity reproduced")
        observed.append(wanted)
    custody.read(binary,expected_binary_pin,16 << 20)
    A.need(A.same(report["binary_fact"],local_fact(A,custody,binary)),"same current binary physical fact")
    custody.stable()
    return dict(schema="heptatorch.i64-heaviside.complete-paired-native-readback.v1",
        status="PASS_COMPLETE_ORIGINAL_AND_HEAVISIDE_PAIRED_NATIVE_READBACK",
        complete_report=dict(fact=local_fact(A,custody,path),value=report),
        complete_family_readbacks=observed,actual_native_rerun=False,actual_Torch_rerun=False,
        original_comparisons=183,heaviside_comparisons=52,
        all_original_Owner_frames_and_outputs_replayed=True,
        source_or_two_cold_admission=False,full_PyTorch_qualification=False)


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode",choices=("family",))
    for name in ("repository","input","input-sha256","family","request","request-sha256","output"):
        parser.add_argument("--"+name,required=True)
    family(parser.parse_args())
    return 0


if __name__=="__main__":
    raise SystemExit(main())
