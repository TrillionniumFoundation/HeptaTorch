#!/usr/bin/env python3
"""Observe the existing bounded Half abs contract on directly constructed aliases."""
import argparse
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
REPOSITORY = HERE.parents[2]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def declared_support(row):
    shape, stride = row["shape"], row["strides"]
    n = math.prod(shape)
    if n > 32768:
        return False
    if not shape:
        return True
    if len(shape) == 1:
        return stride[0] == 1
    if len(shape) != 2 or not n:
        return False
    dense = stride == (shape[1], 1)
    transposed = min(shape) > 1 and stride == (1, shape[0])
    return dense or transposed


def run(a):
    assert not sys.flags.optimize and sys.flags.isolated
    assert os.environ.get("ATEN_CPU_CAPABILITY") == "avx2"
    source = (a.build / "runtime.hepta").read_bytes()
    assert sha(source) == a.source_sha256
    assert sha((a.build / "heptatorch").read_bytes()) == a.native_sha256
    assert b"block half_abs_transposed(" in source and b"fn native_half_empty_byte_offset_live(" in source
    common = load(RUNTIME / "unified_cpu/qualify.py", "abs_direct_build")
    built, _ = common.admit_build(REPOSITORY, a.build)
    assert built["source_sha256"] == a.source_sha256 and built["native_sha256"] == a.native_sha256
    prod = load(RUNTIME / "opt_in_integral_prod/qualify.py", "abs_direct_prod")
    count = load(RUNTIME / "opt_in_count_nonzero/qualify.py", "abs_direct_count")
    life = load(RUNTIME / "opt_in_count_nonzero/lifecycle.py", "abs_direct_life")
    previous = load(RUNTIME / "opt_in_round_rne/qualify.py", "abs_direct_finish")
    view = load(RUNTIME / "opt_in_half_strided_view/qualify.py", "abs_direct_view")
    fixtures = load(HERE / "cases.py", "abs_direct_cases")
    comparison = load(HERE / "qualify.py", "abs_direct_comparison")
    wire = prod.load(REPOSITORY / "tests/integer_tensor_review/wire/protocol.py", "abs_direct_wire", prod.WIRE)
    prod.bind(REPOSITORY / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(REPOSITORY / "tests"))
    from half_logical.native import Memory
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "oracle").mkdir()
    _, provenance = prod.observe(REPOSITORY, a.output / "oracle", a.install_report, [])
    assert len(provenance) == 11 and all(provenance.values())
    import torch
    torch.set_num_threads(1)
    assert torch.backends.cpu.get_cpu_capability() == "AVX2" and torch.get_num_threads() == 1
    rows, sessions, transports = [], [], []
    frame_path = a.output / "input-and-output.frames.bin"
    stream = frame_path.open("xb")

    def capture(raw):
        record = {"offset": stream.tell(), "bytes": len(raw), "sha256": sha(raw)}
        stream.write(struct.pack("<Q", len(raw)) + raw)
        stream.flush()
        return record

    try:
        for code, dtype in ((5, torch.float16), (6, torch.bfloat16)):
            name = "native-" + str(code)
            s = wire.Session(a.build / "heptatorch", directory=a.output / name)
            sessions.append(s)
            count.initialize(prod, wire, s, Memory, life)
            geometries = list(fixtures.geometries(code, minimal=True))
            geometries += [fixtures.geometry(name, shape, strides, offset) for name, shape, strides, offset in (
                ("dense-rank2-offset", (2, 33), (33, 1), 7),
                ("gap-rank2-offset", (2, 33), (70, 2), 7),
                ("dense-rank3-offset", (2, 3, 17), (51, 17, 1), 7),
                ("singleton-rank2-offset", (1, 33), (99, 1), 7),
                ("empty-unit-stride", (0,), (1,), 7),
                ("empty-unit-stride-max-offset", (0,), (1,), (1 << 63) - 1),
                ("empty-zero-stride", (0,), (0,), 7),
                ("empty-rank2", (0, 33), (33, 1), 7),
            )]
            for index, geometry in enumerate(geometries):
                words = fixtures.input_words(geometry, code)
                raw = struct.pack("<" + "H" * len(words), *words)
                base = torch.frombuffer(bytearray(raw), dtype=dtype)
                viewed = torch.as_strided(base, geometry["shape"], geometry["strides"], geometry["offset"])
                expected = torch.abs(viewed)
                wanted = bytes(expected.untyped_storage())
                x = prod.create(wire, s, code, (len(words),), raw)
                root_meta = prod.meta(wire, s, x)
                v = s.run([view.view_packet(wire, x, geometry["shape"], geometry["strides"], geometry["offset"])])[0]["value"]
                view_meta = prod.meta(wire, s, v)
                assert view_meta["storage_id"] == root_meta["storage_id"]
                assert view_meta["version_id"] == root_meta["version_id"]
                assert tuple(view_meta["shape"][:view_meta["rank"]]) == viewed.shape
                assert tuple(view_meta["strides"][:view_meta["rank"]]) == viewed.stride()
                offset = geometry["offset"]
                expected_offset = (1 << 63) | offset if not viewed.numel() and offset > ((1 << 62) - 1) else offset * 2
                assert view_meta["storage_offset"] == expected_offset
                assert prod.physical(s, Memory, v, view_meta)[0] == raw
                owner = s.owner()
                status, records = wire.parse(s.exchange(wire.packet([(3, 26, v)])))
                allowed = declared_support(geometry)
                row = {"dtype": code, "operation": 26, "geometry": geometry,
                       "declared_supported": allowed, "native_status": status,
                       "input": capture(raw), "torch_output": capture(wanted)}
                if not allowed:
                    assert status == 7 and records == [] and s.owner() == owner
                    s.error([(12, x, 0, 0), (3, 26, v)], 7)
                    assert prod.meta(wire, s, x) == root_meta and prod.meta(wire, s, v) == view_meta
                    assert prod.physical(s, Memory, x, root_meta)[0] == raw
                    s.run([(41, x), (41, v)])
                    row.update(status="DECLARED_REFUSAL", owner_unchanged=True, mutation_prefix_rollback=True)
                else:
                    assert status == 0 and len(records) == 1
                    y = records[0]["value"]
                    meta = prod.meta(wire, s, y)
                    s.run([(41, x), (41, v)])
                    physical, node = prod.physical(s, Memory, y, meta)
                    logical = b"".join(s.run([(98, y, start, min(1024, expected.numel() - start))])[0]["payload"]
                                       for start in range(0, max(1, expected.numel()), 1024))
                    assert tuple(meta["shape"][:meta["rank"]]) == expected.shape
                    assert tuple(meta["strides"][:meta["rank"]]) == expected.stride()
                    assert meta["storage_offset"] == meta["version"] == meta["requires_grad"] == 0
                    assert meta["storage_bytes"] == len(wanted) and node[72] == code
                    assert meta["storage_id"] != root_meta["storage_id"] and meta["version_id"] != root_meta["version_id"]
                    diff = {kind: value for kind, value in (
                        ("physical", comparison.differences(physical, wanted)),
                        ("logical", comparison.differences(logical, bytes(expected.clone(memory_format=torch.contiguous_format).untyped_storage()))))
                            if value is not None}
                    row.update(status="DIFFERENCE" if diff else "PASS", differences=diff,
                               native_physical=capture(physical), native_logical=capture(logical),
                               output_survives_all_inputs=True)
                    s.run([(41, y)])
                rows.append(row)
            terminal = previous.finish(s, life, Memory)
            path = a.output / name / "transport.json"
            receipt = json.loads(path.read_bytes())
            assert receipt["exit_code"] == 0 and receipt["executable_sha256"] == a.native_sha256
            transports.append({"name": name, "frames": receipt["frames"], "terminal": terminal,
                               "receipt_sha256": sha(path.read_bytes())})
        assert sha((a.build / "runtime.hepta").read_bytes()) == a.source_sha256
        assert sha((a.build / "heptatorch").read_bytes()) == a.native_sha256
        return {"schema": "heptatorch.half-view-abs-observation.v1",
                "status": "OBSERVED_DIFFERENCES" if any(r["status"] == "DIFFERENCE" for r in rows) else "SCOPED_CONTRACT_OBSERVED",
                "source_sha256": a.source_sha256, "native_sha256": a.native_sha256,
                "oracle_checks": provenance, "case_count": len(rows), "cases": rows,
                "accepted_cases": sum(r["native_status"] == 0 for r in rows),
                "refused_cases": sum(r["native_status"] == 7 for r in rows),
                "transport": transports, "frames_sha256": sha(frame_path.read_bytes()),
                "full_abs_view_support": False, "canonical_credit": False,
                "full_pytorch_rewrite_complete": False}
    finally:
        stream.close()
        for s in sessions:
            if s.poll() is None:
                s.close_input(); s.finish()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "install-report", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    for name in ("source-sha256", "native-sha256"):
        p.add_argument("--" + name, required=True)
    a = p.parse_args()
    result = run(a)
    save(a.output / "result.json", result)
    print(json.dumps({key: result[key] for key in ("status", "case_count", "accepted_cases", "refused_cases")}))
    if result["status"] == "OBSERVED_DIFFERENCES":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
