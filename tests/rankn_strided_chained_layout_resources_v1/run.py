#!/usr/bin/env python3
"""Actual bounded60017 allocation refusal, complete rollback and identical-request recovery."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import resource
import stat
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
NATIVE_SHA = "585d60fc501ec790968936f0d4de74887a3d1491474abc16d4d032b15c7bba51"
SOURCE = "3ab2ff79f720e0b5d1db364939b6c4ddd791e42ab50277c1584dd1b9ba1b65a7"
IMAGE = "702c14c063f75f6a00c39a1417637b0bab36e3e44aafdcfb0608fcde424e2c21"
PLAN = (("transaction-entry", "rank05-positive-overlap-v0"),
        ("positive-overlap-backward", "rank05-positive-overlap-v0"),
        ("zero-stride-shared-version-backward", "rank05-both-zero-v1"))
ORIGINAL_PINS = {'error_contract.py': {'bytes': 2054, 'sha256': '98576b50c3f54967d025f612d3136650d3aff1e3fcee7c1856b6c2b3835f9e07'}, 'resource_cases.py': {'bytes': 8577, 'sha256': '092b51d0e4ef6ae00d7078a274ba0c43c5bce47769de8ce7f51b6461ad677b87'}, 'resource_limits.py': {'bytes': 4226, 'sha256': '0b2f706c64ccdbb174ba3d26daac55e08b3c318be77d02b5dca2e0bd9d8df217'}, 'resource_read.py': {'bytes': 14835, 'sha256': 'd3ffabc7fb381185189cb55ecb98c77a3251a0015003557bf5135eccdcb1c67c'}, 'transport_replay.py': {'bytes': 12558, 'sha256': '8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945'}}


def need(ok, rule):
    if not ok:
        raise ValueError(rule)


def identity(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
         "ordinary single-link complete source or evidence")
    digest = hashlib.sha256()
    count = 0
    with path.open("rb") as stream:
        while block := stream.read(1 << 20):
            digest.update(block)
            count += len(block)
    after = path.lstat()
    fields = lambda value: (value.st_dev, value.st_ino, value.st_size, value.st_mode,
                            value.st_mtime_ns, value.st_ctime_ns, value.st_nlink)
    need(fields(before) == fields(after) and count == before.st_size, "whole stable input through EOF")
    return dict(bytes=count, sha256=digest.hexdigest())


def load(path, name, expected=None):
    path = Path(path).resolve(strict=True)
    before = identity(path)
    need(expected is None or before["sha256"] == expected, "fixed whole source " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(identity(path) == before, "unchanged entire producer through import")
    return module


def configure(native_path, originals):
    global native, s, limits, pressure, release_pressure, table_state, PROOF, error_contract
    native = load(native_path, "resource2436_frozen_actual_numerical_predicates", NATIVE_SHA)
    need(native.OPCODE == 60017, "only the admitted new chained-layout protocol")
    s = native.s
    originals = Path(originals).resolve(strict=True)
    pins = json.loads((originals / "pins.json").read_bytes())
    need(set(pins) == {"resource_cases.py", "resource_limits.py", "resource_read.py",
                      "transport_replay.py", "error_contract.py"}, "entire frozen original helper population")
    need(pins == ORIGINAL_PINS, "all five immutable original helper whole-file pins")
    for name, pin in pins.items():
        need(identity(originals / name) == pin, "whole fixed original helper " + name)
    raw = (originals / "resource_cases.py").read_bytes()
    definitions = {node.name: ast.get_source_segment(raw.decode(), node)
                   for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef)}
    names = ("alias", "table_state", "pressure", "release_pressure")
    dummy = next(node for node in ast.parse(raw).body if isinstance(node, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "DUMMY" for t in node.targets))
    selected = ast.get_source_segment(raw.decode(), dummy) + "\n\n" + "\n\n".join(definitions[n] for n in names) + "\n"
    scope = dict(native=native, s=s, need=need, struct=struct)
    exec(compile(selected, str(HERE / "unchanged-original-pressure.py"), "exec"), scope)
    table_state, pressure, release_pressure = (scope[name] for name in names[1:])
    limits = load(originals / "resource_limits.py", "resource2436_unchanged_original_limits")
    error_contract = load(originals / "error_contract.py", "resource2436_unchanged_allocation_status_contract")
    PROOF = dict(original_sources={str(originals / name): pin for name, pin in pins.items()},
        whole_original_definitions={name: dict(bytes=len(definitions[name].encode()),
            sha256=hashlib.sha256(definitions[name].encode()).hexdigest()) for name in names},
        complete_original_pressure_definitions_unchanged=True,
        complete_original_soft_limit_helper_unchanged=True,
        complete_actual_numerical_state_predicates_unchanged=True,
        native_derivation=native.DERIVATION, internal_gather_or_count_failure_site_instrumented=False)
    return native


def process_stat(raw):
    pid = int(raw.split(b" ", 1)[0])
    fields = raw.decode().rsplit(")", 1)[1].split()
    need(len(fields) >= 21, "complete actual native process stat")
    return dict(pid=pid, ppid=int(fields[1]), start_ticks=int(fields[19]), vm_size=int(fields[20]))


def runner_class():
    class Runner(limits.make_runner(native)):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.mapping_points = []

        def mapping_point(self, label):
            files = self.capture_process(label)
            raw = {name: (self.output / row["path"]).read_bytes() for name, row in files.items()}
            info = process_stat(raw["stat"])
            need(info["pid"] == self.session.pid and info["vm_size"] == limits.vm_size(raw["status"]),
                 "same actual native process and complete kernel memory observations")
            point = dict(label=label, complete_process_files=files, process=info,
                         maps_sha256=s.sha(raw["maps"]))
            self.mapping_points.append(point)
            return point

        def entry_address_space(self, label):
            need(self.active_limits is None, "one actual native soft resource boundary")
            state = self.session.owner()
            before = self.capture_process(label + "-entry-before")
            current = limits.vm_size((self.output / before["status"]["path"]).read_bytes())
            old = resource.prlimit(self.session.pid, resource.RLIMIT_AS)
            need(all(value == resource.RLIM_INFINITY or value >= current for value in old),
                 "existing actual limits admit the already mapped process")
            previous = resource.prlimit(self.session.pid, resource.RLIMIT_AS, (current, old[1]))
            actual = resource.prlimit(self.session.pid, resource.RLIMIT_AS)
            need(previous == old and actual == (current, old[1]), "zero additional mapped-byte allowance actually applied")
            self.active_limits = old
            event = dict(kind="entry_apply", label=label, pid=self.session.pid,
                original_limits=list(old), applied_limits=list(actual), observed_vm_size=current,
                observed_owner_bytes=state["length"], complete_process_files_before=before,
                complete_process_files_after=self.capture_process(label + "-entry-applied"),
                hard_limit_unchanged=True, actual_prlimit_call=True,
                additional_mapping_allowance=0, exact_internal_instruction_instrumented=False)
            self.limit_events.append(event)
            return event

        def finish(self):
            try:
                with (self.output / "mapping-points.json").open("x") as stream:
                    json.dump(self.mapping_points, stream, sort_keys=True, indent=2)
                    stream.write("\n")
            finally:
                super().finish()
    return Runner


def snapshot(run, row, expected, leaf, views, seed, owned, label):
    differences = []
    value = native.state(run, row, expected, leaf, views, seed, owned, owned, label, differences)
    need(not differences, ("every original actual Torch state predicate", label, differences))
    return value


def construct(run, row, actual, label):
    need(actual["recipe"] == row and actual["actual_torch_executed"] is True
         and actual["outcome"]["status"] == "success" and row["chain_depth"] == 2
         and all(step["status"] == "success" for step in actual["outcome"]["backward"]),
         "whole retained actual reference for the declared resource recipe")
    leaf = run.call([s.create(row["leaf"])], label + ":leaf")[0]["value"]
    run.alias = None
    if row["mutation"] is not None:
        run.alias = run.call([native.alias_command(leaf, row["leaf"])], label + ":detached-alias")[0]["value"]
    run.call([(202, 1, 1, leaf)], label + ":requires-grad")
    seeds = [value["value"] for value in run.call([s.create(seed) for seed in row["seeds"]], label + ":seeds")]
    owned = [leaf, *([] if run.alias is None else [run.alias]), *seeds]
    views = []
    snapshot(run, row, actual["initial"], leaf, views, None, owned, label + ":initial")
    for index, geometry in enumerate(row["views"]):
        expected = actual["outcome"]["constructions"][index]
        snapshot(run, row, expected["before"], leaf, views, None, owned, label + ":before-view-" + str(index))
        reply = run.call([native.view_command(leaf if not views else views[-1], geometry)],
                         label + ":view-" + str(index))[0]
        need(reply["value"] not in owned and reply["payload"] == b"", "new native chained view handle")
        views.append(reply["value"])
        owned.append(reply["value"])
        snapshot(run, row, expected["after"], leaf, views, None, owned, label + ":after-view-" + str(index))
    snapshot(run, row, actual["outcome"]["after_construct"], leaf, views, None, owned, label + ":constructed")
    version = None
    if run.alias is not None:
        expected = actual["outcome"]["mutation"]
        snapshot(run, row, expected["before"], leaf, views, None, owned, label + ":mutation-before")
        before = run.memory(label + ":shared-version-before").tensor(leaf)
        run.call([(204, 1, 2, run.alias, 2, 9, 0, 0)], label + ":literal-fill9")
        memory = run.memory(label + ":shared-version-after")
        roots = [memory.tensor(handle) for handle in [leaf, run.alias, *views]]
        need(all(item["version_handle"] == before["version_handle"]
                 and item["version"] == before["version"] + 1 for item in roots),
             "both actual chained views, root and detached alias share the one incremented Version")
        version = dict(before=before["version"], after=roots[0]["version"],
            shared_version_handle=before["version_handle"], native_handles=[leaf, run.alias, *views],
            all_four_native_tensors_share_one_version=True, actual_literal_mutation_executed=True)
        snapshot(run, row, expected["after"], leaf, views, None, owned, label + ":mutation-after")
    return leaf, views, seeds, owned, version


def cleanup(run, leaf, views, seeds, label):
    run.call([native.command(4, leaf), *[native.command(7, h) for h in reversed(views)],
              native.command(7, leaf), *([] if run.alias is None else [(147, 1, 5, run.alias)]),
              *[(147, 1, 5, seed) for seed in seeds]], label + ":release-all")
    run.memory(label + ":entire-owner-reclaimed").population([], [])


def same_mappings(before, after):
    need(before["maps_sha256"] == after["maps_sha256"] and before["process"] == after["process"],
         "all actual process mappings and process incarnation exactly restored after allocation refusal")


def portable_replies(replies):
    return [{k: v.hex() if isinstance(v, bytes) else v for k, v in row.items()} for row in replies]


def execute(run, row, actual, kind):
    label = kind
    leaf, views, seeds, owned, version = construct(run, row, actual, label)
    first = actual["outcome"]["backward"][0]
    if kind == "transaction-entry":
        operation = native.command(5, leaf)
        preflight = portable_replies(run.call([operation], label + ":unbounded-query"))
        limit = run.entry_address_space(label)
        crowded = None
    else:
        snapshot(run, row, first["before"], leaf, views, seeds[0], owned, label + ":before-pressure")
        crowded = pressure(run, 0, label + ":pressure")
        limit = run.limit_address_space(label)
        run.call([native.command(5, leaf)], label + ":bounded-query-preflight")
        operation = native.command(2, views[-1], seeds[0], int(row["retain_graph"][0]))
        preflight = None
    _, boundary = table_state(run, label + ":complete-owner-before-oom")
    mappings_before = run.mapping_point(label + "-mappings-before-oom")
    request = s.wire.packet([operation])
    run.call([operation], label + ":actual-allocation-refusal", status=3)
    mappings_after = run.mapping_point(label + "-mappings-after-oom")
    same_mappings(mappings_before, mappings_after)
    _, after = table_state(run, label + ":complete-owner-after-oom")
    need(after == boundary, "every committed Owner byte and all eight role tables preserved")
    restored = run.restore_address_space(label)
    if crowded is not None:
        release_pressure(run, crowded, label)
        run.memory(label + ":pressure-reclaimed").population(owned, owned)
    replies = run.call([operation], label + ":identical-request-recovery")
    need(s.wire.packet([operation]) == request, "same native child receives the complete byte-identical original request")
    recovered = None
    if kind == "transaction-entry":
        need(portable_replies(replies) == preflight, "same metadata request returns all original response bytes")
    else:
        need(replies[0]["value"] == 1 and replies[0]["payload"] == b"", "native graph backward actually recovers")
        recovered = snapshot(run, row, first["after"], leaf, views, seeds[0], owned,
                             label + ":actual-reference-gradient-recovery")
        got = run.call([native.command(3, leaf), native.command(5, s.wire.reference(1)),
                       native.command(6, s.wire.reference(1))], label + ":complete-public-gradient")
        native.base.old.check_wire(recovered["leaf_gradient"], got[0]["value"], got[1], got[2])
        run.call([native.command(7, got[0]["value"])], label + ":release-public-gradient")
    cleanup(run, leaf, views, seeds, label)
    return dict(id=kind, actual_reference_case=row["id"], actual_reference_sha256=native.cases.digest(actual),
        status="PASS_ACTUAL_ALLOCATION_REFUSAL_AND_IDENTICAL_REQUEST_RECOVERY", actual_error=3,
        request_sha256=s.sha(request), allocation_limit=limit, restored_limit=restored,
        zero_additional_mapping_entry_control=kind == "transaction-entry",
        bounded_metadata_request_succeeded=kind != "transaction-entry", pressured_storage_free=0 if crowded else None,
        pressure=crowded, complete_committed_owner_before=boundary, complete_committed_owner_after=after,
        mappings_before=mappings_before, mappings_after=mappings_after, whole_owner_and_pointer_rollback=True,
        whole_kernel_mapping_rollback=True, recovered_actual_state=recovered, shared_version=version,
        original_actual_state_predicates_unchanged=True, all_owners_reclaimed=True,
        intermediate_gather_or_count_allocation_site_instrumented=False,
        internal_specific_allocation_instruction_qualified=False)


def arguments(parser):
    for name in ("native-producer", "originals", "runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)


def source_paths():
    paths = set(native.producer_paths())
    paths.update(Path(name) for name in PROOF["original_sources"])
    paths.update((Path(next(iter(PROOF["original_sources"]))).parent / "pins.json", Path(__file__).resolve()))
    return sorted(paths)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    arguments(parser)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated unoptimized resource producer")
    configure(args.native_producer, args.originals)
    runtime, build_path, reference_path = (p.resolve(strict=True) for p in
                                          (args.runtime, args.build_report, args.reference))
    build = native.bind(runtime, build_path)
    need(build["native_sha256"] == IMAGE and build["source_sha256"] == SOURCE, "only exact native2436")
    allocation_contract = error_contract.verify(build_path)
    recipes = native.cases.cases()
    need(len(recipes) == 1692 and native.cases.digest(recipes) == native.POPULATION, "complete fixed actual-reference population")
    actual_rows, reference = native.reader.read(reference_path, recipes)
    index = {row["id"]: (row, actual) for row, actual in zip(recipes, actual_rows)}
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {str(path): identity(path) for path in source_paths()}
    copied = args.output / "producers"
    copied.mkdir()
    for path, pin in sources.items():
        saved = copied / pin["sha256"]
        if not saved.exists():
            saved.write_bytes(Path(path).read_bytes())
        need(identity(saved) == pin, "all complete resource and frozen source bytes saved")
    results, sessions, failures = [], [], []
    cls = runner_class()
    for number, (kind, case_id) in enumerate(PLAN):
        directory = args.output / ("case-%02d" % number)
        directory.mkdir()
        run = cls(runtime, directory, owner_cas=True)
        try:
            result = execute(run, *index[case_id], kind)
        except BaseException as error:
            result = dict(id=kind, status="FAIL_ACTUAL_RESOURCE_GATE", error=repr(error), traceback=traceback.format_exc())
            try:
                run.owner("unexpected-resource-failure-complete-owner")
            except BaseException as capture:
                result["failure_owner_capture"] = repr(capture)
            failures.append(result)
        finally:
            run.finish()
        session = dict(directory=directory.name, frames=run.calls, owner_observations=run.owners,
            rollback_frames=run.rollbacks, exit_code=run.session.exit_code, stdout_EOF=True,
            stderr_EOF=True, owner_storage=run.cas.report(), address_space_events=run.limit_events,
            mapping_points=run.mapping_points)
        need(session["exit_code"] == 0, "actual native child completed with both streams drained")
        results.append(result)
        sessions.append(session)
        print(json.dumps(dict(case=kind, status=result["status"], error=result.get("error"))), flush=True)
    post = native.bind(runtime, build_path)
    need(post == build and native.reader.read(reference_path, recipes)[1] == reference,
         "complete unchanged build and retained actual reference after every resource case")
    need({str(path): identity(path) for path in source_paths()} == sources, "every original whole producer unchanged")
    report = dict(schema="heptatorch.chained-layout2436.resources.v1",
        status="FAIL_ACTUAL_RESOURCE_GATE" if failures else "PASS_NATIVE_CHAINED_LAYOUT2436_THREE_RESOURCE_RECOVERIES",
        build=build, post_execution_build=post, reference=reference, population_sha256=native.POPULATION,
        native_producer=str(args.native_producer.resolve()), original_helpers=str(args.originals.resolve()),
        resource_derivation=PROOF, allocation_contract=allocation_contract, sources=sources,
        plan=[list(item) for item in PLAN], cases=results, sessions=sessions, failures=failures,
        frames=sum(v["frames"] for v in sessions), owner_observations=sum(v["owner_observations"] for v in sessions),
        rollback_frames=sum(v["rollback_frames"] for v in sessions),
        actual_allocation_refusals=sum(v["status"].startswith("PASS_") for v in results),
        identical_request_recoveries=sum(v["status"].startswith("PASS_") for v in results),
        transaction_entry_controls=1, bounded_transaction_backward_cases=2,
        native_executed=True, actual_Torch_executed_this_run=False, host_tensor_arithmetic=False,
        intermediate_gather_or_count_allocation_site_instrumented=False,
        internal_specific_allocation_instruction_qualified=False, full_pytorch_rewrite_complete=False)
    with (args.output / "report.json").open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps({k: report[k] for k in ("status", "frames", "owner_observations", "rollback_frames")}), flush=True)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
