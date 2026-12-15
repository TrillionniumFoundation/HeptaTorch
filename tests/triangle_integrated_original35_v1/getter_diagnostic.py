#!/usr/bin/env python3
"""Replay a frozen original76 prefix; observe actual opcode13 mode semantics.

This is a separate native diagnostic, not a repair of the failed original76
report or a replacement for its complete comparisons. No Tensor values are
computed by this driver. Complete native Owner observations are retained.
"""
import argparse
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import re
import stat
import struct
import sys

SOURCE = "c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e"
IMAGE = "e478f549d4523d93fb04b4aaaad94e8a47d3e9551a2bc57d717583cc9971a44d"
BUILD = "4a2644d26c35eaa32d39a350e908e05bd1bc5471f1f0570cf90d1d787fa8f166"
PROTOCOL = "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
TRANSPORT = "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
OBSERVER = "519007114e258d7d64432d308233242767a5f0984fc9a78df0d14ca183e2ea63"
REFERENCE = "fecf1956790f78a9b1238f535c1c7cce9f1237b211c389ac0736d88687bbb9c9"
OLD_REPORT = "8157ac0629144f9595eeb88a967467cdddab4b317c23b52db6b3d4dd50eff2e6"
GETTER = "dca08ad4b285edf407b6da7d1dd55523044654a7669b1ddaacf040f313595b59"
TARGET = (100, 8606711810, 1109917696, 1, 0, 0, 0, 0)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("original76 getter diagnostic: " + message)


def frames(raw, magic):
    at = 0
    while at < len(raw):
        need(at + 16 <= len(raw), "complete frame header")
        mark, count = struct.unpack_from("<8sQ", raw, at)
        need(mark == magic and 32 <= count <= 1 << 20, "bounded frame")
        end = at + 16 + count
        need(end <= len(raw), "complete frame body")
        yield raw[at + 16:end]
        at = end
    need(at == len(raw), "no trailing transport bytes")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--build-directory", type=Path, required=True)
    ap.add_argument("--original-repository", type=Path, required=True)
    ap.add_argument("--legacy-native", type=Path, required=True)
    ap.add_argument("--reference", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    need(__debug__ and not sys.flags.optimize, "original assertions enabled")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / "producers").mkdir()
    (out / "owners").mkdir()
    inputs = {}
    report = dict(schema="heptatorch.original76.explicit-getter-native-diagnostic.v1",
        status="RUNNING", full_original76_status="FAIL", original_cases=76,
        original_failed_cases=15, original_report_modified=False,
        oracle="complete reused original actual Torch view26 reference",
        torch_executed=False, numerical_qualification_transferred=False,
        diagnostic_is_original76_qualification=False, owners=[], prefix=[])

    def bind(path, pin=None, producer=False):
        path = Path(path).resolve(strict=True)
        a = path.stat()
        need(stat.S_ISREG(a.st_mode), "regular input " + str(path))
        raw = path.read_bytes()
        b = path.stat()
        need((a.st_size, a.st_mtime_ns, a.st_ctime_ns) ==
             (b.st_size, b.st_mtime_ns, b.st_ctime_ns), "stable input")
        need(pin is None or sha(raw) == pin, "whole input SHA " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == raw, "unchanged rebound input")
        inputs[str(path)] = raw
        if producer:
            destination = out / "producers" / (sha(raw) + "-" + path.name)
            if not destination.exists():
                destination.write_bytes(raw)
        return raw

    def load(path, pin):
        raw = bind(path, pin, producer=True)
        spec = importlib.util.spec_from_file_location("diagnostic_" + sha(raw), path)
        module = importlib.util.module_from_spec(spec)
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        return module

    def save():
        (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")

    session = None
    try:
        bind(Path(__file__), producer=True)
        build = args.build_directory.resolve()
        source = bind(build / "runtime.hepta", SOURCE)
        bind(build / "heptatorch", IMAGE)
        bind(build / "build.json", BUILD)
        getter = re.search(rb"^fn inspect_command\(.*?^end\n", source, re.M | re.S)
        need(getter is not None and sha(getter[0]) == GETTER, "exact frozen1177 explicit getter")
        (out / "producers" / "inspect_command.hepta").write_bytes(getter[0])
        legacy = args.legacy_native.resolve()
        old = json.loads(bind(legacy / "report.json", OLD_REPORT))
        need(old["status"] == "FAIL" and old["cases"] == 76 and
             old["failed_cases"] == 15 and old["all_inputs_unchanged"], "preserved complete original76 failure")
        observer = load(legacy / "native_observer_bool700_legacy.py", OBSERVER)
        protocol_path = args.original_repository.resolve() / "tests/differentiable_view_native_review/protocol.py"
        bind(protocol_path.with_name("owner_client.py"), TRANSPORT, producer=True)
        wire = load(protocol_path, PROTOCOL)
        oracle = json.loads(bind(args.reference, REFERENCE))
        case = oracle["rows"][0]
        event = case["events"][16]
        need(case["name"] == "view_contiguous_infer" and
             event["label"] == "mutate_result_fill_nograd" and event["accepted"], "fixed actual event")
        expected = event["after"]["tensors"]["result"]
        expected_saved = event["after"]["saved_getters_after_tensor_getters"]["result"]
        need(expected["grad_fn_getter"]["node"]["kind"] == "AsStridedBackward0", "actual Torch getter result")
        case_dir = legacy / "view26/case-00"
        bind(case_dir / "report.json")
        requests = list(frames(bind(case_dir / "raw/requests.frames.bin"), b"HTOWNR01"))
        responses = list(frames(bind(case_dir / "raw/responses.frames.bin"), b"HTOWNS01"))
        need(len(requests) == len(responses) == 2541, "complete original case streams")
        hits = []
        for i, body in enumerate(requests):
            if body[:8] == b"HTORCH03":
                count = struct.unpack_from("<Q", body, 8)[0]
                for j in range(count):
                    if struct.unpack_from("<8Q", body, 32 + j * 64) == TARGET:
                        need(count == 1, "unambiguous standalone mutation")
                        hits.append(i)
        need(hits == [1553], "entire fixed prefix boundary")
        session = wire.Session((build / "heptatorch").resolve(), directory=out / "raw")
        for i in range(hits[0] + 1):
            actual = session.exchange(requests[i])
            need(actual == responses[i], "complete unchanged original response at frame " + str(i + 1))
            report["prefix"].append(dict(frame=i + 1, request_bytes=len(requests[i]),
                request_sha256=sha(requests[i]), response_bytes=len(actual), response_sha256=sha(actual)))

        def observe(label):
            owner = session.owner()
            raw = owner["bytes"]
            memory = observer.Memory(raw)
            index = memory.public_node(TARGET[1])
            node = memory.node(index)
            value = memory.tensor(index)
            compressed = lzma.compress(raw, preset=6)
            file = out / "owners" / (label + ".bin.xz")
            file.write_bytes(compressed)
            need(lzma.decompress(file.read_bytes()) == raw, "complete Owner write/readback")
            row = dict(label=label, frame=session.frames, pointer=owner["pointer"],
                live=owner["live"], bytes=len(raw), sha256=sha(raw),
                packed_file=str(file), packed_bytes=len(compressed), packed_sha256=sha(compressed),
                public_token=TARGET[1], private_node=index, descriptor=list(node),
                op=node[5], edges=list(node[6:8]), edge_enabled=list(node[9:11]),
                view_epoch=node[82], version=memory.row(3, node[28])[2],
                ultimate_base=node[80], tensor=value)
            report["owners"].append(row)
            return raw, row

        before, a = observe("stale-before-getter")
        need(a["op"] == 16 and a["view_epoch"] == 0 and a["version"] == 1, "actual stale ViewBackward descriptor")
        session.run([(13, TARGET[1], 0)])
        metadata, b = observe("after-metadata-mode0")
        need(metadata == before, "mode0 preserves every Owner byte")
        session.run([(13, TARGET[1], 1)])
        refreshed, c = observe("after-real-gradfn-mode1")
        need(refreshed != metadata and c["op"] == 44, "mode1 changes actual HIA descriptor to AsStridedBackward")
        need(c["view_epoch"] == c["version"] == 1, "real view epoch refresh")
        need(c["private_node"] == a["private_node"] and c["edges"][0] == c["ultimate_base"] and
             c["edge_enabled"][0] == 1, "actual native root edge")
        for key in ("native_storage_id", "native_version_id", "native_incarnation", "logical_bytes_hex",
                    "storage_bytes_hex", "shape", "strides", "storage_offset_elements", "version"):
            need(a["tensor"][key] == c["tensor"][key], "getter preserves native Tensor " + key)
        for key in ("logical_bytes_hex", "shape", "strides", "storage_offset_elements", "version"):
            need(c["tensor"][key] == expected["before_grad_fn_getter"][key], "actual Torch Tensor " + key)
        saved = {"_saved_size": c["tensor"]["shape"],
                 "_saved_stride": c["tensor"]["strides"],
                 "_saved_storage_offset": c["tensor"]["storage_offset_elements"]}
        need(saved == {key: value["value"] for key, value in expected_saved.items()}, "actual Torch Saved geometry")
        session.run([(13, TARGET[1], 1)])
        stable, d = observe("after-same-epoch-mode1")
        need(stable == refreshed, "same-epoch actual getter preserves complete Owner")
        session.finish()
        report.update(status="PASS_ACTUAL_EXPLICIT_GETTER_COUNTEREXAMPLE", native_executed=True,
            prefix_frames_replayed=1554, complete_prefix_responses_identical=True, frames=session.frames,
            native_exit=0, stdout_eof=True, stderr_eof=True, stderr_bytes=0,
            real_native_descriptor_changed=True, metadata_mode_complete_owner_unchanged=True,
            same_epoch_getter_complete_owner_unchanged=True, original76_fail_preserved=True,
            complete_saved_geometry_matches_original_actual_torch=True,
            original_getter_kind=expected["grad_fn_getter"]["node"]["kind"],
            all_inputs_unchanged=all(Path(path).read_bytes() == raw for path, raw in inputs.items()))
        need(report["all_inputs_unchanged"], "all complete inputs unchanged after actual native execution")
    except BaseException as error:
        report.update(status="FAIL_DIAGNOSTIC", error_type=type(error).__name__, error=str(error))
        if session is not None and session.input is not None:
            try:
                session.finish()
            except BaseException as cleanup:
                report["cleanup_error"] = repr(cleanup)
        raise
    finally:
        report["inputs"] = {path: dict(bytes=len(raw), sha256=sha(raw)) for path, raw in inputs.items()}
        save()
    print(json.dumps({key: report[key] for key in ("status", "prefix_frames_replayed", "frames", "original76_fail_preserved")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
