#!/usr/bin/env python3
"""Execute scalar64 SGD protocol rejection, recovery, and atomic-frame checks."""
import argparse
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import struct
import sys

OPCODE = 61130


def word(value):
    return struct.unpack("<Q", struct.pack("<d", value))[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--bindings", type=Path, default=Path(__file__).resolve().parents[3] / "bindings/python")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(args.bindings.resolve()))
    import heptatorch as ht

    observations = []
    report = {"schema": "heptatorch.sgd-f64-scalar64-protocol.v1", "status": "RUNNING", "observations": observations,
              "binary_sha256": hashlib.sha256(args.binary.read_bytes()).hexdigest(),
              "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "client_sha256": {str(path.relative_to(args.bindings)): hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in sorted(args.bindings.glob("heptatorch/*.py"))}}

    def snapshot(tensors):
        return [{"metadata": asdict(t.metadata()), "bytes": t.to_bytes().hex()} for t in tensors]

    try:
        with ht.TensorSession(args.binary, trace_directory=args.output / "session") as session:
            p64 = session.tensor([1.0, 2.0], dtype=ht.float64, requires_grad=True)
            g64 = session.tensor([1.0, 1.0], dtype=ht.float64)
            p64.grad = g64
            p32 = session.tensor([3.0, 4.0], dtype=ht.float32, requires_grad=True)
            g32 = session.tensor([1.0, 1.0], dtype=ht.float32)
            p32.grad = g32
            stale = session.tensor([0.0], dtype=ht.float64)
            stale_handle = stale._handle
            stale.release()
            computed = p64 * 2.0
            good = [OPCODE, 1, p64._handle, word(0.125), 0, 0, 0, 0]
            negatives = []
            for version in (0, 2):
                command = good.copy()
                command[1] = version
                negatives.append(("schema-" + str(version), command, 7))
            for field in range(4, 8):
                command = good.copy()
                command[field] = 1
                negatives.append(("reserved-" + str(field), command, 7))
            for label, raw in (("nan", 0x7ff8000000000001), ("infinity", word(float("inf"))),
                               ("negative-infinity", word(-float("inf"))), ("negative", word(-0.1)),
                               ("negative-subnormal", 0x8000000000000001)):
                command = good.copy()
                command[3] = raw
                negatives.append(("rate-" + label, command, 7))
            for label, handle, status in (("float32", p32._handle, 7), ("invalid-handle", 0, 1),
                                          ("stale-handle", stale_handle, 1), ("nonleaf", computed._handle, 5)):
                command = good.copy()
                command[2] = handle
                negatives.append((label, command, status))
            for label, command, status in negatives:
                before = snapshot((p64, p32))
                try:
                    session.native.request([command])
                except ht.NativeError as error:
                    assert error.status == status, (label, error.status, status)
                else:
                    raise AssertionError("invalid command accepted: " + label)
                assert snapshot((p64, p32)) == before, label + " changed state"
                session.audit()
                observations.append({"case": label, "status": "PASS", "expected_error": status,
                                     "state_unchanged": True, "session_recovered": True})

            rate32 = struct.unpack("<I", struct.pack("<f", 0.25))[0]
            invalid = [OPCODE, 1, stale_handle, word(0.125)]
            for label, commands in (("mixed-frame-rollback", [(9, p32._handle, rate32), invalid]),
                                    ("wide-frame-rollback", [good, invalid])):
                before = snapshot((p64, p32))
                try:
                    session.native.request(commands)
                except ht.NativeError as error:
                    assert error.status == 1, (label, error.status)
                else:
                    raise AssertionError("atomic invalid frame accepted")
                assert snapshot((p64, p32)) == before, label + " changed state"
                session.audit()
                observations.append({"case": label, "status": "PASS", "state_unchanged": True})

            for label, rate, disable, missing, empty in (
                ("full-precision", 0.1, False, False, False),
                ("tiny-rate", 1e-300, False, False, False),
                ("large-rate", 1e100, False, False, False),
                ("zero-rate", 0.0, False, False, False),
                ("negative-zero-rate", -0.0, False, False, False),
                ("requires-grad-disabled", 0.125, True, False, False),
                ("missing-gradient", 0.125, False, True, False),
                ("defined-empty-gradient", 0.125, False, False, True),
            ):
                parameter = session.tensor([] if empty else [0.0], dtype=ht.float64, requires_grad=True)
                gradient = session.tensor([] if empty else [1.0], dtype=ht.float64)
                if not missing:
                    parameter.grad = gradient
                if disable:
                    parameter.requires_grad_(False)
                before = parameter.metadata()
                response = session.native.command(OPCODE, 1, parameter._handle, word(rate))
                assert response.value == 1 and not response.payload, label
                after = parameter.metadata()
                assert after.version == before.version + int(not missing), label
                expected = b"" if empty else struct.pack("<d", -rate if not missing and rate != 0.0 else 0.0)
                assert parameter.to_bytes() == expected, (label, parameter.to_bytes().hex(), expected.hex())
                assert after.storage_id == before.storage_id and after.version_id == before.version_id, label
                observations.append({"case": label, "status": "PASS", "output": expected.hex(),
                                     "version_increment": int(not missing)})
            session.audit()
        terminal = json.loads((args.output / "session/transport.json").read_text())
        assert terminal["exit_code"] == 0 and terminal["clean_eof"], terminal
        report.update(status="PASS", passed=len(observations), failed=0)
    except Exception as error:
        report.update(status="FAIL", error=repr(error), passed=len(observations))
        raise
    finally:
        (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "passed", "binary_sha256")}, sort_keys=True))


if __name__ == "__main__":
    main()
