"""Actual complete pow SOURCE readback; original identity and insertion regressions."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

PREFIX = "continuation/i64_tensor_power_v1/source-identity-v1/"
PROFILE = "operator-inputs-gc-i64-tensor-power-v1"
PROGRAM = json.loads(r'''{"path":"continuation/i64_tensor_power_v1/source-identity-v1/build.py","blob_sha":"7b54f20e76698a9a0092af3519b3652462708050","bytes":70224,"sha256":"c41a903c9c6a94ce6f43aee73b09e1df56f3656b824a9d1233e124d8af9bb78e"}''')
INPUT = json.loads(r'''{"path":"continuation/i64_tensor_power_v1/source-identity-v1/input.json","blob_sha":"fc1a5417ad4107f08dd70e3e1ba98a19b2c77756","bytes":125434,"sha256":"cf81ef179a88cef6640fff2c2046cabfb8fea390d4312560b30e047b061a365f"}''')
ORIGINAL_PROGRAM = json.loads(r'''{"path":"continuation/i64_tensor_power_v1/profile-v1/build.py","blob_sha":"05bc6cb5cf459c3a428eccc2ed9eb6301f43da7b","bytes":69885,"sha256":"90ccdc871305e79f796cf7726dfa8a24428541b40f8e73f95e18d9432a635086"}''')
ORIGINAL_INPUT = json.loads(r'''{"path":"continuation/i64_tensor_power_v1/profile-v1/input.json","blob_sha":"53b7698a1414949b4fc174f88cb4edf866731ee8","bytes":125418,"sha256":"70a710e49b9ccb8e9fc7cc06cd875c28c899e3a04df68047519e057f2cbda546"}''')


def load_program(raw, path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def run(repository, input_path, input_sha256, source_root, recovery_root, output):
    repository = Path(repository).resolve(strict=True)
    program_path = repository / PROGRAM["path"]
    raw = program_path.read_bytes()
    actual = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())
    if actual != {key: PROGRAM[key] for key in actual}:
        raise ValueError("complete fixed revised pow producer identity")
    A = load_program(raw, program_path, "power_identity_actual_source_reader")
    custody = A.Custody()
    A.need(Path.cwd() == repository and Path(__file__).resolve(strict=True) ==
           repository / PREFIX / "read_source.py", "actual fixed SOURCE reader and checkout")
    A.need(Path(input_path).resolve(strict=True) == repository / INPUT["path"]
           and input_sha256 == INPUT["sha256"], "fixed revised SOURCE input")
    custody.read(program_path, PROGRAM)
    repository, I, input_pin, bodies, C, G, D, F = A.bind_inputs(
        repository, input_path, input_sha256, custody, PROFILE)
    source_root, recovery_root = A.normalized_root(source_root), A.normalized_root(recovery_root)
    output = A.normalized_root(output)
    A.need(not output.exists() and output.parent.is_dir()
           and output not in source_root.parents and source_root not in output.parents
           and output not in recovery_root.parents and recovery_root not in output.parents,
           "fresh complete readback outside both original output trees")
    report = dict(schema="heptatorch.i64-power.source-identity-regression.v1",
        status="RUNNING", profile=PROFILE, input=input_pin, actual_CPython=True,
        actual_HIA_compilation=False, actual_native_execution=False, actual_Torch=False,
        numerical_qualification=False, historical_qualification_transferred=False)
    try:
        source = A.read_source(repository, I, input_pin, custody, source_root,
                               recovery_root, bodies, C, G, D, F)
        report["complete_source_report"] = source
        original_raw = A.read_fixed(repository, custody, ORIGINAL_PROGRAM)
        old_input_raw = A.read_fixed(repository, custody, ORIGINAL_INPUT)
        original = load_program(original_raw, repository / ORIGINAL_PROGRAM["path"],
                                "power_identity_original_source_producer")
        J = A.decode(old_input_raw)
        for key in ("parent_source71", "parent_client14", "source71", "client14",
                    "power_fixed", "source_overlays", "client_carriers", "limits",
                    "after_runtime", "after_counts", "external_calls", "budgets"):
            A.need(A.same(I[key], J[key]), "complete unchanged original contract field: " + key)
        original_source, _, _ = A.recovery_selection(repository, I, custody, recovery_root, bodies)
        parent = dict(original_source)
        for row in I["source_overlays"]:
            parent[row["name"]] = bodies[row["carrier"]["path"]]
        parent[A.RUNTIME] = A.derive_runtime(I, bodies, G, D, F)
        client = {name: bodies[pin["path"]] for name, pin in I["client_carriers"].items()}
        A.need(set(parent) == set(I["parent_source71"]) and len(parent) == 71
               and len(client) == 14, "all original whole parent source and client paths")
        parent_actual = {name: A.identity(body) for name, body in parent.items()}
        shapes, mismatches = {}, {}
        for label in ("parent_source71", "source71"):
            fixed = I[label]
            A.need(set(fixed) == set(parent) and len(fixed) == 71, "exact71 fixed source paths")
            two = sorted(name for name, pin in fixed.items() if set(pin) == {"bytes", "sha256"})
            three = sorted(name for name, pin in fixed.items()
                           if set(pin) == {"blob_sha", "bytes", "sha256"})
            A.need(len(two) == 60 and len(three) == 11 and set(two + three) == set(fixed),
                   "all60 two-field and11 three-field fixed source identities")
            shapes[label] = dict(two_field_paths=two, three_field_paths=three)
        projected_parent = {name: {key: pin[key] for key in I["parent_source71"][name]}
                            for name, pin in parent_actual.items()}
        A.need(projected_parent == I["parent_source71"]
               and {name: A.identity(body) for name, body in client.items()} == I["parent_client14"],
               "complete original parent bytes and all declared Git identities")
        mismatches["parent_source71"] = sorted(
            name for name in parent_actual if parent_actual[name] != J["parent_source71"][name])
        A.need(mismatches["parent_source71"] == shapes["parent_source71"]["two_field_paths"],
               "exact original parent mismatch is the60 additional identity keys")
        caught = None
        try:
            original.apply_power(J, bodies, parent, client)
        except ValueError as error:
            caught = dict(type=type(error).__name__, message=str(error),
                          traceback=traceback.format_exc())
        A.need(caught is not None and caught["message"] ==
               "complete frozen775ed source71 and ordered9bf client14 before power",
               "actual original apply_power rejects this exact fully verified parent")
        report["actual_original_rejection"] = caught
        insertion_controls = []
        delta = A.decode(bodies[I["power_fixed"]["derivation"]["path"]])
        for route in delta["client_routes"]:
            before, after = bodies[route["before"]["path"]], bodies[route["after"]["path"]]
            prior = route["literal"]["before"].encode("utf-8")
            following = route["literal"]["after"].encode("utf-8")
            A.need(original.replace_whole(before, prior, following, "power client") == after,
                   "original complete client insertion forward remains unchanged")
            rejected = None
            try:
                original.replace_whole(after, following, prior, "power client inverse")
            except ValueError as error:
                rejected = dict(type=type(error).__name__, message=str(error))
            A.need(rejected == dict(type="ValueError",
                    message="one complete replacement preimage: power client inverse")
                   and after.count(following) == 1 and after.replace(following, prior, 1) == before,
                   "old inverse rejects containment; exact whole-file insertion inverse succeeds")
            insertion_controls.append(dict(name=route["name"], before=A.identity(before),
                after=A.identity(after), actual_original_rejection=rejected,
                fixed_complete_inverse_equal=True))
        A.need(len(insertion_controls) == 3, "all three original complete client insertions")
        after_source, after_client = A.apply_power(I, bodies, parent, client)
        source_actual = {name: A.identity(body) for name, body in after_source.items()}
        A.need({name: {key: pin[key] for key in I["source71"][name]}
                for name, pin in source_actual.items()} == I["source71"]
               and {name: A.identity(body) for name, body in after_client.items()} == I["client14"],
               "all final identities including11 complete Git values")
        mismatches["source71"] = sorted(
            name for name in source_actual if source_actual[name] != J["source71"][name])
        A.need(mismatches["source71"] == shapes["source71"]["two_field_paths"],
               "original final equality has the same exact60 extra-key mismatch")
        observed = A.whole_tree(custody, source_root / "source71", I["source71"])
        observed_client = A.whole_tree(custody, source_root / "client14", I["client14"])
        A.need(observed == after_source and observed_client == after_client,
               "actual producer and independent full-function replay have identical85 output files")
        controls = source["value"]["complete_power_SOURCE_controls"]
        A.need(controls["status"] == "PASS_COMPLETE_I64_TENSOR_POWER_SOURCE_ONLY"
               and len(controls["complete_scalar_power_observations"]) == 437
               and len(controls["complete_public_client_routes"]) == 9
               and source["value"]["all14_limits"] == I["limits"]
               and source["value"]["summary"]["source_sha256"] == I["after_runtime"]["sha256"],
               "unchanged complete power SOURCE controls, limits and final runtime")
        custody.stable()
        report.update(status="PASS_ACTUAL_COMPLETE_POWER_SOURCE_IDENTITY_REPAIR",
            actual_original_program=ORIGINAL_PROGRAM, actual_original_input=ORIGINAL_INPUT,
            actual_revised_program=PROGRAM, fixed_field_shapes=shapes,
            original_three_key_comparison_mismatches=mismatches,
            complete_parent_source_identities=parent_actual,
            complete_final_source_identities=source_actual,
            complete_final_client_identities={name: A.identity(body) for name, body in after_client.items()},
            complete_client_inverse_controls=insertion_controls,
            actual_revised_apply_power_completed=True, both_full_source_comparisons_reached=True,
            complete_materialized_outputs_equal=True,
            complete437_scalar_controls=True, complete9_public_routes=True,
            all14_builder_limits_unchanged=True, complete_regression_custody=custody.files)
        A.put_report(output, report)
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_COMPLETE_POWER_SOURCE_IDENTITY_REPAIR",
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        if not output.exists():
            A.put_report(output, report)
        raise
    return dict(status=report["status"], profile=PROFILE,
        complete_source_summary=A.source_command_summary(source),
        original_rejection_type=caught["type"], original_rejection_message=caught["message"],
        exact_client_inverse_controls=3, complete437_scalar_controls=True,
        complete9_public_routes=True, all14_builder_limits_unchanged=True,
        actual_CPython=True, actual_HIA_compilation=False, actual_native_execution=False,
        actual_Torch=False, numerical_qualification=False,
        report=dict(path=str(output), **A.identity(A.Custody().read(output, limit=64 << 20))))


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    for name in ("repository", "input", "input-sha256", "source", "recovery", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    if not (__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode):
        raise ValueError("actual CPython3.12 -I -S -B source comparison")
    result = run(args.repository, args.input, args.input_sha256, args.source, args.recovery, args.output)
    print(json.dumps(result, sort_keys=True, allow_nan=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
