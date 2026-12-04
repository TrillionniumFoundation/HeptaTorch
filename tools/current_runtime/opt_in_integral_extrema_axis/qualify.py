#!/usr/bin/env python3
"""Compare native per-axis integral amin/amax with the unchanged locked oracle."""
import argparse
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import struct
import sys

PRODUCT_HELPER = "63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5"
AXIS_CASES = "09dfb6f6e3fd491a4837f422fa9c913d011b6adea9c7973a25cc8c19291c63f8"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path, name, expected):
    assert sha(path) == expected, "qualification helper digest mismatch"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_output(w, prod, decoder, session, token, expected, dtype, independent):
    shape, stride = tuple(expected.shape), tuple(expected.stride())
    wanted = bytes(expected.untyped_storage())
    width = {1: 1, 2: 8}[dtype]
    meta = prod.meta(w, session, token)
    assert meta["rank"] == len(shape) and tuple(meta["shape"][:len(shape)]) == shape
    assert tuple(meta["strides"][:len(shape)]) == stride
    assert meta["numel"] == expected.numel() and meta["storage_bytes"] == len(wanted)
    assert meta["requires_grad"] == meta["storage_offset"] == meta["version"] == 0
    assert meta["storage_id"] not in {m["storage_id"] for m in independent}
    assert meta["version_id"] not in {m["version_id"] for m in independent}
    words = session.run([(98, token, 0, expected.numel())])[0]
    physical, node = prod.physical(session, decoder, token, meta)
    assert words["value"] == expected.numel() and words["payload"] == physical == wanted
    assert node[72] == dtype and node[51] == node[5] == 0
    info = session.run([(96, token, 0)])[0]
    assert struct.unpack("<4Q", info["payload"])[:2] == (dtype, width)
    return meta, wanted


def run_cases(a, prod, axes, w, decoder, torch):
    session = w.Session(a.candidate, directory=a.output / "candidate")
    rows = []
    for dtype, label, root_shape, values, view in axes.cases():
        root = torch.tensor(values, dtype={1: torch.bool, 2: torch.int64}[dtype]).reshape(root_shape).clone()
        x = torch.as_strided(root, *view) if view else root
        dimensions = list(range(-max(1, x.dim()), max(1, x.dim())))
        for dim, keep, mode in itertools.product(dimensions, (False, True), (0, 1)):
            operator = torch.amin if mode == 0 else torch.amax
            expected, refusal = None, None
            try:
                expected = operator(x, dim=dim, keepdim=keep)
            except IndexError as error:
                assert x.dim() > 0 and x.shape[dim] == 0
                refusal = {"exception": type(error).__name__, "message": str(error)}
            payload = prod.words(dtype, values)
            base = prod.create(w, session, dtype, root_shape, payload)
            token = prod.view_token(w, session, base, view)
            before = prod.meta(w, session, token)
            assert prod.physical(session, decoder, token, before)[0] == payload
            row = {"dtype": dtype, "case": label, "shape": tuple(x.shape),
                   "strides": tuple(x.stride()), "offset": x.storage_offset(),
                   "dim": dim, "keepdim": keep, "mode": mode,
                   "input_sha256": hashlib.sha256(payload).hexdigest()}
            if refusal:
                session.error([(131, token, dim, int(keep), mode)], 7)
                row.update({"status": "EXPECTED_EMPTY_AXIS_REFUSAL", "native_status": 7,
                            "torch_refusal": refusal, "complete_owner_unchanged": True})
            else:
                output = session.run([(131, token, dim, int(keep), mode)])[0]["value"]
                assert output not in (base, token)
                result_meta, raw = check_output(w, prod, decoder, session, output, expected, dtype, [before])
                row.update({"status": "MATCH", "output_shape": tuple(expected.shape),
                            "output_stride": tuple(expected.stride()), "output_count": expected.numel(),
                            "output_sha256": hashlib.sha256(raw).hexdigest()})
            assert prod.meta(w, session, token) == before
            assert prod.physical(session, decoder, token, before)[0] == payload
            assert bytes(root.untyped_storage()) == payload
            if view:
                session.run([(41, token)])
            session.run([(41, base)])
            if expected is not None:
                assert session.run([(98, output, 0, expected.numel())])[0]["payload"] == raw
                assert prod.physical(session, decoder, output, result_meta)[0] == raw
                session.run([(41, output)])
            rows.append(row)
    session.finish()
    return rows


def controls(a, prod, w, decoder, torch):
    session = w.Session(a.candidate, directory=a.output / "controls")
    source = prod.create(w, session, 2, (2, 3), prod.words(2, (2, -3, 5, 7, 11, -13)))
    refused = 0
    for dim in (2, -3, -(1 << 63), (1 << 63) - 1):
        session.error([(131, source, dim, 0, 0)], 7)
        refused += 1
    for keep in (2, (1 << 64) - 1):
        session.error([(131, source, -1, keep, 1)], 7)
        refused += 1
    for mode in (2, (1 << 64) - 1):
        session.error([(131, source, -1, 0, mode)], 7)
        refused += 1
    for offset in range(5, 8):
        packet = [131, source, 0, 0, 0, 0, 0, 0]
        packet[offset] = 1
        session.error([tuple(packet)], 7)
        refused += 1
    scalar = prod.create(w, session, 2, (), prod.words(2, (-7,)))
    for dim in (1, -2):
        session.error([(131, scalar, dim, 0, 1)], 7)
        refused += 1
    session.run([(41, scalar)])
    for invalid in (0, 1, scalar):
        session.error([(131, invalid, 0, 0, 0)], 1)
        refused += 1
    for requires in (0, 1):
        floating = session.run([w.tensor((2,), (1.25, 2.5), requires)])[0]["value"]
        session.error([(131, floating, 0, 0, 0)], 7)
        refused += 1
        session.run([(41, floating)])
    for dtype, width in ((4, 8), (5, 2), (6, 2)):
        floating = prod.create(w, session, dtype, (2,), bytes(width * 2))
        session.error([(131, floating, 0, 0, 1)], 7)
        refused += 1
        session.run([(41, floating)])
    # A successful native allocation and a rejected suffix are one transaction.
    # The following identical first command must succeed after complete rollback.
    session.error([(131, source, 0, 1, 0), (131, source, 2, 0, 1)], 7)
    refused += 1
    root = torch.tensor([[2, -3, 5], [7, 11, -13]], dtype=torch.int64)
    first = torch.amin(root, 0, True)
    second = torch.amax(first, -1, False)
    third = torch.prod(second, 0, False)
    mixed = session.run([(131, source, 0, 1, 0), (131, w.reference(1), -1, 0, 1),
                         (130, w.reference(2), 0, 0), (98, w.reference(3), 0, third.numel())])
    assert mixed[3]["payload"] == bytes(third.untyped_storage())
    predecessors = [prod.meta(w, session, source)]
    for row, expected in zip(mixed[:3], (first, second, third)):
        meta, raw = check_output(w, prod, decoder, session, row["value"], expected, 2, predecessors)
        predecessors.append(meta)
    session.run([(41, source), (41, mixed[0]["value"]), (41, mixed[1]["value"])])
    assert prod.physical(session, decoder, mixed[2]["value"], predecessors[-1])[0] == raw
    session.run([(41, mixed[2]["value"])])
    session.finish()
    return {"state_preserving_refusals": refused, "same_frame_native_result_references": 3,
            "successful_prefix_invalid_suffix_rollback": True, "post_rollback_recovery": True}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "candidate", "install-report", "output"):
        p.add_argument("--" + name, required=True, type=lambda value: Path(value).resolve())
    a = p.parse_args()
    assert not sys.flags.optimize
    initial_sha = sha(a.candidate)
    a.output.mkdir(parents=True, exist_ok=False)
    helper = a.repository / "tools/current_runtime/opt_in_integral_prod/qualify.py"
    prod = load(helper, "extrema_product_helpers", PRODUCT_HELPER)
    axes = load(a.repository / "tools/current_runtime/opt_in_integral_prod_axis/qualify.py", "extrema_axis_cases", AXIS_CASES)
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "extrema_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    _, provenance = prod.observe(a.repository, a.output, a.install_report, [])
    import torch
    rows = run_cases(a, prod, axes, w, Memory, torch)
    guards = controls(a, prod, w, Memory, torch)
    assert sha(a.candidate) == initial_sha
    receipts = [json.loads((a.output / name / "transport.json").read_text()) for name in ("candidate", "controls")]
    for receipt in receipts:
        assert receipt["exit_code"] == 0 and receipt["responses_before_stdin_eof"]
        assert receipt["executable_sha256"] == initial_sha
    report = {"status": "SCOPED_PASS", "candidate_sha256": initial_sha,
              "native_executed": True, "pytorch_executed": True, "oracle_checks": provenance,
              "canonical_credit": False, "cases": len(rows), "controls": guards,
              "matched_outputs": sum(row["status"] == "MATCH" for row in rows),
              "empty_axis_refusals": sum(row["status"] == "EXPECTED_EMPTY_AXIS_REFUSAL" for row in rows),
              "source_case_families": len(list(axes.cases())),
              "view_cases": sum(row["case"] not in ("dense", "empty-axis-identity", "overflow-and-identity") for row in rows),
              "empty_outputs": sum(row.get("output_count") == 0 for row in rows),
              "physical_storage_compared": True, "fresh_storage_and_version": True,
              "input_unchanged": True, "outputs_survive_input_release": True,
              "frames": sum(receipt["frames"] for receipt in receipts),
              "requests_sha256": sha(a.output / "candidate/requests.frames.bin"),
              "responses_sha256": sha(a.output / "candidate/responses.frames.bin"),
              "control_requests_sha256": sha(a.output / "controls/requests.frames.bin"),
              "control_responses_sha256": sha(a.output / "controls/responses.frames.bin"),
              "qualifier_sha256": sha(__file__), "helper_sha256": sha(helper), "rows": rows}
    (a.output / "qualification.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "rows"}, sort_keys=True))


if __name__ == "__main__":
    main()
