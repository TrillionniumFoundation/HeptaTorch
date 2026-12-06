#!/usr/bin/env python3
"""Replay the #119 last-axis keepdim families through the common opcode 130."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "opt_in_integral_prod_axis"))
from qualify import check_output, load, sha

LEGACY_REPORT = "e676f2ed81892b67379ea9a19dcf863d4576a69a83c96ec7e186cbb728e1336a"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "install-report", "legacy-report", "output"):
        parser.add_argument("--" + name, required=True, type=lambda p: Path(p).resolve())
    a = parser.parse_args()
    if not __debug__:
        parser.error("do not disable verification assertions")
    assert sha(a.legacy_report) == LEGACY_REPORT
    historical = json.loads(a.legacy_report.read_bytes())
    candidate = a.build / "heptatorch"
    native = sha(candidate)
    build = json.loads((a.build / "build.json").read_bytes())
    assert build["native_sha256"] == native
    a.output.mkdir(parents=True, exist_ok=False)
    prod = load(a.repository / "tools/current_runtime/opt_in_integral_prod/qualify.py", "legacy_product")
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "legacy_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    inputs = list(prod.make_cases())
    geometries = [(1,), (0,), (2, 0), (0, 3), (2, 0, 3), (2, 3, 0), (2, 3, 1),
                  (2, 3, 4, 0), (0, 3, 2, 5), (2, 0, 0, 4), (1, 2, 3, 1), (17, 257)]
    for dtype in (1, 2):
        for shape in geometries:
            words = tuple((i % 7) != 2 if dtype == 1 else 3 - 2 * (i % 7)
                          for i in range(math.prod(shape)))
            inputs.append((dtype, "keepdim-geometry", shape, words, None))
    _, provenance = prod.observe(a.repository, a.output, a.install_report, inputs)
    import torch
    session = w.Session(candidate, directory=a.output / "native")
    rows = []
    for dtype, label, root_shape, values, view in inputs:
        root = torch.tensor(values, dtype={1: torch.bool, 2: torch.int64}[dtype]).reshape(root_shape).clone()
        x = torch.as_strided(root, *view) if view else root
        expected = torch.ops.aten.prod.dim_int(x, -1, True)
        payload = prod.words(dtype, values)
        assert bytes(root.untyped_storage()) == payload
        base = prod.create(w, session, dtype, root_shape, payload)
        inp = prod.view_token(w, session, base, view)
        old = prod.meta(w, session, inp)
        assert prod.physical(session, Memory, inp, old)[0] == payload
        # Legacy 3/26 is not a product route on the common image.
        session.error([(3, 26, inp)], 7)
        token = session.run([(130, inp, -1, 1)])[0]["value"]
        assert token not in {inp, base}
        md, raw = check_output(w, prod, Memory, session, token, expected, [old])
        assert prod.meta(w, session, inp) == old and prod.physical(session, Memory, inp, old)[0] == payload
        if view:
            session.run([(41, inp)])
        session.run([(41, base)])
        assert prod.physical(session, Memory, token, md)[0] == raw
        assert session.run([(98, token, 0, expected.numel())])[0]["payload"] == raw
        session.run([(41, token)])
        rows.append({"case": label, "dtype": dtype, "input_shape": list(x.shape),
                     "input_words": x.numel(), "output_shape": list(expected.shape),
                     "output_stride": list(expected.stride()), "output_words": expected.numel(),
                     "sha256": hashlib.sha256(raw).hexdigest()})
    session.finish()
    assert len(rows) == 143 and rows == historical["rows"]
    assert sha(candidate) == native
    logs = a.output / "native"
    tr = json.loads((logs / "transport.json").read_bytes())
    assert tr["exit_code"] == 0 and tr["responses_before_stdin_eof"] and tr["executable_sha256"] == native
    result = {"status": "SCOPED_PASS", "canonical_credit": False, "candidate_sha256": native,
              "build_sha256": sha(a.build / "build.json"), "legacy_report_sha256": LEGACY_REPORT,
              "legacy_rows_exact": True, "legacy_wire_compatible": False,
              "legacy_product_refusals": len(rows), "cases": len(rows),
              "view_cases": sum(x[-1] is not None for x in inputs),
              "empty_outputs": sum(row["output_words"] == 0 for row in rows),
              "identity_outputs": sum(not row["input_words"] and row["output_words"] > 0 for row in rows),
              "output_words": sum(row["output_words"] for row in rows),
              "oracle_checks": provenance, "frames": tr["frames"],
              "requests_sha256": sha(logs / "requests.frames.bin"),
              "responses_sha256": sha(logs / "responses.frames.bin"), "rows": rows}
    (a.output / "qualification.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, sort_keys=True))


if __name__ == "__main__":
    main()
