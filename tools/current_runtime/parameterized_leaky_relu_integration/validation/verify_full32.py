#!/usr/bin/env python3
"""Independently read a completed full32 execution and its retained physical bytes.

This is an execution-directory reader, not an archive verifier or a new native
qualification. It never starts native, compiler or Torch processes. Original
on-site assertions and independently replayable predicates are reported apart.
"""
import argparse
import json
from pathlib import Path
import sys
import traceback

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import Reader, need, sha, load, save, tree_manifest
import captures
import execution
import owner_replay
import leaky_capture


def terminal(args, reader):
    value = reader.json(args.terminal_status, args.expected_terminal_sha256)
    need(value["schema"] == "heptatorch.public-h-process-terminal.v1"
         and value["source"] == "h_process_status" and value["job_id"] == args.expected_job_id,
         "explicit authoritative original process terminal identity")
    need(value["state"] == "succeeded" and value["exit_code"] == 0
         and value["timed_out"] is value["cancelled"] is False
         and value["output_complete"] is value["output_durable"] is value["terminal_publication_confirmed"] is True
         and all(v is False for v in value["log_truncated"].values()),
         "the actual full32 job ended zero with durable complete outputs")
    need("launch_nonce" not in value
         and value["transport_metadata_omitted"] == ["launch_nonce"],
         "public terminal summary omits internal transport nonce")
    for stream in ("stdout", "stderr"):
        row = value[stream]
        reader.digest(row["path"], row["sha256"], row["bytes"])
        need(row["bytes"] == value["log_bytes"][stream], "complete original supervisor log")
    return value


def source_proof(args, reader, run, values):
    runtime = args.repository / "tools/current_runtime"
    project_path = runtime / "parameterized_leaky_relu_integration/project.py"
    project = load(project_path, "readback_exact_final933_projection", reader,
                   run["source_inputs"][str(project_path)])
    parent = Path(args.prepared_runtime) / "candidate/aggregate.hepta"
    source = args.execution_root / "first/native/runtime.hepta"
    proof = project.verify(reader.bind(parent), reader.bind(source, args.expected_source_sha256))
    controls = reader.json(args.execution_root / "source-controls.json")
    need(proof == controls["source_admission"] and controls["functions"] == 933
         and controls["source_sha256"] == args.expected_source_sha256,
         "complete final LeakyReLU/generic/owner source inverses and frozen source-control proof")
    need(controls["strided_view_gradient_original_observer_api"]["original_qualifier_sha256"]
         == captures.GENERIC_PIN, "original complete582 callback admission remains pinned")
    need(controls["half_owner_original_qualifier_sha256"] == owner_replay.QUALIFIER_PIN,
         "unchanged strict140 original CLI remains pinned")
    return proof


def verify(args):
    root, output = args.execution_root, args.output
    need(not output.is_relative_to(root) and not root.is_relative_to(output)
         and not output.is_relative_to(args.repository),
         "readback output is separate from the original execution and checkout")
    reader = Reader([*args.input_root, output])
    for path in sorted(HERE.glob("*.py")):
        reader.bind(path)
    receipt = terminal(args, reader)
    need(not (root / "failure.json").exists() and not (root / "failure-reserve.bin").exists(),
         "original complete CI ended without retained failure or active reserve")
    values, children, chain, inputs = execution.chains(root, reader, args.expected_run_sha256,
                            args.expected_source_sha256, args.expected_native_sha256)
    run = values["run"]
    source = source_proof(args, reader, run, values)
    processes = execution.process_logs(root, values, reader)
    builds, cold = execution.cold_builds(args.repository, root, output, reader,
                                        args.expected_source_sha256, args.expected_native_sha256)
    for built in builds:
        inputs |= execution.input_pins(built, reader)
    print(json.dumps(dict(stage="chain-and-two-cold-builds", status="VERIFIED",
                          suites=32, coordinator_processes=len(processes))), flush=True)

    supplemental = {}
    supplemental["parameterized-leaky-relu-f32"] = leaky_capture.verify(args.repository,
        children["parameterized-leaky-relu-f32"]["path"].parent, reader,
        args.expected_source_sha256, args.expected_native_sha256)
    print(json.dumps(dict(stage="original9672-captured-bytes", status="VERIFIED")), flush=True)
    supplemental["parameterized-leaky-broadcast-phase"] = captures.verify_broadcast(args.repository,
        children["parameterized-leaky-broadcast-phase"]["path"].parent, reader,
        args.expected_source_sha256, args.expected_native_sha256)
    print(json.dumps(dict(stage="original216-captured-bytes", status="VERIFIED")), flush=True)
    supplemental["strided-view-grad-accumulation"] = captures.verify_generic(args.repository,
        children["strided-view-grad-accumulation"]["path"].parent, reader,
        args.expected_source_sha256, args.expected_native_sha256)
    print(json.dumps(dict(stage="original582-captured-bytes", status="VERIFIED")), flush=True)
    owner_entry = next(r for r in run["additional_qualifications"] if r["name"] == "half-view-owner-geometry")
    supplemental["half-view-owner-geometry"] = owner_replay.verify(args.repository,
        children["half-view-owner-geometry"]["path"].parent, output / "owner140-original-replay",
        reader, root / "first/native", cold[0]["build_sha256"],
        args.expected_source_sha256, args.expected_native_sha256,
        root / "owner-parent-source.hepta", owner_entry["parent_source_sha256"])
    print(json.dumps(dict(stage="original140-complete-physical-replay", status="VERIFIED")), flush=True)

    transports, images = execution.all_captured_streams(root, reader, inputs, args.expected_native_sha256)
    save(output / "coordinator-processes.json", processes)
    save(output / "captured-native-streams.json", dict(transports=transports, actual_images=images))
    save(output / "selected-numerical-replays.json", supplemental)
    save(output / "two-cold-builds.json", cold)
    save(output / "source-inverse-proof.json", source)
    manifest = tree_manifest(root, reader)
    save(output / "raw-manifest.json", manifest)
    for name in ("coordinator-processes.json", "captured-native-streams.json",
                 "selected-numerical-replays.json", "two-cold-builds.json",
                 "source-inverse-proof.json", "raw-manifest.json"):
        reader.bind(output / name)
    raw_identity = {row["path"]:row for row in manifest["entries"]}
    need(len(raw_identity) == manifest["file_count"], "unique complete physical raw inventory")
    # This last pass independently reopens every bound file and tests full bytes,
    # identity and mode. No previously computed hash is accepted without reread.
    reader.recheck()
    actual_files = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    need(actual_files == set(raw_identity)
         and not any(p.is_symlink() for p in root.rglob("*")), "complete original raw set unchanged")
    save(output / "bound-inputs.json", dict(schema="heptatorch.execution-readback-bound-inputs.v1",
         records=reader.records, every_record_reopened_at_end=True))
    artifacts = {name: dict(bytes=(output/name).stat().st_size, sha256=sha((output/name).read_bytes()))
                 for name in ("coordinator-processes.json", "captured-native-streams.json",
                     "selected-numerical-replays.json", "two-cold-builds.json",
                     "source-inverse-proof.json", "raw-manifest.json", "bound-inputs.json")}
    report = dict(schema="heptatorch.full32.independent-execution-readback.v1",
        status="PASS_COMPLETE_EXECUTION_READBACK_WITH_EXPLICIT_PREDICATE_SCOPE",
        execution_root=str(root), original_job_id=receipt["job_id"],
        original_terminal_status_sha256=args.expected_terminal_sha256,
        original_run_sha256=args.expected_run_sha256,
        source_sha256=args.expected_source_sha256, native_sha256=args.expected_native_sha256,
        functions=933, cold_builds=2, objects_per_build=17, all17_objects_identical=True,
        suites=32, required_suites=sorted(execution.REQUIRED), coordinator_chain=chain,
        mandatory_new_cases=dict(parameterized_leaky_relu=9672,broadcast=216,generic_view_gradient=582,
                                 owner_legal=40,owner_faults=96,owner_rollback=4),
        coordinator_processes=len(processes), coordinator_streams=2*len(processes),
        complete_original_coordinator_exit_zero_and_double_EOF=True,
        native_transport_sessions=len(transports), native_captured_frames=sum(r["frames"] for r in transports),
        every_captured_native_stream_complete=True,
        original_execution_watch_inputs=len(run["source_inputs"]),
        distinct_declared_input_paths=len(inputs), all_bound_files=len(reader.records),
        raw_files=manifest["file_count"], raw_bytes=manifest["bytes"],
        complete_raw_tree_manifest_sha256=artifacts["raw-manifest.json"]["sha256"],
        all_files_and_bound_sources_reopened_and_unchanged=True,
        original_assertion_scope="All32 unchanged on-site numerical matrices and mandatory216/582/140 completed on the same source/ELF; old31 numerical comparators were not all rerun by this reader.",
        independent_predicate_scope={
            "new9672":"Reconstructed frozen literal fixtures and complete request stream; all retained Torch comparison bytes and explicit control coverage/limitations are enumerated in selected-numerical-replays.json.",
            "new216":"Every frozen request and captured response, output/retained/root bytes and complete reference index.",
            "new582":"Every frozen request and captured response, literal input/seed bytes, retained physical/logical and root Torch bytes, complete case/index order.",
            "owner140":"The unchanged original execute_plan(..., replay=True) consumed every recorded request/response, complete owner XZ, mappings, resource action and EOF; strict reference custody recomputed all original eleven checks."},
        non_replayed_live_predicates="The generic and LeakyReLU captures do not retain every /proc owner image; source-pinned original live owner/node/lifetime assertions are not silently promoted to independent physical replay.",
        verification_scope="Completed execution directory and its actual bound inputs; complete archive verification is a separate later operation.",
        complete_archive_verified=False, native_executed_by_readback=False,
        compiler_executed_by_readback=False, Torch_executed_by_readback=False,
        canonical35_plus1124_credit=False, canonical_credit=False,
        full_pytorch_rewrite_complete=False, artifacts=artifacts)
    save(output / "report.json", report)
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository","execution-root","prepared-runtime","terminal-status","output"):
        p.add_argument("--"+name, type=lambda value:Path(value).absolute(), required=True)
    p.add_argument("--input-root",type=lambda value:Path(value).resolve(strict=True),action="append",required=True)
    for name in ("expected-run-sha256","expected-source-sha256","expected-native-sha256",
                 "expected-terminal-sha256","expected-job-id"):
        p.add_argument("--"+name, required=True)
    args = p.parse_args()
    need(not sys.flags.optimize and sys.flags.isolated, "isolated unoptimized readback")
    args.repository = args.repository.resolve(strict=True)
    args.execution_root = args.execution_root.resolve(strict=True)
    args.prepared_runtime = args.prepared_runtime.resolve(strict=True)
    args.output = args.output.resolve()
    need(not args.output.is_relative_to(args.execution_root)
         and not args.execution_root.is_relative_to(args.output)
         and not args.output.is_relative_to(args.repository),
         "reject an output inside original evidence or source before any filesystem mutation")
    args.output.mkdir(parents=True,exist_ok=False)
    try:
        report = verify(args)
        print(json.dumps({k:report[k] for k in ("status","source_sha256","native_sha256","suites",
             "coordinator_processes","native_transport_sessions","native_captured_frames","raw_files","raw_bytes")}),
             flush=True)
    except BaseException:
        save(args.output / "failure.json", dict(status="FAIL_READBACK", traceback=traceback.format_exc(),
             original_native_run_modified=False, native_executed_by_readback=False))
        raise


if __name__ == "__main__":
    main()
