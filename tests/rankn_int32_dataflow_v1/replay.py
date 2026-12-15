#!/usr/bin/env python3
"""Re-execute every factory and mutation predicate from complete retained wire/Owner records."""
import argparse
import gzip
import importlib.util
import json
from pathlib import Path
import re
import struct
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("int32_factory_native_predicates_for_replay", HERE / "native.py")
n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(n)
s = n.s


def frames(path, magic):
    raw, offset, result = Path(path).read_bytes(), 0, []
    while offset < len(raw):
        s.need(offset+16 <= len(raw), "complete recorded outer header")
        observed, size = struct.unpack_from("<8sQ", raw, offset)
        s.need(observed == magic and 32 <= size <= 1 << 20, "bounded recorded complete frame")
        offset += 16
        s.need(offset+size <= len(raw), "complete recorded frame payload")
        result.append(raw[offset:offset+size])
        offset += size
    s.need(offset == len(raw), "no unconsumed framing suffix")
    return result


class Session:
    def __init__(self, root, image, receipt, observer):
        self.root, self.observer = root, observer
        observation_raw = (root/"observations.json").read_bytes()
        order_raw = (root/"owner-order.json").read_bytes()
        transport_raw = (root/"transport/transport.json").read_bytes()
        s.need(s.identity(observation_raw) == receipt["observations"]
               and s.identity(order_raw) == receipt["owner_order"]
               and s.identity(transport_raw) == receipt["transport"], "whole original child receipts")
        self.original_observation, self.order, self.transport = map(json.loads, (observation_raw, order_raw, transport_raw))
        self.requests = frames(root/"transport/requests.frames.bin", b"HTOWNR01")
        self.responses = frames(root/"transport/responses.frames.bin", b"HTOWNS01")
        self.pid = self.transport["pid"]
        self.frames, self.event_at, self.owner_at = 0, 0, 0
        self.events, self.used_archives, self.owner_cache = [], set(), {}
        self.exit_code = None
        s.need(self.transport["executable_sha256"] == image["sha256"]
               and self.transport["exit_code"] == receipt["exit_code"] == 0
               and self.transport["responses_before_stdin_eof"] is True
               and len(self.requests) == len(self.responses) == self.transport["frames"] == receipt["frames"]
               and len(self.original_observation["frames"]) == receipt["frames"]
               and len(self.original_observation["owners"]) == len(self.order["owners"]) == receipt["owner_observations"]
               and len(self.order["events"]) == receipt["events"] == receipt["frames"]+receipt["owner_observations"],
               "all complete exchanges, live-owner records and exact actual image")
        s.need(self.transport["rows"] == [
            dict(frame=i, pid=self.pid, response_bytes=len(raw), stdin_open=True)
            for i, raw in enumerate(self.responses, 1)], "every response was obtained before native stdin EOF")
        s.need(self.pid == receipt["pid"], "actual original child process identity")

    def event(self, kind):
        s.need(self.event_at < len(self.order["events"]), "no extra replay operation")
        value = self.order["events"][self.event_at]
        self.event_at += 1
        s.need(value["kind"] == kind, "exact retained Owner/frame temporal ordering")
        return value

    def exchange(self, request):
        value = self.event("frame")
        s.need(self.frames < len(self.requests) and value == dict(kind="frame", frame=self.frames+1)
               and request == self.requests[self.frames], "entire original request bytes and next-frame identity")
        response = self.responses[self.frames]
        self.frames += 1
        self.events.append(dict(kind="frame", frame=self.frames))
        return response

    def owner(self):
        event = self.event("owner")
        s.need(event == dict(kind="owner", frame=self.frames, index=self.owner_at),
               "Owner observation belongs to the exact retained frame")
        record = self.original_observation["owners"][self.owner_at]
        state = self.order["owners"][self.owner_at]
        self.owner_at += 1
        s.need(record["label"] == state["label"] and record["frame"] == state["frame"] == self.frames
               and record["pointer"] == state["pointer"] and record["bytes"] == state["length"]
               and record["sha256"] == state["sha256"] and state["live"] == 1,
               "original complete live Owner and whole metadata association")
        name = record["archive"]
        s.need(re.fullmatch(r"owners/[0-9a-f]{64}\.bin\.gz", name) is not None
               and name == "owners/"+record["sha256"]+".bin.gz",
               "contained exact content-addressed complete Owner")
        path = self.root/name
        s.need(path.is_file() and not path.is_symlink(), "ordinary retained Owner archive")
        if name not in self.owner_cache:
            raw = gzip.decompress(path.read_bytes())
            s.need(s.identity(raw) == dict(bytes=record["bytes"], sha256=record["sha256"]),
                   "all archived native Owner bytes")
            memory = self.observer.Memory(raw)
            memory.geometry_holds()
            self.owner_cache[name] = raw
        raw = self.owner_cache[name]
        s.need(len(raw) == state["length"], "complete original Owner extent")
        self.used_archives.add(name)
        return dict(pointer=state["pointer"], length=state["length"], bytes=raw, live=state["live"])

    def finish(self):
        s.need(self.frames == len(self.requests) and self.owner_at == len(self.order["owners"])
               and self.event_at == len(self.order["events"]) and self.events == self.order["events"],
               "all original frames and Owner observations consumed in exact order")
        found = {"owners/"+p.name for p in (self.root/"owners").iterdir()}
        s.need(found == self.used_archives, "all and only complete original Owner archives consumed")
        self.exit_code = self.transport["exit_code"]


def main():
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "use Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "reference", "native", "output"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    args.build, args.reference, args.native, args.output = (
        getattr(args, name).resolve() for name in ("build", "reference", "native", "output"))
    args.output.mkdir(parents=True, exist_ok=False)
    own_producers = s.retain(args.output)
    binary, build = n.bind_build(args.build)
    base, source_proof = s.predicates()
    references, reference = s.reference(args.reference)
    report_raw = (args.native/"report.json").read_bytes()
    report = json.loads(report_raw)
    s.need(report["schema"] == "heptatorch.int32-dataflow.native.v1"
           and report["status"] == "PASS_ALL_FACTORY1940_AND_INT32_MUTATION284_NATIVE"
           and report["native_executed"] is True and report["fill_success_required"] is True
           and report["native"] == build["native"] and report["source_sha256"] == build["source_sha256"]
           and report["functions"] == build["functions"], "actual complete gate on the admitted current image")
    inputs_raw = (args.native/"inputs.json").read_bytes()
    results_raw = (args.native/"results.jsonl").read_bytes()
    s.need(s.identity(inputs_raw) == report["inputs"] and s.identity(results_raw) == report["results"],
           "entire retained native inputs and result population")
    inputs = json.loads(inputs_raw)
    s.need(inputs["build"] == build and inputs["reference"] == reference
           and inputs["source_proof"] == source_proof and inputs["native_binary"] == str(binary)
           and inputs["application"] == str(args.build) and inputs["reference_directory"] == str(args.reference)
           and inputs["old_obsolete_build_and_main_executed"] is False,
           "exact source, private reference, application and active entry bindings")
    s.retain(args.native, inputs["sources"])
    records = [json.loads(line) for line in results_raw.splitlines()]
    planned = n.plan(references)
    s.need(len(records) == len(report["runs"]) == len(planned) == 2226,
           "entire factory, mutation and refusal case population")
    wire = s.module(s.ROOT/"tests/differentiable_view_native_review/protocol.py", "int32_factory_pure_wire_replay")
    Test = n.observed_test(base)
    recomputed, unique_owners = [], 0
    try:
        for (kind, index, sample), recorded, receipt in zip(planned, records, report["runs"]):
            name = f"{kind}-{index:04d}"
            s.need(recorded["session"] == receipt["name"] == name, "exact complete case and child order")
            root = args.native/name
            s.need(root.parent == args.native and root.is_dir() and not root.is_symlink(),
                   "contained native case directory")
            replay = Session(root, build["native"], receipt, base.observe)
            def session_factory(executable, directory):
                s.need(executable == binary, "only the admitted original image identity")
                return replay
            replay_wire = types.SimpleNamespace(Payload=wire.Payload, packet=wire.packet, parse=wire.parse,
                reference=wire.reference, Session=session_factory)
            test = Test(replay_wire, binary, args.output/name)
            result = n.execute_case(kind, index, test, sample, base)
            test.finish()
            result["session"] = name
            s.need(result == recorded, "all complete old and added actual-Torch numerical/Owner predicates reproduced")
            s.need((test.directory/"observations.json").read_bytes() == (root/"observations.json").read_bytes()
                   and (test.directory/"owner-order.json").read_bytes() == (root/"owner-order.json").read_bytes(),
                   "all complete original numerical, version, refusal, Owner and event receipts reproduced")
            s.need(test.frame_checks == replay.original_observation["frames"]
                   and test.owner_states == replay.order["owners"], "no unused or altered actual observation metadata")
            unique_owners += len(replay.used_archives)
            recomputed.append(result)
        counts = n.census(recomputed, report["runs"])
        s.need(all(report[key] == value for key, value in counts.items()), "all complete actual native counters")
        s.need({p.name for p in args.native.iterdir() if p.is_dir()} ==
               {"producer", *(row["name"] for row in report["runs"])},
               "all and only expected native producer and case directories")
        s.need(n.bind_build(args.build)[1] == build and s.reference(args.reference)[1] == reference,
               "entire native artifacts and actual reference custody unchanged after replay")
        s.retain(args.native, inputs["sources"])
        s.retain(args.output, own_producers)
        result = dict(schema="heptatorch.int32-dataflow.replay.v1",
            status="PASS_ALL_FACTORY1940_AND_INT32_MUTATION284_RETAINED_RECORDS", **counts,
            native=build["native"], source_sha256=build["source_sha256"], functions=build["functions"],
            native_report=s.identity(report_raw), all_original_predicate_bodies_reexecuted=True,
            all_original_requests_responses_owner_bytes_and_order_consumed=True,
            complete_unique_owner_archives=unique_owners, actual_Torch_custody_rechecked=True,
            whole_successful_mutation_deltas_and_error_rollback_recomputed=True,
            native_executed_in_replay=False, Torch_executed_in_replay=False,
            full_pytorch_rewrite_complete=False)
        n.save(args.output/"report.json", result)
        print(json.dumps(result, sort_keys=True), flush=True)
    except BaseException:
        n.save(args.output/"failure.json", dict(status="FAIL_INT32_DATAFLOW_REPLAY",
            completed=len(recomputed), traceback=traceback.format_exc(),
            native=build["native"], source_sha256=build["source_sha256"]))
        raise


if __name__ == "__main__":
    main()
