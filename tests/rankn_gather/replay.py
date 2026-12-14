#!/usr/bin/env python3
"""Pure replay of ordinary gather records; no runtime, Torch, or controller import."""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
POPULATION_SHA = "de566cb5b3a02c32c43d5246a9b2480ec01fe5c2e08737d8d46e6be821189a64"
LITERAL_SHA = "d4a8338c93da9130665ac44beb71ad1683508245368f538ee8300f50ae0fc4df"
OWNED = ("native.py", "replay.py", "support.py", "cases.py", "build_binding.py")


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(relative, name):
    path = ROOT / relative
    if relative in PINS:
        need(sha(path.read_bytes()) == PINS[relative], "pinned pure dependency " + relative)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def read_json(path):
    return json.loads(path.read_text())


PINS = {
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/rankn_tensor/cases.py": "9b816817a214ec2f9af90d106e213bdffa03f608578282cdab49aaa3206fd432",
    "tests/rankn_views/cases.py": "3b904c98c92fbc28c2849d8df8836b2e11ea3e42f67f6a8e365df37f441d3ea1",
    "tests/rankn_gather/cases.py": "1d89f8dcdf185a6557f991379d5550127e2f17a72234e8bc95ce395dd264f96f",
    "tests/rankn_views/support.py": "e4f99af41555710b991521a1eb0134eae4018d3a62774cab87ce0c2d70da094f",
    "tests/rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "tests/rankn_views/owner_cas.py": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
    "tests/rankn_views/native_replay.py": "8bb92ac25883b3fe7733cfc18d69a4ec935a9f9697aecce8ecd554132dbdf189"
}

wire = module("tests/rankn_views/native_replay.py", "gather_independent_frozen_wire")
cases = module("tests/rankn_gather/cases.py", "gather_pure_recipes")


def input_snapshot(recipe):
    raw, width = bytes.fromhex(recipe["physical_hex"]), recipe["width"]
    logical = bytearray()
    for point in itertools.product(*(range(size) for size in recipe["shape"])):
        address = recipe["offset"] + sum(i * step for i, step in zip(point, recipe["strides"]))
        need(0 <= address < recipe["storage_elements"], "literal valid input address")
        logical.extend(raw[address*width:(address+1)*width])
    return dict(dtype="torch." + recipe["dtype_name"], shape=recipe["shape"], strides=recipe["strides"],
                offset=recipe["offset"], numel=math.prod(recipe["shape"]), width=width,
                storage_bytes=len(raw), physical_hex=raw.hex(), logical_hex=logical.hex())


def output_snapshot(row):
    expected = dict(cases.literal(row))
    expected["dtype"] = "torch." + expected["dtype_name"]
    return expected


def observed(memory, handle, snapshot, query, read):
    return wire.tensor(memory, handle, snapshot, query, read, 0)


class Session(wire.Session):
    def __init__(self, *args):
        super().__init__(*args)
        self.readonly_bytes = 0

    def call(self, commands, label, readonly=False):
        before = self.owner(label + "-before") if readonly else None
        result = super().call(commands, label, 0)
        frame = self.frames[self.at-1]
        transport = self.transport["rows"][self.at-1]
        need(set(transport) == {"frame", "pid", "response_bytes", "stdin_open"}, "complete transport row fields")
        if readonly:
            after = self.owner(label + "-after")
            old, new = before[0], after[0]
            need(before[1] == after[1] and old["length"] == new["length"], "complete readonly Owner bytes")
            need(frame["readonly"] is True and frame["rollback"] is False
                 and frame["complete_owner_unchanged"] is True, "literal readonly metadata")
            need(frame["owner_before_sha256"] == old["sha256"] == frame["owner_after_sha256"] == new["sha256"]
                 and frame["owner_length"] == old["length"]
                 and frame["owner_before_pointer"] == old["pointer"]
                 and frame["owner_after_pointer"] == new["pointer"], "exact readonly observation binding")
            self.readonly_bytes += old["length"]
        else:
            need("readonly" not in frame and "rollback" not in frame, "ordinary successful transaction metadata")
        return result

    def finish(self):
        need(self.at == len(self.frames) and self.owner_at == len(self.owners), "all raw observations consumed")
        need(self.rollback_bytes == self.terminal["rollback_bytes"] == 0
             and self.readonly_bytes == self.terminal["readonly_bytes"], "ordinary/readonly census")


def replay_case(session, row, number, record):
    name = row["id"]
    src_expected, idx_expected = input_snapshot(row["source"]), input_snapshot(row["indices"])
    first = session.call([wire.creation(row["source"]), (147, 1, 2, wire.ref(1)), (147, 1, 3, wire.ref(1)),
                          wire.creation(row["indices"]), (147, 1, 2, wire.ref(4)), (147, 1, 3, wire.ref(4))],
                         name + "-create")
    source, indices = first[0]["value"], first[3]["value"]
    need(not first[0]["payload"] and not first[3]["payload"], "constructor response")
    initial = session.memory(name + "-created")
    a = observed(initial, source, src_expected, first[1], first[2])
    b = observed(initial, indices, idx_expected, first[4], first[5])
    initial.population([source, indices], [source, indices])
    witnesses = [session.observer.source_witness(initial, token) for token in (source, indices)]
    expected = output_snapshot(row)
    result = session.call([(162, 1, 1, source, indices, row["dim"], 0, 0),
                           (147, 1, 2, wire.ref(1)), (147, 1, 3, wire.ref(1))], name + "-gather")
    output = result[0]["value"]
    need(result[0]["opcode"] == 162 and not result[0]["payload"], "gather response")
    live = session.memory(name + "-gathered")
    out = observed(live, output, expected, result[1], result[2])
    live.population([source, indices, output], [source, indices, output])
    need(len({source, indices, output}) == 3, "fresh Tensor handles")
    for key in ("node", "storage", "version_handle"):
        need(len({a[key], b[key], out[key]}) == 3, "independent physical output " + key)
    for token, before in zip((source, indices), witnesses):
        need(session.observer.source_witness(live, token) == before, "all input-owned bytes and Version unchanged")
    out_witness = session.observer.source_witness(live, output)
    commands = []
    for token in (source, indices, output):
        commands += [(147, 1, 2, token), (147, 1, 3, token)]
    readback = session.call(commands, name + "-readback", readonly=True)
    for i, (token, expected_tensor) in enumerate(zip((source, indices, output), (src_expected, idx_expected, expected))):
        observed(live, token, expected_tensor, readback[2*i], readback[2*i+1])
    released = session.call([(147, 1, 5, source), (147, 1, 5, indices),
                             (147, 1, 2, output), (147, 1, 3, output)], name + "-release-inputs")
    need(all(reply["value"] == 1 and not reply["payload"] for reply in released[:2]), "input releases")
    survivor = session.memory(name + "-output-survives")
    survivor.population([output], [output])
    observed(survivor, output, expected, released[2], released[3])
    need(session.observer.source_witness(survivor, output) == out_witness, "output survives input releases unchanged")
    final_reply = session.call([(147, 1, 5, output)], name + "-release-output")
    need(final_reply[0]["value"] == 1 and not final_reply[0]["payload"], "output release")
    session.memory(name + "-reclaimed").population([], [])
    wanted_record = dict(index=number, id=name, source=source, indices=indices, output=output,
                         input_owned_bytes_unchanged=True, fresh_output_storage_and_version=True,
                         output_survives_input_release=True, all_owners_reclaimed=True,
                         end_frame=session.at, status="PASS", session=session.path.name)
    need(record == wanted_record, "entire case summary follows original native bytes")
    keys = ("dtype", "shape", "strides", "offset", "numel", "width", "storage_bytes",
            "physical_hex", "logical_hex", "version", "is_view")
    physical = {key: out[key] for key in keys}
    physical["base_present"] = bool(out["base_handle"])
    return dict(id=name, result=physical)


def verify(execution, build_report):
    report, inputs = read_json(execution / "report.json"), read_json(execution / "inputs.json")
    need(report["schema"] == "heptatorch.rankn-gather-native.v1"
         and report["status"] == "PASS_RANKN_GATHER_NATIVE_ORDINARY_MATRIX"
         and report["native_executed"] is True and report["torch_executed"] is False
         and report["runtime_fallback_used"] is False and report["full_pytorch_rewrite_complete"] is False,
         "ordinary native execution provenance")
    expected_sources = set(PINS) | {"tests/rankn_gather/" + name for name in OWNED}
    need(set(inputs["sources"]) == expected_sources, "complete producer and reader inventory")
    for relative, digest in inputs["sources"].items():
        need(sha((execution / "producer" / relative).read_bytes()) == digest == sha((ROOT / relative).read_bytes()),
             "original/live source identity " + relative)
        if relative in PINS:
            need(digest == PINS[relative], "independently pinned inherited helper")
    binder = module("tests/rankn_gather/build_binding.py", "gather_pure_build_binding")
    bound = binder.bind_build(build_report, build_report.parent / "heptatorch")
    need(inputs["build"] == report["build"], "runtime build report binding")
    for key, value in inputs["build"].items():
        if key != "report_path":
            need(bound[key] == value, "complete cold identity " + key)
    rows = cases.population()
    need(len(rows) == 4710 and cases.digest(rows) == inputs["population_sha256"] == POPULATION_SHA,
         "complete ordinary input population")
    need(cases.digest([cases.literal(row) for row in rows]) == inputs["literal_sha256"] == LITERAL_SHA,
         "independent coordinate population")
    need(inputs["cases"] == 4710 and inputs["batch_cases"] == 64
         and inputs["reference_kind"] == "independent coordinate enumeration", "ordinary run scope")
    observer = module("tests/rankn_views/observer.py", "gather_pure_physical_owner")
    cas_module = module("tests/rankn_views/owner_cas.py", "gather_pure_owner_cas")
    cas = cas_module.Reader(execution / "owner-cas")
    records = wire.json_lines(execution / "cases.jsonl")
    need(len(records) == len(rows), "exact case record census")
    session = None
    sessions = frames = owners = readonly = owner_bytes = 0
    outputs, pids = [], set()
    for number, row in enumerate(rows):
        if session is None:
            path = execution / f"batch-{sessions:04d}"
            session = Session(path, bound, cas, observer, report["sessions"][sessions])
            need(session.pid not in pids, "distinct actual native child")
            pids.add(session.pid)
            session.call([], "initialize")
        outputs.append(replay_case(session, row, number, records[number]))
        if (number+1) % 64 == 0 or number+1 == len(rows):
            session.finish()
            frames += session.at
            owners += session.owner_at
            readonly += session.readonly_bytes
            owner_bytes += sum(item["length"] for item in session.owners)
            sessions += 1
            session = None
    need((sessions, frames, owners) == (74, 23624, 28260), "complete ordinary native population")
    need(len(report["sessions"]) == report["native_children"] == sessions, "complete child census")
    for key, value in dict(cases=4710, gather_calls=4710, successes=4710, errors=0, frames=frames,
                           owner_observations=owners, readonly_bytes=readonly, rollback_bytes=0,
                           input_owned_byte_checks=9420, fresh_output_checks=4710, output_survival_checks=4710,
                           complete_reclamation_checks=4710, logical_output_reads=14130).items():
        need(report[key] == value, "derived report " + key)
    need(report["population_sha256"] == POPULATION_SHA and report["literal_sha256"] == LITERAL_SHA
         and report["reference_kind"] == inputs["reference_kind"]
         and report["actual_torch_reference_compared"] is False, "honest literal-only native qualification")
    owner_files = {path.stem for path in (execution / "owner-cas/owners").glob("*.json")}
    block_files = {path.stem for path in (execution / "owner-cas/blocks").glob("*.gz")}
    need(cas.used_owners == owner_files and cas.used_blocks == block_files, "all retained whole Owners and blocks consumed")
    census = report["owner_cas"]
    need(census["unique_owners"] == len(owner_files) and census["unique_blocks"] == len(block_files)
         and census["actual_observations"] == owners and census["cumulative_raw_bytes"] == owner_bytes
         and census["block_bytes"] == 65536 and census["full_raw_owner_bytes_retained"] is True,
         "independent complete CAS census")
    need(census["stored_compressed_block_bytes"] == sum(path.stat().st_size for path in
         (execution / "owner-cas/blocks").glob("*.gz")), "all compressed block byte counts")
    return dict(status="PASS_RANKN_GATHER_ORDINARY_PURE_REPLAY", cases=4710, gather_calls=4710,
                native_children=sessions, frames=frames, owner_observations=owners,
                cumulative_owner_bytes=owner_bytes, readonly_bytes=readonly, rollback_bytes=0,
                unique_owners=len(owner_files), unique_blocks=len(block_files),
                physical_output_population_sha256=cases.digest(outputs),
                population_sha256=POPULATION_SHA, literal_sha256=LITERAL_SHA,
                source_sha256=bound["source_sha256"], native_sha256=bound["native_sha256"],
                execution_report_sha256=sha((execution / "report.json").read_bytes()),
                reader_sha256=sha(Path(__file__).read_bytes()),
                all_requests_reconstructed=True, all_owner_bytes_verified=True, all_lifetimes_reclaimed=True,
                native_executed=False, torch_executed=False, controller_imported=False,
                actual_torch_reference_compared=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execution", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "pure replay requires assertions enabled")
    result = verify(args.execution.resolve(), args.build_report.resolve())
    need(not args.output.exists(), "fresh replay report")
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
