#!/usr/bin/env python3
"""Independently replay every actual main2817 frame and complete retained Owner."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "6ee44df1f504c408b2993cf02a5826aacbf8bcc6dff4ed7a0324687ebe5a6e01":
    raise AssertionError("complete main2817 application common source")
_spec = importlib.util.spec_from_file_location("main2817_replay_common", _path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
need = common.need
s = common
ORIGINAL, wire, cas, SUPERVISOR = common.framework()


def json_lines(path):
    return [json.loads(line) for line in path.read_bytes().splitlines() if line.strip()]


class Replay:
    def __init__(self, directory, expected):
        self.output = directory
        self.frames = json_lines(directory / "frames.jsonl")
        self.witnesses = json_lines(directory / "owner-witnesses.jsonl")
        self.live_witnesses = json_lines(directory / "owner-live-witnesses.jsonl")
        self.transport = common.Inputs().json(directory / "transport/transport.json")
        self.requests = (directory / "transport/requests.frames.bin").open("rb")
        self.responses = (directory / "transport/responses.frames.bin").open("rb")
        self.reader = cas.Reader(directory / "owner-cas")
        self.calls = self.owners = self.rollbacks = self.logical_bytes = 0
        self.initialized = False
        self.wire = wire
        need(set(self.transport) == {"pid","frames","executable_sha256","rows","exit_code",
                                     "responses_before_stdin_eof"}
             and self.transport["exit_code"] == 0
             and self.transport["responses_before_stdin_eof"] is True
             and self.transport["executable_sha256"] == expected["native_sha256"]
             and self.transport["pid"] == expected["pid"] > 0
             and self.transport["frames"] == len(self.frames) == len(self.transport["rows"])
             and len(self.live_witnesses) == len(self.witnesses),
             "entire completed actual native transport and both full Owner witness streams")
        for index,row in enumerate(self.transport["rows"],1):
            need(set(row) == {"frame","pid","response_bytes","stdin_open"}
                 and row["frame"] == index and row["pid"] == expected["pid"]
                 and row["stdin_open"] is True and type(row["response_bytes"]) is int,
                 "every actual response completed before stdin EOF")

    def owner(self, label):
        need(self.owners < len(self.witnesses), "every required complete Owner observation exists")
        original, row = self.witnesses[self.owners], self.live_witnesses[self.owners]
        need(set(original) == {"label","frame","sha256","length","pointer","pid"}
             and set(row) == set(original) | {"live"}
             and {key:value for key,value in row.items() if key != "live"} == original
             and row["label"] == label and row["frame"] == self.calls
             and row["pid"] == self.transport["pid"]
             and all(type(row[key]) is int for key in ("frame","length","pointer","pid","live"))
             and row["live"] == 1 and row["pointer"] > 0 and row["length"] > 0
             and isinstance(row["sha256"],str)
             and re.fullmatch("[0-9a-f]{64}",row["sha256"]) is not None,
             "exact original Owner observation plus the same read's actual live flag")
        raw = self.reader.get(row["sha256"],row["length"])
        need(common.identity(raw) == dict(bytes=row["length"],sha256=row["sha256"]),
             "every byte of the full retained Owner without slicing")
        self.owners += 1
        self.logical_bytes += len(raw)
        return dict(pointer=row["pointer"],length=row["length"],bytes=raw,live=row["live"])

    @staticmethod
    def frame(stream, magic):
        head = stream.read(16)
        s.need(len(head) == 16, "complete outer transport header")
        got_magic, length = struct.unpack("<8sQ", head)
        s.need(got_magic == magic and 32 <= length <= 1 << 20,
               "exact outer transport framing")
        body = stream.read(length)
        s.need(len(body) == length, "complete framed transport body")
        return body


    def exchange(self, commands, label, expected):
        need(self.calls < len(self.frames), "required complete actual frame exists")
        failure_before = self.owner(label + ":before") if expected else None
        request = wire.packet(commands)
        need(self.frame(self.requests,b"HTOWNR01") == request,
             "whole original request regenerated from the exact complete recipe")
        response = self.frame(self.responses,b"HTOWNS01")
        actual,replies = wire.parse(response)
        self.calls += 1
        record = dict(label=label,frame=self.calls,expected_status=expected,actual_status=actual,
            request_sha256=common.identity(request)["sha256"],
            response_sha256=common.identity(response)["sha256"])
        if expected:
            failure_after = self.owner(label + ":after")
            record["owner_unchanged"] = failure_before == failure_after
            self.rollbacks += 1
            need(failure_before == failure_after and replies == [],
                 "whole original failed transaction Owner pointer/length/live/bytes unchanged")
        else:
            need(len(replies) == len(commands)
                 and [reply["opcode"] for reply in replies] == [command[0] for command in commands],
                 "every original ordered response without host value projection")
        need(actual == expected and self.frames[self.calls-1] == record
             and self.transport["rows"][self.calls-1] == dict(frame=self.calls,
                 pid=self.transport["pid"],response_bytes=len(response),stdin_open=True),
             "entire actual original Runner frame and native response receipt")
        return dict(request=request,response=response,replies=replies)

    def initialize(self):
        need(not self.initialized and self.calls == 0, "one complete actual initialization")
        result = self.exchange([], "initialize", 0)
        need(result["request"] == wire.packet([]) and result["replies"] == [],
             "complete original empty initialization")
        result["after"] = self.owner("initialize:observed-after")
        self.initialized = True
        return result

    def call(self, commands, label, expected=0):
        need(self.initialized, "actual initialization precedes every application frame")
        before = self.owner(label + ":observed-before")
        result = self.exchange(commands,label,expected)
        after = self.owner(label + ":observed-after")
        result.update(before=before,after=after)
        return result

    def finish(self, expected):
        need(set(expected) == {"frames","owner_observations","rollback_frames","owner_storage",
                              "pid","native_sha256","exit_code","stdout_EOF","stderr_EOF"}
             and self.calls == len(self.frames) == expected["frames"]
             and self.owners == len(self.witnesses) == len(self.live_witnesses)
                 == expected["owner_observations"]
             and self.rollbacks == expected["rollback_frames"],
             "all actual frames and every complete original/added Owner observation consumed")
        need(self.requests.read() == self.responses.read() == b"",
             "both complete transport streams end without a suffix")
        self.requests.close()
        self.responses.close()
        owner_paths = list((self.output / "owner-cas/owners").iterdir())
        block_paths = list((self.output / "owner-cas/blocks").iterdir())
        need(all(path.is_file() and not path.is_symlink() and path.suffix == ".json"
                 for path in owner_paths)
             and all(path.is_file() and not path.is_symlink() and path.suffix == ".gz"
                     for path in block_paths),
             "entire actual CAS file population")
        need(self.reader.used_owners == {path.stem for path in owner_paths}
             and self.reader.used_blocks == {path.stem for path in block_paths},
             "every complete retained Owner manifest and compressed block actually decoded")
        storage = dict(schema="heptatorch.whole-owner-cas.v1",block_bytes=65536,
            unique_blocks=len(block_paths),unique_owners=len(owner_paths),
            actual_observations=self.owners,cumulative_raw_bytes=self.logical_bytes,
            stored_compressed_block_bytes=sum(path.stat().st_size for path in block_paths),
            full_raw_owner_bytes_retained=True)
        need(expected["owner_storage"] == storage and expected["exit_code"] == 0
             and expected["pid"] == self.transport["pid"]
             and expected["native_sha256"] == self.transport["executable_sha256"]
             and expected["stdout_EOF"] is expected["stderr_EOF"] is True,
             "whole actual Owner writer census and terminal native process evidence")
        return dict(frames=self.calls,owner_observations=self.owners,rollback_frames=self.rollbacks,
            complete_owner_bytes_read=self.logical_bytes,complete_owner_storage=storage,
            all_requests_and_responses_replayed=True,all_owner_manifests_and_blocks_read=True,
            whole_live_pointer_and_extent_verified=True)


def process_evidence(directory,actual,binary,build,execution,label):
    need(actual["pid"] == execution["pid"] and actual["stdin_open"] is actual["process_alive"] is True
         and actual["selected_executable"] == str(binary)
         and actual["actual_proc_exe"] == build["native"]
         and actual["original_transport_executable_sha256"] == build["native"]["sha256"]
         and actual["actual_proc_file_stat"] == {key:getattr(binary.stat(),key) for key in common.STAT_FIELDS},
         "complete recorded actual process inode and selected whole executable")
    need(label in ("before","after"), "explicit actual process observation role")
    need(actual["frame"] == (1 if label == "before" else execution["frames"]),
         "actual executable observation at complete first/final frame")
    maps = common.Inputs().read(directory / (label + ".maps"))
    limits = common.Inputs().read(directory / (label + ".limits"))
    need(actual["maps"] == common.identity(maps) and actual["limits"] == common.identity(limits)
         and str(binary).encode() in maps, "every byte of actual process mapping and limits evidence")
    return dict(pid=actual["pid"],frame=actual["frame"],actual_proc_exe=actual["actual_proc_exe"],
                maps=actual["maps"],limits=actual["limits"])


def host_identity():
    executable = Path(sys.executable).resolve(strict=True)
    return dict(pid=os.getpid(), process=SUPERVISOR.process_row(os.getpid()),
        argv=list(sys.argv), cwd=str(Path.cwd().resolve(strict=True)),
        executable_path=str(executable), executable=common.identity(common.Inputs().read(executable)),
        isolated=sys.flags.isolated, no_site=sys.flags.no_site,
        dont_write_bytecode=sys.dont_write_bytecode, version=list(sys.version_info[:3]))


def evidence_inventory(root):
    result = {}
    for path in sorted(Path(root).rglob("*"),key=lambda value:value.as_posix()):
        need(not path.is_symlink(), "no archived execution symlink")
        if path.is_file():
            inputs = common.Inputs()
            inputs.read(path)
            result[path.relative_to(root).as_posix()] = inputs.facts[str(path)]
    return result


def host_evidence(host, receipt, argv):
    roots = [row for row in receipt["tracked_processes"] if row["pid"] == receipt["pid"]]
    need(len(roots) == 1 and host["pid"] == receipt["pid"]
         and host["argv"] == [str(value) for value in argv[4:]]
         and host["cwd"] == str(common.ROOT)
         and host["isolated"] == host["no_site"] == 1
         and host["dont_write_bytecode"] is True
         and host["version"][:2] == [3,12]
         and host["executable_path"] == str(Path(sys.executable).resolve(strict=True))
         and host["executable"] == common.identity(common.Inputs().read(Path(sys.executable).resolve(strict=True))),
         "whole actual isolated CPython host, original argv and original supervisor receipt")
    need(all(host["process"][name] == roots[0][name]
             for name in ("ppid","process_group","session","start_ticks"))
         and host["process"]["start_ticks"] > 0,
         "same actual host PID incarnation at supervised creation and process observation")
    return dict(pid=host["pid"],process=host["process"],executable=host["executable"],
                complete_argv=host["argv"])


def worker_argv(runtime, index, preflight_path, output):
    return [sys.executable,"-I","-S","-B",str(HERE / "native.py"),
        "--runtime",str(runtime),"--case-index",str(index),
        "--preflight",str(preflight_path),"--output",str(output)]


def read_case(directory, item, specification, preflight, preflight_path, cases, models,
              expected_native_code, timeout):
    index = specification["index"]
    need(set(item) == {"index","specification","output","supervision","report","receipt"}
         and item["index"] == index and item["specification"] == specification
         and item["output"] == "cases/"+format(index,"03d")
         and item["supervision"] == "processes/case-"+format(index,"03d"),
         "complete fixed producer case, receipt and evidence path contract")
    output = directory / item["output"]
    supervision = directory / item["supervision"]
    inputs = common.Inputs()
    report_raw = inputs.read(output / "report.json",item["report"])
    report = json.loads(report_raw)
    fields = {"schema","status","specification","preflight","preflight_path","runtime",
        "runtime_identity","application_sources","actual_code_before","host",
        "native_executed","actual_PyTorch_executed","complete_3104_qualified",
        "triangle_and_backward_qualified","public_qualification","result","execution",
        "actual_process_before","actual_process_after","native_incarnation_before",
        "native_incarnation_after","actual_code_after","observed_inventory"}
    need(set(report) == fields
         and report["schema"] == "heptatorch.main2817.coexist225.native-case.v1"
         and report["status"] == "PASS_COMPLETE_SELECTED_MAIN2817_NATIVE_APPLICATION_CASE"
         and report["specification"] == specification
         and report["preflight"] == common.identity(inputs.read(preflight_path))
         and report["preflight_path"] == str(preflight_path)
         and report["runtime"] == preflight["runtime"]
         and report["runtime_identity"] == preflight["runtime_identity"]
         and report["application_sources"] == preflight["application_sources"]
         and report["actual_code_before"] == report["actual_code_after"] == expected_native_code,
         "every actual complete native report, source identity and live CodeType")
    argv = worker_argv(Path(preflight["runtime"]),index,preflight_path,output)
    receipt = common.complete_receipt(supervision,argv,timeout,common.ROOT,inputs)
    need(receipt == item["receipt"], "complete actual retained worker receipt")
    host = host_evidence(report["host"],receipt,argv)
    summary = dict(status=report["status"],index=index,kind=specification["kind"],
        frames=report["execution"]["frames"],
        owner_observations=report["execution"]["owner_observations"],
        rollback_frames=report["execution"]["rollback_frames"],
        native_pid=report["execution"]["pid"],public_qualification="HOLD")
    need(inputs.read(supervision / "runner.stdout") == (common.canonical(summary)+"\n").encode()
         and inputs.read(supervision / "runner.stderr") == b"",
         "entire unfiltered worker stdout and stderr; no selected JSON projection")
    observed = output / "observed"
    need({path.name for path in output.iterdir()} == {"report.json","observed"}
         and common.inventory(observed) == report["observed_inventory"],
         "complete actual worker directory and every retained evidence identity")
    for relative, fact in report["observed_inventory"].items():
        raw = inputs.read(observed / relative,{key:fact[key] for key in ("bytes","sha256")})
        need(stat.S_IMODE((observed / relative).stat().st_mode) == fact["mode"],
             "complete retained evidence mode")
    replay = Replay(observed,report["execution"])
    result = cases.execute_case(replay,specification,models)
    need(result == report["result"],
         "all complete case/control outcomes regenerated from actual raw frames and full Owner bytes")
    consumed = replay.finish(report["execution"])
    processes = {label:process_evidence(observed,report["actual_process_"+label],
        Path(preflight["runtime"]),dict(native=preflight["runtime_identity"]),
        report["execution"],label) for label in ("before","after")}
    for label in ("before","after"):
        incarnation = report["native_incarnation_"+label]
        need(set(incarnation) == {"state","ppid","process_group","session","start_ticks"}
             and incarnation["ppid"] == host["pid"]
             and incarnation["session"] == incarnation["process_group"] == host["pid"],
             "recorded production child belongs to the complete actual worker session")
    tracked = [row for row in receipt["tracked_processes"]
               if row["pid"] == report["execution"]["pid"]]
    for row in tracked:
        need(all(row[name] == report["native_incarnation_before"][name]
                 for name in ("ppid","process_group","session","start_ticks")),
             "every supervisor observation of the native child matches its exact actual incarnation")
    # A short-lived child need not overlap the supervisor's polling instant.
    # Its actual parent/starttime, complete mapped ELF, original waitpid result,
    # transport EOFs and every byte of both streams remain mandatory above.
    need(common.inventory(observed) == report["observed_inventory"],
         "whole actual worker evidence unchanged after full raw replay")
    inputs.finish()
    return report,dict(index=index,kind=specification["kind"],report=common.identity(report_raw),
        full_raw_replay=consumed,complete_actual_process_evidence=processes,
        complete_host_evidence=host,complete_supervised_receipt=receipt,
        observed_inventory=report["observed_inventory"])


def read(directory, cold_root, preflight_path):
    directory = Path(directory).resolve(strict=True)
    cold_root = Path(cold_root).resolve(strict=True)
    preflight_path = Path(preflight_path).resolve(strict=True)
    need(directory == cold_root / "native-pair/application/native",
         "same-job application evidence under the six complete cold archive roots")
    inventory = evidence_inventory(directory)
    inputs = common.Inputs()
    execution_raw = inputs.read(directory / "report.json")
    execution = json.loads(execution_raw)
    fields = {"schema","status","cold_root","preflight_path","preflight",
        "application_sources","producer_host","complete_cold_admission",
        "post_execution_cold_admission","cases","complete_population","actual_code_before",
        "actual_code_after","native_executed","actual_Torch_executed",
        "complete_3104_qualified","triangle_and_backward_qualified","public_qualification"}
    need(set(execution) == fields
         and execution["schema"] == "heptatorch.main2817.coexist225.native-execution.v1"
         and execution["status"] == "PASS_COMPLETE_MAIN2817_NATIVE_APPLICATION_POPULATION"
         and execution["cold_root"] == str(cold_root)
         and execution["preflight_path"] == str(preflight_path)
         and execution["preflight"] == common.identity(inputs.read(preflight_path))
         and execution["native_executed"] is True
         and execution["actual_Torch_executed"] is False
         and execution["complete_3104_qualified"] is False
         and execution["triangle_and_backward_qualified"] is False
         and execution["public_qualification"] == "HOLD",
         "whole actual producer report and bounded qualification scope")
    preflight = common.preflight(preflight_path)
    need(preflight["cold_root"] == str(cold_root)
         and execution["application_sources"] == preflight["application_sources"],
         "same full source and physical cold admission")
    binding = common.application_module("binding",preflight,"main2817_replay_binding")
    cases = common.application_module("cases",preflight,"main2817_replay_cases")
    qualification = common.application_module("qualification",preflight,"main2817_replay_qualification")
    native = common.application_module("native",preflight,"main2817_compiled_native_source_only")
    producer = common.application_module("run",preflight,"main2817_compiled_producer_source_only")
    proof = binding.admit(cold_root)
    need(proof == preflight["complete_cold_admission"]
         == execution["complete_cold_admission"] == execution["post_execution_cold_admission"],
         "complete original source, two cold builds, toolchain, every file and EOF receipt repeated")
    sources = common.source_inventory()
    need(sources == execution["application_sources"]
         and common.source_snapshot(directory,sources) == sources,
         "all complete producer source snapshots match current immutable source bytes and modes")
    models = common.models()
    specifications = cases.population(models)
    contract = inputs.json(HERE / "contract.json")
    need(contract["worker_timeout_seconds"] == contract["pure_timeout_seconds"] == 7200
         and contract["outer_application_timeout_seconds"] == 7200,
         "one bounded application stage with unchanged original per-frame and process-exit timeouts")
    native_code = common.actual_modules(dict(common=native.common,cases=cases,native=native,
        original_runner=native.ORIGINAL,wire=native.WIRE,owner_transport=native.WIRE.transport,
        owner_cas=native.CAS,supervisor=native.SUPERVISOR),preflight)
    producer_code = common.actual_modules(producer.modules(preflight),preflight)
    need(execution["actual_code_before"] == execution["actual_code_after"] == producer_code,
         "every complete actual producer CodeType equals the fixed compiled source")
    need({path.name for path in directory.iterdir()} == {"report.json","producer","cases","processes"}
         and {path.name for path in (directory/"cases").iterdir()}
             == {format(index,"03d") for index in range(136)}
         and {path.name for path in (directory/"processes").iterdir()}
             == {"case-"+format(index,"03d") for index in range(136)}
         and len(execution["cases"]) == len(specifications) == 136,
         "all and only 136 complete actual native cases and process receipts")
    own_modules = dict(common=common,replay=types.SimpleNamespace(**globals()),cases=cases,binding=binding,
        qualification=qualification,original_runner=ORIGINAL,wire=wire,
        owner_transport=wire.transport,owner_cas=cas,supervisor=SUPERVISOR)
    actual_code = common.actual_modules(own_modules,preflight)
    reader_host = host_identity()
    need(reader_host["process"]["ppid"] == execution["producer_host"]["pid"]
         and reader_host["process"]["start_ticks"] >= execution["producer_host"]["process"]["start_ticks"] > 0,
         "actual independent pure process is a fresh child of the original application producer")
    reports, replays = [], []
    for specification,item in zip(specifications,execution["cases"]):
        report,replayed = read_case(directory,item,specification,preflight,preflight_path,
            cases,models,native_code,contract["worker_timeout_seconds"])
        need(report["host"]["process"]["ppid"] == execution["producer_host"]["pid"]
             and report["host"]["process"]["start_ticks"] >= execution["producer_host"]["process"]["start_ticks"],
             "every original worker is a fresh actual child of the recorded producer")
        reports.append(report)
        replays.append(replayed)
    population = qualification.evaluate(cases,models,reports)
    need(population == execution["complete_population"],
         "entire actual population independently regenerated without double-counting replay")
    need(evidence_inventory(directory) == inventory
         and common.source_inventory() == sources
         and common.preflight(preflight_path) == preflight
         and binding.admit(cold_root) == proof
         and common.actual_modules(own_modules,preflight) == actual_code,
         "all complete input bytes, modes, inodes, source gates, cold files and code unchanged")
    inputs.finish()
    return dict(schema="heptatorch.main2817.coexist225.application-final.v1",
        status="PASS_COMPLETE_MAIN2817_APPLICATION_RAW_REPLAY_AND_CUSTODY",
        qualification_scope="explicit_main2817_five_object_lifetime_and_scoped_protocol_only",
        complete_population=population,complete_cold_admission=proof,
        complete_source_preflight=preflight,complete_application_sources=sources,
        original_execution_report=common.identity(execution_raw),
        complete_execution_inventory=inventory,complete_raw_replays=replays,
        complete_actual_reader_code=actual_code,reader_host=reader_host,
        native_executed_by_reader=False,Torch_executed_by_reader=False,
        complete_3104_qualified=False,triangle_and_backward_qualified=False,
        public_qualification="HOLD")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("execution","cold-root","preflight","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.version_info[:2] == (3,12), "whole isolated pure CPython3.12 invocation")
    directory = args.execution.resolve(strict=True)
    cold_root = args.cold_root.resolve(strict=True)
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists()
         and output == directory.parent / "complete-final.json"
         and directory not in output.parents,
         "fresh independent pure report outside all retained native case evidence")
    final = read(directory,cold_root,args.preflight)
    output.parent.mkdir(parents=True,exist_ok=True)
    common.write_json(output,final)
    print(common.canonical(dict(status=final["status"],
        complete_native_process_count=final["complete_population"]["complete_native_process_count"],
        formal_release_calls=final["complete_population"]["formal_release_calls"],
        cleanup_release_calls=final["complete_population"]["cleanup_release_calls"],
        actual_population=final["complete_population"]["actual_population"],
        native_executed_by_reader=False,public_qualification="HOLD")))


if __name__ == "__main__":
    main()
