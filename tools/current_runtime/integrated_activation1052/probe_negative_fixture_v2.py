#!/usr/bin/env python3
"""Execute and physically replay the newly unmapped LogSigmoid failure fixture."""
import argparse
from collections import OrderedDict
import importlib.util
import json
from pathlib import Path
import stat
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
HELPERS = "9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7"
STRICT = "83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539"
REPLAY = "fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea"
ORIGINAL_REPLAY_NATIVE = "cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c"
UNKNOWN = (1 << 64) - 1


def load(path, name, expected=None):
    raw = path.read_bytes()
    import hashlib
    if expected is not None and hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("whole pinned negative-fixture dependency")
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def helpers():
    project = load(HERE / "project.py", "combined_negative_fixture_source")
    project.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
                 and not sys.flags.optimize and sys.version_info[:2] == (3, 12)
                 and "torch" not in sys.modules, "pure CPython3.12 native fixture driver")
    q = load(HERE.parent / "empty_saved_view_lifetime/qualify.py", "combined_negative_fixture_capture", HELPERS)
    strict = load(HERE.parent / "parameterized_elu_layout_f32/qualify.py", "combined_negative_fixture_sessions", STRICT)
    return project, q, strict, q.helpers()


def cases(native, ctx, project, strict):
    wire, prod, life, memory = (ctx[key] for key in ("wire", "prod", "life", "Memory"))
    baseline = life.counts(native.owner(), memory)
    native.phase = "combined-negative-fixture-input"
    raw = struct.pack("<f", 0.25)
    root = prod.create(wire, native, 0, (1,), raw, 0)
    root_meta = prod.meta(wire, native, root)
    results = []
    for label, packets in (("unknown-selector", [(3, UNKNOWN, root)]),
                           ("successful-logsigmoid-prefix-rollback", [(3, 65550, root), (3, UNKNOWN, root)])):
        native.phase = label
        before = native.owner()
        first = native.frames + 1
        native.error(packets, 4)
        after = native.owner()
        project.need(after == before, "complete native Owner restored after unsupported-selector refusal")
        project.need(prod.meta(wire, native, root) == root_meta
                     and prod.physical(native, memory, root, root_meta)[0] == raw,
                     "complete original input bytes and metadata unchanged")
        results.append(dict(name=label, expected_status=4, selector=UNKNOWN, first_frame=first,
            last_frame=native.frames, complete_owner_byte_rollback=True,
            owner_sha256=project.sha(before["bytes"]), input_metadata_unchanged=True, input_bytes_unchanged=True))
    native.phase = "combined-negative-fixture-release"
    strict.release(native, root)
    terminal = life.counts(native.owner(), memory)
    life.assert_results(baseline, terminal, 0)
    return dict(cases=results, terminal_counts=terminal)


def run(args):
    p, q, strict, ctx = helpers()
    args.output.mkdir(parents=True, exist_ok=False)
    inputs = {}
    (args.output / "source-inputs").mkdir()
    native = None
    try:
        def bind(path, expected=None):
            path = Path(path).resolve(strict=True)
            raw = p.read(path, expected)
            digest = p.sha(raw)
            row = dict(bytes=len(raw), sha256=digest, mode=stat.S_IMODE(path.stat().st_mode),
                       snapshot="source-inputs/" + digest + ".bin")
            p.need(str(path) not in inputs or inputs[str(path)] == row, "one complete input identity")
            target = args.output / row["snapshot"]
            if target.exists():
                p.need(target.read_bytes() == raw, "complete duplicate snapshot")
            else:
                with target.open("xb") as stream:
                    stream.write(raw)
            inputs[str(path)] = row
            return raw

        profile_module = load(HERE.parent / "successor_admission/profile.py", "combined_negative_fixture_pair", PROFILE)
        profile, physical = profile_module.admit_pair(args.build, args.second_build, p.verify_source,
            expected_build_sha256=(args.expected_first_build_sha256, args.expected_second_build_sha256), bind=bind)
        for path, raw in q.witness.source_inventory([p, q, strict, profile_module, *ctx["modules"],
                                                    *list(sys.modules.values())]).items():
            bind(path, p.sha(raw))
        bind(Path(__file__).resolve())
        strict.dump(args.output / "profile.json", profile)
        strict.dump(args.output / "two-cold-admission.json", physical)
        strict.dump(args.output / "source-input-manifest.json", inputs)
        owners = q.Owners(args.output)
        Capture = q.capture_session_class(ctx["wire"])
        native = Capture(args.build / "heptatorch", args.output / "native", owners)
        ctx["count"].initialize(ctx["prod"], ctx["wire"], native, ctx["Memory"], ctx["life"])
        result = cases(native, ctx, p, strict)
        processes = []
        strict.finish_session(native, ctx, args.output, processes, "combined-negative-fixture", 0, 2)
        native = None
        p.need(len(processes) == 1 and all(p.read(Path(path), row["sha256"]) ==
                 (args.output / row["snapshot"]).read_bytes() for path, row in inputs.items()),
               "one complete actual native child and all original source/build inputs unchanged")
        report = dict(schema="heptatorch.integrated-activation1052.negative-fixture.v1",
            status="PASS_ACTUAL_UNKNOWN_SELECTOR_AND_ATOMIC_ROLLBACK_ONLY",
            source_sha256=profile["source_sha256"], native_sha256=profile["native_sha256"],
            functions=profile["functions"], selector=UNKNOWN, expected_status=4,
            historical_conflicting_selector=65551, source_input_manifest_sha256=p.sha(
                (args.output / "source-input-manifest.json").read_bytes()),
            result=result, native_processes=processes, owner_files=owners.records,
            all_inputs_unchanged=True, native_executed=True, Torch_executed=False,
            numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
        strict.dump(args.output / "report.json", report)
        print(json.dumps({name: report[name] for name in ("status", "source_sha256", "native_sha256",
                                                         "functions", "selector", "expected_status")}), flush=True)
    except BaseException:
        cleanup = {}
        if native is not None:
            try:
                native.finish()
            except BaseException:
                cleanup["native_finish"] = traceback.format_exc()
        strict.dump(args.output / "failure.json", dict(status="FAIL", traceback=traceback.format_exc(),
                    cleanup=cleanup, final_candidate_qualified=False))
        raise


def readback(args):
    p, q, strict, ctx = helpers()
    target = args.directory.resolve(strict=True)
    p.need(target not in args.output.absolute().parents and target != args.output.absolute(),
           "pure reader output remains outside the native evidence")
    args.output.mkdir(parents=True, exist_ok=False)
    lib = load(HERE.parent / "empty_saved_view_lifetime/validation/replay.py", "combined_negative_fixture_replay", REPLAY)
    try:
        report = lib.jsonfile(target / "report.json", args.expected_report_sha256)
        p.need(report["status"] == "PASS_ACTUAL_UNKNOWN_SELECTOR_AND_ATOMIC_ROLLBACK_ONLY"
               and report["selector"] == UNKNOWN and report["expected_status"] == 4
               and report["functions"] == p.function_count()
               and report["source_sha256"] == p.contract()["source_sha256"]
               and report["all_inputs_unchanged"] is True and report["native_executed"] is True
               and report["Torch_executed"] is False, "complete actual combined negative-fixture record")
        sources = lib.jsonfile(target / "source-input-manifest.json", report["source_input_manifest_sha256"])
        for path, row in sources.items():
            raw = lib.read(Path(path), row["sha256"])
            p.need(raw == lib.read(lib.inside(target, row["snapshot"]), row["sha256"])
                   and len(raw) == row["bytes"] and stat.S_IMODE(Path(path).stat().st_mode) == row["mode"],
                   "every executed source and build byte matches its original snapshot")
        self_path = str(Path(__file__).resolve())
        p.need(self_path in sources and p.sha(p.read(Path(self_path))) == sources[self_path]["sha256"],
               "the same whole probe predicates are replayed")

        class Owners(lib.OwnerReader):
            def __init__(self, root, rows):
                self.directory, self.rows = root, rows
                self.cache, self.observed = OrderedDict(), set()
                p.need({str(path.relative_to(root)) for path in (root / "owners").iterdir()} ==
                       {row["path"] for row in rows.values()}, "all and only actual Owner archives")

        owners = Owners(target, report["owner_files"])
        p.need(lib.NATIVE == ORIGINAL_REPLAY_NATIVE, "original frozen physical reader native constant")
        lib.NATIVE = report["native_sha256"]
        Replay = lib.replay_class(ctx["wire"])
        processes = report["native_processes"]
        p.need(len(processes) == 1 and processes[0]["cases"] == 2
               and processes[0]["family"] == "combined-negative-fixture",
               "one complete real two-case fixture process")
        process = processes[0]
        replay = Replay(lib.inside(target, process["path"]), process, owners)
        ctx["count"].initialize(ctx["prod"], ctx["wire"], replay, ctx["Memory"], ctx["life"])
        actual = cases(replay, ctx, p, strict)
        p.need(actual == report["result"], "all original unsupported-selector and whole Owner rollback assertions")
        replay.phase = "terminal-owner-audit"
        p.need(replay.run([(53,)])[0]["value"] == 1, "original terminal Owner audit")
        replay.finish()
        p.need(replay.frames == process["frames"] and replay.refusals == 2
               and owners.observed == set(owners.rows), "every frame and physical Owner consumed exactly once")
        for path, row in list(lib.FILES.items()):
            p.need(len(lib.read(Path(path), row["sha256"])) == row["bytes"]
                   and stat.S_IMODE(Path(path).stat().st_mode) == row["mode"],
                   "all original readback inputs unchanged")
        p.need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
               "negative fixture physical readback never executes Torch")
        result = dict(schema="heptatorch.integrated-activation1052.negative-fixture-readback.v1",
            status="PASS_NEGATIVE_FIXTURE_AND_ATOMIC_ROLLBACK_READBACK",
            source_sha256=report["source_sha256"], native_sha256=report["native_sha256"],
            functions=report["functions"], selector=UNKNOWN, expected_status=4,
            producer_report_sha256=args.expected_report_sha256, cases=2, refusal_frames=2,
            frames=replay.frames, owner_files=len(owners.rows), all_frames_and_owners_consumed=True,
            complete_original_predicates_replayed=True, all_inputs_unchanged=True,
            native_executed_by_reader=False, Torch_executed_by_reader=False,
            numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
        strict.dump(args.output / "report.json", result)
        strict.dump(args.output / "read-files.json", lib.FILES)
        print(json.dumps(result), flush=True)
    except BaseException:
        strict.dump(args.output / "failure.json", dict(status="FAIL", traceback=traceback.format_exc()))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run")
    for name in ("build", "second-build", "output"):
        run_parser.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    for name in ("expected-first-build-sha256", "expected-second-build-sha256"):
        run_parser.add_argument("--" + name, required=True)
    reader = sub.add_parser("read")
    for name in ("directory", "output"):
        reader.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    reader.add_argument("--expected-report-sha256", required=True)
    args = parser.parse_args()
    (run if args.command == "run" else readback)(args)


if __name__ == "__main__":
    main()
