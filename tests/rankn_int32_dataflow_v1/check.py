#!/usr/bin/env python3
"""Bounded source preflight and complete focused factory/mutation final gate."""
import argparse
import ast
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("int32_factory_source_checker", HERE/"sources.py")
s = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s)


def source_check():
    s.need({p.name for p in HERE.glob("*.py")} == s.PYTHON_FILES, "all seven focused Python producers")
    for name in sorted(s.PYTHON_FILES):
        raw = (HERE/name).read_bytes()
        compile(ast.parse(raw, filename=str(HERE/name)), str(HERE/name), "exec", dont_inherit=True, optimize=0)
    bodies, proof = s.proof()
    q, again = s.predicates()
    s.need(proof == again, "complete active original predicate derivation")
    native = s.module(HERE/"native.py", "int32_factory_preflight_native_no_execution")
    Current = native.observed_test(q)
    for name in ("call", "one", "create_command", "alias_command", "check_tensor", "release", "finish", "failure"):
        s.need(name not in Current.__dict__ and getattr(Current, name) is getattr(q.Test, name),
               "actual complete original class method retained: "+name)
    planned = native.plan([dict(input=row) for row in q.inputs.cases()])
    s.need(len(planned) == 2226
           and [kind for kind, _, _ in planned].count("factory") == 1940
           and [kind for kind, _, _ in planned].count("mutation") == 284
           and [index for kind, index, _ in planned if kind == "refusal"] == [0, 7],
           "complete fixed live/replay traversal population")
    ledger = json.loads((HERE/"source-edits.json").read_bytes())
    rejected = []
    for name, row in ledger["files"].items():
        original = (s.ROOT/row["original_path"]).read_bytes()
        wrong = bodies[name] + b"# altered complete source\n"
        try:
            s.need(s.identity(wrong) == row["derived"], "whole derived source pin")
        except AssertionError:
            rejected.append(name+"/whole-file")
        else:
            raise AssertionError("changed complete source accepted")
        if row["edits"]:
            first = row["edits"][0]
            counterexamples = (
                [[first[0], first[1], first[2]+1], *row["edits"][1:]],
                [["nonexistent-complete-source-needle", first[1], first[2]], *row["edits"][1:]],
                [[first[0], first[0], first[2]], *row["edits"][1:]],
            )
            for index, edits in enumerate(counterexamples):
                try:
                    s.changed(original, edits)
                except AssertionError:
                    rejected.append(name+"/literal-"+str(index))
                else:
                    raise AssertionError("invalid original-source transformation accepted")
    s.need(len(rejected) == 17, "every explicit whole-source and transformation counterexample")
    return dict(status="PASS_INT32_DATAFLOW_COMPLETE_SOURCE_PREFLIGHT",
        python_files=7, source_counterexamples_rejected=rejected,
        complete_source_proof=proof, factory_cases=1940, original_six_dtype_cases=1656,
        Int32_cases=284, mutation_cases=284, successful_fill_calls=852, native_sessions_planned=2226,
        original_obsolete_build_and_main_executed=False, native_executed=False, Torch_executed=False,
        numerical_qualification_transferred=False)


def final(args):
    current_sources = source_check()
    native = s.module(HERE/"native.py", "int32_factory_final_current_binding")
    binary, build = native.bind_build(args.build)
    rows, reference = s.reference(args.reference)
    nraw, rraw = (args.native/"report.json").read_bytes(), (args.replay/"report.json").read_bytes()
    nreport, rreport = json.loads(nraw), json.loads(rraw)
    inputs_raw, results_raw = (args.native/"inputs.json").read_bytes(), (args.native/"results.jsonl").read_bytes()
    inputs = json.loads(inputs_raw)
    records = [json.loads(line) for line in results_raw.splitlines()]
    counts = native.census(records, nreport["runs"])
    s.need(nreport["status"] == "PASS_ALL_FACTORY1940_AND_INT32_MUTATION284_NATIVE"
           and rreport["status"] == "PASS_ALL_FACTORY1940_AND_INT32_MUTATION284_RETAINED_RECORDS"
           and nreport["native_executed"] is True
           and nreport["fill_success_required"] is True
           and rreport["native_executed_in_replay"] is False and rreport["Torch_executed_in_replay"] is False
           and rreport["all_original_predicate_bodies_reexecuted"] is True
           and rreport["all_original_requests_responses_owner_bytes_and_order_consumed"] is True
           and rreport["whole_successful_mutation_deltas_and_error_rollback_recomputed"] is True,
           "complete actual native and independent retained predicate replay gates")
    s.need(nreport["native"] == rreport["native"] == build["native"]
           and nreport["source_sha256"] == rreport["source_sha256"] == build["source_sha256"]
           and nreport["functions"] == rreport["functions"] == build["functions"]
           and rreport["native_report"] == s.identity(nraw)
           and nreport["inputs"] == s.identity(inputs_raw)
           and nreport["results"] == s.identity(results_raw),
           "one complete cold-compiled current source and one actual executed image")
    s.need(inputs["build"] == build and inputs["reference"] == reference
           and inputs["source_proof"] == current_sources["complete_source_proof"]
           and [row["session"] for row in records] ==
               [f"{kind}-{index:04d}" for kind, index, _ in native.plan(rows)],
           "all original and added case/receipt identities")
    s.need(all(nreport[key] == rreport[key] == value for key, value in counts.items()),
           "all native and independently replayed complete counters")
    s.retain(args.native, inputs["sources"])
    for receipt in nreport["runs"]:
        path = args.native/receipt["name"]
        for name, filename in (("observations", "observations.json"), ("owner_order", "owner-order.json"),
                               ("transport", "transport/transport.json")):
            s.need(s.identity((path/filename).read_bytes()) == receipt[name], "every complete per-child receipt")
    return dict(schema="heptatorch.int32-dataflow.qualification.v1",
        status="PASS_INT32_FACTORY1940_MUTATION284_CURRENT_IMAGE", **counts,
        native=build["native"], source_sha256=build["source_sha256"], functions=build["functions"],
        original_six_dtype_factory_cases_preserved=1656, actual_reference=reference,
        native_report=s.identity(nraw), replay_report=s.identity(rraw),
        complete_original_source_inverses=True, complete_two_cold_builds=build["complete_two_cold_builds"],
        actual_successful_Int32_fill_required=True, detached_alias_and_fresh_contiguous_copy_qualified=True,
        complete_owner_bytes_and_shared_versions_replayed=True,
        native_op185_preserve_format_clone_qualified=False,
        general_Int32_arithmetic_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "use Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("sources")
    p = sub.add_parser("final")
    for name in ("build", "reference", "native", "replay", "output"):
        p.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    if args.mode == "sources":
        report = source_check()
    else:
        for name in ("build", "reference", "native", "replay", "output"):
            setattr(args, name, getattr(args, name).resolve())
        args.output.mkdir(parents=True, exist_ok=False)
        report = final(args)
        (args.output/"report.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
