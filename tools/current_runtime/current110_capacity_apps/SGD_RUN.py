#!/usr/bin/env python3
"""Run the fixed named-SGD reference or exact-image native population."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
FROZEN_SHA256 = "e6e19ad9e7aba9761ef589e71d105fd62c91dd4a801e0fd6b0cd94d6733ccc49"


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def write(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def need(condition, message):
    if not condition:
        raise AssertionError(message)



def ci_build(args,candidate,index,binary,build,frozen):
    import types
    need(args.ci_bridge is not None and args.ci_request is not None and args.ci_request_sha256 is not None,
         "complete current CI custody declaration")
    path=args.ci_bridge.resolve();raw=path.read_bytes()
    need(pin(raw)=={"bytes":7627,"sha256":"cd7a5df6584bc190723f7bb2e359390148d40a7b860855f8e6c8c719a8d6b4d0"},"whole fixed current CI custody bridge")
    m=types.ModuleType("_named_sgd_actual_ci_custody");m.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m.bind_native(args.ci_request,args.ci_request_sha256,candidate,index,args.source_index_sha256,
                         binary,args.expected_sha256,build,frozen)

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--mode", choices=("oracle", "native"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--torch-site", type=Path)
    for name in ("candidate", "source-index", "binary", "build-report"):
        parser.add_argument("--" + name, type=Path)
    parser.add_argument("--source-index-sha256")
    parser.add_argument("--expected-sha256")
    parser.add_argument("--role", choices=("client14", "canonical-client14"))
    parser.add_argument("--ci-bridge", type=Path)
    parser.add_argument("--ci-request", type=Path)
    parser.add_argument("--ci-request-sha256")
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "use unoptimized Python -I -S -B")
    sys.path.insert(0, str(HERE))
    import cases
    import oracle
    output = args.output.resolve()
    need(not output.exists(), "fresh output required")
    output.mkdir(parents=True)
    plan = cases.plan()
    need(len(plan) == 56 and len({case["name"] for case in plan}) == 56, "complete fixed 56-case population")
    write(output / "PLAN.json", plan)
    own_inputs = {str(path): pin(path.read_bytes()) for path in
                  (Path(__file__), HERE / "cases.py", HERE / "oracle.py")}
    for path in own_inputs:
        (output / ("CONTROLLER-" + Path(path).name)).write_bytes(Path(path).read_bytes())
    rows, provenance, custody, bound = [], None, None, dict(own_inputs)
    started = time.monotonic()
    if args.mode == "oracle":
        need(args.torch_site is not None, "explicit existing reference backend required")
        lib, SGD, provenance = oracle.load(args.torch_site)
        for case in plan:
            row = {"case": case, "status": "FAIL"}
            try:
                row["observation"] = cases.exercise(lib, SGD, lib.tensor, case)
                row["status"] = "PASS"
            except BaseException:
                row["error"] = traceback.format_exc()
            rows.append(row)
            write(output / (case["name"] + ".json"), row)
        bound.update({str(oracle.UPSTREAM / name): identity for name, identity in oracle.PINS.items()})
    else:
        need(all(getattr(args, name) is not None for name in
                 ("candidate", "source_index", "binary", "build_report", "source_index_sha256", "expected_sha256", "role")),
             "complete source, client, build and image identities required")
        frozen_raw = (HERE / "FROZEN_INPUTS.json").read_bytes()
        need(pin(frozen_raw)["sha256"] == FROZEN_SHA256, "fixed reference inputs changed")
        frozen = json.loads(frozen_raw)
        for name, expected in frozen["files"].items():
            path = REPO / name
            need(pin(path.read_bytes()) == expected, "fixed reference input changed: " + name)
            bound[str(path)] = expected
        expected = json.loads((HERE / "EXPECTED.json").read_bytes())
        need(expected["plan"] == plan and expected["total"] == 56 and expected["status"] == "PASS",
             "complete reference expectations")
        provenance = expected["reference_provenance"]
        sys.path.insert(0, str(REPO / "tests/integrated_compat_r53_v1"))
        import common as C
        import verify as V
        original, _ = C.frozen_inputs()
        candidate, index, binary, build = (path.resolve() for path in
            (args.candidate, args.source_index, args.binary, args.build_report))
        custody = ci_build(args, candidate, index, binary, build, original)
        bound.update(custody["bound_inputs"])
        bound.update(custody["build_artifacts"])
        bound[str(HERE / "FROZEN_INPUTS.json")] = pin(frozen_raw)
        write(output / "CUSTODY.json", custody)
        (output / "SOURCE_INDEX.original.json").write_bytes(index.read_bytes())
        (output / "FROZEN_INPUTS.original.json").write_bytes(frozen_raw)
        client = candidate / args.role
        sys.path.insert(0, str(client))
        import heptatorch as lib
        need(Path(lib.__file__).resolve() == client / "heptatorch/__init__.py", "selected complete client import")
        page = C.page_module(original)
        observations = {row["case"]["name"]: row["observation"] for row in expected["cases"]}
        need(set(observations) == {case["name"] for case in plan}, "all fixed reference observations")
        for case in plan:
            row = {"case": case, "status": "FAIL"}
            trace = output / case["name"]
            try:
                with lib.TensorSession(binary, expected_sha256=args.expected_sha256,
                                       trace_directory=trace, timeout=120) as session:
                    try:
                        row["observation"] = cases.exercise(lib, lib.optim.SGD, session.tensor, case)
                        row["matches_reference"] = row["observation"] == observations[case["name"]]
                    except BaseException:
                        row["error"] = traceback.format_exc()
                    row["native_obligations_valid"] = session.audit()
                    if row.get("matches_reference") and row["native_obligations_valid"]:
                        row["status"] = "PASS"
                row["transport"] = C.trace_record(page, trace, custody["native"])
            except BaseException:
                row["status"] = "FAIL"
                row["process_or_trace_error"] = traceback.format_exc()
            finally:
                lib.set_grad_enabled(True)
            rows.append(row)
            write(output / (case["name"] + ".json"), row)
            print(json.dumps({"case": case["name"], "status": row["status"]}), flush=True)
        C.source_tree(candidate, custody["files"])
    changed = []
    for name, identity in bound.items():
        try:
            if pin(Path(name).read_bytes()) != identity:
                changed.append({"path": name, "reason": "bytes changed"})
        except Exception as error:
            changed.append({"path": name, "reason": repr(error)})
    passed = sum(row["status"] == "PASS" for row in rows)
    transports = [row["transport"] for row in rows if "transport" in row]
    success = not changed and len(rows) == 56 and passed == 56
    if args.mode == "native":
        success = success and len(transports) == 56
    report = {
        "schema": "heptatorch.sgd-named-parameters.r54.v1", "mode": args.mode,
        "status": "PASS" if success else "FAIL", "role": args.role,
        "passed": passed, "total": 56, "plan": plan, "cases": rows,
        "reference_provenance": provenance, "elapsed_seconds": time.monotonic() - started,
        "all_inputs_unchanged": not changed, "changed_inputs": changed, "bound_inputs": bound,
        "runner": pin(Path(__file__).read_bytes()), "native_execution_performed": args.mode == "native",
        "native_processes": len(transports),
        "native_frame_pairs": sum(row["completed_frames"] for row in transports),
        "full_optimizer_contract_qualified": False, "full_pytorch_rewrite_complete": False,
    }
    if custody is not None:
        report.update(native=custody["native"], source_index=custody["source_index"],
                      build_report=custody["build_report"], limits=custody["limits"],
                      fresh_cold_build_performed_by_this_runner=False,
                      all_complete_source_and_cold_build_inputs_verified=True,
                      complete_ci65_machine64_recomputed=True,
                      historical_H_job_completion_claimed=False,
                      full_SOURCE_admission=None, original32_qualification=None)
    write(output / "REPORT.json", report)
    print(json.dumps({key: report[key] for key in
                      ("mode", "status", "passed", "total", "native_processes", "native_frame_pairs")}), flush=True)
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
