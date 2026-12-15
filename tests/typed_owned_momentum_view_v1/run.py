#!/usr/bin/env python3
"""Native ownership regression for true views of typed owned momentum state."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BRANCH_SHA = "1ecc722f74226bdddf1dc1c5933816aeee8b17edd1138ba8a3b1f5cc88f51c58"
CAS_SHA = "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b"


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def identity(path):
    path = Path(path).absolute()
    raw = path.read_bytes()
    return dict(path=str(path), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def words(values):
    return struct.pack("<" + "Q" * len(values), *values)


class Case:
    def __init__(self, binary, output, dtype, rank, count, wire, observer, reader, cas):
        self.dtype, self.rank, self.count = dtype, rank, count
        self.wire, self.observer, self.reader, self.cas = wire, observer, reader, cas
        self.output = output
        output.mkdir()
        self.session = wire.Session(binary, directory=output / "transport")
        self.calls, self.owners = [], []
        self.refusals = self.readonly = 0

    def owner(self, label):
        value = self.session.owner()
        self.owners.append(dict(label=label, frame=self.session.frames, pointer=value["pointer"],
            bytes=value["length"], sha256=self.cas.put(value["bytes"])))
        return value

    def call(self, commands, label, error=0, readonly=False):
        before = self.owner(label + "-before") if self.session.frames else None
        packet = self.wire.packet(commands)
        response = self.session.exchange(packet)
        status, rows = self.wire.parse(response)
        after = self.owner(label + "-after")
        self.calls.append(dict(label=label, frame=self.session.frames, expected_status=error, status=status,
            request_sha256=hashlib.sha256(packet).hexdigest(), response_sha256=hashlib.sha256(response).hexdigest(),
            readonly=readonly, pointer_before=None if before is None else before["pointer"], pointer_after=after["pointer"]))
        self.save()
        need(status == error, (label, status, error))
        if error:
            need(before == after and not rows, (label, "complete pointer/length/bytes rollback and no partial replies"))
            self.refusals += 1
        else:
            need(len(rows) == len(commands) and [r["opcode"] for r in rows] == [c[0] for c in commands],
                 (label, "complete ordered reply census"))
        if readonly:
            need(before["bytes"] == after["bytes"] and before["length"] == after["length"],
                 (label, "complete Owner read-only"))
            self.readonly += 1
        return rows

    def ack(self, commands, label):
        rows = self.call(commands, label)
        need(all(r["value"] == 1 and not r["payload"] for r in rows), (label, "exact acknowledgement"))

    def data(self, value):
        word = struct.pack("<e", value) if self.dtype == 5 else struct.pack("<H", self.wire.bits(value) >> 16)
        return word * self.count

    def geometry(self):
        return words([self.dtype, self.rank, 0, self.count, self.count, *([1] * (self.rank - 1)), *([1] * self.rank)])

    def create(self, value, label):
        geo, data = self.geometry(), self.data(value)
        row, = self.call([(147, 1, 1, self.wire.Payload(geo), len(geo), self.wire.Payload(data), len(data), 0)], label)
        need(row["value"] and not row["payload"], "real tensor")
        return row["value"]

    def true_view(self, source):
        return (159, 1, 2, source, self.wire.Payload(words(range(self.rank))), self.rank, 0, 0)

    def query(self, token):
        return [(147, 1, 2, token, 0, 0, 0, 0), (147, 1, 3, token, 0, 0, 0, 0)]

    def release(self, token):
        return (147, 1, 5, token, 0, 0, 0, 0)

    def audit(self, root, public, views, owned, version, value, label):
        commands = []
        for token in ([root] if public else []) + list(views):
            commands.extend(self.query(token))
        rows = self.call(commands, label + "-public-read", readonly=True)
        memory = self.observer.Memory(self.owner(label)["bytes"])
        physical = self.reader.decode(memory, root, public, self.observer)
        node = physical["descriptor"]
        need(node[26] == owned + len(views) and node[39] == owned and node[75] == len(views),
             (label, "exact 208 = 312 + 600, including private roots"))
        need(node[42] == node[77] == node[4] == node[5] == node[51] == node[83] == 0,
             (label, "clean independent audits and no-AD root"))
        need(physical["data"] == self.data(value) and physical["version"][2] == version,
             (label, "whole exact quarter data and shared Version"))
        need(physical["storage"][5:8] == (1 + len(views), 1, 0) and physical["version"][3] == 1 + len(views),
             (label, "exact Storage and Version counts"))
        for token in views:
            child = self.reader.decode(memory, token, True, self.observer)
            row = child["descriptor"]
            need(row[4] == row[5] == row[26] == row[39] == row[75] == 0 and row[51] == row[83] == 1,
                 (label, "real flattened no-AD view"))
            need(row[80:83] == (physical["node"], node[40], 0) and row[27:29] == node[27:29],
                 (label, "exact retained original root/incarnation/saved Version and shared identities"))
            need(child["data"] == physical["data"] and child["version"][2] == version,
                 (label, "all views observe current data/Version"))
        for at in range(0, len(rows), 2):
            payload = struct.unpack("<" + "Q" * (len(rows[at]["payload"]) // 8), rows[at]["payload"])
            need(payload[:6] == (1, self.dtype, self.rank, self.count, 0, self.count)
                 and payload[8] == version and rows[at + 1]["payload"] == self.data(value),
                 (label, "complete public geometry/data agree with physical state"))

    def execute(self):
        try:
            self.call([], "initialize")
            parameter, seed = self.create(1.0, "parameter"), self.create(0.25, "seed")
            self.call([(202, 1, 1, parameter, 0, 0, 0, 0)], "enable-leaf")
            geo = self.geometry()
            adview, = self.call([(211, 1, 1, parameter, self.wire.Payload(geo), len(geo), 0, 0)], "parameter-view")
            self.ack([(220, 1, 1, adview["value"], seed, 1, 0, 0)], "bind-gradient")
            cfg = words([self.wire.bits(0.125), self.wire.bits(0.5), 0, 0, 0, 0])
            group = words([1, 1, 0, 0, 0, 0, 0, 0, 0, parameter])
            opts = []
            for number in (1, 2):
                row, = self.call([(71, 3, self.wire.Payload(cfg), self.wire.Payload(group), 0, 0, 0, 0)], "optimizer-" + str(number))
                opts.append(row["value"])
                self.ack([(72, row["value"])], "first-step-" + str(number))
            opt1, opt2 = opts
            roots = []
            for number, opt in enumerate(opts, 1):
                row, = self.call([(77, opt, 0, 0)], "publish-momentum-" + str(number))
                roots.append(row["value"])
            first, second = roots
            a1, = self.call([self.true_view(first)], "first-root-view")
            a2, = self.call([self.true_view(a1["value"])], "view-of-view-flattened")
            a3, = self.call([self.true_view(first)], "second-root-view")
            b1, = self.call([self.true_view(second)], "other-optimizer-view")
            av = [a1["value"], a2["value"], a3["value"]]
            bv = [b1["value"]]
            self.audit(first, True, av, 1, 0, 0.25, "first-three-views")
            self.audit(second, True, bv, 1, 0, 0.25, "second-independent-state")
            bad = (229, 1, 99, parameter, 0, 0, 0, 0)
            self.call([self.true_view(first), bad], "late-view-create-rollback", error=7)
            self.call([self.release(av[0]), bad], "late-view-release-rollback", error=7)
            self.call([(72, opt1), bad], "late-owned-update-rollback", error=7)
            self.ack([(72, opt1)], "second-state-update")
            self.audit(first, True, av, 1, 2, 0.375, "all-views-share-update")
            self.audit(second, True, bv, 1, 0, 0.25, "other-state-unchanged")
            self.ack([self.release(first)], "release-public-first-root")
            self.call(self.query(first), "stale-root-public-query", error=1)
            self.audit(first, False, av, 1, 2, 0.375, "private-root-with-three-views")
            self.ack([(72, opt1)], "private-root-third-update")
            self.audit(first, False, av, 1, 4, 0.4375, "private-root-updated")
            old = av.pop(0)
            self.ack([self.release(old)], "release-original-view-parent")
            self.call(self.query(old), "released-view-stale", error=1)
            self.audit(first, False, av, 1, 4, 0.4375, "flattened-descendant-outlives-parent")
            self.call([(78, opt1), bad], "late-optimizer-drop-rollback", error=7)
            self.ack([(78, opt1)], "drop-first-optimizer")
            self.audit(first, False, av, 0, 4, 0.4375, "only-views-retain-private-root")
            self.ack([self.release(av.pop())], "release-sibling-view")
            self.audit(first, False, av, 0, 4, 0.4375, "only-last-view-retains-root")
            self.ack([self.release(av.pop())], "release-final-view-and-private-root")
            self.ack([(73, opt2, 1)], "clear-last-gradient")
            self.call([(72, opt2)], "none-step-after-clear", readonly=True)
            self.ack([(78, opt2)], "drop-second-optimizer")
            self.audit(second, True, bv, 0, 0, 0.25, "public-root-outlives-optimizer")
            self.ack([self.release(second)], "release-second-public-root")
            self.audit(second, False, bv, 0, 0, 0.25, "private-root-retained-only-by-view")
            self.ack([self.release(bv.pop()), self.release(seed),
                      (211, 1, 4, adview["value"], 0, 0, 0, 0),
                      (211, 1, 4, parameter, 0, 0, 0, 0)], "final-full-reclamation")
            memory = self.observer.Memory(self.owner("final")["bytes"])
            # The fixed allocator retains its exact descriptor-page Storage and
            # hold. The original full census proves those two identities and
            # rejects every other live object in all eight tables.
            arena = self.observer.arena.inspect(memory, reclaimed=True)
            return dict(status="PASS_NATIVE_TYPED_OWNED_MOMENTUM_VIEW_LIFETIME",
                dtype=self.dtype, rank=self.rank, count=self.count, frames=self.session.frames,
                exact_owner_refusals=self.refusals, whole_owner_readonly_frames=self.readonly,
                two_optimizers=True, flattened_views=True, private_root_outlives_optimizer=True,
                last_view_reclaims_private_root=True, all_eight_tables_reclaimed=True,
                exact_persistent_descriptor_arena=arena,
                actual_torch_executed=False)
        finally:
            self.save()
            self.session.finish()

    def save(self):
        dump(self.output / "calls.json", self.calls)
        dump(self.output / "owners.json", self.owners)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--repository", type=Path, default=ROOT)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "use Python -I -S -B")
    binary, root, output = args.binary.absolute(), args.repository.absolute(), args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    branch, caspath = root / "tests/typed_backward_branching_v1/run.py", root / "tests/rankn_views/owner_cas.py"
    need(identity(branch)["sha256"] == BRANCH_SHA and identity(caspath)["sha256"] == CAS_SHA, "exact unchanged physical readers")
    reader = load(branch, "owned_view_branch_reader")
    wire, observer, dependencies = reader.dependencies(root)
    casmodule = load(caspath, "owned_view_cas")
    cas = casmodule.Writer(output / "owner-cas")
    pins = {str(p): identity(p) for p in (Path(__file__), binary, branch, caspath,
            root / "tests/typed_backward_branching_v1/scenarios.py")}
    report = dict(schema="heptatorch.typed-owned-momentum-view.native.v1", status="RUNNING",
        binary=pins[str(binary)], inputs=pins, dependencies=dependencies, cases=[],
        actual_torch_executed=False, full_pytorch_rewrite_complete=False)
    started = time.monotonic()
    try:
        for dtype in (5, 6):
            for rank in (5, 64):
                for count in (0, 1, 33):
                    case = Case(binary, output / f"d{dtype}-r{rank}-n{count}", dtype, rank, count,
                                wire, observer, reader, cas)
                    row = case.execute()
                    report["cases"].append(row)
                    dump(output / "report.json", report)
                    print(json.dumps(row, sort_keys=True), flush=True)
        need(all(identity(p) == row for p, row in pins.items()), "all exact local inputs unchanged")
        need(all(identity(row["path"]) == row for row in dependencies.values()), "all pinned reader inputs unchanged")
        readback = casmodule.Reader(output / "owner-cas")
        observations = 0
        for path in sorted(output.glob("d*/owners.json")):
            for row in json.loads(path.read_text()):
                readback.get(row["sha256"], row["bytes"])
                observations += 1
        need(observations == cas.observations and readback.used_owners == cas.owners
             and readback.used_blocks == cas.blocks, "all complete raw Owner observations read back exactly")
        report.update(status="PASS_NATIVE_TYPED_OWNED_MOMENTUM_VIEW_LIFETIME", cases_executed=12,
            exact_owner_refusals=sum(r["exact_owner_refusals"] for r in report["cases"]),
            frames=sum(r["frames"] for r in report["cases"]), all_inputs_unchanged=True,
            owner_storage=cas.report(), all_raw_owner_observations_read_back=observations)
    except BaseException as error:
        report.update(status="FAIL_NATIVE_TYPED_OWNED_MOMENTUM_VIEW_LIFETIME",
                      error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        dump(output / "report.json", report)


if __name__ == "__main__":
    main()

