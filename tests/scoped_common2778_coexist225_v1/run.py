#!/usr/bin/env python3
"""Run the complete main2817 production population and one independent pure reader."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "6ee44df1f504c408b2993cf02a5826aacbf8bcc6dff4ed7a0324687ebe5a6e01":
    raise AssertionError("complete main2817 application common source")
_spec = importlib.util.spec_from_file_location("main2817_driver_common",_path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(_path),"exec",dont_inherit=True,optimize=0),common.__dict__)
need = common.need
ORIGINAL, WIRE, CAS, SUPERVISOR = common.framework()


def host_identity():
    executable = Path(sys.executable).resolve(strict=True)
    return dict(pid=os.getpid(), process=SUPERVISOR.process_row(os.getpid()),
        argv=list(sys.argv), cwd=str(Path.cwd().resolve(strict=True)),
        executable_path=str(executable), executable=common.identity(common.Inputs().read(executable)),
        isolated=sys.flags.isolated, no_site=sys.flags.no_site,
        dont_write_bytecode=sys.dont_write_bytecode, version=list(sys.version_info[:3]))


def modules(preflight):
    return dict(common=common,run=types.SimpleNamespace(**globals()),
        cases=common.application_module("cases",preflight,"main2817_driver_cases"),
        binding=common.application_module("binding",preflight,"main2817_driver_binding"),
        qualification=common.application_module("qualification",preflight,"main2817_driver_qualification"),
        replay=common.application_module("replay",preflight,"main2817_compiled_reader_source_only"),
        original_runner=ORIGINAL,wire=WIRE,owner_transport=WIRE.transport,
        owner_cas=CAS,supervisor=SUPERVISOR)


def produce(directory, cold_root, preflight_path, preflight, active, contract):
    directory.mkdir(parents=True,exist_ok=False)
    (directory/"cases").mkdir()
    (directory/"processes").mkdir()
    sources = common.snapshot_sources(directory)
    report = dict(schema="heptatorch.main2817.coexist225.native-execution.v1",status="FAIL",
        cold_root=str(cold_root),preflight_path=str(preflight_path),
        preflight=common.identity(common.Inputs().read(preflight_path)),
        application_sources=sources,producer_host=host_identity(),cases=[],
        native_executed=False,actual_Torch_executed=False,complete_3104_qualified=False,
        triangle_and_backward_qualified=False,public_qualification="HOLD")
    try:
        before = active["binding"].admit(cold_root)
        need(before == preflight["complete_cold_admission"],
             "same entire currently admitted source and independent double cold build")
        report["complete_cold_admission"] = before
        report["actual_code_before"] = common.actual_modules(active,preflight)
        models = common.models()
        specifications = active["cases"].population(models)
        actual_reports = []
        for specification in specifications:
            index = specification["index"]
            case_relative = "cases/"+format(index,"03d")
            receipt_relative = "processes/case-"+format(index,"03d")
            output, supervised = directory/case_relative,directory/receipt_relative
            supervised.mkdir(exist_ok=False)
            item = dict(index=index,specification=specification,output=case_relative,
                        supervision=receipt_relative)
            report["cases"].append(item)
            command = active["replay"].worker_argv(Path(preflight["runtime"]),index,preflight_path,output)
            try:
                SUPERVISOR.execute(command,supervised,contract["worker_timeout_seconds"],cwd=common.ROOT)
            finally:
                # Evidence of a completed actual response is retained even when
                # a later worker assertion fails. It never promotes that case.
                if (output/"report.json").is_file():
                    try:
                        partial = common.Inputs().json(output/"report.json")
                        if partial.get("native_executed") is True:
                            report["native_executed"] = True
                    except BaseException:
                        report.setdefault("failed_report_observations",[]).append(traceback.format_exc())
                common.write_json(directory/"report.json",report)
            receipt = common.complete_receipt(supervised,command,contract["worker_timeout_seconds"],common.ROOT)
            raw = common.Inputs().read(output/"report.json")
            actual = json.loads(raw)
            need(actual["schema"] == "heptatorch.main2817.coexist225.native-case.v1"
                 and actual["status"] == "PASS_COMPLETE_SELECTED_MAIN2817_NATIVE_APPLICATION_CASE"
                 and actual["specification"] == specification and actual["native_executed"] is True,
                 "actual complete selected native case succeeded")
            active["replay"].host_evidence(actual["host"],receipt,command)
            need(actual["host"]["process"]["ppid"] == os.getpid(),
                 "each real selected worker is owned by this actual application producer")
            item.update(report=common.identity(raw),receipt=receipt)
            actual_reports.append(actual)
            common.write_json(directory/"report.json",report)
        report["complete_population"] = active["qualification"].evaluate(active["cases"],models,actual_reports)
        report["post_execution_cold_admission"] = active["binding"].admit(cold_root)
        report["actual_code_after"] = common.actual_modules(active,preflight)
        need(report["post_execution_cold_admission"] == before
             and report["actual_code_before"] == report["actual_code_after"]
             and common.source_inventory() == sources
             and common.source_snapshot(directory,sources) == sources
             and common.preflight(preflight_path) == preflight,
             "every source, CodeType, whole cold input and producer snapshot is unchanged after execution")
        report["status"] = "PASS_COMPLETE_MAIN2817_NATIVE_APPLICATION_POPULATION"
    except BaseException:
        report["traceback"] = traceback.format_exc()
        raise
    finally:
        common.write_json(directory/"report.json",report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("cold-root","preflight","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.version_info[:2] == (3,12), "whole isolated fixed CPython3.12 application driver")
    cold_root = args.cold_root.resolve(strict=True)
    preflight_path = args.preflight.resolve(strict=True)
    preflight = common.preflight(preflight_path)
    output = args.output.absolute()
    need(output == output.resolve() and output == cold_root/"native-pair/application"
         and not output.exists() and preflight["cold_root"] == str(cold_root),
         "fresh complete application output within the already admitted cold archive root")
    output.mkdir(parents=True,exist_ok=False)
    active = modules(preflight)
    contract = common.Inputs().json(HERE/"contract.json")
    need(contract["worker_timeout_seconds"] == contract["pure_timeout_seconds"] == 7200
         and contract["outer_application_timeout_seconds"] == 7200
         and contract["source_timeout_seconds"] == 1800,
         "one declared supervised application stage and preserved original source-stage budget")
    code_before = common.actual_modules(active,preflight)
    report = dict(schema="heptatorch.main2817.coexist225.application.v1",status="FAIL",
        cold_root=str(cold_root),preflight_path=str(preflight_path),
        preflight=common.identity(common.Inputs().read(preflight_path)),
        runtime=preflight["runtime"],runtime_identity=preflight["runtime_identity"],
        application_sources=common.source_inventory(),host=host_identity(),
        native_executed=False,Torch_executed=False,complete_3104_qualified=False,
        triangle_and_backward_qualified=False,public_qualification="HOLD",
        outer_application_timeout_seconds=7200,actual_code_before=code_before)
    try:
        native = produce(output/"native",cold_root,preflight_path,preflight,active,contract)
        report["native_executed"] = native["native_executed"]
        report["native_execution_report"] = common.identity(common.Inputs().read(output/"native/report.json"))
        supervised = output/"pure-supervision"
        supervised.mkdir(exist_ok=False)
        final_path = output/"complete-final.json"
        command = [sys.executable,"-I","-S","-B",str(HERE/"replay.py"),
            "--execution",str(output/"native"),"--cold-root",str(cold_root),
            "--preflight",str(preflight_path),"--output",str(final_path)]
        SUPERVISOR.execute(command,supervised,contract["pure_timeout_seconds"],cwd=common.ROOT)
        receipt = common.complete_receipt(supervised,command,contract["pure_timeout_seconds"],common.ROOT)
        final_raw = common.Inputs().read(final_path)
        final = json.loads(final_raw)
        need(final["schema"] == "heptatorch.main2817.coexist225.application-final.v1"
             and final["status"] == "PASS_COMPLETE_MAIN2817_APPLICATION_RAW_REPLAY_AND_CUSTODY"
             and final["native_executed_by_reader"] is final["Torch_executed_by_reader"] is False
             and final["complete_3104_qualified"] is final["triangle_and_backward_qualified"] is False
             and final["public_qualification"] == "HOLD"
             and final["complete_population"] == native["complete_population"]
             and final["original_execution_report"] == report["native_execution_report"]
             and final["complete_cold_admission"] == native["complete_cold_admission"]
             and final["complete_source_preflight"] == preflight
             and final["complete_application_sources"] == report["application_sources"],
             "the independent pure process reproduced every complete actual result and custody gate")
        active["replay"].host_evidence(final["reader_host"],receipt,command)
        need(final["reader_host"]["process"]["ppid"] == os.getpid(),
             "same actual independent pure child and completed original supervisor receipt")
        summary = dict(status=final["status"],
            complete_native_process_count=final["complete_population"]["complete_native_process_count"],
            formal_release_calls=final["complete_population"]["formal_release_calls"],
            cleanup_release_calls=final["complete_population"]["cleanup_release_calls"],
            actual_population=final["complete_population"]["actual_population"],
            native_executed_by_reader=False,public_qualification="HOLD")
        need(common.Inputs().read(supervised/"runner.stdout") == (common.canonical(summary)+"\n").encode()
             and common.Inputs().read(supervised/"runner.stderr") == b"",
             "complete unfiltered independent pure stdout and stderr")
        need(active["binding"].admit(cold_root) == native["complete_cold_admission"]
             and common.preflight(preflight_path) == preflight
             and common.source_inventory() == report["application_sources"]
             and common.actual_modules(active,preflight) == code_before,
             "all original source/cold/pin predicates and actual modules remain unchanged after pure replay")
        report.update(complete_population=final["complete_population"],
            complete_pure_supervision=receipt,pure_readback=common.identity(final_raw),
            complete_cold_admission=final["complete_cold_admission"],
            actual_code_after=common.actual_modules(active,preflight),
            status="PASS_COMPLETE_MAIN2817_COEXIST225_APPLICATION_AND_PURE_READBACK")
    except BaseException:
        report["traceback"] = traceback.format_exc()
        raise
    finally:
        try:
            if (output/"native/report.json").is_file():
                preserved = common.Inputs().json(output/"native/report.json")
                if preserved.get("native_executed") is True:
                    report["native_executed"] = True
        except BaseException:
            report.setdefault("failed_report_observations",[]).append(traceback.format_exc())
        finally:
            common.write_json(output/"report.json",report)
    print(common.canonical(dict(status=report["status"],
        complete_population=report["complete_population"],
        native_executed=True,Torch_executed=False,complete_3104_qualified=False,
        triangle_and_backward_qualified=False,public_qualification="HOLD")))


if __name__ == "__main__":
    main()
