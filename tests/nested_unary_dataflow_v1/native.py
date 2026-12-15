#!/usr/bin/env python3
"""Execute complete old factory predicates plus actual-Torch Int32 mutation lifecycles."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import signal
import struct
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_spec = importlib.util.spec_from_file_location("int32_factory_complete_sources", HERE / "sources.py")
s = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s)
BINDING_PATH = "tests/nested_options_int32_unary_v1/binding.py"
BINDING_SHA = "cf64ba2d08f7854bbfd43f69e5e171e5348e1fae62e3ccd9dc6b5105aa8e864b"


def bind_build(application):
    path = ROOT / BINDING_PATH
    s.need(s.identity(path.read_bytes())["sha256"] == BINDING_SHA, "whole explicit application binding")
    reader = s.module(path, "int32_factory_complete_cold_pair")
    inputs = reader.Inputs()
    inputs.read(path, dict(sha256=BINDING_SHA))
    current, inverse, binary, cold = reader.admit_application(application, inputs)
    s.need(binary == Path(application).resolve(strict=True) / "native/heptatorch",
           "execute the independently admitted application image")
    result = dict(native=current["artifacts"]["heptatorch"], source_sha256=current["source_sha256"],
        functions=current["functions"], current_artifacts=current, complete_source_inverse=inverse,
        complete_two_cold_builds=cold, complete_inputs=inputs.recheck())
    return binary, json.loads(json.dumps(result, sort_keys=True, allow_nan=False))


class RecordingSession:
    def __init__(self, actual):
        self.actual, self.events = actual, []

    def __getattr__(self, name):
        return getattr(self.actual, name)

    def exchange(self, request):
        response = self.actual.exchange(request)
        self.events.append(dict(kind="frame", frame=self.frames))
        return response


def observed_test(base):
    class Test(base.Test):
        def __init__(self, wire, binary, directory):
            super().__init__(wire, binary, directory)
            self.owner_states = []

        def owner(self, label):
            state = super().owner(label)
            s.need(state["live"] == 1 and state["length"] == len(state["bytes"]),
                   "actual complete live committed Owner")
            self.owner_states.append(dict(label=label, frame=self.session.frames,
                pointer=state["pointer"], length=state["length"], live=state["live"],
                sha256=s.identity(state["bytes"])["sha256"]))
            self.session.events.append(dict(kind="owner", frame=self.session.frames,
                                            index=len(self.owner_states)-1))
            return state

        def save(self):
            super().save()
            save(self.directory / "owner-order.json", dict(events=self.session.events, owners=self.owner_states))
    return Test


def save(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def mutation_only(before, after, handle, physical, version):
    source = before.tensor(handle)
    storage, old = before.storage(source["storage"])
    s.need(len(physical) == len(old) == storage[3], "entire fixed physical destination extent")
    expected = bytearray(before.raw)
    at = before.start + storage[2]
    expected[at:at+len(physical)] = physical
    version_at = 139264 + 128 + (2 * before.slots + (source["version_handle"] & 0xffffff) - 1) * 64 + 16
    struct.pack_into("<Q", expected, version_at, version)
    s.need(bytes(expected) == after.raw,
           "every Owner byte except destination Storage bytes and one shared Version word is unchanged")


def population(memory, handles):
    actual = {}
    for slot in range(1, memory.slots+1):
        at = 139264 + 128 + (slot-1)*64
        if memory.q(at+8) == 1:
            actual[(memory.q(at) << 32) | (1 << 24) | slot] = True
    s.need(set(actual) == set(handles), "all and only current public Tensor handles")
    tensors = {handle: memory.tensor(handle) for handle in handles}
    geometry = {row["geometry_hold"] for row in tensors.values() if row["rank"] > 4}
    s.need(set(memory.geometry_holds()) == geometry, "every and only current geometry owner")
    by_storage, by_version = {}, {}
    for row in tensors.values():
        by_storage[row["storage"]] = by_storage.get(row["storage"], 0) + 1
        by_version[row["version_handle"]] = by_version.get(row["version_handle"], 0) + 1
    for handle, count in by_storage.items():
        s.need(memory.row(2, handle)[5] == count, "exact data Storage strong-owner count")
    for handle, count in by_version.items():
        s.need(memory.row(3, handle)[3] == count, "exact shared Version owner count")
    return tensors


def reclaimed(memory, kind, token):
    at = 139264 + 128 + ((kind-1)*memory.slots + (token & 0xffffff) - 1)*64
    s.need(memory.q(at) != token >> 32 or memory.q(at+8) != 1,
           "the released original Storage/Version generation is no longer live")


def mutation_case(test, reference, base):
    row, expected = reference["input"], reference["mutation"]
    s.need(row["dtype"] == 7 and expected["actual_successful_fill_calls"] == 3,
           "full actual Int32 mutation reference")
    memory_type = base.observe.Memory
    source = test.one(test.create_command(row), label="mutate-create")["value"]
    alias = test.one(test.alias_command(source, base.inputs.alias_recipe(row)), label="mutate-alias")["value"]
    copied = test.one((147, 1, 4, source), label="mutate-copy")["value"]
    s.need(len({source, alias, copied}) == 3, "three distinct public Tensor handles")
    handles = dict(source=source, alias=alias, copy=copied)

    def snapshot(stage, wanted):
        values = {}
        for name, tensor_expected in wanted.items():
            actual = test.check_tensor(handles[name], tensor_expected, stage+"-"+name, readonly=True)
            s.need(actual["dtype"] == 7 and actual["physical_hex"] == tensor_expected["physical_hex"],
                   "actual Torch full Int32 storage bytes, metadata and version")
            values[name] = actual
        memory = memory_type(test.owner(stage+"-complete")["bytes"])
        population(memory, list(handles.values()))
        return memory, values

    current, initial = snapshot("initial", expected["initial"])
    s.need(initial["source"]["storage"] == initial["alias"]["storage"] != initial["copy"]["storage"]
           and initial["source"]["version_handle"] == initial["alias"]["version_handle"] != initial["copy"]["version_handle"],
           "source/alias share data and Version; copy owns independent identities")
    word1, word2, word3 = expected["scalar_words"]
    fill1 = (163, 1, 1, alias, word1, 0, 0, 0)
    test.call([fill1, (147, 1, 2, 0)], error=1, label="late-fill-rollback")
    test.call([(147, 1, 4, alias), fill1, (147, 1, 2, 0)], error=1,
              label="late-copy-and-fill-rollback")
    test.call([test.create_command(row), fill1, (147, 1, 2, 0)], error=1,
              label="late-create-and-fill-rollback")
    for label, command, status in (
        ("word-above32", (163, 1, 1, alias, 1 << 32, 0, 0, 0), 7),
        ("word-negative64", (163, 1, 1, alias, (1 << 64)-1, 0, 0, 0), 7),
        ("fill-version", (163, 2, 1, alias, 0, 0, 0, 0), 7),
        ("fill-action", (163, 1, 2, alias, 0, 0, 0, 0), 7),
        ("fill-reserved", (163, 1, 1, alias, 0, 1, 0, 0), 7),
        ("fill-zero-handle", (163, 1, 1, 0, 0, 0, 0, 0), 1),
    ):
        test.one(command, error=status, label=label)
    after_refusals = memory_type(test.owner("all-mutation-refusals")["bytes"])
    s.need(after_refusals.raw == current.raw, "all refusals restore the entire initial Owner")
    population(after_refusals, list(handles.values()))
    reply = test.one(fill1, label="successful-shared-fill")
    s.need(reply["value"] == alias and reply["payload"] == b"", "fill returns the same public alias")
    after = memory_type(test.owner("shared-fill-complete")["bytes"])
    mutation_only(current, after, alias, bytes.fromhex(expected["after_first"]["alias"]["physical_hex"]), 1)
    current, first = snapshot("after-first", expected["after_first"])
    copy_after = test.one((147, 1, 4, alias), label="copy-mutated-alias")["value"]
    handles["copy_after"] = copy_after
    result = test.check_tensor(copy_after, expected["copied_after_first"], "copy-after-first", readonly=True)
    s.need(result["dtype"] == 7 and result["physical_hex"] == expected["copied_after_first"]["physical_hex"]
           and result["storage"] not in (first["alias"]["storage"], first["copy"]["storage"])
           and result["version_handle"] not in (first["alias"]["version_handle"], first["copy"]["version_handle"]),
           "copy of a mutated alias has exact bytes and independent zero Version")
    test.release(source, "release-original-before-shared-alias")
    del handles["source"]
    test.one((147, 1, 2, source), error=1, label="stale-original-after-release")
    current = memory_type(test.owner("source-released-alias-alive")["bytes"])
    population(current, list(handles.values()))
    s.need(current.tensor(alias)["version"] == 1 and current.tensor(alias)["storage_references"] == 1,
           "alias alone preserves original Storage and Version after original release")
    reply = test.one((163, 1, 1, alias, word2, 0, 0, 0), label="fill-surviving-alias")
    s.need(reply["value"] == alias and reply["payload"] == b"", "surviving alias remains mutable")
    after = memory_type(test.owner("surviving-fill-complete")["bytes"])
    mutation_only(current, after, alias, bytes.fromhex(expected["after_second"]["alias"]["physical_hex"]), 2)
    current, second = snapshot("after-second", expected["after_second"])
    reply = test.one((163, 1, 1, copied, word3, 0, 0, 0), label="fill-independent-copy")
    s.need(reply["value"] == copied and reply["payload"] == b"", "independent copy remains mutable")
    after = memory_type(test.owner("independent-copy-fill-complete")["bytes"])
    mutation_only(current, after, copied, bytes.fromhex(expected["after_third"]["copy"]["physical_hex"]), 1)
    final_live, third = snapshot("after-third", expected["after_third"])
    s.need(second["alias"] == third["alias"] and second["copy_after"] == third["copy_after"],
           "mutating independent copy preserves all source-alias and later-copy metadata and bytes")
    identities = {(2, value["storage"]) for value in third.values()}
    identities |= {(3, value["version_handle"]) for value in third.values()}
    for token in (copied, alias, copy_after):
        test.release(token, "final-release")
    for token in (source, copied, alias, copy_after):
        test.one((147, 1, 2, token), error=1, label="final-stale-query")
        test.one((163, 1, 1, token, 0, 0, 0, 0), error=1, label="final-stale-mutation")
    final = memory_type(test.owner("all-mutation-owners-reclaimed")["bytes"])
    population(final, [])
    for kind, token in sorted(identities):
        reclaimed(final, kind, token)
    return dict(id=row["id"], kind="mutation", status="PASS", fills=3,
        full_owner_data_version_only_deltas=3, late_rollbacks=3,
        fill_domain_refusals=6, stale_query_and_fill_refusals=9,
        shared_mutation_after_source_release=True, both_copies_independent=True,
        all_original_storage_version_generations_reclaimed=True,
        input_sha256=base.inputs.digest(row), frames=test.session.frames,
        owner_observations=len(test.owners), rollback_bytes=test.rollback_bytes,
        readonly_bytes=test.readonly_bytes)


def plan(rows):
    result = [("factory", index, row) for index, row in enumerate(rows)]
    result += [("mutation", index, row) for index, row in enumerate(rows) if row["input"]["dtype"] == 7]
    for dtype in (0, 7):
        sample = next(row for row in rows if row["input"]["id"] == f"d{dtype}-r5-dense")
        result.append(("refusal", dtype, sample))
    s.need(len(result) == 2226, "complete 1940 factory plus284 mutation plus2 refusal sessions")
    return result


def execute_case(kind, index, test, reference, base):
    if kind == "factory":
        row = reference["input"]
        result = base.numerical_case(test, reference,
            controls=len(row["shape"]) in (5, 16, 32, 64) and row["layout"] == "dense")
        s.need(all(result[key]["dtype"] == row["dtype"] for key in ("native_source", "native_copy", "native_alias")),
               "actual declared dtype of original source, independent copy and alias")
        result.update(kind=kind, index=index, owner_observations=len(test.owners))
        return result
    if kind == "mutation":
        return dict(mutation_case(test, reference, base), index=index)
    s.need(kind == "refusal" and index in (0, 7), "explicit original and added refusal population")
    base.refusal_cases(test, reference)
    return dict(kind=kind, index=index, id=reference["input"]["id"], status="PASS",
        full_original_refusal_suite=True, unsupported_dtype3_and8=True, frames=test.session.frames,
        owner_observations=len(test.owners), rollback_bytes=test.rollback_bytes,
        readonly_bytes=test.readonly_bytes)


def census(records, sessions):
    s.need(len(records) == len(sessions) == 2226, "complete native session population")
    factory = [row for row in records if row["kind"] == "factory"]
    mutation = [row for row in records if row["kind"] == "mutation"]
    refusal = [row for row in records if row["kind"] == "refusal"]
    s.need(len(factory) == 1940 and len(mutation) == 284 and len(refusal) == 2
           and all(row["status"] == "PASS" for row in records), "every complete planned case passes")
    s.need(sum(row["frames"] for row in factory) == 29268
           and sum(row["owner_observations"] for row in factory) == 41076,
           "complete original factory exchange and full Owner population")
    s.need([row["index"] for row in refusal] == [0, 7]
           and all(row["frames"] == 35 and row["owner_observations"] == 59 for row in refusal),
           "complete original F32 and added Int32 refusal traversals")
    s.need(all(row["frames"] == 55 and row["owner_observations"] == 111 for row in mutation),
           "complete fixed mutation frame and whole Owner population")
    counts = dict(factory_cases=1940, original_six_dtype_factory_cases=1656, Int32_factory_cases=284,
        Int32_mutation_cases=284, successful_fill_calls=sum(row["fills"] for row in mutation),
        full_owner_mutation_deltas=sum(row["full_owner_data_version_only_deltas"] for row in mutation),
        late_mutation_rollbacks=sum(row["late_rollbacks"] for row in mutation),
        fill_domain_refusals=sum(row["fill_domain_refusals"] for row in mutation),
        stale_query_and_fill_refusals=sum(row["stale_query_and_fill_refusals"] for row in mutation),
        complete_factory_refusal_suites=2, sessions=len(sessions),
        frames=sum(row["frames"] for row in sessions),
        owner_observations=sum(row["owner_observations"] for row in sessions),
        rollback_bytes=sum(row["rollback_bytes"] for row in records),
        readonly_bytes=sum(row["readonly_bytes"] for row in records))
    s.need(counts["successful_fill_calls"] == counts["full_owner_mutation_deltas"] == counts["late_mutation_rollbacks"] == 852
           and counts["fill_domain_refusals"] == 1704 and counts["stale_query_and_fill_refusals"] == 2556,
           "every successful mutation, late rollback and refusal population")
    s.need(counts["frames"] == 44958 and counts["owner_observations"] == 72718,
           "entire exact focused native exchange and Owner population")
    return counts


def main():
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "use Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "reference", "output"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    args.build, args.reference, args.output = args.build.resolve(), args.reference.resolve(), args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    producers = s.retain(args.output)
    base, original_predicates = s.predicates()
    references, reference = s.reference(args.reference)
    binary, build = bind_build(args.build)
    wire = s.module(ROOT / "tests/differentiable_view_native_review/protocol.py", "int32_factory_original_wire")
    wrapped_wire = types.SimpleNamespace(Payload=wire.Payload, packet=wire.packet, parse=wire.parse,
        reference=wire.reference, Session=lambda executable, directory:
            RecordingSession(wire.Session(executable, directory=directory)))
    Test = observed_test(base)
    entry = dict(build=build, reference=reference, source_proof=original_predicates,
        sources=producers, application=str(args.build), reference_directory=str(args.reference),
        native_binary=str(binary), original_full_predicate_entry="Test/numerical_case/refusal_cases",
        old_obsolete_build_and_main_executed=False)
    save(args.output / "inputs.json", entry)
    active, records, sessions = None, [], []
    started = time.monotonic()
    try:
        with (args.output / "results.jsonl").open("x") as stream:
            for kind, index, sample in plan(references):
                name = f"{kind}-{index:04d}"
                active = Test(wrapped_wire, binary, args.output / name)
                result = execute_case(kind, index, active, sample, base)
                active.finish()
                result["session"] = name
                session = dict(name=name, frames=active.session.frames, owner_observations=len(active.owners),
                    events=len(active.session.events), pid=active.session.pid, exit_code=active.session.exit_code,
                    observations=s.identity((active.directory / "observations.json").read_bytes()),
                    owner_order=s.identity((active.directory / "owner-order.json").read_bytes()),
                    transport=s.identity((active.directory / "transport/transport.json").read_bytes()))
                s.need(session["exit_code"] == 0, "actual native child clean exit")
                sessions.append(session); records.append(result); active = None
                stream.write(json.dumps(result, sort_keys=True, allow_nan=False)+"\n"); stream.flush()
                if len(records) % 50 == 0:
                    print(json.dumps(dict(stage="int32-dataflow-native", completed=len(records), total=2226)), flush=True)
        counts = census(records, sessions)
        s.need(bind_build(args.build)[1] == build, "entire application and both cold builds unchanged after execution")
        s.need(s.reference(args.reference)[1] == reference and s.predicates()[1] == original_predicates,
               "all actual reference and whole original predicate sources unchanged")
        s.retain(args.output, producers)
        report = dict(schema="heptatorch.int32-dataflow.native.v1", status="PASS_ALL_FACTORY1940_AND_INT32_MUTATION284_NATIVE",
            **counts, native=build["native"], source_sha256=build["source_sha256"], functions=build["functions"],
            runs=sessions, inputs=s.identity((args.output/"inputs.json").read_bytes()),
            results=s.identity((args.output/"results.jsonl").read_bytes()),
            native_executed=True, actual_Torch_executed_separately=True,
            original_six_dtype_population_preserved=True, complete_original_factory_predicates_retained=True,
            fill_success_required=True, complete_owner_mutation_and_atomic_rollback_checked=True,
            full_pytorch_rewrite_complete=False, elapsed_seconds=time.monotonic()-started)
        save(args.output/"report.json", report)
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        if active is not None:
            active.failure()
            if active.session.poll() is None:
                os.kill(active.session.pid, signal.SIGKILL)
                os.waitpid(active.session.pid, 0)
        save(args.output/"failure.json", dict(status="FAIL_INT32_DATAFLOW_NATIVE",
            completed=len(records), planned=2226, traceback=traceback.format_exc(),
            active_session=active.directory.name if active is not None else None,
            native=build["native"], source_sha256=build["source_sha256"]))
        raise


if __name__ == "__main__":
    main()
