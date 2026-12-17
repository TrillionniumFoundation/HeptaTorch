#!/usr/bin/env python3
"""Run unchanged original populations on the fully admitted typed-view2776 ELF."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE_SHA = "89464148309c082426a4dea33832a6e63cb8c2cb9b3bb91290fc406f7b2f4ba2"
NATIVE_SHA = "6451b1a5da266abe0d9f5ca9ad16d08b9d0fb3922e7545151a3bb720567d49eb"
ORIGINALS = {
    "tools/ci/common2748_typed_clone_merge_v1/differential.py": "de644054cd5b14664948179defaecb4debd1c3ac073269ef1bafff98fb81261d",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/rankn_views/owner_cas.py": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
    "tests/typed_clone_retained_lifecycle_v1/run.py": "972b2e7d2c40b97c607732a9547e1844bd52f7f7b9c99044792c3e6dc1c2778b",
    "tests/typed_clone_retained_lifecycle_v1/reference.py": "b68bacd00ced4c937667843467feff05ddc403612256514dc5670f8951373330",
    "tests/typed_clone_inline_v1/run.py": "81af7aaa1f0bf946c0c320dca00a60bafb0faa460c847c1a0cf049a96a2ae155",
    "tests/typed_clone_inline_v1/reference.py": "6b579a9120ccacdfa71841aba320319a930066299abe0582cc7e28eb2a7ef820",
    "tests/typed_clone_inline_v1/owner_adapter.py": "2e77315cd7cfc3b99e44d8a3892376c653445c882a68fbf60e06d864015ad141",
    "tests/rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/rankn_float_unary_v1/reference_identity.py": "cfcbc286fa7b06c5e0131d7c59422924bb7faa8412a47e845b9b6021108e71c4",
}
PARENTS = {
    "normal4": (10448896, "db4350607cae8c26f327fd92186af41de16ede6717f213f7c343e0ff26c743df"),
    "f32": (10346496, "56f847253bbac1256714b503accb8465f25021ba073bf3b0d74aa45a2861c39d"),
}


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def file_identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "ordinary complete input file")
    return dict(pin(path.read_bytes()), mode=stat.S_IMODE(path.stat().st_mode))


def tree_identity(directory):
    directory = Path(directory).resolve(strict=True)
    result = {}
    for path in sorted(directory.rglob("*")):
        need(not path.is_symlink(), "baseline files have no unresolved links")
        if path.is_file():
            result[str(path.relative_to(directory))] = file_identity(path)
    need(result, "complete nonempty original input population")
    return result


def producers():
    result = {}
    for name, digest in ORIGINALS.items():
        raw = (ROOT / name).read_bytes()
        need(pin(raw)["sha256"] == digest, "entire fixed original numerical producer: " + name)
        result[name] = pin(raw)
    for path in (Path(__file__).resolve(), HERE / "binding.py", HERE / "binding-lock.json"):
        result[str(path.relative_to(ROOT))] = pin(path.read_bytes())
    need(result["tests/typed_clone_view_common2765_v1/binding.py"]["sha256"]
         == "27cfdf714e4f9259b3acd826d98b155f940ac94869d093c812493512596a3d10",
         "complete fixed cross-checkout reader")
    return result


def load_binding():
    path = HERE / "binding.py"
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location("typedview2776_population_complete_binding", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(path.read_bytes() == raw, "whole imported complete binder unchanged")
    return module


def full_build(binding, args):
    result = binding.bind(args.build_report, args.binary)
    need(result["functions"] == 2776 and len(result["objects"]) == 53
         and result["source_sha256"] == SOURCE_SHA and result["native_sha256"] == NATIVE_SHA,
         "the entire actual cold2776 build and every native object")
    for key in ("exact_full_artifact_reader", "exact_source_reconstructed",
                "independent_complete_parent_byte_inverse",
                "independent_complete_view_donor_byte_inverse",
                "independent_complete_component_ancestor_byte_inverse"):
        need(result[key] is True, "complete build admission: " + key)
    outer = result["complete_outer_build"]
    need(outer["all_three_outer_processes_read_completely"] is True
         and outer["all_sixteen_outer_inputs_unchanged"] is True,
         "all original outer process and input records")
    return result


def run(output, label, argv, environment=None):
    directory = output / "processes" / label
    directory.mkdir(parents=True, exist_ok=False)
    request = dict(argv=list(map(str, argv)), cwd=str(ROOT), timeout_seconds=1200,
                   environment_overrides=dict(environment or {}))
    save(directory / "request.json", request)
    child_env = dict(os.environ, **request["environment_overrides"])
    start = time.monotonic()
    child = subprocess.Popen(request["argv"], cwd=ROOT, env=child_env, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    timed_out = False
    try:
        stdout, stderr = child.communicate(timeout=request["timeout_seconds"])
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(child.pid, signal.SIGKILL)
        stdout, stderr = child.communicate(timeout=20)
    (directory / "stdout").write_bytes(stdout)
    (directory / "stderr").write_bytes(stderr)
    terminal = dict(request=request, pid=child.pid, exit_code=child.returncode,
                    stdout_EOF=True, stderr_EOF=True, timed_out=timed_out,
                    elapsed_seconds=time.monotonic() - start, stdout=pin(stdout), stderr=pin(stderr))
    save(directory / "terminal.json", terminal)
    print(json.dumps(dict(stage=label, exit_code=child.returncode,
                          elapsed_seconds=terminal["elapsed_seconds"])), flush=True)
    need(child.returncode == 0 and not timed_out and not stderr,
         ("original process failed; complete streams and terminal preserved", label, terminal))
    return terminal


def check_result(gate, result):
    if gate in PARENTS:
        expected = dict(normal4=(4, 56, 64, 8, 75144960),
                        f32=(16, 240, 320, 32, 322948608))[gate]
        actual = tuple(result[k] for k in ("sessions_per_image", "frames_per_image",
                       "original_owner_witnesses", "native_processes", "full_owner_bytes_compared"))
        need(result["status"] == "PASS_ALL_ORIGINAL_FRAMES_AND_OWNERS_ON_PARENT_AND_COMBINED_ELFS"
             and actual == expected, "every original session, frame and complete Owner witness")
        need(result["binaries"]["candidate"] == dict(bytes=10489856, sha256=NATIVE_SHA)
             and result["binaries"]["parent"] == dict(zip(("bytes", "sha256"), PARENTS[gate]))
             and result["parent_qualification_assumed_without_execution"] is False,
             "both exact ELFs actually executed")
        for row in result["results"]:
            need(row["parent_exit"] == row["candidate_exit"] == 0
                 and all(row[k] is True for k in ("complete_stdout_stderr_EOF",
                         "all_response_bytes_equal", "all_live_owner_bytes_equal",
                         "all_original_owner_bytes_equal")),
                 "all original whole-byte response and Owner assertions unchanged")
    else:
        count = 48 if gate == "retained48" else 60
        expected = (count, count * 2, count * 2, count * 3,
                    888 if count == 48 else 1110, count * 14,
                    469744128 if count == 48 else 587180160)
        actual = tuple(result[k] for k in ("cases", "clone_calls", "retain_grad_calls",
                       "backward_calls", "frames", "owner_observations", "checked_owner_bytes"))
        need(actual == expected and result["status"] ==
             "PASS_FRESH_TYPED_" + gate.upper() + "_COMPLETE_OWNER_LIFECYCLE",
             "the complete original fixed lifecycle matrix")
        need(result["native"] == dict(bytes=10489856, sha256=NATIVE_SHA)
             and result["all_owners_reclaimed"] is True
             and result["original_desktop48_capture_claimed"] is False,
             "new actual image, original reclamation predicates and honest reference scope")
        if gate == "retained48":
            need(result["complete_original_descriptor_storage_version_hold_and_edge_predicates"] is True,
                 "all original whole Owner predicates")
        else:
            for key in ("complete_original_native_assertions_unchanged",
                        "complete_original_owner_predicates_recovered_by_inverse",
                        "all_84_descriptor_words_compared", "original_extended_geometry_population_not_replaced"):
                need(result[key] is True, "complete original inline assertion: " + key)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--gate", choices=("normal4", "f32", "retained48", "inline60"), required=True)
    for name in ("binary", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("source", "parent-binary", "owner-source", "python"):
        parser.add_argument("--" + name, type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with every original assertion enabled")
    if args.gate in PARENTS:
        need(args.source is not None and args.parent_binary is not None,
             "both original baseline and original parent ELF required")
        source = args.source.resolve(strict=True)
        parent_raw = args.parent_binary.read_bytes()
        need(pin(parent_raw) == dict(zip(("bytes", "sha256"), PARENTS[args.gate])),
             "complete exact original parent executable")
    else:
        need(args.owner_source is not None and args.python is not None,
             "complete original Owner source and pinned fresh Torch interpreter required")
        source = args.owner_source.resolve(strict=True)
    args.output.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    before = producers()
    baseline_before = tree_identity(source)
    save(args.output / "producer-inputs.json", before)
    save(args.output / "original-inputs-before.json", baseline_before)
    save(args.output / "invocation.json",
         dict(argv=sys.argv, pid=os.getpid(), source=str(source), binary=str(args.binary.resolve()),
              build_report=str(args.build_report.resolve())))
    for name, identity in before.items():
        target = args.output / "producer" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        raw = (ROOT / name).read_bytes()
        need(pin(raw) == identity, "actual full producer snapshot")
        target.write_bytes(raw)
    processes = []
    try:
        binding = load_binding()
        build_before = full_build(binding, args)
        save(args.output / "complete-binding-before.json", build_before)
        flags = [sys.executable, "-I", "-S", "-B"]
        if args.gate in PARENTS:
            sessions, frames, owners = dict(normal4=(4, 56, 64), f32=(16, 240, 320))[args.gate]
            processes.append(run(args.output, "original-differential", [
                *flags, ROOT / "tools/ci/common2748_typed_clone_merge_v1/differential.py",
                "--source", source, "--parent-binary", args.parent_binary,
                "--candidate-binary", args.binary, "--expected-sessions", str(sessions),
                "--expected-frames", str(frames), "--expected-witnesses", str(owners),
                "--output", args.output / "native"]))
        else:
            directory = "typed_clone_retained_lifecycle_v1" if args.gate == "retained48" else "typed_clone_inline_v1"
            processes.append(run(args.output, "fresh-reference", [
                args.python, "-I", "-B", ROOT / "tests" / directory / "reference.py",
                "--output", args.output / "reference"],
                {"ATEN_CPU_CAPABILITY": "avx2", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}))
            processes.append(run(args.output, "original-native", [
                *flags, ROOT / "tests" / directory / "run.py", "--binary", args.binary,
                "--reference", args.output / "reference", "--owner-source", source,
                "--output", args.output / "native"]))
        result_raw = (args.output / "native/report.json").read_bytes()
        result = json.loads(result_raw)
        check_result(args.gate, result)
        build_after = full_build(binding, args)
        save(args.output / "complete-binding-after.json", build_after)
        after, baseline_after = producers(), tree_identity(source)
        save(args.output / "original-inputs-after.json", baseline_after)
        need(after == before and baseline_after == baseline_before and build_after == build_before,
             "every full producer, original input and entire build proof unchanged")
        if args.gate in PARENTS:
            need(args.parent_binary.read_bytes() == parent_raw, "complete original parent ELF unchanged")
        summary_keys = ("status", "sessions_per_image", "frames_per_image", "original_owner_witnesses",
                        "native_processes", "full_owner_bytes_compared", "cases", "clone_calls",
                        "retain_grad_calls", "backward_calls", "frames", "owner_observations",
                        "checked_owner_bytes", "all_owners_reclaimed")
        report = dict(schema="heptatorch.typedview2776.inherited-population.v1",
            status="PASS_ORIGINAL_" + args.gate.upper() + "_ON_COMPLETE_TYPEDVIEW2776_BUILD",
            gate=args.gate, functions=2776, source_sha256=SOURCE_SHA, native_sha256=NATIVE_SHA,
            objects=53, actual_native_executed=True, actual_fresh_Torch_executed=args.gate not in PARENTS,
            original_numeric_and_Owner_assertions_unchanged=True,
            complete_build_read_before_and_after=True, complete_build_proofs_equal=True,
            complete_original_input_files=len(baseline_before),
            complete_original_input_bytes=sum(row["bytes"] for row in baseline_before.values()),
            full_original_input_census_unchanged=True, all_original_producers_unchanged=True,
            original_numerical_report=pin(result_raw),
            numerical_result={key: result[key] for key in summary_keys if key in result},
            processes=processes, elapsed_seconds=time.monotonic() - start,
            qualification_transferred_from_parent=False, pure_execution_claimed=False,
            full_pytorch_rewrite_complete=False)
        save(args.output / "report.json", report)
        print(json.dumps(report), flush=True)
    except BaseException:
        save(args.output / "failure.json", dict(status="FAIL_INHERITED_POPULATION",
            gate=args.gate, traceback=traceback.format_exc(), completed_processes=processes,
            elapsed_seconds=time.monotonic() - start, native_sha256=NATIVE_SHA))
        raise


if __name__ == "__main__":
    main()
