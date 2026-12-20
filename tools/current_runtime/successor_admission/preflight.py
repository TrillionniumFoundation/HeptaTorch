#!/usr/bin/env python3
"""Exercise the prepared successor's original35/F64 source admission gates."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types


def load(path, role, bind=None):
    raw = path.read_bytes() if bind is None else bind(path)
    result = types.ModuleType(role)
    result.__file__ = str(path)
    sys.modules[role] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def require_source_success(value):
    """Reject an explicit unsuccessful result before recording stage admission."""
    if value is False:
        raise ValueError("source admission callback returned False")
    if isinstance(value, dict) and "status" in value:
        status = value["status"]
        if not isinstance(status, str) or not (status == "PASS" or status.startswith("PASS_")):
            raise ValueError("source admission callback did not report PASS: " + repr(status))
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    common = load(Path(__file__).resolve().parent / "profile.py", "successor_preflight_physical")
    repository = args.prepared.resolve(strict=True) / "candidate"
    sys.path.insert(0, str(repository / "tests"))
    inputs = common.Inputs()
    here = repository / "tools/current_runtime/successor_admission"
    rt = load(here / "runtime.py", "successor_preflight_runtime", inputs.bind)
    profile = rt.profile(inputs.bind)
    directory = Path(profile["build_directory"])
    rows = []
    state = {}

    def stage(name, operation):
        try:
            value = require_source_success(operation())
            state[name] = value
            rows.append(dict(stage=name, status="PASS_SOURCE_ADMISSION_ONLY"))
        except Exception as error:
            rows.append(dict(stage=name, status="BLOCKED", error_type=type(error).__name__,
                             reason=str(error), traceback=traceback.format_exc()))
        print(json.dumps(rows[-1], sort_keys=True), flush=True)

    stage("complete_actual_build_and_source", lambda: rt.bind_actual_build(directory, inputs))
    stage("asstrided16_original_command_domain", lambda: rt.original_command_route(inputs.bind, "asstrided16"))
    stage("resource7_original_command_domain", lambda: rt.resource_original_domain(inputs.bind))

    def fe():
        old = load(here / "fe_routes.py", "successor_preflight_FE", inputs.bind)
        contract = json.loads(inputs.bind(repository / "tools/current_runtime/half_addsub_fe_owner_contract.json", old.OWNER_CONTRACT))
        tombstone = json.loads(inputs.bind(repository / "tools/current_runtime/half_addsub_fe_tombstone_contract.json", old.TOMBSTONE_CONTRACT))
        names = [*contract["function_identities"], *tombstone["functions"], "half_mul_cast",
                 *[name for selected in contract["pure_subtrees_without_descriptor_constructors"].values() for name in selected]]
        return rt.actual_fe_owner_paths(names, inputs.bind)

    stage("all99_original_FE_owner_bodies", fe)

    def constructor():
        sys.path.insert(0, str(repository / "tests/current_runtime_original35"))
        observer = load(repository / "tests/current_runtime_original35/observer.py", "successor_preflight_original35_observer", inputs.bind)
        implementation = load(here / "constructor.py", "successor_preflight_constructor", inputs.bind)
        built, canonical, inverse = rt.bind_actual_build(directory, inputs)
        bodies = load(here / "transition.py", "successor_preflight_body_reader", inputs.bind).bodies(
            inputs.bind(directory / "runtime.hepta", profile["source_sha256"]), profile["functions"])
        config = json.loads(inputs.bind(repository / "tests/tensor_to_frozen35_accounting/profile.json"))
        return implementation.checked_transition(built, bodies, config["function_pins"], observer.CONSTRUCTORS,
            repository, directory, inputs, observer.checked_transition)

    stage("all27_original_constructor_body_domain", constructor)

    def f64_view():
        observer = load(repository / "tests/f64_view/run.py", "successor_preflight_F64_view", inputs.bind)
        result = observer.profile(repository, directory, profile["build_sha256"], inputs)
        common.need(observer.COUNTS["cases"] == 1124 and observer.COUNTS["native_sessions"] == 1175,
                    "complete original F64 observer denominator")
        return result

    stage("full1124_F64_view_source_admission", f64_view)
    stage("all_original_bound_inputs_unchanged", inputs.recheck)
    blocked = [row for row in rows if row["status"] == "BLOCKED"]

    def serializable(value):
        if isinstance(value, bytes):
            return dict(bytes=len(value), sha256=hashlib.sha256(value).hexdigest())
        if isinstance(value, dict):
            return {str(key):serializable(item) for key,item in value.items()}
        if isinstance(value, (list, tuple)):
            return [serializable(item) for item in value]
        return value

    report = dict(schema="heptatorch.successor.original35-source-preflight.v1",
        status="BLOCKED_SOURCE_PREFLIGHT" if blocked else "PASS_SOURCE_PREFLIGHT_ONLY",
        source_sha256=profile["source_sha256"], native_sha256=profile["native_sha256"],
        functions=profile["functions"], units=profile["units"], rows=rows, blocked_stages=len(blocked),
        original_groups=35, original_cases=16365, additional_f64_cases=1124, additional_f64_sessions=1175,
        source_results=serializable(state), inputs=inputs.records, native_execution_performed=False,
        Torch_executed=False, numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps(dict(status=report["status"], blocked_stages=len(blocked)), sort_keys=True), flush=True)
    return 1 if blocked else 0


if __name__ == "__main__":
    raise SystemExit(main())
