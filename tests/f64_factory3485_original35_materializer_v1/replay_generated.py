"""Replay the actual generated route entry in its own ordinary Python process."""
import argparse
import json
from pathlib import Path
import sys
import types


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--repository", type=Path, required=True)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--canonical", type=Path, required=True)
    p.add_argument("--phase-one", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    path = Path(__file__).resolve().with_name("controls.py")
    raw = path.read_bytes(); controls = types.ModuleType("_materializer_replay_utilities")
    controls.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), controls.__dict__)
    need, sha, load, snapshot = controls.need, controls.sha, controls.load, controls.snapshot
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated actual source replay")
    first = json.loads(a.phase_one.read_bytes())
    need(first["status"] == "PASS_MATERIALIZER_SOURCE_PHASE_ONE_ONLY"
         and first["actual_twelve_domain_source_entry_executions"] == 1
         and first["rejected_controls"] == 22 and first["generated_entry_replay_pending"] is True
         and first["actual_cold_profile_admitted"] is False,
         "the entire clean first source phase, without cold/native credit")
    package = a.repository / "tools/current_runtime/f64_factory3485_original35_materializer_v1"
    bridge = load(package / "dispatch_bridge.py", "_materializer_replay_bridge")
    paths = [Path(s) for s in first["all_inputs_after"]]
    need({str(q): snapshot(q) for q in paths} == first["all_inputs_after"],
         "all original phase-one full inputs still physically unchanged")
    generated_path = a.repository / "tools/current_runtime/successor_admission/command_routes.py"
    need(dict(bytes=generated_path.stat().st_size, sha256=sha(generated_path.read_bytes()))
         == first["derived_commands"], "the complete actual generated source bytes")
    before = {str(q): snapshot(q) for q in [*paths, Path(__file__).resolve(), generated_path, a.phase_one]}
    source, canonical = a.source.read_bytes(), a.canonical.read_bytes()
    original = load(package / "basis/command_routes.py", "_materializer_replay_original_parser")
    actual = original.functions(source)
    generated = load(generated_path, "_source_controls_actual_generated_route")
    route = generated.prove_routes(source, canonical, "asstrided16")
    need(route["actual_command_sha256"] == sha(actual["command"])
         and route["actual_root_to_retained_hook"]["retained"]["sha256"] == sha(actual["softmin_protocol_previous_command"])
         and route["historical_body_substituted_for_actual_body"] is False
         and route["family_trace_required"] is True and route["full_original35_qualified"] is False,
         "the actual generated entry consumes all source proofs, without transferring qualification")
    need(not a.output.exists(), "new actual replay results")
    a.output.mkdir(parents=True)
    route_file = controls.write_gzip(a.output / "generated-route-full-source-result.json.gz", route)
    try:
        generated.prove_routes(source, canonical, "partial7")
    except ValueError as exc:
        refusal = dict(label="unregistered original group", exception=type(exc).__name__, message=str(exc))
    else:
        raise ValueError("unregistered original group accepted")
    after = {str(q): snapshot(Path(q)) for q in before}
    need(before == after, "all actual generated caller and original source bytes unchanged")
    result = dict(schema="heptatorch.final3485.generated-route-replay.v1",
        status="PASS_ACTUAL_GENERATED_ROUTE_SOURCE_ONLY", actual_domain_runs=1, complete_domains=12,
        hook=route["actual_root_to_retained_hook"], complete_generated_source_result=route_file,
        refusals=[refusal], all_inputs_before=before, all_inputs_after=after,
        phase_one_sha256=sha(a.phase_one.read_bytes()), native_executed=False, Torch_executed=False,
        actual_cold_profile_admitted=False, original33_source_gates_passed=False, full_original35_qualified=False)
    (a.output / "report.json").write_bytes(controls.encoded(result))
    need((a.output / "report.json").read_bytes() == controls.encoded(result), "whole actual replay report bytes")
    print(json.dumps(dict(status=result["status"], actual_domain_runs=1, rejected_controls=1), sort_keys=True))


if __name__ == "__main__":
    main()
