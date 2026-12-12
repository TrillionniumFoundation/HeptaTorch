#!/usr/bin/env python3
"""Finite legacy regressions with live independently owned rank-N tensors."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
WIRE = ROOT / "tests/differentiable_view_native_review/protocol.py"
WIRE_SHA = "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
CLIENT_SHA = "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"


def need(ok, label):
    if not ok:
        raise AssertionError(label)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def words(raw):
    need(len(raw) % 8 == 0, "whole u64 payload")
    return list(struct.unpack("<" + "Q" * (len(raw) // 8), raw))


def c_strides(shape):
    answer = [0] * len(shape)
    product = 1
    for index in range(len(shape) - 1, -1, -1):
        answer[index] = product
        product *= max(shape[index], 1)
    return answer


def bind_build(executable):
    binary = executable.read_bytes()
    build_raw = (executable.parent / "build.json").read_bytes()
    source = (executable.parent / "runtime.hepta").read_bytes()
    build = json.loads(build_raw)
    need(build["status"] == "PASS_NATIVE_BUILD_ONLY", "successful complete cold build required")
    need(build["native_sha256"] == sha(binary) and build["source_sha256"] == sha(source),
         "same complete source and native image as actual cold build")
    need(len(build["units"]) == 26 and all(row["compiler_exit"] == 0 for row in build["units"]),
         "all26 genuine native compiler results required")
    return dict(executable=str(executable), native_sha256=sha(binary), source_sha256=sha(source),
                build_report_sha256=sha(build_raw), functions=build["functions"], native_objects=26)


class Case:
    def __init__(self, wire, executable, directory, extended):
        self.wire = wire
        self.directory = directory
        directory.mkdir()
        self.session = wire.Session(executable, directory=directory / "transport")
        self.extended = extended
        self.rows = []
        self.semantic = []
        self.checks = 0
        self.high = []
        self.snapshots = []
        self.stage = "setup"

    def eq(self, actual, expected, label):
        self.checks += 1
        need(actual == expected, (self.stage, label, actual, expected))

    def one(self, *command, expected_status=0):
        before = self.session.owner() if expected_status else None
        request = self.wire.packet([command])
        response = self.session.exchange(request)
        status, records = self.wire.parse(response)
        item = dict(stage=self.stage, opcode=command[0], status=status,
                    request_sha256=sha(request), response_sha256=sha(response))
        self.rows.append(item)
        self.eq(status, expected_status, "frame status")
        if status:
            self.eq(records, [], "refused frame has no published result")
            after = self.session.owner()
            self.eq(after, before, "complete original Owner retained on refusal")
            item.update(rollback_bytes=before["length"], owner_sha256=sha(before["bytes"]),
                        before_owner={"pointer": before["pointer"], "length": before["length"],
                                      "sha256": sha(before["bytes"])},
                        after_owner={"pointer": after["pointer"], "length": after["length"],
                                     "sha256": sha(after["bytes"])})
            owners = self.directory / "owners"
            owners.mkdir(exist_ok=True)
            owner_file = owners / (item["owner_sha256"] + ".bin.gz")
            if not owner_file.exists():
                owner_file.write_bytes(gzip.compress(before["bytes"], mtime=0))
            return None
        self.eq(len(records), 1, "one response")
        self.eq(records[0]["opcode"], command[0], "response opcode")
        item.update(value=records[0]["value"], payload_hex=records[0]["payload"].hex())
        return records[0]

    def make(self, *command):
        return self.one(*command)["value"]

    def tensor(self, shape, values, requires=0):
        return self.make(*self.wire.tensor(shape, values, requires))

    def typed(self, dtype, shape, raw):
        config = struct.pack("<8Q", len(shape), 0, *shape, *([0] * (4 - len(shape))), 160, len(raw))
        return self.make(97, dtype, self.wire.Payload(config + raw))

    def typed_value(self, tensor, expected, count, label):
        row = self.one(98, tensor, 0, count)
        self.eq(row["payload"], expected, label + " exact typed bytes")
        self.semantic.append(dict(label=label, values_hex=row["payload"].hex()))

    def value(self, tensor, expected, label, gradient=False):
        row = self.one(11 if gradient else 10, tensor)
        wanted = struct.pack("<" + "f" * len(expected), *expected)
        self.eq(row["value"], len(expected), label + " count")
        self.eq(row["payload"], wanted, label + " exact bytes")
        self.semantic.append(dict(label=label, values_hex=row["payload"].hex()))

    def audit(self):
        self.eq(self.one(53)["value"], 1, "complete original and extended Owner audits")

    def geometry(self, dtype, shape, storage_elements, offset=0, strides=None):
        data = [dtype, len(shape), offset, storage_elements, *shape, *(strides or c_strides(shape))]
        return struct.pack("<" + "Q" * len(data), *data)

    def high_create(self, dtype, shape, raw, width):
        geometry = self.geometry(dtype, shape, len(raw) // width)
        tensor = self.make(147, 1, 1, self.wire.Payload(geometry), len(geometry),
                           self.wire.Payload(raw), len(raw), 0)
        return tensor, geometry, raw

    def setup_high(self):
        if not self.extended:
            return
        f32 = self.high_create(0, [2, 1, 1, 1, 3], struct.pack("<6f", 2, 4, 6, 8, 10, 12), 4)
        half = self.high_create(5, [1] * 63 + [2], struct.pack("<2H", 0x3800, 0xC000), 2)
        self.high = [f32, half]
        for tensor, geometry, raw in list(self.high):
            alias = self.make(147, 1, 6, tensor, self.wire.Payload(geometry), len(geometry), 0, 0)
            self.high.append((alias, geometry, raw))
        self.snapshots = []
        for tensor, geometry, raw in self.high:
            query = self.one(147, 1, 2, tensor, 0, 0, 0, 0)
            read = self.one(147, 1, 3, tensor, 0, 0, 0, 0)
            self.eq(read["payload"], raw, "initial high-rank logical data")
            self.snapshots.append((query["payload"], raw))
        self.audit()

    def high_unchanged(self):
        for (tensor, _, _), (query, raw) in zip(self.high, self.snapshots):
            self.eq(self.one(147, 1, 2, tensor, 0, 0, 0, 0)["payload"], query,
                    "high-rank geometry/Storage/Version identity retained")
            self.eq(self.one(147, 1, 3, tensor, 0, 0, 0, 0)["payload"], raw,
                    "high-rank bytes retained during legacy execution")
        self.audit()

    def backward(self, tensor, retain=0):
        row = self.one(58, tensor, 0, retain)
        self.eq(row["value"], 0, "successful structured backward")
        payload = words(row["payload"])
        self.eq(len(payload), 4, "structured backward payload")
        self.eq(payload[0], 0, "structured backward runtime status")

    def arithmetic_autograd(self):
        self.stage = "broadcast-backward"
        x = self.tensor([2, 2], [1, 2, 3, 4], 1)
        coefficient = self.tensor([], [2])
        product = self.make(2, 3, x, coefficient)
        self.value(product, [2, 4, 6, 8], "broadcast product")
        total = self.make(4, 7, product)
        self.value(total, [20], "sum product")
        self.backward(total, retain=1)
        self.value(x, [2, 2, 2, 2], "first gradient", gradient=True)
        self.backward(total, retain=0)
        self.value(x, [4, 4, 4, 4], "accumulated gradient", gradient=True)
        self.eq(self.one(8, x)["value"], 1, "zero gradient")
        self.value(x, [0, 0, 0, 0], "cleared gradient", gradient=True)
        for tensor in (total, product, coefficient, x):
            self.one(41, tensor)
        self.high_unchanged()

        self.stage = "view-saved-backward"
        x = self.tensor([2, 2], [-2, -1, 1, 2], 1)
        view = self.make(6, x, 0, 1)
        relu = self.make(3, 5, view)
        self.value(relu, [0, 1, 0, 2], "transpose relu")
        loss = self.make(4, 7, relu)
        self.backward(loss)
        self.value(x, [0, 0, 1, 1], "view backward", gradient=True)
        for tensor in (loss, relu, view, x):
            self.one(41, tensor)
        self.high_unchanged()

    def typed_arithmetic(self):
        self.stage = "legacy-typed-arithmetic"
        def bf16(values):
            return b"".join(struct.pack("<H", struct.unpack("<I", struct.pack("<f", value))[0] >> 16)
                            for value in values)
        formats = [(4, lambda v: struct.pack("<" + "d" * len(v), *v)),
                   (5, lambda v: struct.pack("<" + "e" * len(v), *v)), (6, bf16)]
        for dtype, encode in formats:
            x = self.typed(dtype, [3], encode([0.5, 2, -4]))
            coefficient = self.typed(dtype, [], encode([2]))
            product = self.make(2, 3, x, coefficient)
            self.typed_value(product, encode([1, 4, -8]), 3, "dtype" + str(dtype) + " product")
            negative = self.make(3, 6, x)
            self.typed_value(negative, encode([-0.5, -2, 4]), 3, "dtype" + str(dtype) + " negation")
            self.typed_value(x, encode([0.5, 2, -4]), 3, "dtype" + str(dtype) + " source preserved")
            for tensor in (negative, product, coefficient, x):
                self.one(41, tensor)
            self.high_unchanged()
        scalar = self.one(14, 0, self.wire.bits(2), self.wire.bits(3))
        self.eq(scalar["value"], self.wire.bits(5), "legacy scalar numerical dispatch")
        self.semantic.append(dict(label="scalar-add", bits=scalar["value"]))

    def saved_storage_release(self):
        self.stage = "saved-storage-public-release"
        x = self.tensor([2], [2, 3], 1)
        square = self.make(2, 3, x, x)
        weak = self.make(42, x)
        self.one(41, x)
        hold = self.make(43, weak)
        self.eq(hold != 0, True, "Saved dependency keeps released leaf Storage live")
        self.one(45, hold)
        self.value(square, [4, 9], "square after releasing public leaf")
        loss = self.make(4, 7, square)
        self.backward(loss)
        self.one(41, loss)
        self.one(41, square)
        self.one(43, weak, expected_status=6)
        self.one(44, weak)
        self.high_unchanged()

    def legacy_boundaries(self):
        if not self.extended:
            return
        self.stage = "legacy-high-rank-refusals"
        low = self.tensor([1], [1])
        for high, _, _ in self.high[:2]:
            commands = [
                (2, 1, high, low), (2, 1, low, high), (2, 3, high, low),
                (3, 5, high), (3, 6, high), (4, 7, high), (5, high, low),
                (6, high, 0, 1), (7, high), (8, high), (9, high, self.wire.bits(0.5)),
                (10, high), (11, high), (12, high, 0, self.wire.bits(1)), (13, high),
                (17, high, 1, 1, 0, 0, 0), (18, high), (19, high),
                (20, 18, high, 0, 0), (21, 20, high, 0), (29, high, 0),
                (32, high, low), (39, high, 0, 1), (40, high, 0, 1), (41, high),
                (42, high), (58, high, 0, 0), (59, high), (91, high), (93, high),
                (94, high), (95, high, self.wire.bits(1)), (96, high), (98, high, 0, 1),
                (100, high, self.wire.bits(1)), (106, high, 1),
                (143, high, 0), (144, high, 0), (145, high, 0), (146, high, high),
            ]
            for command in commands:
                self.one(*command, expected_status=7)
        self.one(41, low)
        self.high_unchanged()

    def transactional_boundaries(self):
        if not self.extended:
            return
        self.stage = "legacy-and-rankn-same-frame-rollback"
        low = self.tensor([2], [1, 2])
        high, geometry, raw = self.high[0]
        batches = [
            [(12, low, 0, self.wire.bits(9)), (18, low), (3, 5, high)],
            [(147, 1, 1, self.wire.Payload(geometry), len(geometry), self.wire.Payload(raw), len(raw), 0),
             (18, self.wire.reference(1))],
        ]
        for commands in batches:
            before = self.session.owner()
            request = self.wire.packet(commands)
            response = self.session.exchange(request)
            status, records = self.wire.parse(response)
            self.eq(status, 7, "late legacy refusal retains original frame status")
            self.eq(records, [], "no prefix allocations or mutations published")
            after = self.session.owner()
            self.eq(after, before, "whole Owner including extended geometry rolls back")
            owner_sha = sha(before["bytes"])
            owners = self.directory / "owners"
            owners.mkdir(exist_ok=True)
            target = owners / (owner_sha + ".bin.gz")
            if not target.exists():
                target.write_bytes(gzip.compress(before["bytes"], mtime=0))
            self.rows.append(dict(stage=self.stage, opcodes=[command[0] for command in commands],
                                  status=status, rollback_bytes=before["length"], owner_sha256=owner_sha,
                                  before_owner={"pointer": before["pointer"], "length": before["length"],
                                                "sha256": sha(before["bytes"])},
                                  after_owner={"pointer": after["pointer"], "length": after["length"],
                                               "sha256": sha(after["bytes"])},
                                  request_sha256=sha(request), response_sha256=sha(response)))
            self.value(low, [1, 2], "same-frame mutation remains uncommitted")
            self.high_unchanged()
        self.one(41, low)

    def finish(self):
        self.stage = "release-extended"
        for tensor, _, _ in self.high:
            self.one(147, 1, 5, tensor, 0, 0, 0, 0)
        self.high.clear()
        self.audit()
        self.session.finish()
        result = dict(status="PASS_FINITE_LEGACY_COEXISTENCE", extended=self.extended,
                      checks=self.checks, frames=self.session.frames,
                      exit_code=self.session.exit_code, stdout_EOF=True, stderr_EOF=True,
                      semantic=self.semantic, calls=self.rows)
        (self.directory / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--without-extended", action="store_true")
    parser.add_argument("--baseline", type=Path,
                        help="Compare original1317, candidate legacy-only and candidate mixed sessions.")
    args = parser.parse_args()
    need(not sys.flags.optimize, "assertions enabled")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    spec = importlib.util.spec_from_file_location("original_legacy_wire", WIRE)
    need(sha(WIRE.read_bytes()) == WIRE_SHA and sha(WIRE.with_name("owner_client.py").read_bytes()) == CLIENT_SHA,
         "unchanged original legacy wire and native Owner transport")
    wire = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wire)
    if args.baseline:
        need(not args.without_extended, "baseline comparison includes the mixed session")
        baseline = args.baseline.resolve(strict=True)
        need(sha(baseline.read_bytes()) == "f474be55dfeb1bb8921eda82958713f9a4b6c1c20d7bf8f37f555f609dfa6e71",
             "fixed actual1317 baseline image required")
        runs = [("baseline1317", baseline, False), ("candidate-legacy", args.binary.resolve(), False),
                ("candidate-mixed", args.binary.resolve(), True)]
    else:
        runs = [("mixed-session", args.binary.resolve(), not args.without_extended)]
    own_source = Path(__file__).read_bytes()
    results = []
    for label, executable, extended in runs:
        binding = bind_build(executable)
        case = Case(wire, executable, out / label, extended)
        try:
            case.setup_high()
            case.arithmetic_autograd()
            case.typed_arithmetic()
            case.saved_storage_release()
            legacy_numerical = list(case.semantic)
            case.legacy_boundaries()
            case.transactional_boundaries()
            result = case.finish()
            need(bind_build(executable) == binding, "source/image/build unchanged during native session")
            result.update(binding, legacy_numerical=legacy_numerical, wire_sha256=WIRE_SHA,
                          owner_client_sha256=CLIENT_SHA, controller_sha256=sha(own_source))
            (out / label / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
            results.append(result)
        except Exception as error:
            result = dict(status="FAIL", stage=case.stage, error=repr(error), calls=case.rows,
                          checks=case.checks, frames=case.session.frames, binding=binding)
            try:
                case.session.finish()
                result["exit_code"] = case.session.exit_code
            except Exception as closing:
                result["close_error"] = repr(closing)
            (out / "failure.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
            raise
    if args.baseline:
        need(results[0]["legacy_numerical"] == results[1]["legacy_numerical"] == results[2]["legacy_numerical"],
             "all shared legacy numerical results match actual1317 and both candidate contexts")
    need(Path(__file__).read_bytes() == own_source, "controller unchanged during execution")
    report = dict(status="PASS_FINITE_LEGACY_COEXISTENCE", sessions=len(results),
                  baseline_compared=bool(args.baseline), checks=sum(row["checks"] for row in results),
                  frames=sum(row["frames"] for row in results),
                  shared_numerical_observations=len(results[0]["legacy_numerical"]),
                  source_and_build_bound=True, original_full35_executed=False,
                  full_pytorch_rewrite_complete=False,
                  runs=[{key: row[key] for key in ("executable", "native_sha256", "source_sha256",
                        "build_report_sha256", "functions", "extended", "checks", "frames", "exit_code")}
                        for row in results])
    (out / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
