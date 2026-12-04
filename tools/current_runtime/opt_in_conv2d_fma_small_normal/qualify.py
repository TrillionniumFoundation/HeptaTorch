"""Real exact-bit qualification of the wider FMA Conv2d input interval."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import random
import struct
import tempfile

p = Path(__file__).resolve().parents[1] / "opt_in_conv2d_cpu_fma/qualify.py"
spec = importlib.util.spec_from_file_location("fma_parent", p)
parent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)

ELF = "ccdb77a31e31430604cdef0e419af8e8b6c413242930a09aa3ece672e93facbd"
SOURCE = "07e03f7cb51cc4ef159d01ce94b4ce1feb687bd847ce67a5043322da4fc096b8"


def run(binary, before, source, wheel, install, mode):
    import torch

    assert not os.environ.get("DNNL_MAX_CPU_ISA")
    assert os.environ.get("ONEDNN_MAX_CPU_ISA") == (None if mode == 0 else "AVX2")
    parent.lock(torch)
    dispatch = parent.verbose_kernel("jit:avx512_core" if mode == 0 else "jit:avx2")
    reference = parent.custody.verify_torch_custody(wheel, install, torch)
    assert hashlib.sha256(source.read_bytes()).hexdigest() == SOURCE
    raw, sha, measure = parent.custody.values, parent.custody.sha, parent.prior.measure
    ordinary_rng = random.Random(662171)
    new_rng = random.Random(537294)
    old_rows, new_rows, refusals = [], [], []
    with tempfile.TemporaryDirectory(prefix="heptatorch-conv-fma-small-") as temp:
        def bind(key, binary, digest):
            path = Path(temp, key)
            path.mkdir()
            return parent.wire.stage_executable(path, parent.wire.pinned_bytes(binary, digest, parent.wire.ELF_CAP))
        old, new = bind("parent", before, parent.ELF), bind("candidate", binary, ELF)
        for n in (2, 3):
            shapes = ((n, 2, 4, 4), (2, 2, 3, 3), (2,))
            shape = (n, 2, 2, 2)
            geom = (*shapes[:2], (1, 1), (0, 0), (1, 1), mode)

            def observe(name, ts, expanded):
                inputs = tuple(map(raw, ts))
                value, kernel = parent.rounding.observe(torch, *ts)
                assert kernel == "aten::mkldnn_convolution"
                expected = raw(value)
                after = measure(new, geom, inputs, shape, op=128)
                assert after["output"] == expected, (n, name, mode, parent.up.upstream.bits_differ(expected, after["output"])[:4])
                assert tuple(map(raw, ts)) == inputs
                if expanded:
                    prior = measure(old, geom, inputs, None, op=128, refusal=10)
                    assert any(2**-32 <= abs(f) < 2**-24 for q in inputs for (f,) in struct.iter_unpack("<f", q))
                else:
                    prior = measure(old, geom, inputs, shape, op=128)
                    assert prior == after, (n, name, "prior result/protocol changed")
                return {"n": n, "name": name, "input_sha256": list(map(sha, inputs)),
                        "output_sha256": sha(expected), "words": n*8,
                        "native_frames": after["native_frames"], "parent_frames": prior["native_frames"]}

            for name, ts in parent.samples(torch, n, ordinary_rng):
                old_rows.append(observe(name, ts, False))

            for index in range(32):
                ts = []
                for shape_in, count in zip(shapes, (n*32, 36, 2)):
                    words = [0, 0x80000000, 0x3f800000, 0xbf800000]
                    words += [(e << 23) | new_rng.randrange(1 << 23) | (sign << 31)
                              for e in range(95, 103) for sign in (0, 1)]
                    chosen = [new_rng.choice(words) for _ in range(count)]
                    data = bytearray(struct.pack("<" + "I"*count, *chosen))
                    ts.append(torch.frombuffer(data, dtype=torch.float32).reshape(shape_in))
                ts[0].reshape(-1)[0] = 2**-32 if index % 2 else -(2**-32)
                new_rows.append(observe(f"mixed-{index:02}", ts, True))

            for edge in (2**-32, -(2**-32), 2**-31, -(2**-31), 2**-25, -(2**-25)):
                ts = [torch.full(s, edge, dtype=torch.float32) for s in shapes]
                ts[1][:, 1].neg_()
                ts[2].zero_()
                new_rows.append(observe(f"cancel-{edge.hex()}", ts, True))

            for word in (0x2f7fffff, 0xaf7fffff, 1, 0x41000001, 0x7f800000, 0x7fc00000):
                inputs = [parent.base.previous.pack_values(s, 7) for s in shapes]
                inputs[0] = struct.pack("<I", word) + inputs[0][4:]
                after = measure(new, geom, tuple(inputs), None, op=128, refusal=10)
                prior = measure(old, geom, tuple(inputs), None, op=128, refusal=10)
                assert prior == after
                refusals.append({"n": n, "raw": f"{word:08x}", "frames": after["native_frames"]})

            inputs = tuple(parent.base.previous.pack_values(s, 7) for s in shapes)
            for op, g, target, kwargs in (
                (128, (*geom[:-1], 2), None, {"refusal": 10}),
                (128, geom, None, {"refusal": 7, "grad": (False, True, False)}),
                (127, (*geom[:-1], 1), None, {"refusal": 10}),
                (125, (*geom[:-1], 1), shape, {}),
                (126, (*geom[:-1], 1), shape, {}),
            ):
                prior = measure(old, g, inputs, target, op=op, **kwargs)
                after = measure(new, g, inputs, target, op=op, **kwargs)
                assert prior == after
                refusals.append({"n": n, "op": op, "guard": kwargs.get("refusal"),
                                 "frames": after["native_frames"]})
    return {"schema": "heptatorch.conv2d-fma-small-normal.v1", "status": "PASS_SCOPED",
            "mode": mode, "dispatch": dispatch, "reference": reference, "elf_sha256": ELF,
            "source_sha256": SOURCE, "parent_elf_sha256": parent.ELF,
            "old_cases": len(old_rows), "new_cases": len(new_rows),
            "old_words": sum(c["words"] for c in old_rows), "new_words": sum(c["words"] for c in new_rows),
            "old_rows": old_rows, "new_rows": new_rows, "guards_and_regressions": refusals,
            "canonical_runtime_changed": False, "full_pytorch_qualification": False}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ("binary", "before", "source", "wheel", "install"):
        cli.add_argument("--" + arg, type=Path, required=True)
    cli.add_argument("--mode", type=int, choices=(0, 1), required=True)
    print(json.dumps(run(**vars(cli.parse_args())), indent=2, sort_keys=True))
