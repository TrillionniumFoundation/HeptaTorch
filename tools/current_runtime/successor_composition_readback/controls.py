#!/usr/bin/env python3
"""Negative controls against the actual composition capture and production reader."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import types

HERE = Path(__file__).resolve().parent


def load(path):
    raw = path.read_bytes()
    module = types.ModuleType("composition_physical_controls_reader")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--expected-manifest-sha256", required=True)
    parser.add_argument("--expected-report-sha256", required=True)
    parser.add_argument("--expected-reader-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    reader, digest = load(HERE / "readback.py")
    reader.need(digest == args.expected_reader_sha256, "exact tested production reader")
    reader.disable_execution()
    reader.need(not args.output.exists() and not args.output.absolute().is_relative_to(args.directory.absolute()),
                "new isolated controls directory")
    args.output.mkdir(parents=True)
    value = reader.setup(args.directory, args.manifest, args.expected_manifest_sha256,
                         args.expected_report_sha256)
    producer, ctx = value["producer"], value["ctx"]
    rows = []

    def rejected(name, action):
        try:
            action()
        except ValueError as error:
            rows.append(dict(name=name, rejected=True, reason=str(error)))
        else:
            raise ValueError("production reader accepted corruption: " + name)

    def fresh(group=3):
        native = value["Replay"](group)
        ctx["count"].initialize(ctx["prod"], ctx["wire"], native, ctx["Memory"], ctx["life"])
        return native

    def run_case(case):
        native = fresh()
        return reader.replay_case(90, producer.GEOMETRIES[3], producer.CHAINS[0],
                                  case, native, ctx, producer)

    positive = run_case(value["cases"][90])
    reader.need(positive["index"] == 90 and positive["stages"] == 2
                and positive["first_backwards"] == 1, "actual unmodified production case is accepted")
    flip = lambda text: (bytes([bytes.fromhex(text)[0] ^ 1]) + bytes.fromhex(text)[1:]).hex()
    mutations = [
        ("original-case-index", lambda v: v.update(index=91)),
        ("original-geometry", lambda v: v.update(geometry="scalar")),
        ("ordered-chain", lambda v: v["chain"].__setitem__(0, "elu")),
        ("missing-original-stage", lambda v: v["stages"].pop()),
        ("serialized-stage-shape", lambda v: v["stages"][0].update(shape=[6])),
        ("serialized-stage-strides", lambda v: v["stages"][0]["strides"].__setitem__(0, 99)),
        ("serialized-stage-logical-byte", lambda v: v["stages"][0].update(logical_hex=flip(v["stages"][0]["logical_hex"]))),
        ("serialized-stage-physical-byte", lambda v: v["stages"][0].update(physical_hex=flip(v["stages"][0]["physical_hex"]))),
        ("complete-stage-metadata", lambda v: v["stages"][0]["metadata"].update(version=1)),
        ("composed-root-gradient", lambda v: v.update(root_gradient_hex=flip(v["root_gradient_hex"]))),
        ("retained-view-gradient", lambda v: v.update(retained_gradient_hex=flip(v["retained_gradient_hex"]))),
        ("terminal-owner-inventory", lambda v: v["terminal_counts"]["live_objects"].__setitem__(0, 1)),
    ]
    for name, mutate in mutations:
        case = copy.deepcopy(value["cases"][90])
        mutate(case)
        rejected(name, lambda case=case: run_case(case))

    def transport(mutate):
        native = value["Replay"](0)
        mutate(native)
        ctx["count"].initialize(ctx["prod"], ctx["wire"], native, ctx["Memory"], ctx["life"])

    def flip_raw(raw):
        return bytes([raw[0] ^ 1]) + raw[1:]

    for name, mutation in [
        ("actual-request-byte", lambda n: n.requests.__setitem__(0, flip_raw(n.requests[0]))),
        ("actual-response-byte", lambda n: n.responses.__setitem__(0, flip_raw(n.responses[0]))),
        ("missing-first-request", lambda n: n.requests.pop(0)),
        ("actual-event-pid", lambda n: n.events[0].update(pid=n.pid + 1)),
        ("actual-event-phase", lambda n: n.events[0].update(phase="wrong")),
        ("actual-event-frame-order", lambda n: n.events[0].update(frame=2)),
        ("actual-event-request-sha", lambda n: n.events[0].update(request_sha256="0" * 64)),
        ("actual-event-response-length", lambda n: n.events[0].update(response_bytes=1)),
        ("actual-owner-digest", lambda n: n.events[0]["after"].update(sha256="0" * 64)),
        ("actual-owner-continuity", lambda n: n.events[1]["before"].update(pointer=n.events[1]["before"]["pointer"] + 8)),
    ]:
        rejected(name, lambda mutation=mutation: transport(mutation))
    rejected("all-original-frames-required-before-finish", lambda: value["Replay"](0).finish())
    valid = struct.pack("<8sQ", b"HTOWNR01", 32) + b"x" * 32
    reader.need(reader.frames(valid, b"HTOWNR01") == [b"x" * 32], "valid complete frame parser")
    for name, raw in [
        ("frame-header-truncated", valid[:15]),
        ("frame-body-truncated", valid[:-1]),
        ("frame-trailing-byte", valid + b"x"),
        ("frame-magic-changed", b"X" + valid[1:]),
        ("frame-oversize", struct.pack("<8sQ", b"HTOWNR01", (1 << 20) + 1) + b"x" * 32),
        ("frame-short-payload", struct.pack("<8sQ", b"HTOWNR01", 31) + b"x" * 31),
    ]:
        rejected(name, lambda raw=raw: reader.frames(raw, b"HTOWNR01"))

    digest0 = next(iter(value["owners"]))
    owner = value["owners"][digest0]
    packed = (args.directory / owner["path"]).read_bytes()
    reader.owner_stream(packed, owner, digest0)
    rejected("compressed-owner-sha", lambda: reader.owner_stream(flip_raw(packed), owner, digest0))
    concatenated = packed + packed
    extra_stream = dict(owner, compressed_bytes=len(concatenated), compressed_sha256=reader.sha(concatenated))
    rejected("concatenated-owner-stream", lambda: reader.owner_stream(concatenated, extra_stream, digest0))
    wrong_digest = "0" * 64
    wrong_owner = dict(owner, sha256=wrong_digest, path="owners/" + wrong_digest + ".owner.xz")
    rejected("decoded-entire-owner-sha", lambda: reader.owner_stream(packed, wrong_owner, wrong_digest))
    short_owner = dict(owner, bytes=max(0, owner["bytes"] - 1))
    rejected("decoded-owner-size", lambda: reader.owner_stream(packed, short_owner, digest0))

    seal, _ = load(HERE / "seal.py")
    p = args.output / "single-physical-file.bin"
    p.write_bytes(b"whole original bytes")
    _, original = seal.read(p)
    rejected("physical-file-wrong-sha", lambda: seal.read(p, "0" * 64))
    link = args.output / "symlink.bin"
    link.symlink_to(p.name)
    rejected("physical-file-symlink", lambda: seal.read(link))
    link.unlink()
    hard = args.output / "hardlink.bin"
    os.link(p, hard)
    rejected("physical-file-hardlink", lambda: seal.read(p))
    hard.unlink()
    value["recheck"]()
    reader.need(hashlib.sha256((HERE / "readback.py").read_bytes()).hexdigest() == args.expected_reader_sha256,
                "same actual production reader after every control")
    result = dict(schema="heptatorch.successor.composition-readback-corruption-controls.v1",
                  status="PASS_ACTUAL_CAPTURE_AND_PRODUCTION_READER_CORRUPTION_CONTROLS",
                  controls=len(rows), rejected=sum(r["rejected"] for r in rows), rows=rows,
                  positive_actual_case=positive, reader_sha256=args.expected_reader_sha256,
                  original_report_sha256=args.expected_report_sha256,
                  manifest_sha256=args.expected_manifest_sha256,
                  all_original_capture_and_source_inputs_unchanged=True,
                  native_executed=False, Torch_imported=False, full_reference_custody_replayed=False)
    with (args.output / "report.json").open("x") as stream:
        stream.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(dict(status=result["status"], controls=result["controls"], rejected=result["rejected"])),
          flush=True)


if __name__ == "__main__":
    main()
