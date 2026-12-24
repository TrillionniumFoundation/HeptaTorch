"""Supervise the actual HIA closure cases and read every stopped output in full."""
import argparse
import importlib.util
import json
import lzma
from pathlib import Path
import sys
import traceback

P = Path(__file__).absolute().parent
spec = importlib.util.spec_from_file_location("sgd_closure_controller_support", P / "case_support.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
need = C.need


def module_from(inputs, pin, name):
    raw = inputs.read(pin)
    path = inputs.root / pin["path"]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    need(C.whole(path, pin)[0] == raw, "whole loaded fixed module unchanged")
    return module


def saved_json(path):
    raw, fact = C.whole(path)
    return json.loads(raw), fact


def stopped_owner(owner, case, directory):
    root = directory / "native" / "owners"
    rows, index_fact = saved_json(root / "index.json")
    summary, summary_fact = saved_json(root / "SUMMARY.json")
    need(summary == case["final_owner"] and summary["only_descriptor_pages_remain"] is True
         and summary["all_eight_tables_checked"] is True
         and summary["full_owner_reads"] == len(rows)
         and {k: index_fact["identity"][k] for k in ("bytes", "sha256")} == summary["index"],
         "complete saved original Owner index and summary")
    facts = []
    last = None
    for row in rows:
        need(type(row["length"]) is int and 0 < row["length"] <= 64 * (1 << 20),
             "original complete Owner extent bound")
        compressed, fact = C.whole(root / row["raw"])
        decoder = lzma.LZMADecompressor()
        raw = decoder.decompress(compressed, max_length=row["length"] + 1)
        need(decoder.eof and not decoder.unused_data and len(raw) == row["length"]
             and C.identity(raw)["sha256"] == row["sha256"], "whole exact original Owner memory")
        memory = owner.Memory(raw)
        tables = {str(kind): {str(token): list(values) for token, values in owner.live_rows(memory, kind).items()}
                  for kind in range(1, 9)}
        nodes = {}
        for index in range(1, memory.q(8)):
            values = owner.indexed_node(memory, index)
            need(values[38] in (0, 1), "whole original descriptor live flag")
            if values[38]:
                nodes[str(index)] = list(values)
        census, census_fact = saved_json(root / row["census"]["path"])
        need({k: census_fact["identity"][k] for k in ("bytes", "sha256")}
             == {k: row["census"][k] for k in ("bytes", "sha256")}, "whole saved census identity")
        expected = dict(frame=row["frame"], label=row["label"], slots=memory.slots,
                        next_node=memory.q(8), live_counts=memory.live_counts(),
                        all_eight_live_tables=tables, all_live_descriptors84=nodes)
        need(census == expected, "every original Owner table and 84-word descriptor redecoded")
        facts.append(dict(record=row, compressed=fact, census=census_fact,
                          complete_decoded_identity=C.identity(raw)))
        last = raw
    need(last is not None, "complete Owner capture population")
    identity = case["root_descriptor"]
    owner.descriptor_only_contract(last, identity["index"], identity["storage"], identity["version"])
    return dict(index=index_fact, summary=summary_fact, complete_captures=facts,
                exact_original_descriptor_only_contract_reexecuted=True)


def stopped_worker(inputs, worker, owner, directory, phase):
    report, fact = saved_json(directory / "native-report.json")
    plan = json.loads(inputs.read(inputs.value["programs"]["native_cases"]))
    cases = [x for x in plan["cases"] if x["phase"] == phase]
    need(report["schema"] == "heptatorch.sgd-closure-grad-mode.actual-native-cases.v1"
         and report["status"] == "PASS_ACTUAL_HIA_CLOSURE_CASES" and report["phase"] == phase,
         "complete actual native worker success")
    need(report["expected_case_names"] == [x["name"] for x in cases]
         and [x["name"] for x in report["cases"]] == [x["name"] for x in cases]
         and report["actual_native_processes"] == len(cases), "complete exact native case population")
    all_cases = []
    for index, (specification, case) in enumerate(zip(cases, report["cases"])):
        root = directory / ("%02d-" % index + specification["name"])
        saved, current = saved_json(root / "case-report.json")
        need(saved == case and case["status"] == "PASS" and case["cleanup_errors"] == [],
             "entire saved successful case equals complete worker report")
        trace = worker.complete_trace(root / "native" / "trace", case["native_pid"])
        need(trace == case["complete_native_transport"], "whole original stopped native trace reverified")
        owners = stopped_owner(owner, case, root)
        all_cases.append(dict(case_report=current, native_transport=trace, original_owner=owners))
    complete_files = {}
    for path in sorted(directory.rglob("*")):
        need(not path.is_symlink(), "no unbound symbolic output path")
        if path.is_file():
            _, item = C.whole(path)
            complete_files[path.relative_to(directory).as_posix()] = item
        else:
            need(path.is_dir(), "ordinary output directory")
    return dict(original_report=dict(fact=fact, value=report), cases=all_cases,
                complete_file_inventory=complete_files)


def command(inputs, phase, client, native, output):
    return [sys.executable, "-I", "-S", "-B",
            str(inputs.root / inputs.value["programs"]["native_worker"]["path"]),
            "--repository", str(inputs.root), "--input", inputs.input_fact["path"],
            "--input-sha256", inputs.input_fact["identity"]["sha256"],
            "--native", str(native), "--client14", str(client), "--phase", phase,
            "--output", str(output)]


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--repository", required=True, type=Path)
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--input-sha256", required=True)
    ap.add_argument("--native", required=True, type=Path)
    ap.add_argument("--client14", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    a = ap.parse_args()
    inputs = C.Inputs(a.repository, a.input, a.input_sha256)
    output = inputs.fresh(a.output)
    result = dict(schema="heptatorch.sgd-closure-grad-mode.complete-native-qualification.v1",
                  status="RUNNING", default_runtime_promoted=False, full_PyTorch_complete=False,
                  fresh_HIA_compilation=False, original_supervisor_unchanged=True,
                  phases=[], actual_Torch_reference_executed=False)
    try:
        native = C.direct(a.native)
        _, native_fact = C.whole(native, inputs.value["native"]["image"])
        source = module_from(inputs, inputs.value["programs"]["source_controls"], "sgd_closure_source_execution")
        source_output = output / "source-controls"
        source_output.mkdir()
        source_report = source.run(inputs, source_output)
        need(source_report["completed_source_controls"] == 34 and len(source_report["original_defects"]) == 2,
             "actual same-process complete SOURCE controls before native")
        result["complete_source_report"] = source_report
        result["client_derivation"] = C.native_client14(inputs, a.client14, output / "client14")
        supervisor = module_from(inputs, inputs.value["programs"]["supervisor"], "sgd_closure_original_supervisor")
        worker = module_from(inputs, inputs.value["programs"]["native_worker"], "sgd_closure_original_worker")
        owner = module_from(inputs, inputs.value["programs"]["owner_observer"], "sgd_closure_original_owner")
        for phase in ("before", "after"):
            client = C.direct(a.client14) if phase == "before" else output / "client14"
            process = output / (phase + "-process")
            process.mkdir()
            destination = output / phase
            argv = command(inputs, phase, client, native, destination)
            receipt = supervisor.execute(argv, process, 600, cwd=inputs.root, mirror_stderr=False)
            saved, receipt_fact = saved_json(process / "runner.json")
            need(saved == receipt and receipt["argv"] == argv and receipt["timeout_seconds"] == 600
                 and receipt["started"] is True and receipt["exit_code"] == 0
                 and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                 and not receipt.get("timed_out", False) and receipt["forced_cleanup"] is False
                 and receipt["cleanup_errors"] == [] and receipt["running_descendants_after_cleanup"] == []
                 and "execution_error" not in receipt, "actual original supervisor full successful stop")
            streams = {}
            raw_streams = {}
            for name in ("stdout", "stderr"):
                raw, fact = C.whole(process / ("runner." + name))
                need(fact["identity"]["bytes"] == receipt[name + "_bytes"]
                     and fact["identity"]["sha256"] == receipt[name + "_sha256"], "whole supervisor stream")
                streams[name], raw_streams[name] = fact, raw
            need(raw_streams["stderr"] == b"", "complete successful native worker stderr")
            readback = stopped_worker(inputs, worker, owner, destination, phase)
            report = readback["original_report"]["value"]
            expected = dict(status=report["status"], phase=phase, completed_cases=len(report["cases"]),
                            expected_cases=len(report["cases"]), actual_native_processes=report["actual_native_processes"])
            need(raw_streams["stdout"] == (json.dumps(expected, sort_keys=True) + "\n").encode(),
                 "entire native worker stdout is its exact complete summary")
            result["phases"].append(dict(phase=phase, process=dict(fact=receipt_fact, value=receipt),
                                         streams=streams, complete_stopped_readback=readback))
        need(C.whole(native, inputs.value["native"]["image"])[1] == native_fact, "whole native image unchanged")
        inputs.verify_unchanged()
        result.update(status="PASS_ACTUAL_HIA_SGD_CLOSURE_SCOPE",
                      original_native_defect_cases=2, candidate_native_functional_cases=26,
                      actual_native_processes=28, complete_native_image=native_fact,
                      complete_input_facts=inputs.watch, complete_native_traces_and_Owners_retained=True)
    except BaseException as error:
        result.update(status="FAIL_ACTUAL_HIA_SGD_CLOSURE_SCOPE",
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    C.put_json(output / "qualification.json", result)
    print(json.dumps(dict(status=result["status"], completed_phases=len(result["phases"]),
                          original_native_defect_cases=result.get("original_native_defect_cases"),
                          candidate_native_functional_cases=result.get("candidate_native_functional_cases")),
                     sort_keys=True), flush=True)
    return 0 if result["status"] == "PASS_ACTUAL_HIA_SGD_CLOSURE_SCOPE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
