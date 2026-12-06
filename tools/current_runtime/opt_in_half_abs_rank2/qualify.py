#!/usr/bin/env python3
"""Pinned eager Torch and native predecessor for bounded row-major half ABS."""
import argparse
import json
import os
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "opt_in_half_abs_avx2"))
from qualify import load, sha, pack

import importlib.util
spec = importlib.util.spec_from_file_location("rank2_projection", HERE / "project.py")
projection = importlib.util.module_from_spec(spec)
spec.loader.exec_module(projection)
REPO = HERE.parents[2]
PRIOR = "717f2c07c983435b4cb92bbaeb52c52014a72b379d10517e3e46dd6d12d7fd33"


def main(a):
    import torch
    assert not sys.flags.optimize and os.environ.get("ATEN_CPU_CAPABILITY") == "avx2"
    assert torch.backends.cpu.get_cpu_capability() == "AVX2"
    torch.set_num_threads(1)
    assert torch.get_num_threads() == 1
    assert sha(a.parent.read_bytes()) == PRIOR
    data = projection.project(a.parent_source.read_bytes())
    assert data == (a.build / "runtime.hepta").read_bytes() == (a.second_build / "runtime.hepta").read_bytes()
    image = (a.build / "heptatorch").read_bytes()
    assert image == (a.second_build / "heptatorch").read_bytes()
    first = {p.name: sha(p.read_bytes()) for p in a.build.glob("*.o")}
    second = {p.name: sha(p.read_bytes()) for p in a.second_build.glob("*.o")}
    assert len(first) == 16 and first == second

    prod = load(HERE.parent / "opt_in_integral_prod/qualify.py", "rank2_prod")
    old = load(HERE.parent / "opt_in_round_rne/qualify.py", "rank2_round")
    life = load(HERE.parent / "opt_in_count_nonzero/lifecycle.py", "rank2_life")
    count = load(HERE.parent / "opt_in_count_nonzero/qualify.py", "rank2_count")
    w = prod.load(REPO / "tests/integer_tensor_review/wire/protocol.py", "rank2_wire", prod.WIRE)
    prod.bind(REPO / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(REPO / "tests"))
    from half_logical.native import Memory
    a.output.mkdir(parents=True, exist_ok=False)
    witness = a.output / "oracle"
    witness.mkdir()
    prod.observe(REPO, witness, a.install_report, [])

    def session(path, name):
        s = w.Session(path, directory=a.output / name)
        count.initialize(prod, w, s, Memory, life)
        return s

    def out(s, token, expected, tag, parents):
        m = prod.meta(w, s, token)
        raw, node = prod.physical(s, Memory, token, m)
        assert (m["rank"], m["numel"]) == (expected.ndim, expected.numel())
        assert tuple(m["shape"][:expected.ndim]) == tuple(expected.shape)
        assert tuple(m["strides"][:expected.ndim]) == expected.stride(), (m, expected.stride())
        assert node[72] == tag and node[51] == node[5] == 0
        assert m["requires_grad"] == m["storage_offset"] == m["version"] == 0
        assert all(m["storage_id"] != p["storage_id"] and m["version_id"] != p["version_id"] for p in parents)
        want = bytes(expected.untyped_storage())
        assert raw == want, (tag, tuple(expected.shape), next((i for i, (x, y) in enumerate(zip(raw, want)) if x != y), None))
        gathered = bytearray()
        for start in range(0, max(1, expected.numel()), 1024):
            n = min(1024, expected.numel() - start)
            r = s.run([(98, token, start, n)])[0]
            assert r["value"] == n and len(r["payload"]) == n * 2
            gathered.extend(r["payload"])
        assert gathered == raw
        return sha(raw)

    positives, retained, refusals, frames = [], [], [], {}
    for tag, dtype, exp in ((5, torch.float16, 0x7c00), (6, torch.bfloat16, 0x7f80)):
        b, s = session(a.parent, f"prior-{tag}"), session(a.build / "heptatorch", f"native-{tag}")
        sentinel = [0, 0x8000, 1, 0x8001, exp - 1, exp, 0x8000 | exp,
                    exp + 1, 0x8000 | (exp + 1), exp + 3, 0x8000 | (exp + 3),
                    exp + 49, 0xffff]
        combos = [(r, c) for r in (1, 2, 3, 4, 5, 8, 16) for c in (1, 2, 7, 15, 16, 17, 31, 32, 33)]
        combos.extend([(7, 4681), (128, 256), (256, 128), (1, 32768)])
        cases = [(shape, [sentinel[i % len(sentinel)] for i in range(shape[0] * shape[1])])
                 for shape in combos]
        for lo in (0, 32768):
            cases.append(((128, 256), list(range(lo, lo + 32768))))
        for lo in range(0, 65536, 27):
            end = min(65536, lo + 27)
            # A bounded representative tail sample plus exhaustive vector words.
            if lo % 513 == 0:
                cases.append(((1, end - lo), list(range(lo, end))))
        for shape, words in cases:
            raw = pack(words)
            expected = torch.frombuffer(bytearray(raw), dtype=dtype).reshape(shape).abs()
            bx = prod.create(w, b, tag, shape, raw)
            b.error([(3, 26, bx)], 7)
            b.run([(41, bx)])
            x = prod.create(w, s, tag, shape, raw)
            meta = prod.meta(w, s, x)
            y = s.run([(3, 26, x)])[0]["value"]
            assert prod.meta(w, s, x) == meta and prod.physical(s, Memory, x, meta)[0] == raw
            s.run([(41, x)])
            positives.append([tag, shape, sha(raw), out(s, y, expected, tag, [meta])])
            s.run([(41, y)])

        for shape, words in [((), [sentinel[-1]]), ((0,), []), ((31,), sentinel * 2 + sentinel[:5]),
                             ((32,), sentinel * 2 + sentinel[:6]), ((33,), sentinel * 2 + sentinel[:7])]:
            raw = pack(words)
            ref = torch.frombuffer(bytearray(raw), dtype=dtype) if raw else torch.empty(0, dtype=dtype)
            expected = ref.reshape(shape).abs()
            hits = []
            for sess in (b, s):
                x = prod.create(w, sess, tag, shape, raw)
                m = prod.meta(w, sess, x)
                y = sess.run([(3, 26, x)])[0]["value"]
                hits.append(out(sess, y, expected, tag, [m]))
                sess.run([(41, x), (41, y)])
            assert hits[0] == hits[1]
            retained.append([tag, shape, hits[0]])

        for label, shape, size in (("rank3", (2, 2, 2), 8), ("empty-row", (0, 3), 0),
                                   ("empty-column", (3, 0), 0), ("over-cap", (3, 10923), 32769)):
            for sess in (b, s):
                x = prod.create(w, sess, tag, shape, pack([0x8000] * size))
                sess.error([(3, 26, x)], 7)
                sess.run([(41, x)])
            refusals.append([tag, label, shape])
        # A valid allocation followed by a stale-handle suffix must roll back.
        x = prod.create(w, s, tag, (2, 4), pack(sentinel[:8]))
        s.error([(3, 26, x), (3, 26, 0)], 1)
        s.run([(41, x)])

        # Preserve both the direct-Half constructor refusal and the independently
        # reachable permutation created by an F32 view followed by preserve cast.
        transpose = struct.pack("<10Q", 2, 3, 2, 0, 0, 1, 3, 0, 0, 0)
        for sess in (b, s):
            x = prod.create(w, sess, tag, (6,), pack(sentinel[:6]))
            sess.error([(111, x, w.Payload(transpose), 80)], 7)
            sess.run([(41, x)])
            x = sess.run([w.tensor((6,), [1, 2, 3, 4, 5, 6])])[0]["value"]
            v = sess.run([(111, x, w.Payload(transpose), 80)])[0]["value"]
            y = sess.run([(108, v, tag, 0, 0)])[0]["value"]
            m = prod.meta(w, sess, y)
            assert m["strides"][:2] == [1, 3]
            sess.error([(3, 26, y)], 7)
            sess.run([(41, x), (41, v), (41, y)])
        refusals.append([tag, "transpose", (3, 2)])

        old.finish(s, life, Memory)
        old.finish(b, life, Memory)
        frames[str(tag)] = [s.frames, b.frames]
    return {"status": "SCOPED_PASS", "native_sha256": sha(image), "source_sha256": sha(data),
            "locked_predecessor": PRIOR, "objects": first, "cases": positives, "retained": retained,
            "refusals": refusals, "frames": frames, "canonical_credit": False,
            "full_pytorch_rewrite_complete": False}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "parent-source", "build", "second-build", "install-report", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    result = main(a)
    (a.output / "result.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: val for key, val in result.items() if key not in ("objects", "cases")}, sort_keys=True))
