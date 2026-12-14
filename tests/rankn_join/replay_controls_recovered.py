#!/usr/bin/env python3
"""Independent archive-only review of rebuilt join lifecycle/resource controls."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("join_control_archive", HERE / "replay_recovered.py")
r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
s, wire = r.s, r.wire


def lifetimes(archive, samples):
    labels = ["initialize"]; archive.expect("initialize", [])
    for dtype in s.inputs.DTYPES:
        for action in (1, 2):
            sample = samples[f"d{dtype}-r05-a{action}-dense"]
            row, expected = sample["input"], sample["result"]
            label = "lifetime-" + row["id"]
            commands = [r.create(value) for value in row["tensors"]]
            commands += [r.join([wire.reference(1), wire.reference(2), wire.reference(3)], action, row["dim"]),
                         (147, 1, 2, wire.reference(4)), (147, 1, 3, wire.reference(4))]
            first = archive.expect(label + "-same-frame", commands)
            records = first["values"]
            handles, output = [v["value"] for v in records[:3]], records[3]["value"]
            query = s.metadata(records[4], records[5], output, expected)
            geometry = s.inputs.geometry(dict(dtype=dtype, shape=expected["shape"], strides=expected["strides"],
                                               offset=0, storage_elements=expected["numel"]))
            alias_frame = archive.expect(label + "-alias", [(147, 1, 6, output, wire.Payload(geometry), len(geometry), 0, 0)])
            alias = alias_frame["values"][0]["value"]
            memory = archive.memory(label + "-all-live", alias_frame["number"])
            inputs = [s.tensor(memory, h, x) for h, x in zip(handles, sample["tensors"])]
            source = s.tensor(memory, output, expected, query); view = s.tensor(memory, alias, expected)
            s.need(len(set(handles + [output, alias])) == 5
                   and source["storage"] == view["storage"]
                   and source["version_handle"] == view["version_handle"]
                   and source["geometry_hold"] != view["geometry_hold"]
                   and source["storage_references"] == view["storage_references"] == 2,
                   "distinct live Tensor/geometry records with shared output data/version")
            for field in ("token", "storage", "version_handle"):
                s.need(source[field] not in {x[field] for x in inputs}, "fresh join " + field)
            s.need(memory.live_tensor_count() == len(memory.geometry_holds()) == 5, "exact all-live ownership census")
            archive.expect(label + "-release-bases", r.release(handles + [output]))
            archive.expect(label + "-stale", [r.join(handles, action, row["dim"])], 1)
            survived = archive.expect(label + "-survive", [(147, 1, 2, alias), (147, 1, 3, alias)])
            q = s.metadata(*survived["values"], alias, expected)
            memory = archive.memory(label + "-survivor", survived["number"])
            s.tensor(memory, alias, expected, q)
            s.need(memory.live_tensor_count() == len(memory.geometry_holds()) == 1, "only surviving output alias remains")
            last = archive.expect(label + "-release-alias", r.release([alias]))
            s.empty(archive.memory(label + "-final", last["number"]))
            labels += [label + suffix for suffix in ("-same-frame", "-alias", "-release-bases", "-stale", "-survive", "-release-alias")]
    return labels


def protocol(archive):
    labels = []
    def check(label, commands, status=0):
        labels.append(label)
        return archive.expect(label, commands, status)
    source = s.inputs.source(2, [2, 3], "gapped")
    handle = check("protocol-source", [r.create(source)])["values"][0]["value"]
    query = check("protocol-query", [(147, 1, 2, handle)])["values"][0]
    q = struct.unpack("<" + "Q" * (len(query["payload"]) // 8), query["payload"])
    for field, values in ((1, (0, 2, s.inputs.MASK)), (2, (0, 3, s.inputs.MASK)),
                          (6, (1, s.inputs.MASK)), (7, (1, s.inputs.MASK))):
        for value in values:
            bad = list(r.join([handle, handle])); bad[field] = value
            check(f"protocol-field{field}-{value}", [bad], 7)
    for count in (0, 65537, s.inputs.MASK):
        bad = list(r.join([handle])); bad[3] = count
        check(f"protocol-count-{count}", [bad], 2)
    for pointer in (0, 32, 95, 97, s.inputs.MASK):
        bad = list(r.join([handle])); bad[4] = pointer
        check(f"protocol-payload-{pointer}", [bad], 7)
    for index, wrong in enumerate((0, s.inputs.MASK, q[6], q[7], wire.reference(1))):
        check(f"protocol-handle-{index}", [r.join([handle, wrong, handle])], 1)
    other = check("protocol-other-dtype", [r.create(s.inputs.source(0, [2, 3]))])["values"][0]["value"]
    check("protocol-mixed-dtype", [r.join([handle, other])], 7)
    grad = check("protocol-grad-input", [wire.tensor((2, 3), (1, 2, 3, 4, 5, 6), requires=1)])["values"][0]["value"]
    check("protocol-grad-refusal", [r.join([grad])], 7)
    bad = list(r.join([handle])); bad[1] = 0
    for name, commands, status in (
        ("join-then-version", [r.join([handle, handle]), bad], 7),
        ("create-join-version", [r.create(source), r.join([wire.reference(1), handle]), bad], 7),
        ("release-join", [(147, 1, 5, handle), r.join([handle])], 1),
        ("join-drop-stale", [r.join([handle, handle]), (147, 1, 5, wire.reference(1)), r.join([0])], 1),
        ("mutate-bad-dim", [(12, grad, 0, wire.bits(17)), r.join([handle], dim=s.inputs.MAX)], 2),
        ("forward-reference", [r.join([wire.reference(2)]), r.create(source)], 1),
    ):check("rollback-" + name, commands, status)
    final = check("protocol-cleanup", r.release([handle, other, grad]))
    s.empty(archive.memory("protocol-final", final["number"]))
    return labels


def resources(archive, samples):
    labels = ["resource-initialize"]; archive.expect(labels[0], [])
    line = next(x for x in (archive.path / "child-limits.txt").read_text().splitlines() if x.startswith("Max address space"))
    s.need(line.split()[-3:-1] == [str(24 << 20)] * 2, "actual child soft/hard24 MiB address-space limit")
    s.need((archive.path / "child-maps.txt").stat().st_size > 0, "actual limited process mapping retained")
    for dtype in s.inputs.DTYPES:
        for action in (1, 2):
            rank = 64 if action == 1 else 63
            source = s.inputs.source(dtype, [1] * rank)
            source.update(shape=[128, 65536] + [1] * (rank - 2), strides=[0] * rank)
            label = f"resource-d{dtype}-a{action}"
            first = archive.expect(label + "-create", [r.create(source)])
            handle = first["values"][0]["value"]
            failed = archive.expect(label + "-actual-allocation-failure", [r.join([handle, handle], action)], 3)
            s.need(failed["number"] == first["number"] + 1, "actual allocation error after successful valid large view creation")
            memory = archive.memory(label + "-actual-allocation-failure-before", first["number"])
            public = memory.row(1, handle); node = memory.node(public[6]); storage, data = memory.storage(node[27])
            s.need(node[0] == rank and node[1] == 128 * 65536 and node[72] == dtype and node[29] == 0
                   and data.hex() == source["physical_hex"] and storage[3] == source["width"],
                   "actual large broadcast view uses only one physical source element")
            hold = memory.row(6, node[13]); _, geometry = memory.storage(hold[2])
            g = struct.unpack("<" + "Q" * (len(geometry) // 8), geometry)
            s.need(g[:8] == (observer.GEOMETRY_MAGIC, 1, rank, public[6], node[40], 128 * 65536, 64 + 16 * rank, 0)
                   and list(g[8:8 + rank]) == source["shape"] and list(g[8 + rank:]) == source["strides"],
                   "physical geometry binds exact large attempted allocation")
            last = archive.expect(label + "-release", r.release([handle]))
            s.need(last["number"] == failed["number"] + 1, "failed allocation leaves original source releasable")
            key = f"d{dtype}-r05-a{action}-dense"
            small_labels = r.case(archive, samples[key])
            s.need(archive.frames[small_labels[0]]["number"] == failed["number"] + 2,
                   "small successful recovery follows failure in same process")
            labels += [label + "-create", label + "-actual-allocation-failure", label + "-release"] + small_labels
    s.empty(archive.memory("resource-final", len(archive.frames)))
    return labels


observer = r.observer


def verify(path, reference):
    report = r.bind_report(path, "PASS_RECOVERED_JOIN_NATIVE_CONTROLS")
    _, rows = s.reference(reference); samples = {row["input"]["id"]: row for row in rows}
    regular = r.Archive(path / "controls"); limited = r.Archive(path / "resources")
    labels = lifetimes(regular, samples) + protocol(regular)
    s.need(list(regular.frames) == labels and len(labels) == report["regular"]["frames"] == 109,
           "complete exact lifetime and protocol frame population")
    labels = resources(limited, samples)
    s.need(list(limited.frames) == labels and len(labels) == report["resources"]["frames"] == 73,
           "complete exact resource and recovery frame population")
    s.need(regular.refusals == 43 and limited.refusals == 12
           and regular.rollback == report["regular"]["rollback_bytes"]
           and regular.readonly == report["regular"]["readonly_bytes"]
           and limited.rollback == report["resources"]["rollback_bytes"]
           and len(regular.owners) == report["regular"]["complete_owner_observations"] == 147
           and len(limited.owners) == report["resources"]["complete_owner_observations"] == 61,
           "independent complete rollback and physical snapshot census")
    s.need(report["lifetime_cases"] == report["actual_allocation_failures"] == report["recovery_cases"] == 12,
           "all dtype/action lifetime and resource pairs present")
    return dict(status="PASS_RECOVERED_JOIN_CONTROL_ARCHIVE_REPLAY", frames=182, refused_transactions=55,
                lifetime_cases=12, actual_allocation_failures=12, same_process_recoveries=12,
                complete_owner_observations=208, complete_owner_bytes=regular.owner_bytes + limited.owner_bytes,
                rollback_bytes=regular.rollback + limited.rollback, readonly_bytes=regular.readonly,
                source_sha256=r.SOURCE, native_sha256=r.ELF, reference_sha256=s.REFERENCE_SHA,
                native_report_sha256=s.sha((path / "report.json").read_bytes()),
                native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser()
    for name in ("native", "reference", "output"):parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(); s.pin_helpers()
    result = verify(args.native, args.reference)
    with args.output.open("x") as stream:stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":main()
