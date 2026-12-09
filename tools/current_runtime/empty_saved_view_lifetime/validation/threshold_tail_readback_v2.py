#!/usr/bin/env python3
"""Read every saved empty-tail frame/physical owner; never run native code or Torch."""
import argparse
from collections import OrderedDict
import hashlib
import importlib.util
import json
import lzma
import math
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parents[2]
REPLAY = "fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea"
QUALIFIER = "9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7"
ORIGINAL = "22aeebaae46e595a7a15e1d0e42928bc37dfe1cb9be3af70bfd747c25d88a7fd"
CLIENT = "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"

def module(path, name, digest):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    sys.modules[name] = m
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), m.__dict__)
    return m

lib = module(HERE / "replay.py", "threshold_empty_tail_saved_reader", REPLAY)
need, read, sha, inside, frames, dump = lib.need, lib.read, lib.sha, lib.inside, lib.frames, lib.dump

class Owners:
    def __init__(self, directory, manifest, life, Memory):
        self.directory, self.rows = directory, manifest["owner_manifest"]
        self.cache, self.seen = OrderedDict(), set()
        self.life, self.Memory = life, Memory
        self.counts = {}
        need(len(self.rows) == manifest["owner_files"]
             and sum(r["bytes"] for r in self.rows.values()) == manifest["owner_raw_bytes"],
             "complete raw owner denominator")
        actual = {p.name for p in (directory / "owners").iterdir()}
        need(actual == {Path(r["path"]).name for r in self.rows.values()}, "no missing or extra owner files")
    def get(self, digest):
        if digest in self.cache:
            value = self.cache.pop(digest)
            self.cache[digest] = value
            return value
        r = self.rows[digest]
        need(r["sha256"] == digest, "exact owner manifest key")
        packed = read(inside(self.directory, r["path"]), r["compressed_sha256"])
        need(len(packed) == r["compressed_bytes"] and r["bytes"] <= 64 * (1 << 20),
             "complete bounded owner extent")
        d = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
        raw = d.decompress(packed, max_length=r["bytes"] + 1)
        need(d.eof and not d.unused_data and len(raw) == r["bytes"] and sha(raw) == digest,
             "single XZ through EOF and complete physical owner raw SHA")
        self.counts[digest] = self.life.counts({"bytes":raw}, self.Memory)
        self.seen.add(digest)
        self.cache[digest] = raw
        while len(self.cache) > 8:
            self.cache.popitem(last=False)
        return raw
    def owner(self, ref):
        need({k:v for k,v in ref.items() if k not in ("pointer","length","live")}
             == self.rows[ref["sha256"]], "exact physical owner reference")
        raw = self.get(ref["sha256"])
        need(ref["live"] == 1 and type(ref["pointer"]) is int
             and ref["length"] == len(raw) and (ref["pointer"] == 0) == (len(raw) == 0),
             "actual owner descriptor")
        return dict(pointer=ref["pointer"], length=ref["length"], live=1, bytes=raw)

def command_words(body):
    need(len(body) >= 32 and body[:8] == b"HTORCH03", "original v3 command magic")
    count, extent, zero = struct.unpack_from("<3Q", body, 8)
    need(extent == len(body) and zero == 0 and 32 + 64 * count <= len(body),
         "complete original command packet")
    return [struct.unpack_from("<8Q", body, 32 + 64 * i) for i in range(count)]

def verify_boundary_prewarm(a, all_requests, all_responses, tr, life, Memory, wire, cleanup):
    directory=a.directory/"page-boundary-prewarm"
    report=lib.jsonfile(a.directory/"page-boundary-prewarm.json")
    capture=lib.jsonfile(directory/"capture.json")
    need(report["capture"]==capture and report["public_creates"]==report["successful_public_releases"]==252
         and report["applies_only_to_tail_only_phase"] is True and report["added_to_full9680"] is False,
         "explicit bounded public prewarm applies only to the short tail run")
    owners=Owners(directory,capture,life,Memory)
    requests=frames(read(directory/"requests.frames.bin",capture["requests.frames.bin"]["sha256"]),b"HTOWNR01")
    responses=frames(read(directory/"responses.frames.bin",capture["responses.frames.bin"]["sha256"]),b"HTOWNS01")
    raw=read(directory/"owner-events.jsonl",capture["owner-events.jsonl"]["sha256"])
    events=[json.loads(line) for line in raw.splitlines()]
    need(raw.endswith(b"\n") and len(events)==len(requests)==len(responses)==504,
         "all public prewarm frames through EOF")
    first,last=capture["first_native_frame"],capture["last_native_frame"]
    need(capture["frames"]==504 and capture["pid"]==tr["pid"] and last-first+1==504
         and all_requests[first-1:last]==requests and all_responses[first-1:last]==responses,
         "prewarm is the exact original native stream interval")
    initial=owners.owner(events[0]["before"]);prior=None;active=None;pair_before=None;checks=0
    for i,(event,request,response) in enumerate(zip(events,requests,responses,strict=True),1):
        need(event["window_frame"]==i and event["native_frame"]==first+i-1
             and event["pid"]==tr["pid"] and event["phase"]=="legal-public-empty-create-release-to-boundary"
             and event["request_bytes"]==len(request) and event["request_sha256"]==sha(request)
             and event["response_bytes"]==len(response) and event["response_sha256"]==sha(response),
             "exact prewarm frame, PID, phase, and full request/response bytes")
        before,after=owners.owner(event["before"]),owners.owner(event["after"])
        if prior is not None:need(prior==before,"prewarm full owners form one state sequence")
        commands=command_words(request);status,records=wire.parse(response)
        need(status==0 and len(commands)==len(records)==1,"successful single public prewarm command")
        c,r=commands[0],records[0]
        need(c[0]==r["opcode"] and r["payload"]==b"","exact public prewarm response")
        if i%2:
            need(active is None and c==(97,0,96,0,0,0,0,0)
                 and struct.unpack_from("<8Q",request,96)==(1,0,0,0,0,0,160,0)
                 and len(request)==160,"independent canonical empty F32 factory packet")
            active=r["value"];pair_before=before
            node=Memory(after["bytes"]).node(active)
            need(node[0]==1 and node[1]==0 and node[72]==0,"actual empty F32 Tensor created")
        else:
            need(active is not None and c==(41,active,0,0,0,0,0,0) and r["value"]==1,
                 "exact actual public release of the preceding allocation")
            proof=cleanup.check(pair_before,after,life,Memory)
            need(proof["newly_allocated_descriptors"]==1 and proof["added_pages"]==0,
                 "every prewarm allocation is released with all old state preserved")
            checks+=1;active=None
        prior=after
    final=cleanup.check(initial,prior,life,Memory)
    need(final==report["cleanup"] and final["baseline_highwater"]==2
         and final["terminal_highwater"]==254 and checks==252 and active is None,
         "complete prewarm cleanup proof reconstructed")
    for digest in owners.rows:owners.get(digest)
    need(owners.seen==set(owners.rows),"every prewarm owner fully decoded")
    return dict(frames=504,public_creates=252,successful_releases=252,
        complete_cleanup_replays=252,owner_files=len(owners.seen),
        owner_raw_bytes=capture["owner_raw_bytes"],cleanup=final)

def run(a):
    need(__debug__, "assertions enabled")
    q = module(HERE.parent / "qualify.py", "threshold_tail_readback_helpers", QUALIFIER)
    ctx = q.helpers()
    cleanup = module(HERE / "descriptor_page_cleanup.py", "threshold_page_cleanup_readback",
        "6fe0f38757726e5e60f31b8cb1f4dff5079673ef9da0dd93128ea57b2af954e3")
    read(HERE / "descriptor_page_cleanup.py", "6fe0f38757726e5e60f31b8cb1f4dff5079673ef9da0dd93128ea57b2af954e3")
    wire, life, Memory, prod = (ctx[n] for n in ("wire","life","Memory","prod"))
    original = ROOT / "tools/current_runtime/parameterized_threshold_f32/qualify.py"
    read(original, ORIGINAL)
    oq = module(original, "threshold_tail_original_declarations", ORIGINAL)
    terminal = lib.jsonfile(a.metadata / "terminal-status.json")
    need(terminal["job_id"] == a.expected_job_id and terminal["state"] == "succeeded"
         and terminal["exit_code"] == 0 and terminal["output_complete"]
         and terminal["output_durable"] and terminal["terminal_publication_confirmed"]
         and terminal["cancelled"] is False and terminal["timed_out"] is False,
         "authoritative successful original outer job")
    for channel in ("stdout","stderr"):
        need(terminal["log_synced"][channel] and not terminal["log_truncated"][channel]
             and terminal["log_errors"][channel] is None
             and terminal["log_bytes"][channel]["seen"] == terminal["log_bytes"][channel]["stored"],
             "complete authoritative outer streams")
        need(len(read(a.metadata / channel)) == terminal["log_bytes"][channel]["stored"],
             "complete outer stream bytes")
    process = lib.jsonfile(a.metadata / "process.json")
    need(process["exit_code"] == 0 and process["timed_out"] is False
         and process["stdout_EOF"] and process["stderr_EOF"] and process["source_unchanged"]
         and process["python_unchanged"] and process["child_timeout_seconds"] in (900,5400),
         "actual locked reference/native child completed with both EOF")
    for channel in ("stdout","stderr"):
        raw = read(a.metadata / ("child." + channel), process[channel + "_sha256"])
        need(len(raw) == process[channel + "_bytes"], "full child stream bytes")
    need(process["stderr_bytes"] == 0, "no child stderr")
    successor = lib.jsonfile(a.directory / "successor-report.json", a.expected_report_sha256)
    need(successor["status"] in ("PASS_TAIL_ONLY", "PASS_ORIGINAL9680_WITH_EMPTY_TAIL_SUCCESSOR")
         and successor["whole_file_inverse_exact"] and successor["all_inputs_unchanged"],
         "actual scoped successor success")
    report = lib.jsonfile(a.directory / "report.json", successor["report_sha256"])
    source = read(a.build_directory / "runtime.hepta", successor["source_sha256"])
    read(a.build_directory / "heptatorch", successor["native_sha256"])
    sources = lib.jsonfile(a.directory / "successor-source-input-manifest.json")
    need(len(sources) == successor["source_inputs"], "complete frozen source inventory")
    for entry in sources:
        raw = read(inside(a.directory, entry["snapshot"]), entry["sha256"])
        need(len(raw) == entry["bytes"], "complete source snapshot")
    proof = lib.jsonfile(a.directory / "whole-file-derivation.json")
    derived = read(a.directory / "derived-qualify.py", proof["derived_sha256"])
    inverse = derived
    for edit in reversed(proof["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(inverse.count(after) == 1, "single inverse observer site")
        inverse = inverse.replace(after, before, 1)
    need(inverse == read(original) and sha(inverse) == ORIGINAL, "every original observer byte restored")
    tail_proof = lib.jsonfile(a.directory / "tail-whole-file-derivation.json", successor["tail_derivation_sha256"])
    need(tail_proof["whole_file_inverse_exact"] and successor["tail_whole_file_inverse_exact"], "explicit complete tail inverse")
    executed_tail = next(e for e in sources if e["path"] == str(HERE / "threshold_tail_v2.py"))
    tail_source = read(inside(a.directory, executed_tail["snapshot"]), tail_proof["successor_tail_sha256"])
    restored_tail = tail_source
    for edit in reversed(tail_proof["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(restored_tail.count(after) == 1, "exact new tail inverse site")
        restored_tail = restored_tail.replace(after, before, 1)
    need(restored_tail == read(HERE / "threshold_tail.py", "3a68e1c227b50243070fddf2085dddb4a42fff45f6af22ec8c1fc48e575525aa"),
         "complete old failed tail restored without reclassifying its result")
    directory = a.directory / "empty-tail"
    tail = lib.jsonfile(directory / "report.json", successor["tail_report_sha256"])
    capture = lib.jsonfile(directory / "capture.json")
    need(capture == tail["capture"] and tail["totals"] == successor["tail"],
         "tail report exactly binds complete capture")
    need(tail["status"] == "PASS_TWO_EMPTY_TAIL_CONTROLS"
         and tail["totals"] == tail["expected"], "all additional assertions completed")
    owners = Owners(directory, capture, life, Memory)
    for digest in owners.rows:
        owners.get(digest)
    requests = frames(read(directory / "requests.frames.bin", capture["requests.frames.bin"]["sha256"]), b"HTOWNR01")
    responses = frames(read(directory / "responses.frames.bin", capture["responses.frames.bin"]["sha256"]), b"HTOWNS01")
    events_raw = read(directory / "owner-events.jsonl", capture["owner-events.jsonl"]["sha256"])
    events = [json.loads(line) for line in events_raw.splitlines()]
    need(events_raw.endswith(b"\n") and len(requests) == len(responses) == len(events) == capture["frames"],
         "every physical tail frame and event through EOF")
    tr = lib.jsonfile(a.directory / "native/transport.json")
    all_requests = frames(read(a.directory / "native/requests.frames.bin"), b"HTOWNR01")
    all_responses = frames(read(a.directory / "native/responses.frames.bin"), b"HTOWNS01")
    need(tr["pid"] == capture["pid"] and tr["exit_code"] == 0
         and tr["executable_sha256"] == successor["native_sha256"]
         and tr["responses_before_stdin_eof"] is True
         and tr["frames"] == len(tr["rows"]) == len(all_requests) == len(all_responses),
         "actual native process, executable and all envelope frames")
    for i, row in enumerate(tr["rows"], 1):
        need(row == dict(frame=i,pid=tr["pid"],response_bytes=len(all_responses[i-1]),stdin_open=True),
             "each main native frame has its actual transport receipt")
    first, last = capture["first_native_frame"], capture["last_native_frame"]
    need(first >= 1 and last - first + 1 == len(events)
         and all_requests[first-1:last] == requests and all_responses[first-1:last] == responses,
         "captured tail is the exact contiguous actual native stream range")
    prewarm = None
    if successor["phase"] == "tail-only":
        prewarm = verify_boundary_prewarm(a, all_requests, all_responses, tr, life, Memory, wire, cleanup)
    objects = {}
    baseline_owner = None
    cleanup_checks = []
    observed = dict(control_slots=0,threshold_forwards=0,successful_backwards=0,
                    saved_version_refusals=0,stale_handle_refusals=0,successful_output_releases=0)
    pairs = []
    metadata_reads = physical_tensor_checks = gradient_reads = logical_reads = 0
    prior = None
    class SavedOwner:
        def __init__(self, owner): self.value = owner
        def owner(self): return self.value
    for i,(request,response,event) in enumerate(zip(requests,responses,events,strict=True),1):
        need(event["window_frame"] == i and event["native_frame"] == first+i-1
             and event["pid"] == tr["pid"] and event["request_bytes"] == len(request)
             and event["request_sha256"] == sha(request)
             and event["response_bytes"] == len(response) and event["response_sha256"] == sha(response),
             "every window frame/PID/phase/request/response identity")
        before, after = owners.owner(event["before"]), owners.owner(event["after"])
        if prior is not None:
            need(prior == before, "physical owners are contiguous across every actual exchange")
        prior = after
        commands = command_words(request)
        status, records = wire.parse(response)
        if status:
            need(not records and before == after and len(commands) == 1,
                 "all rejection packets have full raw owner rollback")
            op = commands[0][0]
            if status == 6:
                need(op == 29 and event["phase"].startswith("saved-version-refusal"), "Saved-Version rejection")
                observed["saved_version_refusals"] += 1
            else:
                need(status == 1 and op in (13,93,3,29) and event["phase"] == "stale-empty-public-handle",
                     "exact stale-public-handle rejection")
                observed["stale_handle_refusals"] += 1
            continue
        need(len(records) == len(commands), "every successful command reply")
        memory = Memory(after["bytes"])
        if not objects and commands[0][0] == 97 and event["phase"] in (
                "empty-high-offset-constructor-0", "empty-high-offset-constructor-1"):
            baseline_owner = before
        for command, record in zip(commands,records,strict=True):
            op = command[0]
            need(record["opcode"] == op, "actual operation response")
            if op == 97:
                need(command[1] == 0 and command[2] == 96, "public F32 tensor creation")
                config = struct.unpack_from("<8Q",request,96)
                rank,requires = config[:2]
                shape = tuple(config[2:2+rank]);raw = request[config[6]:config[6]+config[7]]
                need(len(raw) == math.prod(shape)*4 and config[6] == 160
                     and shape in ((4,),(3,),(0,3)) and requires in (0,1), "exact declared tail tensor")
                token = record["value"]
                need(token not in objects, "no duplicate live public handle")
                objects[token] = dict(role="root" if shape==(4,) else "seed_or_temporary",
                    shape=shape,requires=requires,raw=raw,version=0)
            elif op == 111:
                config = struct.unpack_from("<10Q",request,command[2])
                need(command[3] == 80 and config == (2,0,3,0,0,20,2,0,0,1<<30),
                     "exact original empty-high-offset public request")
                parent = objects[command[1]]
                node = memory.node(command[1])
                token = record["value"]
                need(token not in objects, "new view public handle")
                objects[token] = dict(role="view",shape=(0,3),requires=parent["requires"],
                    storage=node[27],version_id=node[28],version=0)
            elif op == 3:
                need(command[1] == 65542, "same public Threshold selector")
                source_handle = command[2];parent = objects[source_handle]
                threshold,replacement = command[3:5]
                need((threshold,replacement) in oq.PAIRS and parent["role"] == "view",
                     "declared exact binary64 parameters and empty input view")
                token = record["value"];node = memory.node(token);pn = memory.node(source_handle)
                need(token not in objects and node[5] == (63 if parent["requires"] else 0)
                     and node[27] != pn[27] and node[28] != pn[28] and node[29] == 0,
                     "fresh empty Threshold object/Storage/Version and graph identity")
                if parent["requires"]:
                    need(node[22:24] == (threshold,replacement), "complete saved binary64 words")
                objects[token] = dict(role="threshold",shape=(0,3),requires=parent["requires"],raw=b"",version=0,
                                     words=(threshold,replacement))
                pairs.append((threshold,replacement));observed["threshold_forwards"] += 1
            elif op == 91:
                need(objects[command[1]]["role"] == "view", "retained gradient of the declared view")
                token = record["value"]
                need(token and token not in objects, "owned fresh public retained gradient")
                objects[token] = dict(role="retained",shape=(0,3),requires=0,raw=b"",version=0)
            elif op == 13:
                token = command[1];m = wire.meta(record);expected = objects[token]
                raw,node = prod.physical(SavedOwner(after),Memory,token,m)
                need(tuple(m["shape"][:m["rank"]]) == expected["shape"]
                     and m["numel"] == math.prod(expected["shape"])
                     and m["requires_grad"] == expected["requires"] and node[72] == 0,
                     "every public geometry agrees with the full physical Tensor")
                if expected["role"] == "view":
                    need(tuple(m["strides"][:2]) == (20,2) and m["storage_offset"] == 4*(1<<30)
                         and m["storage_bytes"] == 16 and m["storage_id"] == expected["storage"]
                         and m["version_id"] == expected["version_id"]
                         and m["version"] == expected["version"], "full view shared storage geometry")
                    need(raw in (struct.pack("<4f",1,2,3,4),struct.pack("<4f",2,3,4,5)),
                         "full original or explicitly mutated physical root Storage")
                else:
                    need(raw == expected["raw"] and m["storage_offset"] == 0
                         and m["storage_bytes"] == len(raw) and m["version"] == expected["version"],
                         "every physical output/gradient/root Storage and Version")
                    if expected["shape"] == (0,3):
                        need(tuple(m["strides"][:2]) == (3,1), "actual empty dense result stride")
                metadata_reads += 1;physical_tensor_checks += 1
            elif op == 95:
                need(command[2] == 0x3f800000 and objects[command[1]]["role"] == "root",
                     "sole declared public root +1 mutation")
                objects[command[1]]["raw"] = struct.pack("<4f",2,3,4,5)
                objects[command[1]]["version"] = 1
                changed_version = memory.node(command[1])[28]
                for item in objects.values():
                    if item["role"] == "view" and item["version_id"] == changed_version:
                        item["version"] = 1
            elif op == 29:
                need(objects[command[1]]["role"] == "threshold"
                     and objects[command[2]]["shape"] == (0,3) and record["value"] == 1,
                     "actual successful empty Threshold backward")
                observed["successful_backwards"] += 1
            elif op == 11:
                need(objects[command[1]]["role"] == "root" and record["value"] == 4
                     and record["payload"] == bytes(16), "exact four positive-zero root cotangents")
                gradient_reads += 1
            elif op == 39:
                need(command[2:4] == (0,0) and record["value"] == 0 and record["payload"] == b"",
                     "every empty logical read is empty")
                logical_reads += 1
            elif op == 96:
                node = memory.node(command[1])
                dtype,width,incarnation,leaf = struct.unpack("<4Q",record["payload"])
                need(dtype == 0 and width == 4 and incarnation == node[40] and leaf in (0,1),
                     "actual public dtype/width/incarnation match physical descriptor")
            elif op in (93,94,59):
                need(record["value"] in (0,1) and record["payload"] == b"", "boolean public retain/gradient query")
            elif op == 41:
                token = command[1]
                need(token in objects, "every release is an actual live public handle")
                if objects[token]["role"] == "threshold":
                    observed["successful_output_releases"] += 1
                del objects[token]
            elif op == 53:
                need(record["value"] == 1 and not objects, "actual final public audit after every handle release")
                observed["control_slots"] += 1
                c = owners.counts[event["after"]["sha256"]]
                need(c["valid_descriptors"] == 0 and all(c["live_objects"][j] == 0 for j in (0,2,3,6)),
                     "no remaining original/gradient/Saved objects at public terminal")
            else:
                raise AssertionError("unrecognized successful tail command: " + str(op))
        if not objects and any(c[0] == 41 for c in commands):
            need(baseline_owner is not None, "recorded initial owner for the same original slot")
            cleanup_checks.append(cleanup.check(baseline_owner, after, life, Memory))
    need(len(cleanup_checks) == 4 and cleanup_checks == tail["descriptor_page_cleanup"],
         "all four complete owner cleanup assertions independently replayed")
    need(not objects and observed == tail["totals"] == successor["tail"], "exact independently reconstructed tail denominator")
    need(pairs == list(oq.PAIRS)+[oq.PAIRS[2]]+list(oq.PAIRS)+[oq.PAIRS[0],oq.PAIRS[2]],
         "all eight parameter groups in each original slot plus declared Saved/root-first witnesses")
    expected = lib.jsonfile(a.directory / "expected/index.json")
    need(len(expected) == report["expected_frames"], "complete saved actual Torch reference index")
    paths = set()
    for r in expected:
        need(r["path"] not in paths, "unique captured reference")
        paths.add(r["path"])
        need(len(read(inside(a.directory,r["path"]),r["sha256"])) == r["bytes"],
             "every actual Torch reference frame read in full")
    need(owners.seen == set(owners.rows), "all saved physical owners fully decoded")
    result = dict(schema="heptatorch.threshold-empty-tail-readback.v2",
        descriptor_page_cleanup=cleanup_checks, page_boundary_prewarm=prewarm,
        all_eight_live_tables_and_old_descriptor_prefix_replayed=True,
        tail_whole_file_inverse_exact=True,
        status="PASS_ALL_SAVED_EMPTY_TAIL_FRAMES_AND_PHYSICAL_OWNERS",
        successor_report_sha256=a.expected_report_sha256, source_sha256=sha(source),
        native_sha256=successor["native_sha256"], original_observer_sha256=ORIGINAL,
        whole_file_inverse_exact=True, counters=observed, frames=len(events),
        native_pid=tr["pid"], main_native_frames=tr["frames"],
        all_native_envelope_bytes_read_through_EOF=True, tail_exact_subsequence_of_actual_native_stream=True,
        owner_files=len(owners.seen), owner_raw_bytes=capture["owner_raw_bytes"],
        all_owner_SHA_and_descriptor_page_inventory_verified=True,
        metadata_reads=metadata_reads, physical_tensor_checks=physical_tensor_checks,
        exact_zero_root_gradient_reads=gradient_reads, empty_logical_reads=logical_reads,
        actual_Torch_reference_files=len(expected), source_snapshots=len(sources),
        every_rejection_complete_raw_owner_rollback=True,
        actual_output_releases=observed["successful_output_releases"],
        original_native_stdout_stderr_EOF_asserted_by_frozen_finish=True,
        frozen_native_transport_finish_sha256=CLIENT,
        native_executed_by_reader=False, Torch_executed_by_reader=False,
        complete_original9680_predicate_replay_claimed=False,
        independently_reconstructed_empty_tail_native_predicates=True,
        full_original_reference_numerical_algorithm_reimplemented=False,
        complete_archive_verified=False)
    dump(a.output / "read-files.json",lib.FILES)
    result["read_file_count"] = len(lib.FILES)
    result["read_files_sha256"] = sha((a.output / "read-files.json").read_bytes())
    dump(a.output / "report.json",result)
    print(json.dumps(result,sort_keys=True))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("directory","metadata","build-directory","output"):
        p.add_argument("--"+name,required=True,type=lambda x:Path(x).absolute())
    p.add_argument("--expected-job-id",required=True)
    p.add_argument("--expected-report-sha256",required=True)
    a = p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    try:
        run(a)
    except BaseException:
        dump(a.output / "failure.json",dict(status="FAIL",traceback=traceback.format_exc(),
            original_native_failure_reclassified=False))
        raise

if __name__=="__main__":
    main()
