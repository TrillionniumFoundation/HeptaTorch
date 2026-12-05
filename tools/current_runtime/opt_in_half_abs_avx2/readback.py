#!/usr/bin/env python3
"""Decode the half-abs producer's original captures without Torch or its wire helper."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import zipfile

IMAGE = "717f2c07c983435b4cb92bbaeb52c52014a72b379d10517e3e46dd6d12d7fd33"
PRIOR = "7ab7286bb557f281e7cd9bf4c81039e5e6abc3f3f6f6143a4917dc4ec89dba30"
ROOT = "heptatorch-recovery-half-abs/"
MIB = 1 << 20


def digest(raw):
    return sha256(raw).hexdigest()


def frames(raw, expected):
    at = 0
    while at < len(raw):
        magic, size = struct.unpack_from("<8sQ", raw, at)
        assert magic == expected and 32 <= size <= MIB
        end = at + 16 + size
        assert end <= len(raw)
        yield raw[at + 16:end]
        at = end


def requests(raw):
    magic, count, size, flags = struct.unpack_from("<8s3Q", raw)
    assert magic == b"HTORCH03" and size == len(raw) and not flags
    assert 1 <= count and 32 + 64 * count <= size
    return [struct.unpack_from("<8Q", raw, 32 + 64 * i) for i in range(count)]


def responses(raw, expected):
    magic, version, count, status = struct.unpack_from("<8s3Q", raw)
    assert magic == b"HTORSP03" and version == 3
    if status:
        assert count == 0 and len(raw) == 32
        return status, []
    assert count == len(expected)
    rows = []
    at = 32
    for want in expected:
        op, err, value, size = struct.unpack_from("<4Q", raw, at)
        at += 32
        assert op == want[0] and not err and at + size <= len(raw)
        rows.append((value, raw[at:at + size]))
        at += size
    assert at == len(raw)
    return status, rows


def expected_words(source, dtype):
    size = len(source) // 2
    vector = size - size % 32
    result = bytearray(len(source))
    for i, (word,) in enumerate(struct.iter_unpack("<H", source)):
        word &= 0x7fff
        if i >= vector:
            if dtype == 5 and word > 0x7c00:
                word |= 0x0200
            elif dtype == 6 and word > 0x7f80:
                word = 0x7fc0
        struct.pack_into("<H", result, 2 * i, word)
    return result


def capture(load, dtype, prior=False):
    path = f"half-abs/{'prior' if prior else 'native'}-{dtype}/"
    rece = json.loads(load(path + "transport.json"))
    assert rece["executable_sha256"] == (PRIOR if prior else IMAGE)
    rawq = frames(load(path + "requests.frames.bin"), b"HTOWNR01")
    rawa = frames(load(path + "responses.frames.bin"), b"HTOWNS01")
    inputs, outputs, complete, refusals, recoveries = {}, {}, [], [], []
    pending = None
    index = 0
    bounds = []
    pressure_only = set()
    refused_at = None
    source_ids = {}
    for index, (q, a, row) in enumerate(zip(rawq, rawa, rece["rows"], strict=True), 1):
        assert row == {"frame": index, "pid": rece["pid"], "response_bytes": len(a),
                       "stdin_open": True}
        cmds = requests(q)
        status, values = responses(a, cmds)
        if pending is not None:
            assert q == pending and status == 0
            recoveries.append(values[0][0])
            pending = None
        if status:
            (cmd,) = cmds
            assert cmd[:2] == (3, 26) and not any(cmd[3:])
            shape, source = inputs[cmd[2]]
            if prior:
                assert status == 7
                refusals.append((shape, digest(source)))
            elif status == 7:
                assert len(shape) == 2 or len(source) // 2 > 32768
                bounds.append(shape)
            else:
                assert status == 3 and len(source) == 65536 and not recoveries
                assert refused_at is None and len(bounds) == 2
                refused_at = len(pressure_only)
                pending = q
            continue
        for cmd, (value, payload) in zip(cmds, values, strict=True):
            op = cmd[0]
            if op == 97 and cmd[1] == dtype:
                rank, grad, *rest = struct.unpack_from("<8Q", q, cmd[2])
                offset, size = rest[-2:]
                assert not grad and offset == 160 and size + offset == len(q) and size % 2 == 0
                assert value not in inputs and value not in outputs
                inputs[value] = (rest[:rank], q[offset:])
            elif op == 3:
                assert not prior and cmd[1] == 26 and not payload
                shape, source = inputs[cmd[2]]
                assert value not in inputs and value not in outputs and len(shape) <= 1
                assert cmd[2] in source_ids
                if len(bounds) == 2 and refused_at is None:
                    assert value not in pressure_only and len(source) == 65536
                    pressure_only.add(value)
                    continue
                outputs[value] = (shape, source, bytearray(), source_ids[cmd[2]], False, 0)
            elif op == 13 and cmd[1] in outputs:
                shape, source, seen, parent_ids, _, reads = outputs[cmd[1]]
                rank, n, grad, *layout = struct.unpack("<16Q", payload)
                assert rank == len(shape) and n * 2 == len(source) and not grad
                assert list(layout[:rank]) == shape and layout[4:4 + rank] == [1] * rank
                assert layout[10:13] == [0, 0, len(source)]
                assert all(got != old for got, old in zip(layout[8:10], parent_ids, strict=True))
                outputs[cmd[1]] = (shape, source, seen, parent_ids, True, reads)
            elif op == 13 and cmd[1] in inputs:
                rank, n, grad, *layout = struct.unpack("<16Q", payload)
                shape, source = inputs[cmd[1]]
                assert rank == len(shape) and n * 2 == len(source) and not grad
                observed = tuple(layout[8:10])
                assert cmd[1] not in source_ids or source_ids[cmd[1]] == observed
                source_ids[cmd[1]] = observed
            elif op == 98:
                shape, source, seen, parent_ids, meta, reads = outputs[cmd[1]]
                assert meta and value == cmd[3] and len(payload) == value * 2
                assert cmd[2] * 2 == len(seen)
                assert value == min(1024, len(source) // 2 - cmd[2])
                assert value > 0 or (not source and reads == 0)
                seen.extend(payload)
                outputs[cmd[1]] = (shape, source, seen, parent_ids, meta, reads + 1)
            elif op == 41:
                token = cmd[1]
                inputs.pop(token, None)
                source_ids.pop(token, None)
                pressure_only.discard(token)
                if token in outputs:
                    shape, source, seen, _, meta, reads = outputs.pop(token)
                    assert meta and reads == max(1, (len(source) + 2047) // 2048)
                    assert seen == expected_words(source, dtype)
                    record = (shape, len(seen) // 2, digest(source), digest(seen))
                    if token in recoveries:
                        recoveries[recoveries.index(token)] = record
                    else:
                        complete.append(record)
            else:
                assert op in (13, 53, 97)
    assert index == rece["frames"] and not inputs and not outputs and not source_ids and pending is None
    assert not pressure_only
    return complete, refusals, recoveries, bounds, index, refused_at


def audit(load):
    for path, expected in (("build1/native/heptatorch", IMAGE), ("build2/native/heptatorch", IMAGE),
                           ("previous/native/heptatorch", PRIOR)):
        assert digest(load(path)) == expected
    summary = json.loads(load("half-abs/result.json"))
    assert summary["status"] == "SCOPED_PASS" and summary["native_sha256"] == IMAGE
    result = {"native_sha256": IMAGE, "cases": 0, "words": 0, "frames": 0,
              "prior_refusals": 0, "limit_recoveries": 0, "shape_refusals": 0,
              "canonical_credit": False}
    for dtype in (5, 6):
        native, refused, replay, bounds, frames_n, refused_at = capture(load, dtype)
        _, old, _, _, frames_old, _ = capture(load, dtype, prior=True)
        rows = [r for r in summary["cases"] if r["dtype"] == dtype]
        assert not refused and bounds == [[1, 1], [32769]]
        assert native == [(r["shape"], r["words"], r["input_sha256"], r["output_sha256"]) for r in rows]
        assert old == [(s, i) for s, _, i, _ in native]
        control, = [r for r in summary["resource_controls"] if r["dtype"] == dtype]
        response, = replay
        assert response[:2] == ([32768], 32768) and response[3] == control["replay_sha256"]
        assert control["refusal_at"] == refused_at
        assert (control["replay_bytes"], control["native_frames"], control["prior_frames"]) == (
            65536, frames_n, frames_old)
        result["cases"] += len(native)
        result["words"] += sum(row[1] for row in native)
        result["frames"] += frames_n + frames_old
        result["prior_refusals"] += len(old)
        result["limit_recoveries"] += len(replay)
        result["shape_refusals"] += len(bounds)
    assert result["cases"] == summary["case_count"] == 4422
    assert result["words"] == summary["words"] == 395260
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path, help="scope output directory or original Actions ZIP")
    a = p.parse_args()
    if sys.flags.optimize:
        raise RuntimeError("assertions must be enabled")
    if a.source.is_dir():
        result = audit(lambda name: (a.source / name).read_bytes())
    else:
        with zipfile.ZipFile(a.source) as archive:
            names = archive.namelist()
            assert len(set(names)) == len(names)
            result = audit(lambda name: archive.read(ROOT + name))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
