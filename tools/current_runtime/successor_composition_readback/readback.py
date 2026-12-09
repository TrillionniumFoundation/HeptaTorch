#!/usr/bin/env python3
"""Replay every composition180 native predicate against serialized reference bytes.

The reader cannot execute processes or import Torch. Captured reference bytes are
checked against the physical native transcript; full wheel custody and an
independent recomputation of Torch are deliberately not claimed.
"""
import argparse
from functools import lru_cache
import hashlib
import importlib.abc
import importlib.util
import json
import lzma
import math
from pathlib import Path
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRODUCER = "07d641acf697b2210969d37ad4000fadb9ed7793b1a3f0b708ed5ea1064d7fea"
HELPERS = "9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7"
CLIENT = "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"


def need(value, message):
    if not value:
        raise ValueError("composition physical replay: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, raw, role):
    module = types.ModuleType(role)
    module.__file__ = str(path)
    sys.modules[role] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def disable_execution():
    class NoTorch(importlib.abc.MetaPathFinder):
        def find_spec(self, fullname, path=None, target=None):
            if fullname == "torch" or fullname.startswith("torch."):
                raise RuntimeError("Torch import forbidden in a physical readback")
            return None
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "no preloaded Torch")
    sys.meta_path.insert(0, NoTorch())
    def audit(event, args):
        if event in ("subprocess.Popen", "os.system", "os.posix_spawn", "os.fork", "pty.spawn") or event.startswith("os.exec"):
            raise RuntimeError("process execution forbidden in a physical readback: " + event)
    sys.addaudithook(audit)


def frames(raw, magic):
    output = []
    offset = 0
    while offset < len(raw):
        need(len(raw) - offset >= 16, "complete frame header")
        tag, size = struct.unpack_from("<8sQ", raw, offset)
        need(tag == magic and 32 <= size <= (1 << 20) and offset + 16 + size <= len(raw),
             "correct magic and bounded complete frame")
        output.append(raw[offset + 16:offset + 16 + size])
        offset += 16 + size
    need(offset == len(raw), "entire framed transport consumed")
    return output


def owner_stream(packed, row, digest):
    need(row["sha256"] == digest and row["path"] == "owners/" + digest + ".owner.xz"
         and type(row["bytes"]) is int and 0 <= row["bytes"] <= 64 * (1 << 20),
         "bounded content-addressed complete Owner")
    need(len(packed) == row["compressed_bytes"] and sha(packed) == row["compressed_sha256"],
         "complete compressed Owner identity")
    decoder = lzma.LZMADecompressor(memlimit=128 * (1 << 20))
    raw = decoder.decompress(packed, max_length=row["bytes"] + 1)
    need(decoder.eof and not decoder.unused_data and len(raw) == row["bytes"] and sha(raw) == digest,
         "one complete XZ stream and all physical Owner bytes")
    return raw


def replay_case(index, geometry, chain, expected, native, ctx, producer):
    wire, prod, life, Memory, old = (ctx[key] for key in ("wire", "prod", "life", "Memory", "old"))
    label, shape, strides, offset, span = geometry
    need(expected["index"] == index and expected["geometry"] == label
         and expected["chain"] == list(chain) and len(expected["stages"]) == len(chain),
         "fixed complete case index, geometry and ordered chain")
    native.phase = "composition-%03d" % index
    baseline = life.counts(native.owner(), Memory)
    values = [-4.0, -3.0, -1.25, -0.5, -0.125, 0.0, 0.125, 0.5, 1.25, 3.0, 4.0]
    chain_index = index % len(producer.CHAINS)
    raw = struct.pack("<" + "f" * span, *[values[(i + chain_index) % len(values)] for i in range(span)])
    root = prod.create(wire, native, 0, (span,), raw, 1)
    root_meta = prod.meta(wire, native, root)
    view = native.run([old.view_packet(wire, root, shape, strides, offset)])[0]["value"]
    need(native.run([(93, view)])[0]["value"] == 1, "retain actual source view")
    handle = view
    outputs = []
    n = math.prod(shape)
    for operation, stage in zip(chain, expected["stages"]):
        need(stage["operation"] == operation and stage["shape"] == list(shape)
             and len(stage["strides"]) == len(shape), "recorded reference stage and geometry")
        previous_meta = prod.meta(wire, native, handle)
        handle = native.run([producer.command(operation, handle)])[0]["value"]
        outputs.append(handle)
        meta = prod.meta(wire, native, handle)
        physical, node = prod.physical(native, Memory, handle, meta)
        logical = native.run([(98, handle, 0, n)])[0]
        need(meta["rank"] == len(shape) and tuple(meta["shape"][:len(shape)]) == shape
             and tuple(meta["strides"][:len(shape)]) == tuple(stage["strides"])
             and node[72] == 0 and meta["requires_grad"] == 1
             and meta["storage_offset"] == 0 and meta["version"] == 0
             and meta["storage_id"] != previous_meta["storage_id"]
             and meta["version_id"] != previous_meta["version_id"],
             "complete stage metadata, zero view owner and fresh Storage/Version: " + operation)
        need(meta == stage["metadata"], "all serialized native metadata words reproduced from the raw transcript")
        wanted_logical = bytes.fromhex(stage["logical_hex"])
        wanted_physical = bytes.fromhex(stage["physical_hex"])
        need(len(wanted_logical) == 4 * n and logical["value"] == n
             and logical["payload"] == wanted_logical and physical == wanted_physical,
             "exact stage logical and full physical bytes against serialized reference: " + operation)
    seed_values = [(-1.0 if i % 2 else 0.5) for i in range(n)]
    seed_raw = struct.pack("<" + "f" * n, *seed_values)
    seed = prod.create(wire, native, 0, shape, seed_raw, 0)
    need(native.run([(29, handle, seed)])[0]["value"] == 1, "composed native first backward")
    got = native.run([(11, root)])[0]
    expected_gradient = bytes.fromhex(expected["root_gradient_hex"])
    need(len(expected_gradient) == 4 * span and got["value"] == span and got["payload"] == expected_gradient,
         "exact composed root cotangents including storage gaps")
    retained = native.run([(91, view)])[0]["value"]
    retained_words = native.run([(98, retained, 0, n)])[0]
    expected_retained = bytes.fromhex(expected["retained_gradient_hex"])
    need(len(expected_retained) == 4 * n and retained_words["value"] == n
         and retained_words["payload"] == expected_retained,
         "exact composed retained source-view cotangents")
    need(prod.meta(wire, native, root) == root_meta
         and prod.physical(native, Memory, root, root_meta)[0] == raw,
         "composed forwards/backward preserve original complete source bytes and version")
    releases = native.run([(41, value) for value in [retained, seed, *reversed(outputs), view, root]])
    need(all(row["value"] == 1 for row in releases), "every graph/gradient/input public release")
    terminal = life.counts(native.owner(), Memory)
    life.assert_results(baseline, terminal, 0)
    need(terminal == expected["terminal_counts"], "complete original terminal live-object and descriptor census")
    return dict(index=index, geometry=label, chain=list(chain), stages=len(chain), first_backwards=1,
                frames_consumed=native.frames)


def setup(directory, manifest_path, expected_manifest, expected_report):
    seal_path = HERE / "seal.py"
    seal_raw = seal_path.read_bytes()
    seal = load(seal_path, seal_raw, "composition_original_capture_seal")
    manifest_raw, manifest_record = seal.read(manifest_path, expected_manifest)
    manifest = json.loads(manifest_raw)
    directory = seal.physical(directory)
    need(manifest["schema"] == "heptatorch.successor.composition-capture-seal.v1"
         and manifest["status"] == "PHYSICAL_CAPTURE_SEAL_ONLY" and manifest["directory"] == str(directory)
         and manifest["report_sha256"] == expected_report
         and manifest["full_reference_custody_replayed"] is False
         and manifest["numerical_qualification_granted"] is False, "explicit physical capture seal")
    files = manifest["files"]
    need(set(files) == seal.census(directory), "entire captured file census without additions or omissions")

    def read_capture(name):
        need(name in files and Path(name).as_posix() == name and not Path(name).is_absolute()
             and ".." not in Path(name).parts, "fixed relative captured file")
        raw, row = seal.read(directory / name, files[name]["sha256"])
        need(row == files[name], "original sealed file identity, size, mode and complete bytes: " + name)
        return raw

    for name in files:
        read_capture(name)
    report = json.loads(read_capture("report.json"))
    cases = json.loads(read_capture("cases.json"))
    need(sha(read_capture("report.json")) == expected_report
         and report["schema"] == "heptatorch.canonical1009-activation-composition.v1"
         and report["status"] == "PASS_FOCUSED_COMPOSITION"
         and report["functions"] == 1009 and report["cases"] == report["first_backwards"] == len(cases) == 180
         and report["geometries"] == 6 and report["ordered_pairs"] == 25 and report["triple_chains"] == 5
         and report["native_executed"] is True and report["Torch_executed"] is True
         and report["full_reference_custody_replayed"] is False
         and report["independent_physical_readback_completed"] is False
         and report["replaces_original_hard1044"] is False and report["full_pytorch_rewrite_complete"] is False,
         "original finite composition report and complete180 census")
    need(len(report["original_eleven_reference_checks"]) == 11
         and all(type(v) is bool and v for v in report["original_eleven_reference_checks"].values()),
         "recorded eleven provenance predicates only")
    input_records = {}
    for path, digest in report["input_pins"].items():
        _, input_records[path] = seal.read(Path(path), digest)
    script = ROOT / "tools/current_runtime/canonical1009_activations/qualify_composition.py"
    need(report["input_pins"].get(str(script)) == PRODUCER, "exact complete original composition producer")
    producer = load(script, seal.read(script, PRODUCER)[0], "composition_original_producer")
    helper = ROOT / "tools/current_runtime/empty_saved_view_lifetime/qualify.py"
    need(report["input_pins"].get(str(helper)) == HELPERS, "exact original native/Owner helpers")
    q = load(helper, seal.read(helper, HELPERS)[0], "composition_original_native_helpers")
    ctx = q.helpers()
    for module in (q, *ctx["modules"]):
        path = str(Path(module.__file__).resolve())
        need(path in report["input_pins"], "every loaded native helper was executed and frozen by the producer")
        seal.read(Path(path), report["input_pins"][path])
    need(len(producer.CHAINS) == 30 and len(producer.GEOMETRIES) == 6
         and producer.HELPERS == HELPERS, "all frozen ordered pairs/triples and six original geometries")
    owners = report["owner_files"]
    used = set()
    need({name for name in files if name.startswith("owners/")} ==
         {"owners/" + digest + ".owner.xz" for digest in owners}, "whole original Owner file inventory")

    @lru_cache(maxsize=8)
    def owner_bytes(digest):
        need(digest in owners, "Owner exists in the immutable original producer report")
        return owner_stream(read_capture(owners[digest]["path"]), owners[digest], digest)

    def physical(row):
        need(row["sha256"] in owners, "recorded Owner digest")
        base = owners[row["sha256"]]
        need(set(row) == set(base) | {"pointer", "length", "live"}
             and all(row[k] == v for k, v in base.items())
             and row["length"] == row["bytes"] and row["live"] == 1
             and type(row["pointer"]) is int and row["pointer"] >= 0
             and (row["pointer"] == 0) == (row["length"] == 0), "actual complete Owner event identity")
        used.add(row["sha256"])
        return dict(pointer=row["pointer"], length=row["length"], live=row["live"], bytes=owner_bytes(row["sha256"]))

    class Replay:
        run = ctx["wire"].Session.run
        error = ctx["wire"].Session.error
        def __init__(self, group):
            name = "native-%02d" % group
            expected_names = {name + "/" + tail for tail in (
                "requests.frames.bin", "responses.frames.bin", "owner-events.jsonl",
                "native-terminal.json", "transport.json")}
            need({p for p in files if p.startswith(name + "/")} == expected_names,
                 "complete original native process file census")
            self.requests = frames(read_capture(name + "/requests.frames.bin"), b"HTOWNR01")
            self.responses = frames(read_capture(name + "/responses.frames.bin"), b"HTOWNS01")
            event_raw = read_capture(name + "/owner-events.jsonl")
            self.events = [json.loads(line) for line in event_raw.splitlines()]
            terminal = json.loads(read_capture(name + "/native-terminal.json"))
            transport = json.loads(read_capture(name + "/transport.json"))
            need(len(self.requests) == len(self.responses) == len(self.events)
                 == terminal["frames"] == transport["frames"] == 593,
                 "all original frames in one geometry session")
            need(terminal["exit_code"] == transport["exit_code"] == 0
                 and terminal["pid"] == transport["pid"] and type(terminal["pid"]) is int
                 and terminal["pid"] > 0 and terminal["stdin_closed"] is True
                 and terminal["stdout_EOF_observed_by_frozen_finish"] is True
                 and terminal["stderr_EOF_observed_by_frozen_finish"] is True
                 and terminal["frozen_finish_source_sha256"] == CLIENT
                 and terminal["executable_sha256"] == transport["executable_sha256"] == report["native_sha256"]
                 and terminal["owner_events_bytes"] == len(event_raw)
                 and terminal["owner_events_sha256"] == sha(event_raw)
                 and transport["responses_before_stdin_eof"] is True,
                 "actual terminal status, both EOFs, frozen finish and exact native identity")
            self.pid = terminal["pid"]
            need(len(transport["rows"]) == len(self.events), "complete transport row census")
            for i, row in enumerate(transport["rows"]):
                need(row == dict(frame=i + 1, pid=self.pid, stdin_open=True,
                                 response_bytes=len(self.responses[i])), "each original live-process transport record")
            self.frames = 0
            self.phase = "initialization"
        def owner(self):
            row = self.events[0]["before"] if self.frames == 0 else self.events[self.frames - 1]["after"]
            return physical(row)
        def exchange(self, body):
            need(self.frames < len(self.events), "no replay after actual terminal")
            event = self.events[self.frames]
            need(event["frame"] == self.frames + 1 and event["pid"] == self.pid
                 and event["phase"] == self.phase and body == self.requests[self.frames]
                 and event["request_bytes"] == len(body) and event["request_sha256"] == sha(body),
                 "complete original request, order, phase and process")
            need(self.owner() == physical(event["before"]), "complete physical Owner continuity before request")
            response = self.responses[self.frames]
            need(event["response_bytes"] == len(response) and event["response_sha256"] == sha(response),
                 "complete original response frame")
            physical(event["after"])
            self.frames += 1
            return response
        def finish(self):
            need(self.frames == len(self.requests), "all captured frames replayed through original EOF")

    def recheck():
        need(set(files) == seal.census(directory), "unchanged whole capture at end")
        for name in files:
            read_capture(name)
        for path, row in input_records.items():
            need(seal.read(Path(path), row["sha256"])[1] == row, "all original629 source inputs tail-read unchanged")
        need(seal.read(manifest_path, expected_manifest)[1] == manifest_record, "external physical seal unchanged")
        need(seal.read(seal_path)[0] == seal_raw, "capture sealing implementation unchanged")
        need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules), "Torch never imported")
    return dict(report=report, cases=cases, producer=producer, ctx=ctx, Replay=Replay, used=used,
                owners=owners, files=files, input_records=input_records, recheck=recheck,
                seal_sha256=sha(seal_raw))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--expected-manifest-sha256", required=True)
    parser.add_argument("--expected-report-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated -I -S -B pure reader")
    need(not args.output.absolute().is_relative_to(args.directory.absolute()) and not args.output.exists(),
         "new reader output outside the original evidence tree")
    disable_execution()
    before_reader = Path(__file__).read_bytes()
    value = setup(args.directory, args.manifest, args.expected_manifest_sha256, args.expected_report_sha256)
    producer, ctx = value["producer"], value["ctx"]
    rows, processes = [], []
    for group, geometry in enumerate(producer.GEOMETRIES):
        native = value["Replay"](group)
        ctx["count"].initialize(ctx["prod"], ctx["wire"], native, ctx["Memory"], ctx["life"])
        for offset, chain in enumerate(producer.CHAINS):
            index = group * len(producer.CHAINS) + offset
            rows.append(replay_case(index, geometry, chain, value["cases"][index], native, ctx, producer))
        native.phase = "terminal-owner-audit"
        need(native.run([(53,)])[0]["value"] == 1, "original final native owner audit")
        native.finish()
        processes.append(dict(directory="native-%02d" % group, pid=native.pid, frames=native.frames))
        print(json.dumps(dict(stage="pure-physical-replay", completed=len(rows), frames=native.frames)), flush=True)
    need(len(rows) == 180 and len({p["pid"] for p in processes}) == 6
         and value["used"] == set(value["owners"]), "all cases, distinct processes and all original physical Owners")
    value["recheck"]()
    need(Path(__file__).read_bytes() == before_reader, "reader source unchanged")
    report = value["report"]
    result = dict(schema="heptatorch.successor.composition180-physical-readback.v1",
                  status="PASS_COMPLETE_SERIALIZED_REFERENCE_PHYSICAL_REPLAY",
                  original_report_sha256=args.expected_report_sha256, manifest_sha256=args.expected_manifest_sha256,
                  reader_sha256=sha(before_reader), seal_source_sha256=value["seal_sha256"],
                  source_sha256=report["source_sha256"], native_sha256=report["native_sha256"],
                  cases=180, first_backwards=180, geometries=6, ordered_pairs=25, triple_chains=5,
                  frames=sum(p["frames"] for p in processes), processes=processes, rows=rows,
                  owner_files=len(value["owners"]),
                  owner_decoded_bytes=sum(v["bytes"] for v in value["owners"].values()),
                  sealed_evidence_files=len(value["files"]), original_inputs=len(value["input_records"]),
                  all_evidence_and_source_inputs_tail_read=True, whole_capture_census_unchanged=True,
                  all_original_native_predicates_replayed=True, every_request_response_and_owner_replayed=True,
                  native_executed_by_reader=False, Torch_imported_by_reader=False,
                  Torch_expected_values_recomputed=False, serialized_reference_replay=True,
                  full_reference_custody_replayed=False, source_ancestry_recomputed=False,
                  replaces_original_hard1044=False, full_pytorch_rewrite_complete=False)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key:result[key] for key in ("status", "cases", "frames", "owner_files",
                                                "original_inputs", "full_reference_custody_replayed")}), flush=True)


if __name__ == "__main__":
    main()
