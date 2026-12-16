#!/usr/bin/env python3
"""Purely replay every complete paired request, response, Owner and original cold-build predicate."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import struct
import sys

HERE = Path(__file__).resolve().parent
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "88a50503bdc7c8e224d932347b695557f57d982c33a0c9d02e83205903ba7777":
    raise AssertionError("complete common reader")
_spec = importlib.util.spec_from_file_location("leaf_replay_common", _path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
native = common.load(HERE / "native.py", "leaf_frozen_native_predicates", "cb34bfb4b6eab3fef2211875cfb6efab786552c5e05a31790eebfafefeb9fc05")
cases, admission, wire, cas = native.cases, native.admission, native.wire, native.cas
need = common.need
s = common


def json_lines(path):
    return [json.loads(line) for line in path.read_bytes().splitlines() if line.strip()]



class Replay:
    def __init__(self, directory, expected):
        self.output = directory
        self.frames = json_lines(directory / "frames.jsonl")
        self.witnesses = json_lines(directory / "owner-witnesses.jsonl")
        self.transport = json.loads((directory / "transport/transport.json").read_bytes())
        self.requests = (directory / "transport/requests.frames.bin").open("rb")
        self.responses = (directory / "transport/responses.frames.bin").open("rb")
        self.reader = cas.Reader(directory / "owner-cas")
        self.calls = self.owners = self.rollbacks = self.logical_bytes = 0
        need(self.transport["exit_code"] == 0 and self.transport["responses_before_stdin_eof"] is True
             and self.transport["executable_sha256"] == expected["native_sha256"]
             and self.transport["pid"] == expected["pid"] > 0
             and self.transport["frames"] == len(self.frames) == len(self.transport["rows"]),
             "entire actual completed native transport and selected ELF")
        for index,row in enumerate(self.transport["rows"],1):
            need(row["frame"] == index and row["pid"] == expected["pid"] and row["stdin_open"] is True,
                 "every actual response completed before stdin EOF")
        self.call([], "initialize")

    def owner(self,label):
        need(self.owners < len(self.witnesses), "every required complete Owner observation exists")
        row = self.witnesses[self.owners]
        need(row["label"] == label and row["frame"] == self.calls
             and row["pid"] == self.transport["pid"] and row["live"] == 1,
             "actual whole Owner observation at exact command boundary")
        raw = self.reader.get(row["sha256"],row["length"])
        need(common.identity(raw) == dict(bytes=row["length"],sha256=row["sha256"])
             and (row["pointer"] == 0) == (row["length"] == 0), "entire actual Owner and pointer extent")
        self.owners += 1
        self.logical_bytes += len(raw)
        return dict(pointer=row["pointer"],length=row["length"],bytes=raw,live=row["live"])

    @staticmethod
    def frame(stream, magic):
        head = stream.read(16)
        s.need(len(head) == 16, "complete outer transport header")
        got_magic, length = struct.unpack("<8sQ", head)
        s.need(got_magic == magic and 32 <= length <= 1 << 20,
               "exact outer transport framing")
        body = stream.read(length)
        s.need(len(body) == length, "complete framed transport body")
        return body


    def call(self,commands,label,expected=0,observe=False):
        need(self.calls < len(self.frames), "required complete actual frame exists")
        before = self.owner(label + ":before") if self.calls else None
        request = wire.packet(commands)
        need(self.frame(self.requests,b"HTOWNR01") == request, "whole original request regenerated from exact recipe")
        response = self.frame(self.responses,b"HTOWNS01")
        actual,replies = wire.parse(response)
        self.calls += 1
        after = self.owner(label + ":after")
        record = dict(label=label,frame=self.calls,expected_status=expected,observe_contract=observe,
            actual_status=actual,request_sha256=common.identity(request)["sha256"],
            response_sha256=common.identity(response)["sha256"])
        if actual:
            need(before is not None and before == after and replies == [],
                 "all original failed transaction bytes and pointer roll back without partial replies")
            self.rollbacks += 1
            record["owner_unchanged"] = True
        else:
            need(len(replies) == len(commands)
                 and [reply["opcode"] for reply in replies] == [command[0] for command in commands],
                 "every original ordered raw response without host value projection")
        need(self.frames[self.calls-1] == record
             and self.transport["rows"][self.calls-1]["response_bytes"] == len(response),
             "entire actual frame receipt and outer response length")
        need(observe or actual == expected, (label,"actual recorded transaction status",actual,expected))
        return dict(**record,replies=replies,before=before,after=after)


    def finish(self,expected):
        need(self.calls == len(self.frames) == expected["frames"]
             and self.owners == len(self.witnesses) == expected["owner_observations"]
             and self.rollbacks == expected["rollback_frames"],
             "all actual frames and every complete Owner observation consumed")
        need(self.requests.read() == self.responses.read() == b"", "complete transport EOF without suffix")
        self.requests.close();self.responses.close()
        owner_paths = list((self.output / "owner-cas/owners").iterdir())
        block_paths = list((self.output / "owner-cas/blocks").iterdir())
        need(all(path.is_file() and path.suffix == ".json" for path in owner_paths)
             and all(path.is_file() and path.suffix == ".gz" for path in block_paths),
             "entire actual CAS file population")
        need(self.reader.used_owners == {path.stem for path in owner_paths}
             and self.reader.used_blocks == {path.stem for path in block_paths},
             "every retained complete Owner manifest and compressed block actually decoded")
        storage = dict(schema="heptatorch.whole-owner-cas.v1",block_bytes=65536,
            unique_blocks=len(block_paths),unique_owners=len(owner_paths),
            actual_observations=self.owners,cumulative_raw_bytes=self.logical_bytes,
            stored_compressed_block_bytes=sum(path.stat().st_size for path in block_paths),
            full_raw_owner_bytes_retained=True)
        need(expected["owner_storage"] == storage and expected["exit_code"] == 0
             and expected["stdout_EOF"] is expected["stderr_EOF"] is True,
             "complete actual Owner writer population and terminal process evidence")
        return dict(frames=self.calls,owner_observations=self.owners,rollback_frames=self.rollbacks,
            complete_owner_bytes_read=self.logical_bytes,complete_owner_storage=storage,
            all_requests_and_responses_replayed=True,all_owner_manifests_and_blocks_read=True)


def process_evidence(directory,actual,binary,build,execution,label):
    need(actual["pid"] == execution["pid"] and actual["stdin_open"] is actual["process_alive"] is True
         and actual["selected_executable"] == str(binary)
         and actual["actual_proc_exe"] == build["native"]
         and actual["original_transport_executable_sha256"] == build["native"]["sha256"]
         and actual["actual_proc_file_stat"] == {key:getattr(binary.stat(),key) for key in common.STAT_FIELDS},
         "complete recorded actual process inode and selected whole executable")
    need(label in ("before","after"), "explicit actual process observation role")
    need(actual["frame"] == (1 if label == "before" else execution["frames"]),
         "actual executable observation at complete first/final frame")
    maps = common.Inputs().read(directory / (label + ".maps"))
    limits = common.Inputs().read(directory / (label + ".limits"))
    need(actual["maps"] == common.identity(maps) and actual["limits"] == common.identity(limits)
         and str(binary).encode() in maps, "every byte of actual process mapping and limits evidence")
    return dict(pid=actual["pid"],frame=actual["frame"],actual_proc_exe=actual["actual_proc_exe"],
                maps=actual["maps"],limits=actual["limits"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native","parent-build","candidate-build","preflight","output"):
        parser.add_argument("--" + name,type=Path,required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "complete isolated pure reader invocation")
    directory = args.native.resolve(strict=True)
    builds = {"parent":args.parent_build.resolve(strict=True),"candidate":args.candidate_build.resolve(strict=True)}
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists()
         and all(root != output and root not in output.parents for root in [directory,*builds.values()]),
         "fresh final report outside all admitted evidence")
    inventory = common.inventory(directory)
    report = json.loads(common.Inputs().read(directory / "report.json"))
    fields = {"schema","status","source_preflight","admission","sources","sides","native_executed",
        "actual_Torch_executed","saved_failure_cause_confirmed","old_run49804650246_reclassified",
        "full_typed3104_executed","runtime_qualified","public_qualification","paired_contract",
        "post_execution_admission","side_inventories"}
    need(set(report) == fields
         and report["schema"] == "heptatorch.public-leaf-canonical-handle.paired-native.v1"
         and report["status"] == "PASS_ACTUAL_PAIRED_CANONICAL_LEAF_CONTRACT_ONLY"
         and report["native_executed"] is True
         and all(report[key] is False for key in ("actual_Torch_executed","saved_failure_cause_confirmed",
             "old_run49804650246_reclassified","full_typed3104_executed","runtime_qualified"))
         and report["public_qualification"] == "HOLD", "exact actual paired native scope and final fields")
    preflight = common.preflight(args.preflight.resolve(strict=True))
    need(preflight == report["source_preflight"], "same complete source preflight")
    proof = admission.admit(builds["parent"],builds["candidate"])
    need(proof == report["admission"] == report["post_execution_admission"],
         "all original source/build predicates independently replayed on the same four complete images")
    sources = common.source_inventory()
    need(sources == report["sources"], "every complete current actual producer source")
    expected_sources = {}
    for relative,fact in sources.items():
        snapshot = directory / "producer" / relative
        need(common.Inputs().read(snapshot,fact) == common.Inputs().read(common.ROOT / relative,fact),
             "same entire original producer file and archived byte copy")
        expected_sources[relative] = dict(**fact,mode=0o400)
    need(common.inventory(directory / "producer") == expected_sources, "complete producer snapshot census")
    results, consumed, processes = {}, {}, {}
    need(set(report["sides"]) == set(report["side_inventories"]) == {"parent","candidate"},
         "both complete actual side result populations")
    for side in ("parent","candidate"):
        actual = report["sides"][side]
        child_directory = directory / side
        need(actual == json.loads(common.Inputs().read(child_directory / "result.json"))
             and set(actual) == {"result","execution","actual_process_before","actual_process_after",
                                  "actual_executed_cold_image","identical_cold_b_image_admitted"}
             and actual["actual_executed_cold_image"] == "cold-a"
             and actual["identical_cold_b_image_admitted"] is True
             and common.inventory(child_directory) == report["side_inventories"][side],
             "complete side result and same-byte evidence census")
        replay = Replay(child_directory,actual["execution"])
        result = cases.run_all(replay)
        need(result == actual["result"], "every complete original case and control result regenerated")
        consumed[side] = replay.finish(actual["execution"])
        processes[side] = {label:process_evidence(child_directory,actual["actual_process_" + label],
            builds[side] / "cold-a/heptatorch",proof["sides"][side],actual["execution"],label)
            for label in ("before","after")}
        results[side] = actual
    need(results["parent"]["execution"]["pid"] != results["candidate"]["execution"]["pid"],
         "two separate actual native children")
    paired = native.pair_contract(results)
    need(paired == report["paired_contract"] and common.inventory(directory) == inventory
         and common.source_inventory() == sources
         and common.preflight(args.preflight.resolve(strict=True)) == preflight,
         "all original complete evidence, sources and exact paired outcome unchanged")
    need(admission.admit(builds["parent"],builds["candidate"]) == proof,
         "full source and cold reader inputs unchanged after every archived native record")
    final = dict(schema="heptatorch.public-leaf-canonical-handle.paired-final.v1",
        status="PASS_COMPLETE_ACTUAL_PAIRED_LEAF_CONTRACT_AND_PURE_REPLAY",
        qualification_scope="complete_fixed2440_leaf_return_contract_only",
        complete_admission=proof,complete_source_preflight=preflight,complete_sources=sources,
        original_execution_report=common.identity(common.Inputs().read(directory / "report.json")),
        complete_execution_inventory=inventory,complete_raw_replays=consumed,
        complete_actual_process_evidence=processes,paired_contract=paired,
        native_executed_by_reader=False,Torch_executed_by_reader=False,
        parent_counterexamples_reclassified_as_pass=False,
        historical_failed_run_reclassified=False,full_typed3104_executed=False,
        general_public_leaf_qualification=False,runtime_qualified=False,public_qualification="HOLD")
    output.parent.mkdir(parents=True,exist_ok=True)
    common.write_json(output,final)
    print(common.canonical(dict(status=final["status"],**paired,runtime_qualified=False,public_qualification="HOLD")))


if __name__ == "__main__":
    main()
