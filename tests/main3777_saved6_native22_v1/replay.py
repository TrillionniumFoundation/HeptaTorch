#!/usr/bin/env python3
"""Complete pure transport/Owner replay, without executing an ELF or importing Torch."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON_SHA = "48134495f79d2e4c40b616616de06949de91334aee4179423fdd6ffddf1ab89d"
_common_path = HERE / "common.py"
assert hashlib.sha256(_common_path.read_bytes()).hexdigest() == COMMON_SHA
_spec = importlib.util.spec_from_file_location("smallreduce_application_common", _common_path)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

import argparse
import json
import os
import re
import sys
import zlib

_prefix_path = Path(__file__).resolve().with_name("prefix-policy.py")
_prefix_raw = _prefix_path.read_bytes()
assert hashlib.sha256(_prefix_raw).hexdigest() == "15edf918a2b1c462303c647d397b8989ca7f4b52c6ab877b6de539643949154f"
_prefix_spec = importlib.util.spec_from_file_location("saved6_fixed_prefix_policy", _prefix_path)
P = importlib.util.module_from_spec(_prefix_spec)
_prefix_spec.loader.exec_module(P)
assert _prefix_path.read_bytes() == _prefix_raw


class Replay:
    def __init__(self, directory, wire, cas, memory, reads, native_record, outer_pid):
        self.directory, self.wire, self.memory, self.reads = directory, wire, memory, reads
        self.calls = self.owners = self.rollbacks = 0
        self.saved6_commits = 0
        self.requests = G.raw_transport(reads.bind(directory / "transport/requests.frames.bin"), b"HTOWNR01")
        self.responses = G.raw_transport(reads.bind(directory / "transport/responses.frames.bin"), b"HTOWNS01")
        self.frames = G.json_lines(reads.bind(directory / "frames.jsonl"))
        self.witnesses = G.json_lines(reads.bind(directory / "owner-witnesses.jsonl"))
        self.live = G.json_lines(reads.bind(directory / "owner-live.jsonl"))
        self.transport = G.parse(reads.bind(directory / "transport/transport.json"))
        self.cas = cas.Reader(directory / "owner-cas")
        self.cas_files = {}
        for path in sorted((directory / "owner-cas").rglob("*")):
            G.need(not path.is_symlink(), "no alternate Owner CAS path")
            if path.is_dir():
                continue
            raw = reads.bind(path)
            relative = path.relative_to(directory / "owner-cas").as_posix()
            if relative.startswith("blocks/"):
                G.need(re.fullmatch(r"blocks/[0-9a-f]{64}\.gz", relative) is not None, "canonical complete Owner block name")
                decoder = zlib.decompressobj(31)
                decoded = decoder.decompress(raw) + decoder.flush()
                G.need(decoder.eof and decoder.unused_data == decoder.unconsumed_tail == b"",
                       "entire original single gzip block with no suffix or omitted EOF")
                G.need(G.identity(decoded)["sha256"] == path.name[:-3], "full actual decompressed block identity")
            else:
                G.need(re.fullmatch(r"owners/[0-9a-f]{64}\.json", relative) is not None, "canonical complete Owner manifest")
                value = G.parse(raw)
                G.need(set(value) == {"schema", "bytes", "sha256", "block_bytes", "blocks"}
                       and value["sha256"] == path.stem, "whole original Owner manifest shape")
            self.cas_files[relative] = G.identity(raw)
        self.record = native_record
        G.need(len(self.requests) == len(self.responses) == len(self.frames) == native_record["frames"]
               and len(self.witnesses) == len(self.live) == native_record["owner_observations"],
               "complete original frame and full Owner populations")
        G.need(self.transport["pid"] == native_record["initial_process"]["pid"] == native_record["final_process"]["pid"]
               and self.transport["frames"] == len(self.frames)
               and self.transport["executable_sha256"] == native_record["runtime_identity"]["sha256"]
               and self.transport["exit_code"] == 0 and self.transport["responses_before_stdin_eof"] is True,
               "complete original successful transport receipt")
        G.need(self.transport["rows"] == [
            dict(frame=index + 1, pid=self.transport["pid"], response_bytes=len(response), stdin_open=True)
            for index, response in enumerate(self.responses)], "every original response before stdin EOF")
        G.need(native_record["original_finish_returned"] is True and native_record["stdout_EOF"] is True
               and native_record["stderr_EOF"] is True and native_record["exit_code"] == 0
               and native_record["stderr_bytes"] == native_record["stdout_after_final_complete_response_bytes"] == 0
               and native_record["cleanup_changed_success"] is False, "original unchanged finish and entire empty EOF tails")
        for label in ("initial_process", "final_process"):
            process = native_record[label]
            G.need(process["pid"] == self.transport["pid"] and process["ppid"] == outer_pid
                   and process["executable"] == native_record["runtime"]
                   and process["executable_identity"] == native_record["runtime_identity"],
                   "exact actual process and executable identities")
            prefix = label.replace("_", "-")
            original = {}
            G.need(set(process["records"]) == {"stat", "maps", "cmdline", "environ", "limits", "status"},
                   "all six original complete process records")
            for name, fact in process["records"].items():
                G.need(fact["path"] == prefix + "." + name + ".bin", "exact original process record path")
                original[name] = reads.bind(directory / fact["path"], {key: fact[key] for key in ("bytes", "sha256")})
            fields = original["stat"].decode("ascii").rsplit(")", 1)[1].split()
            G.need(int(fields[1]) == outer_pid and int(fields[19]) == process["start_ticks"]
                   and original["cmdline"] == os.fsencode(native_record["runtime"]) + b"\0"
                   and original["environ"] == b"PATH=\0",
                   "full source-derived original direct child argv/environment and incarnation")
            mappings = [line.split(None, 5) for line in original["maps"].decode("ascii").splitlines()]
            G.need(any(len(row) == 6 and row[5] == native_record["runtime"] and "x" in row[1]
                       for row in mappings), "actual selected ELF executable mapping in complete /proc record")
        G.need(native_record["initial_process"]["start_ticks"] == native_record["final_process"]["start_ticks"],
               "same child through the original successful finish")
        self.call([], "initialize")

    def owner(self, label):
        G.need(self.owners < len(self.witnesses), "no missing full Owner read")
        witness, live = self.witnesses[self.owners], self.live[self.owners]
        G.need(set(witness) == {"label", "frame", "sha256", "length", "pointer", "pid"}
               and set(live) == {"label", "frame", "sha256", "length", "pointer", "pid", "live"}
               and {key: value for key, value in live.items() if key != "live"} == witness
               and witness["label"] == label and witness["frame"] == self.calls
               and witness["pid"] == self.transport["pid"] and type(live["live"]) is int and live["live"] == 1
               and type(witness["pointer"]) is int and witness["pointer"] > 0
               and type(witness["length"]) is int and 0 < witness["length"] <= 64 << 20,
               "every original pointer/length/live/whole-byte observation")
        raw = self.cas.get(witness["sha256"], witness["length"])
        self.owners += 1
        return dict(pointer=witness["pointer"], length=witness["length"], bytes=raw, live=live["live"])

    def call(self, commands, label, status=0):
        before = self.owner(label + ":before") if status else None
        G.need(self.calls < len(self.requests), "no omitted or added public native frame")
        request, response = self.requests[self.calls], self.responses[self.calls]
        G.need(request == self.wire.packet(commands), "complete original public request bytes")
        actual, replies = self.wire.parse(response)
        self.calls += 1
        record = dict(label=label, frame=self.calls, expected_status=status, actual_status=actual,
                      request_sha256=G.identity(request)["sha256"], response_sha256=G.identity(response)["sha256"])
        if status:
            after = self.owner(label + ":after")
            record["owner_unchanged"] = before == after
            self.rollbacks += 1
            G.need(before == after and not replies, "entire actual refused Owner/pointer/live and no partial response")
        else:
            G.need(len(replies) == len(commands) and [row["opcode"] for row in replies] == [row[0] for row in commands],
                   "every complete ordered actual native response")
        G.need(actual == status and self.frames[self.calls - 1] == record, "exact original status and frame receipt")
        return replies


    def call_saved6(self, commands, label, policy):
        """Consume exactly the selected actual error6 frame and both complete Owner reads."""
        P.request(commands, label, policy)
        G.need(getattr(self, "case_policy", None) == policy, "same fixed case and selected prefix policy")
        before = self.owner(label + ":before")
        G.need(self.calls < len(self.requests), "one existing complete selected native frame")
        request, response = self.requests[self.calls], self.responses[self.calls]
        G.need(request == self.wire.packet(commands), "complete actual selected57 request")
        actual, replies = self.wire.parse(response)
        self.calls += 1
        after = self.owner(label + ":after")
        record = dict(label=label, frame=self.calls, expected_status=6, actual_status=actual,
                      request_sha256=G.identity(request)["sha256"], response_sha256=G.identity(response)["sha256"],
                      owner_unchanged=before == after, error_prefix_policy=policy["policy"],
                      case_index=policy["case_index"])
        G.need(self.frames[self.calls - 1] == record and actual == 6 and replies == []
               and before["bytes"] != after["bytes"] and before["live"] == after["live"] == 1,
               "entire selected error6 receipt and actual changed Owner; no simulated frame")
        self.saved6_commits += 1
        return replies

    def observe(self, label, handles):
        return G.observe(self.owner(label + ":committed"), self.calls, label, handles, self.memory.Memory)

    def finish(self):
        G.need(self.calls == len(self.frames) and self.owners == len(self.witnesses)
               and self.rollbacks == self.record["rollback_frames"]
               and self.saved6_commits == self.record["saved6_prefix_commits"]
               and self.rollbacks + self.saved6_commits == self.record["status_error_frames"],
               "whole original frame/Owner/rollback EOF")
        expected_owners = {name.removeprefix("owners/").removesuffix(".json")
                           for name in self.cas_files if name.startswith("owners/")}
        expected_blocks = {name.removeprefix("blocks/").removesuffix(".gz")
                           for name in self.cas_files if name.startswith("blocks/")}
        G.need(self.cas.used_owners == expected_owners and self.cas.used_blocks == expected_blocks,
               "all complete original Owner bytes and every compressed block consumed")
        report = dict(schema="heptatorch.whole-owner-cas.v1", block_bytes=65536,
                      unique_blocks=len(expected_blocks), unique_owners=len(expected_owners),
                      actual_observations=self.owners,
                      cumulative_raw_bytes=sum(row["length"] for row in self.witnesses),
                      stored_compressed_block_bytes=sum(row["bytes"] for name, row in self.cas_files.items() if name.startswith("blocks/")),
                      full_raw_owner_bytes_retained=True)
        G.need(report == self.record["complete_owner_storage"], "all original complete Writer statistics")


def pure_report(native_root, binding, outer, reads):
    cases, cases_code = G.local("cases.py")
    memory, memory_code = G.local("observer.py")
    source_binding, source_binding_code = G.local("source_binding.py")
    source_binding_raw = reads.bind(HERE / "source-binding.json", G.contract()["local_inputs"]["source-binding.json"])
    failure, failure_code = G.local("failure.py")
    original, wire, cas, original_code = G.runner_modules()
    G.need(binding["Owner_source"] == G.contract()["required_Owner"]
           and len(binding["complete_actual_Owner_files"]) == 5, "same complete actual Owner contract in pure replay")
    report = G.parse(reads.bind(native_root / "report.json"))
    prefix_code = G.verify_actual(P, HERE / "prefix-policy.py", G.contract()["local_inputs"]["prefix-policy.py"])
    G.need(report["schema"] == "heptatorch.main3777.saved6-22.native.v1"
           and report["status"] == "PASS_ALL_TWENTYTWO_SAVED6_3777_DOUBLE_COLD_NATIVE_TRAJECTORIES"
           and report["native_executed"] is True and report["Torch_executed"] is False
           and report["public_frames"] == 4270 and report["complete_owner_observations"] == 5418
           and report["original_protocol_refusals"] == 574 and report["complete_atomic_refusals"] == 570
           and report["saved6_prefix_commits"] == 4 and len(report["cases"]) == 44,
           "complete actual original native gate receipt")
    G.need(report["complete_actual_code"] ==
           dict(cases=cases_code, source_binding=source_binding_code, observer=memory_code, failure=failure_code,
                prefix_policy=prefix_code, **original_code),
           "actual original native module and observer full 19-field code")
    expected_abi = {}
    expected_current_source = {}
    expected_legacy = {}
    expected_created = {}
    created_evidence = G.parse(reads.bind(HERE / "created-leaf-protocol-evidence.json",
                                        G.contract()["local_inputs"]["created-leaf-protocol-evidence.json"]))
    legacy_evidence = G.parse(reads.bind(HERE / "legacy-protocol-evidence.json",
                                        G.contract()["local_inputs"]["legacy-protocol-evidence.json"]))
    for variant in ("a", "b"):
        source = reads.bind(Path(binding["images"][variant]["source_path"]),
                            binding["images"][variant]["source"])
        expected_abi[variant] = memory.validate_source(source)
        historical_parent, expected_current_source[variant] = source_binding.bind_received(source, source_binding_raw, binding["complete_donor_source_files"], reads.bind)
        G.need(expected_current_source[variant] == binding["complete_current_source_binding"]
               and source_binding_code == binding["complete_current_source_binding_code"],
               "whole actual Bool+ordinary57 source binding reconstructed for each cold image")
        expected_legacy[variant] = cases.validate_legacy_protocol_source(historical_parent, legacy_evidence)
        expected_created[variant] = cases.validate_created_leaf_protocol_source(historical_parent, created_evidence)
        G.need(expected_created[variant] == binding["complete_original147_created_leaf_contract_source"],
               "same entire original-created leaf contract bound to each actual core")
        G.need(expected_legacy[variant] == binding["complete_legacy_inline_contract_source"],
               "whole exact original35 family/query/release source receipts")
    G.need(report["complete_current_source_binding"] == expected_current_source,
           "every combined3435 source-binding field consumed without omissions")
    G.need(report["complete_owner_source_abi"] == expected_abi,
           "complete actual parent and candidate Owner ABI source receipts")
    G.need(report["complete_legacy_inline_contract_source"] == expected_legacy,
           "every full new original-contract source field is consumed in pure replay")
    G.need(report["complete_original147_created_leaf_contract_source"] == expected_created,
           "all complete new original-contract receipt fields consumed in independent pure replay")
    fixture = cases.load()
    result = []
    for number, record in enumerate(report["cases"]):
        variant = "a" if number < 22 else "b"
        index = number % 22
        item = fixture["cases"][index]
        G.need(record["variant"] == variant and record["index"] == index
               and record["name"] == item["recipe"]["name"] and record["status"] == "PASS_NATIVE_TRAJECTORY"
               and record["runtime"] == binding["images"][variant]["runtime_path"]
               and record["runtime_identity"] == binding["images"][variant]["native"],
               "all declared22 recipes on both exact3424 cold images")
        directory = native_root / variant / ("%02d" % index)
        G.need(G.parse(reads.bind(directory / "report.json")) == record, "entire per-process native report")
        replay = Replay(directory, wire, cas, memory, reads, record, outer["pid"])
        replay.case_policy = P.selected(item)
        observed = cases.execute(replay, item)
        actual_raw = reads.bind(directory / "trajectory.json", record["trajectory_identity"])
        G.need(observed == G.parse(actual_raw), "entire actual trajectory reconstructed from full raw transport and Owner")
        replay.finish()
        result.append(dict(variant=variant, index=index, trajectory=observed,
                           complete_owner_storage=record["complete_owner_storage"]))
    return dict(schema="heptatorch.main3777.saved6-22.native-pure.v1",
                status="PASS_ALL_ORIGINAL_NATIVE_BYTES_AND_EOF", trajectories=result,
                public_frames=4270, complete_owner_observations=5418, original_refusals=574,
                complete_atomic_refusals=570, saved6_prefix_commits=4,
                native_executed_by_reader=False, Torch_executed_by_reader=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("native", "binding", "native-process", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    reads = G.Reads()
    G.source_inventory(reads)
    binding = G.parse(reads.bind(args.binding.resolve(strict=True)))
    outer = G.parse(reads.bind(args.native_process.resolve(strict=True)))
    G.need(outer == G.parse(reads.bind(args.native_process.parent / "runner.json"))
           and outer["started"] is True and outer["exit_code"] == 0 and outer["stdout_EOF"] is True
           and outer["stderr_EOF"] is True and outer["stderr_bytes"] == 0
           and outer["forced_cleanup"] is False and not outer.get("timed_out")
           and not outer["cleanup_errors"] and not outer["running_descendants_after_cleanup"]
           and not outer["terminated_process_groups"], "complete native observer supervisor receipt")
    for channel in ("stdout", "stderr"):
        stream = reads.bind(args.native_process.parent / ("runner." + channel))
        G.need(G.identity(stream) == dict(bytes=outer[channel + "_bytes"], sha256=outer[channel + "_sha256"]),
               "entire supervised native observer output")
    result = dict(schema="heptatorch.main3777.saved6-22.native-pure.v1", status="FAIL_PURE_REPLAY",
                  native_executed_by_reader=False, Torch_executed_by_reader=False)
    try:
        result = pure_report(args.native.resolve(strict=True), binding, outer, reads)
        result["complete_input_reads"] = reads.unchanged()
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error))
        raise
    finally:
        result["captured_input_reads"] = dict(sorted(reads.rows.items()))
        G.dump(output / "report.json", result)
        print(json.dumps({key: result[key] for key in ("schema", "status", "native_executed_by_reader", "Torch_executed_by_reader")}), flush=True)


if __name__ == "__main__":
    main()
