#!/usr/bin/env python3
"""Reconstruct and independently verify the complete e891 source from a checkout."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
CHECKOUT = HERE.parents[2]
INPUTS_SHA256 = "d41e959eff509cd2094243cc7d4e85fdfcc9348e4bd4a2b94ff1ea7d04963971"
COMMON_SHA256 = "03a9648848f924eab56c189dbd779c0981e92e4ffb5a9a3c83b08ef8041099e4"
PROFILE = "COMPLETE_CHECKOUT_E891_SOURCE_ONLY"
PATHS = {
    "parent_source_package": "tools/current_runtime/portable_training3478_source_v1",
    "parent_consumer": "tools/current_runtime/portable_training3478_cold_v1",
    "successor_consumer": "tools/current_runtime/portable_training3478_int64_source_v1",
    "successor_module": "tools/current_runtime/typed_overlap_training3478_int64_argument_v1",
}

def need(value, message):
    if not value:
        raise AssertionError("complete e891 checkout source: " + str(message))

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical file path")
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink == 1,
         "regular source with one physical link")
    need(stat.S_IMODE(a.st_mode) == 0o644, "exact source file mode0644")
    raw = path.read_bytes()
    z = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(a, k) == getattr(z, k) for k in fields) and len(raw) == a.st_size,
         "entire stable source file")
    return raw, dict(path=str(path), **pin(raw), physical={k: getattr(a, k) for k in fields})

def inputs(checkout):
    checkout = Path(checkout)
    need(checkout.is_dir() and checkout.resolve(strict=True) == checkout, "canonical checkout")
    raw, lock_row = read(HERE / "checkout-inputs.json")
    need(pin(raw)["sha256"] == INPUTS_SHA256, "entire fixed checkout input manifest")
    manifest = json.loads(raw)
    need(manifest["schema"] == "heptatorch.portable3478-int64.checkout-inputs.v1"
         and manifest["profile"] == PROFILE, "separate source-only profile")
    rows = manifest["files"]
    need(type(rows) is list and len(rows) == 44 and len({r["path"] for r in rows}) == 44,
         "all44 unique fixed input roles")
    result = {}
    for want in rows:
        relative = Path(want["path"])
        need(not relative.is_absolute() and str(relative) == want["path"]
             and all(p not in ("", ".", "..") for p in relative.parts), "relative source role")
        raw, actual = read(checkout / relative)
        need(pin(raw) == {k: want[k] for k in ("bytes", "sha256")} and want["mode"] == 0o644,
             "whole exact input bytes: " + str(relative))
        need(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == want["git_blob"],
             "whole fixed Git identity: " + str(relative))
        result[str(relative)] = actual
    own_raw, own_row = read(Path(__file__).resolve())
    return manifest, dict(manifest=lock_row, entry=own_row, fixed_inputs=result)

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def output_path(value, roots):
    output = Path(value).absolute()
    need(output.resolve(strict=False) == output and not output.exists() and not output.is_symlink(),
         "new canonical output directory; existing runs are preserved")
    need(all(not output.is_relative_to(root) and not root.is_relative_to(output) for root in roots),
         "outputs separate from every immutable source package")
    output.parent.mkdir(parents=True, exist_ok=True)
    need(output.parent.resolve(strict=True) == output.parent, "canonical output parent")
    return output

def run(output_value):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "Python -I -S -B and active assertions")
    manifest, before = inputs(CHECKOUT)
    roles = {name: CHECKOUT / path for name, path in PATHS.items()}
    output = output_path(output_value, [HERE, *roles.values()])
    source_path = roles["successor_consumer"] / "source.py"
    common_path = roles["successor_consumer"] / "common.py"
    need(pin(read(common_path)[0])["sha256"] == COMMON_SHA256, "unchanged bounded source-stage helper")
    S = load(source_path, "checkout_e891_original_source")
    C = S.common()
    K, _ = C.bootstrap(roles["parent_consumer"], manifest["successor_consumer_lock_sha256"])
    output.mkdir(exist_ok=False)
    python = sys.executable
    flags = [python, "-I", "-S", "-B"]
    parent = output / "parent-source"
    successor = output / "successor-source"
    replay_path = output / "source-replay.json"
    materialize_argv = [
        *flags, str(roles["parent_source_package"] / "materialize.py"),
        "--output", str(parent),
        "--expected-lock-sha256", manifest["original_source_package_lock_sha256"],
    ]
    try:
        K.save(output / "checkout-inputs-before.json", before)
        materialize = C.stage(K, materialize_argv, CHECKOUT, output / "processes/parent-materialization")
        parent_raw, parent_row = K.read(parent / "report.json", mode=0o644)
        parent_result = K.parse_json(parent_raw)
        need(parent_result["status"] == "PASS_COMPLETE_PORTABLE3478_SOURCE_ONLY"
             and parent_result["profile"] == "SOURCE_ONLY"
             and K.same(parent_result["source"], C.PARENT)
             and parent_result["complete_source_input_count"] == 77,
             "complete actual77-source parent materialization")
        for flag in ("compiler_executed", "native_application_executed", "Torch_executed", "qualification_transferred"):
            need(parent_result[flag] is False, "parent source-only scope: " + flag)
        args = SimpleNamespace(
            parent_consumer=roles["parent_consumer"], parent_source_package=roles["parent_source_package"],
            parent_prepared=parent, successor_module=roles["successor_module"], output=successor,
            expected_parent_report_sha256=pin(parent_raw)["sha256"],
            expected_inputs_sha256=manifest["successor_consumer_lock_sha256"],
        )
        # The unchanged producer executes its four original bounded child stages.
        prepared = S.prepare(args)
        prepared_raw, prepared_row = K.read(successor / "report.json", mode=0o644)
        need(K.same(prepared, K.parse_json(prepared_raw)), "entire actual original source report")
        verify_argv = [*flags, str(source_path)]
        for name in ("parent_consumer", "parent_source_package", "parent_prepared", "successor_module", "output"):
            verify_argv.extend(["--" + name.replace("_", "-"), str(getattr(args, name))])
        verify_argv.extend([
            "--expected-parent-report-sha256", args.expected_parent_report_sha256,
            "--expected-inputs-sha256", args.expected_inputs_sha256,
            "--verify", "--result-output", str(replay_path),
        ])
        verification = C.stage(K, verify_argv, CHECKOUT, output / "processes/independent-source-replay")
        replay_raw, replay_row = K.read(replay_path, mode=0o644)
        replay = K.parse_json(replay_raw)
        need(replay["status"] == "PASS_COMPLETE_E891_SOURCE_REPLAY_ONLY"
             and replay["all_original_fields_and_physical_identities_equal"] is True
             and K.same(replay["complete_original_result"], prepared),
             "separate-process complete source replay, every original field equal")
        for flag in C.FALSE_FLAGS:
            need(prepared[flag] is False and replay[flag] is False, "source-only scope: " + flag)
        outer_stages = {
            "parent_materialization": C.read_stage(K, output / "processes/parent-materialization",
                                                  materialize_argv, CHECKOUT, materialize),
            "independent_source_replay": C.read_stage(K, output / "processes/independent-source-replay",
                                                     verify_argv, CHECKOUT, verification),
        }
        _, after = inputs(CHECKOUT)
        need(before == after, "all44 exact checkout inputs and entry physically unchanged")
        for path, wanted in [(parent / "report.json", parent_row), (successor / "report.json", prepared_row),
                             (replay_path, replay_row)]:
            need(K.same(K.read(path, wanted, 0o644)[1], wanted), "complete original report remains unchanged")
        _, executable = K.read(Path(python).resolve(strict=True))
        report = dict(
            schema="heptatorch.portable3478-int64.checkout-source.v1", status="PASS_COMPLETE_CHECKOUT_E891_SOURCE_ONLY",
            profile=PROFILE, source=C.SOURCE, parent_source=C.PARENT,
            functions=3478, partition_units=30, original_materialized_source_count=77,
            original_producer_files=18, checkout_files=44,
            checkout=str(CHECKOUT), output=str(output), python_argv0=python, python_executable=executable,
            checkout_inputs_before=before, checkout_inputs_after=after,
            complete_parent_materialization_report=parent_row, complete_source_preparation_report=prepared_row,
            complete_independent_source_replay_report=replay_row,
            complete_original_source_result_equal_to_independent_replay=True,
            original_four_source_stage_names=sorted(prepared["source_processes"]),
            outer_source_processes=outer_stages,
            source_phase_entry="unchanged complete source.prepare API",
            original_source_child_timeout_seconds=1200, original_child_cleanup_timeout_seconds=15,
            original_child_address_space_limit_bytes=4 * (1 << 30), original_child_cpu_affinity_count=1,
            original_child_file_creation_umask=0o022,
            **{name: False for name in C.FALSE_FLAGS},
        )
        report["entire_output_census_before_report"] = K.census(output)
        K.save(output / "report.json", report)
        print(json.dumps({k: report[k] for k in ("status", "profile", "source", "functions",
                         "partition_units", "original_materialized_source_count", "checkout_files",
                         "compiler_executed", "native_application_executed", "Torch_executed")}, sort_keys=True), flush=True)
        return report
    except BaseException:
        K.save(output / "failure.json", dict(
            schema="heptatorch.portable3478-int64.checkout-source-failure.v1",
            status="FAIL_COMPLETE_CHECKOUT_SOURCE", traceback=traceback.format_exc(),
            original_outputs_and_failed_processes_retained=True, runtime_qualified=False,
        ))
        raise

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.output)

if __name__ == "__main__":
    main()
