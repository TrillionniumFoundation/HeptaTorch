#!/usr/bin/env python3
"""External native protocol-147 tests against independent pinned Torch records.

The numerical process never imports PyTorch, calls a HIA interpreter, modifies
the executable, or edits the child's memory. Owner bytes are read from its own
child only. All request/response frames and compressed observed Owners survive
a failing assertion. A new result is specific to the supplied executable.
"""
import argparse
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import sys
import time
import traceback


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise AssertionError(message)


HERE = Path(__file__).resolve().parent
inputs = module(HERE / "cases.py", "rankn_test_inputs")
observe = module(HERE / "observer.py", "rankn_read_only_owner")


def bind_build(report_path, binary):
    """Verify the cold build's actual source, tools, objects and linked image."""
    report = json.loads(report_path.read_text())
    root = report_path.parent
    need(report["schema"] == "heptatorch.complete-runtime-build.v1"
         and report["status"] == "PASS_NATIVE_BUILD_ONLY", "successful complete native build receipt")
    need(report["all_inputs_unchanged"] is True and report["objects_reused"] is False
         and report["link_exit"] == 0, "cold build with stable source inputs")
    need(report["units_planned"] == len(report["units"]) == 26
         and report["complete_core_bodies_matched"] == report["functions"]
         and report["functions"] >= 1347, "complete rank-N source and 26 compiled units")
    need(sha(binary.read_bytes()) == report["native_sha256"]
         and binary.stat().st_size == report["native_bytes"], "executed image equals linked image")
    need(sha((root/"runtime.hepta").read_bytes()) == report["source_sha256"]
         and sha((root/"manifest.json").read_bytes()) == report["manifest_sha256"],
         "actual aggregate and source manifest match build receipt")
    manifest = json.loads((root/"manifest.json").read_text())
    need(manifest["runtime"]["sha256"] == report["source_sha256"], "manifest binds complete source")
    tool_pins = {"compiler": ("stack-module-compiler", "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),
                 "linker": ("stack-linker-session", "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")}
    for role, (name, digest) in tool_pins.items():
        need(report[role+"_sha256"] == sha((root/"toolchain"/name).read_bytes()) == digest,
             (role, "exact native toolchain"))
    processes = {p["name"]: p for p in report["processes"]}
    need(len(processes) == len(report["processes"]) == 27, "one cold process per object and linker")
    manifest_units = {u["name"]: u for u in manifest["units"]}
    need(set(processes) == {u["name"] for u in report["units"]} | {"link"}, "complete process names")
    for p in processes.values():
        need(p["started"] and p["exit_code"] == 0 and p["stderr_bytes"] == 0
             and p["stdout_EOF"] and p["stderr_EOF"], (p["name"], "real process clean EOF and exit"))
    for unit in report["units"]:
        name = unit["name"]
        source = (root/(name+".hepta")).read_bytes()
        obj = (root/(name+".o")).read_bytes()
        process = processes[name]
        need(unit["compiler_exit"] == unit["compiler_stderr_bytes"] == 0
             and (root/(name+".stderr")).read_bytes() == b"", (name, "clean compiler output"))
        need(sha(source) == unit["source_sha256"] == manifest_units[name]["sha256"] == process["input_sha256"]
             and len(source) == process["input_bytes"], (name, "exact compiled source bytes"))
        need(sha(obj) == unit["object_sha256"] == process["stdout_sha256"]
             and len(obj) == unit["object_bytes"] == process["stdout_bytes"], (name, "exact compiled object bytes"))
    link = processes["link"]
    link_request = (root/"link.request.bin").read_bytes()
    need(sha(link_request) == link["input_sha256"] and len(link_request) == link["input_bytes"]
         and link["stdout_sha256"] == report["native_sha256"] and link["stdout_bytes"] == report["native_bytes"]
         and (root/"link.stderr").read_bytes() == b"", "exact linker transaction")
    return dict(report_path=str(report_path), report_sha256=sha(report_path.read_bytes()),
                source_sha256=report["source_sha256"], manifest_sha256=report["manifest_sha256"],
                functions=report["functions"], objects=len(report["units"]),
                compiler_sha256=report["compiler_sha256"], linker_sha256=report["linker_sha256"],
                native_sha256=report["native_sha256"], cold_build=True)


class Test:
    def __init__(self, wire, binary, directory):
        self.wire = wire
        self.directory = directory
        directory.mkdir()
        self.session = wire.Session(binary, directory=directory / "transport")
        self.owners = []
        self.frame_checks = []
        self.rollback_bytes = 0
        self.readonly_bytes = 0

    def owner(self, label):
        state = self.session.owner()
        digest = sha(state["bytes"])
        name = digest + ".bin.gz"
        owner_root = self.directory / "owners"
        owner_root.mkdir(exist_ok=True)
        target = owner_root / name
        if not target.exists():
            target.write_bytes(gzip.compress(state["bytes"], compresslevel=1, mtime=0))
        self.owners.append(dict(label=label, frame=self.session.frames, pointer=state["pointer"],
                                bytes=state["length"], sha256=digest, archive="owners/"+name))
        return state

    def call(self, commands, *, error=0, label="request", readonly=False):
        before = self.owner(label+"-before") if error or readonly else None
        raw_request = self.wire.packet(commands)
        response = self.session.exchange(raw_request)
        status, rows = self.wire.parse(response)
        need(status == error, (label, "status", status, "expected", error))
        if error:
            after = self.owner(label+"-after")
            need(not rows and before == after, (label, "failed transaction preserves entire committed Owner"))
            self.rollback_bytes += before["length"]
        else:
            need(len(rows) == len(commands), (label, "complete record count"))
            need([row["opcode"] for row in rows] == [row[0] for row in commands], (label, "record order"))
            if readonly:
                after = self.owner(label+"-after")
                need(after["length"] == before["length"] and after["bytes"] == before["bytes"],
                     (label, "read-only query preserves every Owner byte"))
                self.readonly_bytes += before["length"]
        self.frame_checks.append(dict(frame=self.session.frames, label=label,
                                      request_sha256=sha(raw_request), response_sha256=sha(response),
                                      expected_status=error, commands=len(commands)))
        return rows

    def one(self, command, **kw):
        rows = self.call([command], **kw)
        return rows[0] if rows else None

    def create_command(self, row):
        geometry = inputs.geometry(row)
        data = bytes.fromhex(row["physical_hex"])
        return (147, 1, 1, self.wire.Payload(geometry), len(geometry), self.wire.Payload(data), len(data), 0)

    def alias_command(self, handle, row):
        geometry = inputs.geometry(row)
        return (147, 1, 6, handle, self.wire.Payload(geometry), len(geometry), 0, 0)

    def check_tensor(self, handle, expected, label, *, readonly=False):
        query = self.one((147, 1, 2, handle), label=label+"-query", readonly=readonly)
        words = struct.unpack("<" + "Q" * (len(query["payload"])//8), query["payload"])
        rank = len(expected["shape"])
        need(len(words) == 14+2*rank and words[0] == 1 and query["value"] == handle,
             (label, "query schema and real public handle"))
        value = self.one((147, 1, 3, handle), label=label+"-read", readonly=True)
        need(value["value"] == handle and value["payload"].hex() == expected["logical_hex"],
             (label, "logical bytes equal actual Torch output"))
        state = self.owner(label+"-physical")
        memory = observe.Memory(state["bytes"])
        tensor = memory.tensor(handle)
        for field in ("shape", "strides", "offset", "numel", "width", "logical_hex", "storage_bytes", "version", "requires_grad", "is_view"):
            need(tensor[field] == expected[field], (label, "physical", field, tensor[field], expected[field]))
        query_expected = (1, tensor["dtype"], rank, tensor["numel"], tensor["offset"],
                          tensor["storage_bytes"]//tensor["width"], tensor["storage"], tensor["version_handle"],
                          tensor["version"], 0, 0, 0, tensor["geometry_hold"], tensor["geometry_bytes"],
                          *tensor["shape"], *tensor["strides"])
        need(words == query_expected, (label, "all query fields equal independent physical observation"))
        memory.geometry_holds()
        return tensor

    def release(self, handle, label):
        row = self.one((147, 1, 5, handle), label=label)
        need(row["value"] == 1 and row["payload"] == b"", (label, "release result"))

    def save(self):
        (self.directory / "observations.json").write_text(json.dumps(dict(
            owners=self.owners, frames=self.frame_checks, rollback_bytes=self.rollback_bytes,
            readonly_bytes=self.readonly_bytes), indent=2, sort_keys=True)+"\n")

    def finish(self):
        self.session.finish()
        self.save()

    def failure(self):
        self.save()
        if self.session.poll() is None:
            self.session.close_input()
            until = time.monotonic()+5
            while self.session.poll() is None and time.monotonic() < until:
                time.sleep(.001)
        return self.session.poll()


def numerical_case(test, reference, *, controls):
    row = reference["input"]
    handle = test.one(test.create_command(row), label="create")["value"]
    source = test.check_tensor(handle, reference["source"], "source", readonly=True)
    need(source["physical_hex"] == row["physical_hex"], "all original physical bytes preserved")
    copy_handle = test.one((147, 1, 4, handle), label="fresh-copy")["value"]
    copy = test.check_tensor(copy_handle, reference["copy"], "copy", readonly=True)
    need(copy_handle != handle and copy["storage"] != source["storage"]
         and copy["version_handle"] != source["version_handle"], "copy has independent Tensor/Storage/Version")
    alias_row = inputs.alias_recipe(row)
    alias_handle = test.one(test.alias_command(handle, alias_row), label="detached-alias")["value"]
    alias = test.check_tensor(alias_handle, reference["alias"], "alias", readonly=True)
    need(alias_handle not in (handle, copy_handle) and alias["storage"] == source["storage"]
         and alias["version_handle"] == source["version_handle"], "alias shares only data Storage/Version")
    if len(row["shape"]) > 4:
        need(len({source["geometry_hold"], copy["geometry_hold"], alias["geometry_hold"]}) == 3,
             "three extended descriptors have three independent geometry owners")
        if controls:
            for opcode, command in ((13, (13, handle)), (96, (96, handle)),
                                    (98, (98, handle, 0, source["numel"])),
                                    (3, (3, 1, handle)), (41, (41, handle))):
                test.one(command, error=7, label=f"legacy-rank-refusal-{opcode}")
            test.one((45, source["geometry_hold"]), error=1, label="private-geometry-public-release-refusal")
    test.release(handle, "release-source-before-alias")
    test.one((147, 1, 2, handle), error=1, label="stale-source-handle")
    surviving = test.check_tensor(alias_handle, reference["alias"], "surviving-alias")
    need(surviving["storage"] == source["storage"], "alias Storage survives source release")
    test.release(copy_handle, "release-independent-copy")
    test.release(alias_handle, "release-last-alias")
    final = observe.Memory(test.owner("released-all")["bytes"])
    need(final.live_tensor_count() == 0 and final.geometry_holds() == {},
         "all public Tensors and extended geometry holds are reclaimed")
    return dict(id=row["id"], frames=test.session.frames, native_source=source,
                native_copy=copy, native_alias=alias, rollback_bytes=test.rollback_bytes,
                readonly_bytes=test.readonly_bytes, status="PASS")


def refusal_cases(test, sample):
    row = sample["input"]
    h = test.one(test.create_command(row), label="refusal-baseline-create")["value"]
    for label, command, status in (
        ("bad-version", (147, 2, 2, h), 7),
        ("bad-action-zero", (147, 1, 0, h), 7),
        ("bad-action-seven", (147, 1, 7, h), 7),
        ("query-reserved", (147, 1, 2, h, 1), 7),
        ("read-reserved", (147, 1, 3, h, 0, 0, 0, 1), 7),
        ("copy-reserved", (147, 1, 4, h, 1), 7),
        ("release-reserved", (147, 1, 5, h, 0, 1), 7),
        ("zero-handle", (147, 1, 2, 0), 1),
    ):
        test.one(command, error=status, label=label)
    mutations = []
    for name, key, value, status in (("rank65", "shape", [1]*65, 2),
                                   ("bad-dtype3", "dtype", 3, 7),
                                   ("bad-dtype7", "dtype", 7, 7),
                                   ("negative-offset", "offset", 2**64-1, 2),
                                   ("offset-over-bound", "offset", 2**30+1, 2),
                                   ("storage-over-bound", "storage_elements", 16777217, 2)):
        bad = dict(row, **{key: value})
        if key == "shape":
            bad["strides"] = [1]*65
        mutations.append((name, bad, status))
    for name, sizes, strides in (
        ("negative-stride", [2]*5, [2**64-1, 1, 1, 1, 1]),
        ("negative-size", [2**64-1]+[1]*4, [1]*5),
        ("size-over-bound", [262145]+[1]*4, [0]*5),
        ("product-over-bound", [262144, 65, 1, 1, 1], [0]*5),
        ("span-overflow", [2, 2, 1, 1, 1], [2**63-1, 2**63-1, 1, 1, 1]),
        ("storage-too-small", [3, 3, 1, 1, 1], [3, 1, 1, 1, 1]),
    ):
        bad = dict(row, shape=sizes, strides=strides, offset=0, storage_elements=1,
                   physical_hex=inputs.storage_data(row["dtype"], 1).hex())
        mutations.append((name, bad, 2))
    for name, bad, status in mutations:
        test.one(test.create_command(bad), error=status, label=name)
    good = test.create_command(row)
    invalid_length = list(good)
    invalid_length[4] -= 8
    test.one(tuple(invalid_length), error=7, label="truncated-geometry-length")
    invalid_reserved = list(good)
    invalid_reserved[7] = 1
    test.one(tuple(invalid_reserved), error=7, label="create-reserved")
    invalid_pointer = list(good)
    invalid_pointer[3] = 32
    test.one(tuple(invalid_pointer), error=7, label="geometry-before-payload-floor")
    wrong_dtype_alias = inputs.alias_recipe(row)
    wrong_dtype_alias["dtype"] = 6 if row["dtype"] != 6 else 0
    test.one(test.alias_command(h, wrong_dtype_alias), error=7, label="alias-dtype-mismatch")
    wrong_length_alias = inputs.alias_recipe(row)
    wrong_length_alias["storage_elements"] += 1
    test.one(test.alias_command(h, wrong_length_alias), error=2, label="alias-storage-length-mismatch")
    # The first command really allocates a Tensor; the second fails later in
    # the same transaction. Compare the entire previously committed Owner.
    test.call([good, (147, 1, 2, 0)], error=1, label="late-frame-failure-restores-allocation")
    test.check_tensor(h, sample["source"], "after-all-refusals")
    # Actual request-local FE references pass across create, query and copy.
    response = test.call([good, (147, 1, 2, test.wire.reference(1)),
                          (147, 1, 4, test.wire.reference(1))], label="same-frame-create-query-copy")
    created, copied = response[0]["value"], response[2]["value"]
    need(response[1]["value"] == created and copied != created, "actual same-frame handle resolution")
    test.check_tensor(copied, sample["copy"], "same-frame-copy")
    for token in (h, created, copied):
        test.release(token, "cleanup-refusal-baseline")
    final = observe.Memory(test.owner("refusal-cleanup")["bytes"])
    need(final.live_tensor_count() == 0 and final.geometry_holds() == {}, "no allocation survives refusal suite")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repository", type=Path, required=True)
    ap.add_argument("--binary", type=Path, required=True)
    ap.add_argument("--build-report", type=Path, required=True)
    ap.add_argument("--reference", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--case-limit", type=int)
    args = ap.parse_args()
    need(not sys.flags.optimize, "unoptimized assertion checks")
    args.repository = args.repository.resolve()
    args.binary = args.binary.resolve()
    args.build_report = args.build_report.resolve()
    args.reference = args.reference.resolve()
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    wire_path = args.repository / "tests/retained_nonleaf_review/protocol.py"
    wire = module(wire_path, "unchanged_owned_wire_transport")
    reference_report = json.loads((args.reference / "report.json").read_text())
    raw_reference = (args.reference / "observations.jsonl").read_bytes()
    need(reference_report["status"] == "PASS_RANKN_PINNED_TORCH_REFERENCE"
         and sha(raw_reference) == reference_report["observations_sha256"], "complete independent reference identity")
    need(reference_report["torch_version"] == "2.15.0+cpu"
         and reference_report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e", "fixed independent Torch build")
    for name in ("cases.py", "reference.py"):
        need(reference_report["sources"][name] == sha((HERE/name).read_bytes()),
             (name, "current external reference source binding"))
    reference_process = json.loads((args.reference/"process.json").read_text())
    reference_stdout = (args.reference/"process.stdout").read_bytes()
    reference_stderr = (args.reference/"process.stderr").read_bytes()
    need(reference_process["exit_code"] == 0 and reference_process["stderr_bytes"] == len(reference_stderr) == 0
         and reference_process["stdout_bytes"] == len(reference_stdout)
         and json.loads(reference_stdout.splitlines()[-1]) == reference_report,
         "independent reference process receipt and complete stdout/empty stderr")
    reference_provenance = json.loads((args.reference/"provenance.json").read_text())
    need(reference_provenance["process_sha256"] == sha((args.reference/"process.json").read_bytes())
         and reference_provenance["observations_sha256"] == sha(raw_reference), "reference transfer provenance")
    rows = [json.loads(line) for line in raw_reference.splitlines()]
    need(inputs.digest([r["input"] for r in rows]) == reference_report["cases_sha256"], "all exact reference recipes")
    expected = inputs.cases()
    need([r["input"] for r in rows] == expected[:len(rows)], "fixed case order and complete recipe identity")
    if args.case_limit is not None:
        rows = rows[:args.case_limit]
    identity = dict(binary_sha256=sha(args.binary.read_bytes()), reference_sha256=sha(raw_reference),
                    build=bind_build(args.build_report, args.binary), reference_provenance=reference_provenance,
                    reference_report_sha256=sha((args.reference/"report.json").read_bytes()),
                    reference_process_sha256=sha((args.reference/"process.json").read_bytes()),
                    reference_stdout_sha256=sha(reference_stdout),
                    sources={p.name: sha(p.read_bytes()) for p in (HERE/"cases.py", HERE/"observer.py", HERE/"qualify.py")},
                    protocol_sha256=sha(wire_path.read_bytes()),
                    transport_sha256=sha(wire_path.with_name("owner_client.py").read_bytes()))
    (args.output / "inputs.json").write_text(json.dumps(identity, indent=2, sort_keys=True)+"\n")
    started = time.monotonic()
    passed = 0
    total_frames = 0
    total_owners = 0
    rollbacks = 0
    readonly = 0
    active = None
    current = "initialization"
    try:
        with (args.output / "results.jsonl").open("x") as out:
            for index, reference in enumerate(rows):
                current = reference["input"]["id"]
                active = Test(wire, args.binary, args.output/f"case-{index:04d}")
                result = numerical_case(active, reference,
                                        controls=len(reference["input"]["shape"]) in (5, 16, 32, 64)
                                        and reference["input"]["layout"] == "dense")
                active.finish()
                total_frames += active.session.frames
                total_owners += len(active.owners)
                rollbacks += active.rollback_bytes
                readonly += active.readonly_bytes
                result["process_id"] = active.session.pid
                result["exit_code"] = active.session.exit_code
                out.write(json.dumps(result, sort_keys=True)+"\n")
                passed += 1
                active = None
                if passed % 50 == 0:
                    out.flush()
                    print(json.dumps(dict(stage="native-rankn", passed=passed, total=len(rows))), flush=True)
        sample = next((r for r in rows if len(r["input"]["shape"]) == 5 and r["input"]["dtype"] == 0), None)
        refusal_passed = False
        if sample is not None:
            current = "protocol-domain-transaction-controls"
            active = Test(wire, args.binary, args.output/"refusal-controls")
            refusal_cases(active, sample)
            active.finish()
            total_frames += active.session.frames
            total_owners += len(active.owners)
            rollbacks += active.rollback_bytes
            readonly += active.readonly_bytes
            refusal_passed = True
            active = None
        need(sha(args.binary.read_bytes()) == identity["binary_sha256"], "executable unchanged after all actual runs")
        report = dict(status="PASS_RANKN_NATIVE_TORCH_AND_PHYSICAL_OWNER", cases=passed,
                      full_matrix=passed == 1656, protocol_domain_transaction_controls=refusal_passed,
                      frames=total_frames, owner_observations=total_owners, rollback_bytes=rollbacks,
                      readonly_bytes=readonly, native_executed=True, torch_executed_here=False,
                      reference_executed_separately=True, elapsed_seconds=time.monotonic()-started,
                      identity=identity, full_pytorch_rewrite_complete=False,
                      general_rankn_operators_qualified=False, autograd_extension_qualified=False)
        (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        exit_code = active.failure() if active is not None else None
        failure = dict(status="FAIL_RANKN_NATIVE_QUALIFICATION", failed_case=current,
                       cases_completed=passed, native_executed=bool(passed or active),
                       active_child_exit_code=exit_code, traceback=traceback.format_exc(), identity=identity)
        (args.output / "failure.json").write_text(json.dumps(failure, indent=2, sort_keys=True)+"\n")
        raise


if __name__ == "__main__":
    main()
