#!/usr/bin/env python3
"""Original supervisor plus complete independent reader for allocation follow-up output."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import struct
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMMON = ROOT / "tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/common.py"
common_raw = COMMON.read_bytes()
if len(common_raw) != 5155 or hashlib.sha256(common_raw).hexdigest() != "3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605":
    raise ValueError("entire original native common")
C = types.ModuleType("allocation_outer_original_common")
C.__file__ = str(COMMON)
exec(compile(common_raw, str(COMMON), "exec", dont_inherit=True, optimize=0), C.__dict__)
PASS = "PASS_ACTUAL_NESTED_BACKWARD_ALLOCATION3_WHOLE_OWNER_ROLLBACK_ONLY"
RAW = "HEPTATORCH_ALLOCATION_RAW_V1 "
FINAL = "HEPTATORCH_ALLOCATION_REPORT_V1 "


def whole(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def read_reference(root, pin):
    raw, fact = C.regular(C.relative(root, pin["path"]), pin["identity"])
    C.need(whole(raw) == pin["identity"], "whole actual referenced evidence")
    return raw, fact


def transport_readback(raw, application, child):
    current, seen, terminal, part_rows, total = None, {}, None, 0, 0
    for line in raw.decode("utf-8", "strict").splitlines():
        C.need(terminal is None, "final summary is the last complete stdout line")
        if line.startswith(FINAL):
            C.need(current is None, "no incomplete raw item before final summary")
            terminal = C.decode(line[len(FINAL):].encode("utf-8"))
            continue
        C.need(line.startswith(RAW), "entire child stdout uses fixed full-byte transport")
        row = C.decode(line[len(RAW):].encode("utf-8"))
        path = row["path"]
        if row["kind"] == "begin":
            C.need(current is None and path not in seen and row["part_bytes_bound"] == 32768
                   and type(row["part_count"]) is int and row["part_count"] >= 0,
                   "one complete unique raw begin")
            current = dict(path=path, identity=row["complete_identity"], parts=[],
                           count=row["part_count"], labels=row["labels"])
        elif row["kind"] == "part":
            C.need(current is not None and path == current["path"]
                   and type(row["ordinal"]) is int and row["ordinal"] == len(current["parts"])
                   and row["offset_bytes"] == sum(len(p) for p in current["parts"]),
                   "complete contiguous raw part order")
            body = base64.b64decode(row["base64"], validate=True)
            C.need(type(row["bytes"]) is int and len(body) == row["bytes"] <= 32768
                   and hashlib.sha256(body).hexdigest() == row["sha256"],
                   "complete original binary part identity")
            current["parts"].append(body)
            part_rows += 1
        else:
            C.need(row["kind"] == "end" and current is not None and path == current["path"],
                   "one exact full raw end")
            body = b"".join(current["parts"])
            C.need(len(current["parts"]) == current["count"] == row["part_count"]
                   and len(body) == row["complete_bytes"]
                   and whole(body) == current["identity"] == row["complete_identity"],
                   "whole raw reassembly and all three identities")
            physical, unused = read_reference(application, dict(path=path, identity=whole(body)))
            C.need(physical == body, "full console bytes equal complete original raw file")
            seen[path] = dict(identity=whole(body), labels=current["labels"])
            total += len(body)
            current = None
    C.need(current is None and terminal is not None and terminal["status"] == PASS
           and terminal["actual_Torch"] is False
           and terminal["unique_raw_files"] == len(seen),
           "all raw items closed and exact successful final summary")
    report_raw, unused = C.regular(application / "report.json")
    transported_report, unused = read_reference(application, terminal["complete_report"])
    C.need(report_raw == transported_report and C.decode(report_raw) == child,
           "entire child report was transported without projection")
    expected = {row["path"]:dict(identity=row["identity"], labels=row["labels"])
                for row in child["all_distinct_raw_evidence"]}
    C.need(len(expected) == len(child["all_distinct_raw_evidence"]),
           "all distinct raw files unique in complete report")
    final_pin = terminal["complete_report"]
    C.need(final_pin["path"] not in expected and final_pin["path"] in seen
           and seen[final_pin["path"]]["identity"] == final_pin["identity"]
           and seen[final_pin["path"]]["labels"] == ["complete-final-report-json"],
           "one separate entire final report stream")
    observed = {path:value for path,value in seen.items() if path != final_pin["path"]}
    C.need(observed == expected, "no missing extra or relabelled raw stream")
    return dict(unique_files=len(seen), complete_raw_bytes=total, complete_part_rows=part_rows,
                full_stdout=whole(raw), complete_final_summary=terminal)


def admit_child(child, application, wire, driver_input, side):
    C.need(child["schema"] == "heptatorch.f64.nested-sub.actual-allocation-control.v1"
           and child["status"] == PASS and child["side"] == side
           and child["allocation_input"] == driver_input
           and child["actual_native_started"] is True and child["actual_Torch"] is False
           and child["actual_native_allocation3_observed"] is True
           and child["two_complete_confirmed_triples"] is True
           and child["main27_fixture_changed"] is False
           and child["production_runtime_changed"] is False
           and child["no_live_state_word_modified"] is True
           and child["direct_one_GiB_allocator_hard_limit_used"] is False
           and child["error"] is None and not child.get("final_retention_or_identity_error")
           and child["complete_inputs"] == child["complete_inputs_after"],
           "complete actual child outcome and immutable source boundaries")
    setup = child["setup"]
    frozen, unused = read_reference(application, setup["before_owner"])
    expected, unused = read_reference(application, setup["successful_owner"])
    C.need(setup["no_private_state_mutation"] is True
           and setup["graph_data_and_Versions_preserved"] is True
           and setup["complete_before_filler_graph"] == setup["complete_after_filler_graph"]
           and setup["exact_original_queue_bytes"] == 56 + 40 * (setup["root_descriptor"] + 1)
           and setup["aligned_queue_bytes"] == (setup["exact_original_queue_bytes"] + 15) & ~15
           and setup["frozen_inventory"]["maximum_free_bytes"] < setup["aligned_queue_bytes"]
           and setup["successful_inventory"]["pool_bytes"] > setup["frozen_inventory"]["pool_bytes"],
           "real unchanged graph and actual queue pool growth precondition")
    session = child["setup_session"]
    C.need(type(session["exit_code"]) is int and session["exit_code"] == 0
           and session["original_owner_finish_returned"] is True
           and session["stdout_EOF"] is True and session["stderr_EOF"] is True
           and session["clean_stderr"] is True
           and session["lifetime"] == dict(live_tensor_slots=0, live_descriptors=[]),
           "original real setup Owner lifetime fully closed")
    processes = child["complete_private_processes"]
    C.need(type(child["actual_private_process_count"]) is int
           and 8 <= child["actual_private_process_count"] == len(processes) <= 48
           and [r["ordinal"] for r in processes] == list(range(1, len(processes) + 1)),
           "complete finite actual process population")
    indexed = {row["ordinal"]:row for row in processes}
    state = setup["complete_state"]
    commands = {"high57":(57,state["root"],state["seed"],1),
                "low57":(57,state["root"],state["seed"],1),
                "low98":(98,state["root"],0,0)}
    matched = []
    triples = child["search"]["complete_repeated_triples"]
    low_limit = child["search"]["selected"]["limit_bytes"]
    C.need(type(low_limit) is int and 4096 <= low_limit < 536870912 and low_limit % 4096 == 0
           and len(triples) == 2, "two repeated triples at one actual smaller page-bound limit")
    seen = set()
    for ordinal, triple in enumerate(triples):
        C.need(triple["ordinal"] == ordinal, "strict two-triple ordinal")
        sequence = [triple[key]["ordinal"] for key in ("high57","low98","low57")]
        C.need(sequence == sorted(sequence), "within-triple process execution order")
        for key in ("high57", "low98", "low57"):
            ref = triple[key]
            C.need(ref["ordinal"] in indexed and ref["ordinal"] not in seen,
                   "each confirming native process counted once")
            seen.add(ref["ordinal"])
            row = indexed[ref["ordinal"]]
            limit = 536870912 if key == "high57" else low_limit
            C.need(row["limit_bytes"] == ref["limit_bytes"] == limit
                   and ref["command"] == list(commands[key])
                   and row["started"] is True and type(row["exit_code"]) is int and row["exit_code"] == 0
                   and row["stdout_EOF"] is True and row["stderr_EOF"] is True
                   and row["limit_applied_before_exec"] is True
                   and row["timed_out"] is False and row["forced_cleanup"] is False
                   and row["protocol_valid"] is True and row["error"] is None
                   and row["complete_tool"] == child["actual_private_probe"]
                   and row["complete_tool_fact"] == row["complete_tool_fact_after"],
                   "exact complete confirmed native child and limit")
            input_raw, unused = read_reference(application, row["input"])
            stdout, unused = read_reference(application, row["stdout_raw"])
            stderr, unused = read_reference(application, row["stderr_raw"])
            C.need(stderr == b"" and row["stderr"] == C.identity(stderr)
                   and row["stdout"] == C.identity(stdout),
                   "complete confirmed stdout and clean stderr")
            packet = wire.packet([commands[key]])
            C.need(input_raw == struct.pack("<4Q",len(frozen),96,64,0) + frozen + packet
                   and len(packet) == 96 and row["capacity"] == 64 and row["entropy_bytes"] == 0,
                   "exact identical Owner input and original one-command public packet")
            C.need(len(stdout) >= 24, "full actual native envelope")
            returned, size, capacity = struct.unpack_from("<3Q",stdout)
            C.need(capacity == 64 and len(stdout) == 88 + size and size <= 16777216,
                   "complete native envelope with original sufficient response capacity")
            status, records = wire.parse(stdout[24:24+returned])
            after = stdout[88:]
            expected_status = 3 if key == "low57" else 0
            expected_records = [] if key == "low57" else [
                dict(opcode=commands[key][0],value=1 if key == "high57" else 0,payload=b"")]
            C.need(returned == (32 if key == "low57" else 64)
                   and type(status) is int and status == expected_status and records == expected_records
                   and after == (expected if key == "high57" else frozen),
                   "actual raw native status records and complete Owner triple")
            matched.append(dict(triple=ordinal,role=key,process_ordinal=row["ordinal"],
                limit_bytes=limit,status=status,input=whole(input_raw),stdout=whole(stdout),
                full_owner=whole(after)))
    return dict(complete_confirmed_native_processes=matched,actual_confirming_processes=6,
                all48_or_fewer_processes_preserved=len(processes),
                full_rollback_bytes=len(frozen),actual_low_address_bytes=low_limit)


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--input-sha256", required=True)
    ap.add_argument("--build", type=Path, required=True)
    ap.add_argument("--private-probe-build", type=Path)
    ap.add_argument("--side", choices=("a","b"), required=True)
    ap.add_argument("--source-controls", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    C.need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
           and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "isolated actual original host")
    output = a.output.absolute()
    C.need(output.resolve() == output and not output.exists(), "fresh complete outer output")
    output.mkdir(parents=True)
    process_dir = output / "process"
    process_dir.mkdir()
    application = output / "application"
    inputs, primary, gate, receipt, argv = C.Inputs(), None, None, None, None
    report = dict(schema="heptatorch.nested-allocation.complete-supervised.v1",
        status="FAIL_SUPERVISED_ALLOCATION_CONTROL", side=a.side, actual_native=False,
        actual_Torch=False, original_process_seconds=600, error=None, retention_errors=[])
    try:
        raw = inputs.bind(HERE / "allocation-input.json", a.input_sha256)
        I = C.decode(raw)
        def bind(pin):
            body = inputs.bind(C.relative(ROOT,pin["path"]),pin)
            C.need(whole(body) == {k:pin[k] for k in ("blob_sha","bytes","sha256")},
                   "whole outer fixed input")
            return body
        def module(pin,name):
            bind(pin)
            return inputs.module(C.relative(ROOT,pin["path"]),pin,name)
        C.need(bind(I["outer_program"]) == Path(__file__).read_bytes(), "whole executing outer source")
        bind(I["program"])
        bind(I["source_controls"])
        F = C.decode(bind(I["main_fixture"]))
        C.need(I["supervisor"] == F["dependencies"]["supervisor"], "unchanged complete original supervisor")
        gate = module(F["programs"]["gate"], "allocation_original_gate")
        supervisor = module(I["supervisor"], "allocation_original_supervisor")
        bind(F["dependencies"]["owner_client"])
        wire = module(F["dependencies"]["wire"], "allocation_original_wire")
        control_raw = inputs.bind(a.source_controls.resolve(strict=True))
        control = C.decode(control_raw)
        C.need(control["status"] == "PASS_ALLOCATION_CLASSIFICATION_AND_RAW_TRANSPORT_SOURCE_ONLY"
               and control["classification_cases"] == 31 and control["positive_cases"] == 3
               and control["rejection_cases"] == 28 and control["actual_CPython"] is True
               and control["actual_native"] is False and control["actual_HIA"] is False
               and control["complete_inputs"] == control["complete_inputs_after"],
               "complete preceding actual31 SOURCE controls")
        control_inputs = control["complete_inputs"]
        C.need(control_inputs[str((HERE / "allocation-input.json").resolve(strict=True))]["identity"] == C.identity(raw)
               and control_inputs[str(C.relative(ROOT,I["program"]["path"]).resolve(strict=True))]["identity"]
                   == {k:I["program"][k] for k in ("bytes","sha256")},
               "preceding SOURCE controls used this exact input and actual driver")
        report["complete_SOURCE_controls"] = dict(identity=whole(control_raw), value=control)
        driver = C.relative(ROOT,I["program"]["path"])
        argv = [sys.executable,"-I","-S","-B",str(driver),"--input-sha256",a.input_sha256,
                "--build",str(a.build.resolve(strict=True)),"--side",a.side,"--output",str(application)]
        if a.private_probe_build is not None:
            private_spec = I["private_output_capacity"]
            private_admitter = module(private_spec["programs"]["admission"],
                                      "allocation_outer_explicit_private_probe_admission")
            original_build = a.build.resolve(strict=True)
            gate.validate_build_directory(original_build,whole(bind(I["main_fixture"])),report)
            original_built_raw = inputs.bind(original_build / "result.json")
            unused_path, unused_probe, private_fact = private_admitter.admit(
                C,ROOT,private_spec,a.private_probe_build,original_build,original_built_raw,inputs)
            report["private_output_capacity"] = private_fact
            argv += ["--private-probe-build",str(a.private_probe_build.resolve(strict=True))]
        receipt = supervisor.execute(argv,process_dir,600,cwd=ROOT)
        terminal = gate.bind_terminal(process_dir,receipt,argv,report)
        gate.require_success(terminal["complete_original_receipt"],argv,600)
        stdout, unused = C.regular(process_dir/"runner.stdout")
        stderr, unused = C.regular(process_dir/"runner.stderr")
        C.need(stderr == b"", "original strict clean complete child stderr")
        child_raw, child_fact = C.regular(application/"report.json")
        child = C.decode(child_raw)
        if a.private_probe_build is not None:
            C.need(child.get("private_output_capacity") == report["private_output_capacity"]
                   and child["actual_private_probe"] == report["private_output_capacity"]["private_probe"],
                   "same complete explicitly admitted private probe in parent and actual child")
        report["complete_child_report"] = dict(fact=child_fact,value=child)
        report["complete_raw_transport"] = transport_readback(stdout,application,child)
        report["independent_raw_triple_readback"] = admit_child(child,application,wire,whole(raw),a.side)
        report.update(status="PASS_SUPERVISED_ACTUAL_NESTED_ALLOCATION3_WHOLE_OWNER",
                      actual_native=True, complete_inputs_after=inputs.recheck())
    except BaseException as error:
        primary = error
        report["error"] = traceback.format_exc()
    finally:
        if gate is not None and (process_dir/"runner.json").is_file():
            try:
                gate.bind_terminal(process_dir,receipt,argv,report)
            except BaseException:
                report["retention_errors"].append(traceback.format_exc())
        report["complete_inputs"] = inputs.rows
        if report["retention_errors"]:
            report["status"] = "FAIL_SUPERVISED_ALLOCATION_CONTROL"
            if primary is None:
                primary = ValueError("complete terminal retention failed")
        C.write(output/"report.json",report)
        raw_report, unused = C.regular(output/"report.json")
        print(json.dumps(dict(status=report["status"],side=a.side,complete_report=whole(raw_report),
                              actual_native=report["actual_native"],actual_Torch=False),sort_keys=True),flush=True)
    if primary is not None:
        raise primary


if __name__ == "__main__":
    main()
