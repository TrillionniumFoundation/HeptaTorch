#!/usr/bin/env python3
"""Preserve common1093 controls with explicit rounding-gradient successors."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMMON = "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
OWNER = "9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f"
LIFE = "651a647df22f60576993488ffa4269f2b6beac23d92f5a19b7403516c3897ab8"
PARENT848 = "7c694aa22f70e7d9ed4f044fce73ad0e56d730b37fd8a38b3c5a3cd4a8165157"
SUCCESSORS = {19: "trunc", 20: "floor", 21: "ceil"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name, expected):
    if sha(path.read_bytes()) != expected:
        raise ValueError("common control dependency changed: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def controls(wire, session, torch, square_autograd=True):
    """Run every original request recipe; map only grad ops19..21 to success."""
    common = load(HERE.parent / "unified_cpu/qualify.py", "successor_common_original", COMMON)
    life = load(HERE.parent / "opt_in_count_nonzero/lifecycle.py", "successor_common_life", LIFE)
    if sha((ROOT / "tests/half_logical/native.py").read_bytes()) != OWNER:
        raise ValueError("original physical owner decoder changed")
    sys.path.insert(0, str(ROOT / "tests"))
    from half_logical.native import Memory
    if not session.owner()["length"]:
        warm = session.run([wire.tensor((0,), [])])[0]["value"]
        session.run([(41, warm)])
    baseline = life.counts(session.owner(), Memory)
    owner_directory = session.directory / "common-successor-owners" if session.directory else None

    def capture():
        owner = session.owner()
        result = {"sha256": sha(owner["bytes"]), "length": owner["length"],
                  "counts": life.counts(owner, Memory)}
        if owner_directory:
            result["physical_capture"] = life.save_owner(owner_directory, owner)
        return result

    def meta(token):
        return wire.meta(session.run([(13, token)])[0])

    def unchanged(token, original, data):
        assert meta(token) == original
        assert common.physical(session, Memory, token, original)[0] == data

    requests, successors = [], []
    x = session.run([wire.tensor((2, 2), [1, -2, 3, -4], requires=1)])[0]["value"]
    leaf = torch.tensor([[1.0, -2.0], [3.0, -4.0]], requires_grad=True)
    original_meta = meta(x)
    original_raw = bytes(leaf.untyped_storage())
    assert common.physical(session, Memory, x, original_meta)[0] == original_raw
    for op in common.UNARY:
        request = wire.packet([(3, op, x)])
        success = op in SUCCESSORS or op == 16 and square_autograd
        if success:
            expected = getattr(torch.ops.aten, common.UNARY[op]).default(leaf)
            expected.backward(torch.ones_like(expected))
            before = capture()
            # This is the unchanged original single-command request.
            status, records = wire.parse(session.exchange(request))
            assert status == 0 and len(records) == 1 and records[0]["opcode"] == 3
            y = records[0]["value"]
            output_meta = common.observe(wire, session, Memory, y, expected, [original_meta])
            seed = session.run([wire.tensor((2, 2), [1, 1, 1, 1])])[0]["value"]
            assert session.run([(29, y, seed)])[0]["value"] == 1
            assert session.run([(11, x)])[0]["payload"] == bytes(leaf.grad.untyped_storage())
            unchanged(x, original_meta, original_raw)
            after_backward = capture()
            session.run([(41, y), (41, seed)])
            after_release = capture()
            if op in SUCCESSORS:
                # Verify the same original input on a successful prefix that
                # must disappear when the second record has an invalid token.
                session.error([(3, op, x), (3, op, 0)], 1)
                unchanged(x, original_meta, original_raw)
                assert session.run([(11, x)])[0]["payload"] == bytes(leaf.grad.untyped_storage())
                successors.append({"operation": op, "name": SUCCESSORS[op],
                                   "request_hex": request.hex(), "original_expected_status": 5,
                                   "successor_status": 0, "output_metadata": output_meta,
                                   "output_sha256": sha(bytes(expected.untyped_storage())),
                                   "gradient_sha256": sha(bytes(leaf.grad.untyped_storage())),
                                   "before": before, "after_backward": after_backward,
                                   "after_output_release": after_release,
                                   "input_storage_metadata_and_version_unchanged": True,
                                   "prefix_failure_whole_owner_rollback": True})
        else:
            session.error([(3, op, x)], 5)
            unchanged(x, original_meta, original_raw)
        requests.append({"family": "gradient", "operation": op,
                         "request_hex": request.hex(), "status": 0 if success else 5})
    session.run([(41, x)])
    stale = session.run([wire.tensor((2,), [1, 2])])[0]["value"]
    session.run([(41, stale)])
    for op in (16, 19, 22, 23, 24, 25):
        session.error([(3, op, stale)], 1)
        requests.append({"family": "stale", "operation": op,
                         "request_hex": wire.packet([(3, op, stale)]).hex(), "status": 1})
    x = session.run([wire.tensor((2, 2), [1, -2, 3, -4])])[0]["value"]
    view = session.run([(6, x, 0, 1)])[0]["value"]
    for op in common.UNARY:
        session.error([(3, op, view)], 7)
        requests.append({"family": "strided-F32", "operation": op,
                         "request_hex": wire.packet([(3, op, view)]).hex(), "status": 7})
    session.run([(41, view), (41, x)])
    typed = common.create(wire, session, 2, (2,), common.raw_words(2, (1, 2)))
    floating = session.run([wire.tensor((2,), [1, -2])])[0]["value"]
    for left, right in ((typed, typed), (typed, floating), (floating, typed)):
        session.error([(2, 16, left, right)], 4)
        requests.append({"family": "copysign-dtype", "request_hex": wire.packet([(2, 16, left, right)]).hex(), "status": 4})
    session.run([(41, typed), (41, floating)])
    terminal = life.counts(session.owner(), Memory)
    assert terminal["valid_descriptors"] == baseline["valid_descriptors"] == 0
    assert all(terminal["live_objects"][i] == baseline["live_objects"][i] == 0 for i in (0, 2, 3, 6))
    assert len(requests) == 23 and len(successors) == 3
    return {"schema": "heptatorch.common-rounding-control-successors.v1",
            "original_controls_source_sha256": COMMON, "original_request_recipes": requests,
            "original_requests_executed": 23, "gradient_refusals": 4 - int(square_autograd),
            "gradient_numerical_successors": successors, "gradient_successor_count": 3,
            "stale_handle_refusals": 6, "strided_float_refusals": 7,
            "wrong_copysign_dtype_refusals": 3, "square_autograd_checked": square_autograd,
            "whole_owner_rollback_checked": True, "new_prefix_rollback_controls": 3,
            "original_F64_controls_in_this_function": 0,
            "terminal_counts": terminal, "owner_input_and_lifetime_checks": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-source", "source-reviewer", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--source-reviewer-sha256", required=True)
    a = parser.parse_args()
    assert not sys.flags.optimize
    a.output.mkdir(parents=True, exist_ok=False)
    report = {"schema": "heptatorch.common-expanded-qualification.v1", "status": "RUNNING",
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    session, rows = None, []
    try:
        assert sha(a.parent_source.read_bytes()) == PARENT848
        assert len(a.source_reviewer_sha256) == 64
        reviewer = load(a.source_reviewer, "common_complete_source_reviewer", a.source_reviewer_sha256)
        source = reviewer.source_report(a.parent_source.read_bytes(), (a.build / "runtime.hepta").read_bytes())
        assert source["functions"] == 858 and source["source_sha256"] == sha((a.build / "runtime.hepta").read_bytes())
        common = load(a.repository / "tools/current_runtime/unified_cpu/qualify.py", "common_original_1093", COMMON)
        built, bound = common.admit_build(a.repository, a.build)
        assert built["functions"] == 858 and built["source_sha256"] == source["source_sha256"]
        for path in (Path(__file__), a.parent_source, a.source_reviewer, a.install_report,
                     a.repository / "tools/current_runtime/unified_cpu/qualify.py",
                     a.repository / "tests/pytorch_oracle.py",
                     a.repository / "tests/integer_tensor_review/wire/protocol.py",
                     a.repository / "tests/integer_tensor_review/wire/owner_client.py",
                     a.repository / "tests/half_logical/native.py",
                     a.repository / "compatibility/pytorch-oracle-lock.json",
                     a.repository / "compatibility/upstream-lock.json",
                     a.repository / "tools/current_runtime/opt_in_count_nonzero/lifecycle.py"):
            bound[path] = path.read_bytes()
        torch, provenance = common.oracle(a.repository, a.output, a.install_report)
        wire = common.load("common_expanded_wire", a.repository / "tests/integer_tensor_review/wire/protocol.py")
        sys.path.insert(0, str(a.repository / "tests"))
        from half_logical.native import Memory
        session = wire.Session(a.build / "heptatorch", directory=a.output / "native")
        for label, exercise in (("unary", common.exercise_unary), ("copysign", common.exercise_copysign),
                                ("integral", common.exercise_integral)):
            exercise(torch, wire, session, Memory, rows)
            print(json.dumps({"phase": label, "cases_completed": len(rows), "frames": session.frames}), flush=True)
        guards = controls(wire, session, torch, True)
        assert len(rows) == 1093 and sum(row["elements"] for row in rows) == 95351
        session.finish()
        transport = json.loads((a.output / "native/transport.json").read_bytes())
        assert transport["exit_code"] == 0 and transport["responses_before_stdin_eof"]
        assert transport["executable_sha256"] == built["native_sha256"]
        assert all(path.read_bytes() == raw for path, raw in bound.items())
        assert common.admit_build(a.repository, a.build)[0] == built
        assert reviewer.source_report(a.parent_source.read_bytes(), (a.build / "runtime.hepta").read_bytes()) == source
        report.update(status="SCOPED_PASS", cases=len(rows), elements=95351,
                      native_sha256=built["native_sha256"], source_admission=source,
                      source_reviewer_sha256=a.source_reviewer_sha256,
                      source_sha256=built["source_sha256"], native_executed=True, pytorch_executed=True,
                      oracle_checks=provenance["checks"], controls=guards, frames=transport["frames"],
                      source_pins={str(path): sha(raw) for path, raw in bound.items()},
                      requests_sha256=sha((a.output / "native/requests.frames.bin").read_bytes()),
                      responses_sha256=sha((a.output / "native/responses.frames.bin").read_bytes()))
    except BaseException as error:
        report.update(status="FAIL", error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        if session is not None and session.input is not None:
            try:
                session.finish()
            except BaseException as error:
                report["cleanup_error"] = str(error)
        report["rows"] = rows
        (a.output / "qualification.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "cases", "elements", "frames", "native_sha256")}, sort_keys=True))


if __name__ == "__main__":
    main()
