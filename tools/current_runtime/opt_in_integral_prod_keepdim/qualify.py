#!/usr/bin/env python3
"""Actual Torch differential and exact #112 route replay for keepdim product."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "opt_in_integral_prod_last"
CANDIDATE = "c3e3830ade166d895326ee3dad0460a334284a3cc5ee5cac192c30230a09627a"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def last_module():
    p = OLD / "qualify.py"
    assert sha(p) == "968a482b8318fdc2527c6f5fc854bf8c575c03874149dec957ed82870d131939"
    spec = importlib.util.spec_from_file_location("parent_last_prod", p)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "candidate", "parent", "extrema", "install-report", "output"):
        ap.add_argument("--" + name, required=True, type=lambda p: Path(p).resolve())
    a = ap.parse_args()
    assert not sys.flags.optimize
    last = last_module()
    for path, digest in ((a.parent, last.CANDIDATE), (a.extrema, last.PARENT), (a.candidate, CANDIDATE)):
        assert sha(path) == digest
    ref = OLD / "qualification.json"
    assert sha(ref) == "3ae709d1f43b301858d09284b4d60bf7c444c6b43d337cd7a945648bc82028ee"
    a.output.mkdir(parents=True, exist_ok=False)
    extrema = last.verified_import(HERE.parent / "opt_in_integral_extrema/qualify.py")
    prod = extrema.original(HERE.parent / "opt_in_integral_prod/qualify.py")
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "keepdim_wire", prod.WIRE)
    sys.path.insert(0, str(a.repository / "tests"))
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    from half_logical.native import Memory
    import torch

    old_run = a.output / "prior-axis"
    old_run.mkdir()
    replay = last.exercise(SimpleNamespace(repository=a.repository, output=old_run, install_report=a.install_report,
                                           candidate=a.candidate, parent=a.extrema), prod, w, Memory)
    original = json.loads(ref.read_bytes())
    assert all(original[k] == json.loads(json.dumps(v)) for k, v in replay.items())

    inputs = list(prod.make_cases())
    geometries = [(1,), (0,), (2, 0), (0, 3), (2, 0, 3), (2, 3, 0), (2, 3, 1), (2, 3, 4, 0),
                  (0, 3, 2, 5), (2, 0, 0, 4), (1, 2, 3, 1), (17, 257)]
    for dtype in (1, 2):
        for shape in geometries:
            values = tuple((i % 7) != 2 if dtype == 1 else 3 - 2 * (i % 7)
                           for i in range(math.prod(shape)))
            inputs.append((dtype, "keepdim-geometry", shape, values, None))
    obs = a.output / "keepdim"
    obs.mkdir()
    _, provenance = prod.observe(a.repository, obs, a.install_report, inputs)
    s = w.Session(a.candidate, directory=obs / "candidate")
    p = w.Session(a.parent, directory=obs / "parent")
    rows = []
    for dtype, label, root_shape, values, view in inputs:
        root = torch.tensor(values, dtype={1: torch.bool, 2: torch.int64}[dtype]).reshape(root_shape).clone()
        x = torch.as_strided(root, *view) if view else root
        expected = torch.ops.aten.prod.dim_int(x, -1, True)
        raw = bytes(expected.untyped_storage())
        assert expected.dtype == torch.int64 and expected.untyped_storage()._cdata != root.untyped_storage()._cdata
        payload = prod.words(dtype, values)
        base = prod.create(w, s, dtype, root_shape, payload)
        inp = prod.view_token(w, s, base, view)
        p_base = prod.create(w, p, dtype, root_shape, payload)
        p_inp = prod.view_token(w, p, p_base, view)
        p.error([(3, 26, p_inp)], 7)
        old = prod.meta(w, s, inp)
        assert prod.physical(s, Memory, inp, old)[0] == payload
        token = s.run([(3, 26, inp)])[0]["value"]
        assert token not in {inp, base}
        md = last.compare(w, Memory, prod, s, token, raw, tuple(expected.shape), tuple(expected.stride()),
                          expected.numel(), [old])
        assert prod.meta(w, s, inp) == old and prod.physical(s, Memory, inp, old)[0] == payload
        if view:
            s.run([(41, inp)])
            p.run([(41, p_inp)])
        s.run([(41, base)])
        p.run([(41, p_base)])
        assert prod.physical(s, Memory, token, md)[0] == raw
        s.run([(41, token)])
        rows.append({"case": label, "dtype": dtype, "input_shape": tuple(x.shape),
                     "input_words": x.numel(), "output_shape": tuple(expected.shape),
                     "output_stride": tuple(expected.stride()), "output_words": expected.numel(),
                     "sha256": hashlib.sha256(raw).hexdigest()})
    for session in (s, p):
        f = session.run([w.tensor((2,), (1.0, -2.0))])[0]["value"]
        stale = prod.create(w, session, 2, (), prod.words(2, (3,)))
        session.run([(41, stale)])
        session.error([(3, 26, f)], 4)
        session.error([(3, 26, stale)], 1)
        session.error([(3, 26, 1)], 1)
        session.run([(41, f)])
        session.finish()
    logs = obs / "candidate"
    tr = json.loads((logs / "transport.json").read_bytes())
    assert tr["exit_code"] == 0 and tr["responses_before_stdin_eof"] is True
    result = {"status": "SCOPED_PASS", "canonical_credit": False, "candidate_sha256": CANDIDATE,
              "prior_axis_replay_cases": replay["cases"], "prior_axis_transport_exact": True,
              "parent_sha256": last.CANDIDATE, "oracle_checks": provenance, "cases": len(rows),
              "parent_refusals": len(rows), "view_cases": sum(x[-1] is not None for x in inputs),
              "empty_output_cases": sum(row["output_words"] == 0 for row in rows),
              "identity_output_cases": sum(not row["input_words"] and row["output_words"] > 0 for row in rows),
              "input_words": sum(row["input_words"] for row in rows),
              "output_words": sum(row["output_words"] for row in rows),
              "negative_controls_per_image": 3, "frames": tr["frames"],
              "requests_sha256": sha(logs / "requests.frames.bin"),
              "responses_sha256": sha(logs / "responses.frames.bin"), "rows": rows}
    (a.output / "qualification.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, sort_keys=True))


if __name__ == "__main__":
    main()
