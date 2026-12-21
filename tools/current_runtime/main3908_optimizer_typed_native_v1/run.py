#!/usr/bin/env python3
"""Execute the explicit native copy protocol and compare complete Owner snapshots."""
import argparse
import json
import os
import signal
import struct
import subprocess
import sys
import time
import traceback
import hashlib
from pathlib import Path
import types
HERE = Path(__file__).resolve().parent
_common = (HERE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "8657e7c114301d78d996a84d1c1818d910703900ec2f27759a544279a21e3a3a":
    raise ValueError("complete state-copy common source")
C = types.ModuleType("state_copy_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


class Run:
    def __init__(self, binary, output, wire, observer, address_limit):
        self.output, self.wire, self.O = output, wire, observer
        output.mkdir(parents=True, exist_ok=False)
        self.session = wire.Session(binary, directory=output / "transport", address_limit=address_limit)
        self.events, self.owners, self.owned = [], [], {}
        self.closed = False

    def owner(self, label):
        state = self.session.owner()
        pin = C.identity(state["bytes"])
        target = self.output / "owner-cas" / (pin["sha256"] + ".bin")
        if target.exists():
            C.need(C.regular(target, pin)[0] == state["bytes"], "whole existing Owner CAS readback")
        else:
            C.write_bytes(target, state["bytes"])
        self.owners.append({"label": label, "frame": self.session.frames,
            "pid": self.session.pid, "pointer": state["pointer"], "length": state["length"],
            "live": state["live"], "identity": pin, "path": target.relative_to(self.output).as_posix()})
        return state

    def memory(self, label):
        return self.O.Memory(self.owner(label)["bytes"])

    def call(self, commands, label, error=0, readonly=False, exact_refusal=True):
        before = self.owner(label + "/before") if error or readonly else None
        request = self.wire.packet(commands)
        response = self.session.exchange(request)
        status, records = self.wire.parse(response)
        event = {"label": label, "frame": self.session.frames, "pid": self.session.pid,
                 "request": C.identity(request), "response": C.identity(response),
                 "commands": len(commands), "expected_status": error, "status": status,
                 "complete_records": [{"opcode": r["opcode"], "value": r["value"],
                                        "payload_hex": r["payload"].hex()} for r in records]}
        self.events.append(event)
        C.need(status == error, "actual native status " + label)
        if before is not None:
            after = self.owner(label + "/after")
            event["complete_owner_before"] = C.identity(before["bytes"])
            event["complete_owner_after"] = C.identity(after["bytes"])
            if readonly or (error and exact_refusal):
                C.need(before["length"] == after["length"] and before["bytes"] == after["bytes"],
                       "whole read-only or refused Owner bytes")
            if error and exact_refusal:
                C.need(before == after, "refused transaction keeps the exact Owner pointer and bytes")
        if error:
            C.need(not records, "rejected request exposes no partial result")
        else:
            C.need(len(records) == len(commands)
                   and [r["opcode"] for r in records] == [c[0] for c in commands],
                   "whole successful opcode order and count")
        return records

    def own(self, row):
        handle = row["value"]
        C.need(handle and not row["payload"] and (handle >> 24) & 255 == 1,
               "real returned public Tensor")
        self.owned.setdefault(handle, 1)
        return handle

    def create(self, row, label):
        if row["requires_grad"]:
            C.need(row["dtype"] in (0, 4) and row["offset"] == 0,
                   "tracked fixtures use the original typed floating constructor")
            expected, stride = [], 1
            for size in reversed(row["shape"]):
                expected.append(stride)
                stride *= size
            C.need(row["strides"] == list(reversed(expected))
                   and row["storage_elements"] == stride,
                   "complete original tracked literal geometry")
            data = bytes.fromhex(row["physical_hex"])
            shape = row["shape"]
            config = struct.pack("<8Q", len(shape), 1, *(shape + [0] * (4 - len(shape))),
                                 160, len(data))
            handle = self.own(self.call([(97, row["dtype"], self.wire.Payload(config + data))],
                                       label + "/original-tracked-literal")[0])
            return handle
        geometry = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"],
                    *row["shape"], *row["strides"]]
        packed = struct.pack("<" + "Q" * len(geometry), *geometry)
        data = bytes.fromhex(row["physical_hex"])
        command = (147, 1, 1, self.wire.Payload(packed), len(packed),
                   self.wire.Payload(data), len(data), 0)
        handle = self.own(self.call([command], label + "/create")[0])
        return handle

    def scalar(self, word, requires, label):
        raw = bytes.fromhex(word)[::-1]
        row = {"dtype": 0, "shape": [], "strides": [], "offset": 0,
               "storage_elements": 1, "physical_hex": raw.hex(), "requires_grad": requires}
        return self.create(row, label)

    def values(self, handle, expected, label):
        tensor = self.memory(label + "/memory").tensor(handle)
        result = self.call([(98, handle, 0, tensor["numel"])], label + "/read", readonly=True)[0]
        C.need(result["value"] == tensor["numel"]
               and result["payload"].hex() == expected == tensor["logical_hex"],
               "complete actual native logical bytes")
        return tensor

    def audit(self, label):
        result = self.call([(53,)], label)[0]
        C.need(result["value"] == 1 and result["payload"] == b"", "original whole native Owner audit")

    def release(self, handle, label):
        before = self.owner(label + "/before")
        request = self.wire.packet([(41, handle)])
        response = self.session.exchange(request)
        status, rows = self.wire.parse(response)
        self.events.append({"label": label, "frame": self.session.frames,
                            "request": C.identity(request), "response": C.identity(response),
                            "status": status, "original_public_release_fallback": status == 7})
        if status == 7:
            C.need(self.owner(label + "/refused") == before,
                   "original legacy-to-rankN release refusal preserves complete Owner")
            rows = self.call([(147, 1, 5, handle)], label + "/rankN")
        else:
            C.need(status == 0, "original public release status")
        C.need(len(rows) == 1 and rows[0]["value"] == 1 and rows[0]["payload"] == b"",
               "one original public reference released")

    def finish(self):
        for handle, count in reversed(list(self.owned.items())):
            for index in range(count):
                self.release(handle, "release/" + str(handle) + "/" + str(index))
        self.audit("final-native-audit")
        closed = self.memory("all-public-and-graph-closed").empty_public_and_graph()
        self.session.finish()
        self.closed = True
        report = {"pid": self.session.pid, "exit_code": self.session.exit_code,
                  "frames": self.session.frames, "whole_owner_snapshots": self.owners,
                  "complete_events": self.events, "lifetime": closed,
                  "original_owner_finish_returned": True, "stdout_EOF": True,
                  "stderr_EOF": True, "clean_stderr": True}
        C.write(self.output / "session.json", report)
        return report

    def failure(self):
        failure = {"traceback": traceback.format_exc(), "pid": self.session.pid,
                   "frames": self.session.frames, "complete_events": self.events,
                   "complete_owner_snapshots": self.owners}
        try:
            self.session.close_input()
            end = time.monotonic() + 5
            while self.session.poll() is None and time.monotonic() < end:
                time.sleep(0.01)
            if self.session.poll() is None:
                os.kill(self.session.pid, signal.SIGKILL)
                while self.session.poll() is None:
                    time.sleep(0.01)
                failure["forced_cleanup"] = True
            failure["exit_code"] = self.session.exit_code
            for name, fd in (("stderr", self.session.stderr), ("stdout", self.session.output)):
                if fd is not None:
                    chunks = []
                    while True:
                        raw = os.read(fd, 65536)
                        if not raw:
                            break
                        chunks.append(raw)
                    C.write_bytes(self.output / (name + "-after-failure.bin"), b"".join(chunks))
        except BaseException:
            failure["cleanup_traceback"] = traceback.format_exc()
        finally:
            C.write(self.output / "failure.json", failure)


def mutate(run, destination, source, expected_physical, label, packet=None):
    before = run.memory(label + "/before")
    old = before.tensor(destination)
    q = packet or {"version": 1, "action": 1, "no_grad": 1, "reserved": [0, 0]}
    result = run.call([(60200, q["version"], q["action"], destination, source,
                       q["no_grad"], *q["reserved"])], label)[0]
    C.need(result["value"] == destination and result["payload"] == b"",
           "copy preserves the original destination public handle")
    after = run.memory(label + "/after")
    run.O.mutation_only(run.O, before, after, destination, expected_physical, old["version"] + 1)
    new = after.tensor(destination)
    C.need(new["requires_grad"] == old["requires_grad"]
           and new["operation_kind"] == old["operation_kind"]
           and new["history_word"] == old["history_word"]
           and new["storage"] == old["storage"] and new["version_handle"] == old["version_handle"],
           "no-grad copy retains leaf/history/Storage/Version identities")
    return before, after


def ordinary(run, case):
    handles = {name: run.create(row, name) for name, row in case["roots"].items()}
    for view in case.get("views", []):
        row = run.call([(160, 1, 2, handles[view["parent"]], view["dimension"],
                         view["start"], view["length"], 0)], "view/" + view["name"])[0]
        handles[view["name"]] = run.own(row)
    destination, source = handles[case["destination"]], handles[case["source"]]
    q = case["packet"]
    command = (60200, q["version"], q["action"],
               case.get("invalid_destination", destination), case.get("invalid_source", source),
               q["no_grad"], *q["reserved"])
    before = run.memory("case-before")
    old = before.tensor(destination)
    if case["status"]:
        run.call([command], "copy-refusal", error=case["status"])
        after = run.memory("case-after-refusal")
    else:
        unused, after = mutate(run, destination, source,
                               bytes.fromhex(case["expected"]["destination_physical_hex"]),
                               "copy", q)
    new = after.tensor(destination)
    C.need(new["version"] == old["version"] + case["expected"]["version_delta"]
           and new["physical_hex"] == case["expected"]["destination_physical_hex"]
           and new["logical_hex"] == case["expected"]["destination_logical_hex"],
           "all literal physical/logical bytes and one shared Version")
    run.values(destination, new["logical_hex"], "destination")
    for name, handle in handles.items():
        actual = after.tensor(handle)
        run.values(handle, actual["logical_hex"], "alias/" + name)
    run.audit("post-copy-native-audit")
    return {"id": case["id"], "status": case["status"], "before": old, "after": new,
            "all_named_actual_tensors": {name: after.tensor(handle) for name, handle in handles.items()}}


def ad_case(run, case):
    kind = case["kind"]
    source = run.scalar(case["source_word"], False, "source")
    leaf = run.scalar(case.get("leaf_word", case.get("destination_word")), True, "leaf")
    destination, gradient = leaf, None
    if kind in ("existing_gradient", "held_gradient"):
        run.call([(57, leaf, 0, 0)], "first-backward")
        gradient = run.own(run.call([(91, leaf)], "first-gradient")[0])
        second = run.call([(91, leaf)], "same-canonical-gradient")[0]
        C.need(second["value"] == gradient and not second["payload"],
               "canonical91 does not acquire another public reference")
        run.values(gradient, bytes.fromhex(case["gradient_word"])[::-1].hex(), "old-gradient")
    elif kind == "nonleaf":
        destination = run.own(run.call([(3, 6, leaf)], "native-neg-nonleaf")[0])
    elif kind == "parameter_alias":
        rows = run.call([(19, leaf), (90, run.wire.reference(1), 1)], "native-Parameter-pattern")
        destination = run.own(rows[0])
        C.need(rows[1]["value"] == destination and not rows[1]["payload"],
               "original detach-plus-tracked-leaf atomic Parameter pattern")
    elif kind == "saved_version":
        result = run.own(run.call([(2, 3, leaf, leaf)], "native-mul-saves-input")[0])
    before = run.memory("AD-before-copy")
    expected = bytes.fromhex(case["source_word"])[::-1]
    unused, after = mutate(run, destination, source, expected, "explicit-no-grad-copy")
    run.values(destination, expected.hex(), "AD-destination")
    if gradient is not None:
        C.need(before.tensor(gradient) == after.tensor(gradient), "existing gradient descriptor and raw Storage unchanged")
    if kind == "nonleaf":
        run.call([(57, destination, 0, 0)], "preserved-history-backward")
        gradient = run.own(run.call([(91, leaf)], "preserved-leaf-gradient")[0])
        run.values(gradient, bytes.fromhex(case["expected_leaf_gradient"])[::-1].hex(), "exact-original-neg-gradient")
    elif kind == "parameter_alias":
        old_leaf, changed_leaf = before.tensor(leaf), after.tensor(leaf)
        changed_destination = after.tensor(destination)
        C.need(changed_leaf["storage"] == changed_destination["storage"] == old_leaf["storage"]
               and changed_leaf["version_handle"] == changed_destination["version_handle"]
               and changed_leaf["version"] == old_leaf["version"] + 1
               and changed_leaf["logical_hex"] == expected.hex()
               and changed_destination["requires_grad"]
               and changed_destination["operation_kind"] == 0,
               "existing tracked Parameter-like alias observes shared data and Version")
    elif kind == "saved_version":
        run.call([(57, result, 0, 0)], "stale-original-Saved-refused",
                 error=case["backward_status"], exact_refusal=False)
        no_gradient = run.call([(91, leaf)], "no-gradient-from-stale-Saved")[0]
        C.need(no_gradient["value"] == 0 and no_gradient["payload"] == b"",
               "original stale-Saved refusal does not fabricate a leaf gradient")
        C.need(run.memory("stale-Saved-after").tensor(leaf)["version"]
               == after.tensor(leaf)["version"], "backward cannot restore the old Version")
    elif kind == "held_gradient":
        run.call([(92, leaf, 0)], "clear-leaf-gradient")
        run.values(gradient, bytes.fromhex(case["gradient_word"])[::-1].hex(),
                   "returned-gradient-outlives-clear")
    no_source_gradient = run.call([(91, source)], "source-has-no-AD-edge")[0]
    C.need(no_source_gradient["value"] == 0 and not no_source_gradient["payload"],
           "state copy did not create a differentiable source edge")
    run.audit("AD-final-native-audit")
    return {"id": case["id"], "before_destination": before.tensor(destination),
            "after_destination": after.tensor(destination), "kind": kind}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--side", choices=("a", "b"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    inputs = C.Inputs()
    spec = C.contract(args.contract_sha256, inputs)
    C.need(spec["native_execution_enabled"] is True, "actual application remains explicitly disabled")
    built = C.decode(inputs.bind(args.build / "result.json"))
    C.need(built["status"] == "PASS_OPTIMIZER_TYPED3924_TWO_COLD_AND_OWNED_ENTRY_PREPARATION"
           and built["candidate_source"] == spec["candidate_source"]
           and built["actual_cold_processes"] == 130
           and built["cold"][0]["image"] == built["cold"][1]["image"] == built["image"]
           and len(built["private_probe_preparation_processes"]) == 2,
           "whole new native build, not an inherited old image")
    binary = (args.build / "cold" / args.side / "heptatorch").resolve(strict=True)
    inputs.bind(binary, built["image"])
    fixture = C.decode(inputs.bind(HERE / "cases.json", spec["local_inputs"]["cases.json"]))
    C.need(len(fixture["state_copy_cases"]) == 50 and len(fixture["AD_lifetime_cases"]) == 5,
           "complete original50+5 fixed cases")
    owner_pin = spec["dependencies"]["owner_client"]
    inputs.bind(C.relative(C.ROOT, owner_pin["path"]), owner_pin)
    wire_pin = spec["dependencies"]["wire"]
    wire = inputs.module(C.relative(C.ROOT, wire_pin["path"]), wire_pin, "state_copy_original_wire")
    observer = inputs.module(HERE / "observer.py", spec["local_inputs"]["observer.py"], "state_copy_observer")
    observer.initialize(inputs, spec)
    output = args.output.absolute()
    C.need(output.resolve() == output and not output.exists(), "fresh full application output")
    output.mkdir(parents=True)
    report = {"schema": "heptatorch.state-copy60200.actual-regression.v1", "status": "FAIL",
              "side": args.side, "native": built["image"], "candidate_source": spec["candidate_source"],
              "cases": [], "sessions": [], "Torch_executed": False,
              "Python_arithmetic_fallback": False, "full_copy_or_load_state_dict": False}
    active = None
    try:
        for case in fixture["state_copy_cases"] + fixture["AD_lifetime_cases"]:
            active = Run(binary, output / "cases" / case["id"], wire, observer,
                         spec["native_address_limit"])
            result = ordinary(active, case) if case["kind"] in ("copy", "views") else ad_case(active, case)
            report["cases"].append(result)
            report["sessions"].append(active.finish())
            active = None
        C.need(len(report["cases"]) == 55 and len(report["sessions"]) == 55,
               "complete numerical/alias/AD/lifetime population")
        report.update(status="PASS_STATE_COPY_NATIVE55_ONLY", native_executed=True,
                      complete_inputs_after=inputs.recheck())
    except BaseException:
        report["error"] = traceback.format_exc()
        if active is not None:
            active.failure()
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        C.write(output / "report.json", report)
    print(json.dumps({"status": report["status"], "cases": 55, "side": args.side}, sort_keys=True))


if __name__ == "__main__":
    main()
