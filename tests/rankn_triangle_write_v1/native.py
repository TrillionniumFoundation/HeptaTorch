#!/usr/bin/env python3
"""Execute every frozen triangular write recipe and retain all raw Owner states."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


s = load(HERE.parent / "rankn_expand_v1/run.py", "triangle_write_complete_transport")
cases = load(HERE / "cases.py", "triangle_write_frozen_recipes")
reader = load(HERE / "reference_rows.py", "triangle_write_actual_reference_reader")
observer = load(HERE / "observer.py", "triangle_write_complete_owner_decoder")
MASK = (1 << 64) - 1
OPCODE = 60013
BATCH = 32
EXPECTED_NATIVE = "8f54252be26c5c4319d6943fb72fac4ad38b39ad8eec8b3a6ec30bd2df3a006a"


def command(source, destination, action, diagonal, mode="out"):
    return (OPCODE, 1, action + (2 if mode == "inplace" else 0), source,
            0 if mode == "inplace" else destination, diagonal & MASK, 0, 0)


def geometry(row):
    words = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"],
             *row["shape"], *row["strides"]]
    return struct.pack("<" + "Q" * len(words), *words)


def storage_alias(source, row):
    raw = geometry(row)
    return (147, 1, 6, source, s.wire.Payload(raw), len(raw), 0, 0)


class Runner(s.Runner):
    def memory(self, label):
        return observer.Memory(self.owner(label)["bytes"])


def bind(binary, report_path):
    checker = ROOT / "tools/current_runtime/rankn_triangle_write_v1/recheck.py"
    with tempfile.TemporaryDirectory(prefix="triangle-write-complete-build-") as directory:
        output = Path(directory) / "recheck.json"
        process = subprocess.run([sys.executable, "-I", "-S", "-B", str(checker),
            "--build-report", str(report_path), "--native-sha256", EXPECTED_NATIVE, "--output", str(output)],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=1800, check=False)
        s.need(process.returncode == 0 and not process.stderr,
               ("entire paired build and original source inverse", process.stdout.decode(), process.stderr.decode()))
        proof = json.loads(output.read_bytes())
    top = json.loads(report_path.read_bytes())
    first = Path(top["builds"]["native-first"]["path"])
    s.need(binary.resolve() == (first / "heptatorch").resolve()
           and reader.identity(binary)["sha256"] == proof["native_sha256"],
           "selected ELF is the fully checked first cold build")
    return dict(functions=top["functions"], native_sha256=proof["native_sha256"],
        source_sha256=proof["source_sha256"], paired_build_report=reader.identity(report_path),
        source_inverse_regenerated=True, complete_files_rechecked=proof["complete_files_rechecked"],
        counts=proof["counts"], complete_build_proof=proof)


def setup(run, row):
    label = row["id"]
    root = run.call([s.create(row["input"])], label + ":create-source")[0]["value"]
    source, owned, public = root, [root], [root]
    if row["source_retained_view"]:
        source = run.call([s.expand(root, [-1] * len(row["input"]["shape"]))], label + ":retain-source-view")[0]["value"]
        owned.append(source)
        run.call([(147, 1, 5, root)], label + ":release-source-root")
        public = [source]
    alias = row["alias"]
    construction = "exact-declared-object-storage-view-relationships"
    if alias == "separate":
        destination_root = run.call([s.create(row["destination"])], label + ":create-destination")[0]["value"]
        destination = destination_root
        owned.append(destination_root)
        public.append(destination_root)
        if row["destination_retained_view"]:
            destination = run.call([s.expand(destination_root, [-1] * len(row["destination"]["shape"]))],
                                   label + ":retain-destination-view")[0]["value"]
            owned.append(destination)
            run.call([(147, 1, 5, destination_root)], label + ":release-destination-root")
            public.remove(destination_root)
            public.append(destination)
    elif alias == "same-object":
        destination = source
    elif alias == "identity-view":
        destination = run.call([s.expand(source, [-1] * len(row["input"]["shape"]))], label + ":identity-destination")[0]["value"]
        owned.append(destination)
        public.append(destination)
    elif alias == "transpose-alias":
        rank = len(row["input"]["shape"])
        destination = run.call([(159, 1, 1, source, rank - 2, rank - 1, 0, 0)], label + ":transpose-destination")[0]["value"]
        owned.append(destination)
        public.append(destination)
    elif alias == "partial-alias":
        # The frozen parent exposes a general Storage alias, but no noAD
        # arbitrary as_strided true-root constructor. Preserve this diagnostic
        # construction difference explicitly instead of inventing a view edge.
        s.need(row["bounded_contract"] is False, "partial alias remains a predefined diagnostic")
        destination = run.call([storage_alias(source, row["destination"])], label + ":partial-storage-alias")[0]["value"]
        owned.append(destination)
        public.append(destination)
        construction = "OPEN-general-noAD-as-strided-true-root-constructor-storage-alias-observed"
    else:
        raise ValueError("frozen alias category")
    return source, destination, owned, public, construction


def check_wire(value, handle, query, data):
    fields = value["native_identity"]
    identity = value["identity"]
    words = (1, value["dtype"], len(value["shape"]), value["numel"], value["offset"],
        value["storage_bytes"] // value["width"], identity["storage_impl"], fields["version_handle"],
        value["version"], 0, int(identity["is_view"]),
        fields["base_handle"], fields["geometry_hold"], fields["geometry_bytes"],
        *value["shape"], *value["strides"])
    s.need(s.query_words(query) == words and query["value"] == data["value"] == handle
           and data["payload"].hex() == value["logical_hex"],
           "every public metadata word and complete raw logical payload agrees with independent Owner decoding")


def state(run, source, destination, owned, public, label):
    memory = run.memory(label + ":owner")
    value = memory.state(source, destination, owned, public)
    handles = list(dict.fromkeys((source, destination)))
    replies = run.call([request for handle in handles for request in
                       ((147, 1, 2, handle), (147, 1, 3, handle))], label + ":public-read")
    for index, handle in enumerate(handles):
        snapshot = memory.snapshot(handle, source)
        check_wire(snapshot, handle, *replies[2 * index:2 * index + 2])
    return memory, value


def compare(row, before, after, observed, native_status, construction):
    differences = observer.compare_state(before, observed["before"], "before")
    differences += observer.compare_state(after, observed["after"], "after")
    status = "error" if native_status else "success"
    if status != observed["outcome"]["status"]:
        differences.append(dict(path="outcome.status", native=status, torch=observed["outcome"]["status"]))
    if status == observed["outcome"]["status"] == "success":
        for key in observer.VALUES:
            if after["destination"][key] != observed["outcome"]["result"][key]:
                differences.append(dict(path="outcome.result." + key,
                    native=after["destination"][key], torch=observed["outcome"]["result"][key]))
        for key, value in (("result_is_destination", True), ("result_is_source", row["alias"] == "same-object")):
            if value != observed["outcome"][key]:
                differences.append(dict(path="outcome." + key, native=value, torch=observed["outcome"][key]))
    for label in ("source", "destination"):
        for key in ("tensor_impl", "python_object", "storage_impl", "storage_data_ptr", "base_tensor_impl"):
            actual_stable = before[label]["identity"][key] == after[label]["identity"][key]
            reference_stable = observed["before"][label]["identity"][key] == observed["after"][label]["identity"][key]
            if actual_stable != reference_stable:
                differences.append(dict(path=label + ".identity-stability." + key,
                                        native=actual_stable, torch=reference_stable))
    if construction.startswith("OPEN"):
        differences.append(dict(path="native-construction", native=construction,
            torch="actual-as-strided-view-with-original-root"))
    return differences


def execute(run, row, observed=None):
    label = row["id"]
    source, destination, owned, public, construction = setup(run, row)
    before_memory, before = state(run, source, destination, owned, public, label + ":before")
    for name, operand in (("source", "input"), ("destination", "destination")):
        s.need(all(before[name][key] == row[operand][key] for key in
                   ("dtype", "shape", "strides", "offset", "width", "physical_hex")),
               "complete native input/target matches every raw fixture field")
    s.need(before["relationships"]["shared_storage"] is (row["alias"] != "separate")
           and before["relationships"]["source_is_destination"] is (row["alias"] == "same-object"),
           "actual native source and destination Storage and object relationships")
    op = command(source, destination, row["action"], row["diagonal"], row["mode"])
    native_status = 0 if row["bounded_contract"] else 7
    prefix = 0
    if not native_status:
        # Even a mask that leaves all values unchanged must roll back its Version.
        run.call([op, (OPCODE, 2, 1, 0, 0, 0, 0, 0)], label + ":successful-write-prefix-rollback", status=7)
        prefix = 1
    replies = run.call([op], label + ":write", status=native_status)
    if not native_status:
        s.need(replies[0]["value"] == destination and replies[0]["payload"] == b"",
               "successful write returns exactly the already existing destination handle")
    after_memory, after = state(run, source, destination, owned, public, label + ":after")
    observer.unchanged_metadata(before_memory, after_memory, owned, destination, not native_status)
    differences = [] if observed is None else compare(row, before, after, observed, native_status, construction)
    run.call([(147, 1, 5, handle) for handle in public], label + ":release-public")
    run.memory(label + ":reclaimed").population([], [])
    run.call([op], label + ":released-handle", status=1)
    qualification = "NATIVE_CAPTURE_ONLY" if observed is None else (
        "PASS_BOUNDED_ACTUAL_DIFFERENTIAL" if row["bounded_contract"] and not differences else
        "FAIL_BOUNDED_ACTUAL_DIFFERENTIAL" if row["bounded_contract"] else
        "DIAGNOSTIC_OBSERVATIONS_MATCH" if not differences else "OPEN_DIAGNOSTIC_DIFFERENCE")
    return dict(id=label, recipe_sha256=cases.digest(row), bounded_contract=row["bounded_contract"],
        status=qualification, native_status=native_status, construction=construction,
        before=before, after=after, returned_existing_destination=not native_status,
        actual_reference_sha256=None if observed is None else cases.digest(observed), differences=differences,
        counts=dict(cases=1, bounded=int(row["bounded_contract"]), diagnostics=int(not row["bounded_contract"]),
            native_success=int(not native_status), native_refused=int(bool(native_status)),
            write_prefix_rollbacks=prefix, stale_refusals=1,
            bounded_mismatches=int(bool(differences) and row["bounded_contract"]),
            diagnostic_mismatches=int(bool(differences) and not row["bounded_contract"])),
        all_owners_reclaimed=True, no_added_public_reference=True,
        actual_torch_comparison=observed is not None)


def controls(run):
    row = s.fixed.source(0, [2, 3], [3, 1], 0, 6)
    source, destination = [reply["value"] for reply in run.call([s.create(row), s.create(row)], "controls:create")]
    good = command(source, destination, 1, 0)
    bad = [
        ("version-priority", (OPCODE, 2, 1, 0, 0, 0, 0, 0), 7),
        ("action0-priority", (OPCODE, 1, 0, 0, 0, 0, 0, 0), 7),
        ("action5-priority", (OPCODE, 1, 5, 0, 0, 0, 0, 0), 7),
        ("inplace-target-priority", (OPCODE, 1, 3, 0, destination, 0, 0, 0), 7),
        ("reserved48-priority", (OPCODE, 1, 1, 0, 0, 0, 1, 0), 7),
        ("reserved56-priority", (OPCODE, 1, 1, 0, 0, 0, 0, 1), 7),
        ("missing-source", command(0, destination, 1, 0), 1),
        ("missing-target", command(source, 0, 1, 0), 1),
        ("unresolved-reference", command(s.wire.reference(1), destination, 1, 0), 1),
    ]
    for name, request, status in bad:
        run.call([request], "controls:" + name, status=status)
    run.call([(204, 1, 2, source, 2, 9, 0, 0), good,
              (OPCODE, 2, 1, 0, 0, 0, 0, 0)], "controls:fill-and-write-prefix-rollback", status=7)
    replies = run.call([command(source, destination, 1, (1 << 63) - 1),
                       command(s.wire.reference(1), 0, 2, -(1 << 63), "inplace")],
                      "controls:same-frame-return-references")
    s.need([reply["value"] for reply in replies] == [destination, destination]
           and all(reply["payload"] == b"" for reply in replies), "both results are the same original target handle")
    memory = run.memory("controls:after-composed-writes")
    memory.population([source, destination], [source, destination])
    s.need(memory.tensor(source)["logical_hex"] == memory.tensor(destination)["logical_hex"]
           and memory.tensor(source)["version"] == 0 and memory.tensor(destination)["version"] == 2,
           "both all-keep extremes execute and increment target Version exactly twice")
    run.call([(147, 1, 5, source), (147, 1, 5, destination)], "controls:release")
    run.memory("controls:reclaimed").population([], [])
    mismatches = 0
    for dtype in (1, 2, 4, 5, 6):
        a, b = [reply["value"] for reply in run.call([s.create(row), s.create(s.fixed.source(dtype, [2,3],[3,1],0,6))],
                                                   "controls:dtype:" + str(dtype) + ":create")]
        run.call([command(a,b,1,0)], "controls:dtype:" + str(dtype) + ":refuse", status=5)
        run.call([(147,1,5,a),(147,1,5,b)], "controls:dtype:" + str(dtype) + ":release")
        run.memory("controls:dtype:" + str(dtype) + ":reclaimed").population([],[])
        mismatches += 1
    for shape in ([3,2], [1,2,3], [6], []):
        other = s.fixed.source(0, shape, cases.original().contiguous(shape), 0, 6)
        a,b = [reply["value"] for reply in run.call([s.create(row),s.create(other)], "controls:shape:"+str(shape)+":create")]
        run.call([command(a,b,1,0)], "controls:shape:"+str(shape)+":refuse", status=2)
        run.call([(147,1,5,a),(147,1,5,b)], "controls:shape:"+str(shape)+":release")
        run.memory("controls:shape:"+str(shape)+":reclaimed").population([],[])
    ad = 0
    for dtype in (0,4,5,6):
        for rank in (2,5,64):
            operand=s.fixed.source(dtype,[1]*rank,[1]*rank,0,1)
            replies=run.call([s.create(operand),(202,1,1,s.wire.reference(1)),s.create(operand)],
                             f"controls:ad:{dtype}:{rank}:create")
            leaf,plain=replies[0]["value"],replies[2]["value"]
            for name,request in (("source",command(leaf,plain,1,0)),("target",command(plain,leaf,2,0)),
                                 ("inplace",command(leaf,0,1,0,"inplace"))):
                run.call([request], f"controls:ad:{dtype}:{rank}:"+name,status=7)
                ad += 1
            run.call([(202,1,4,leaf),(147,1,5,plain)],f"controls:ad:{dtype}:{rank}:release")
            run.memory(f"controls:ad:{dtype}:{rank}:reclaimed").population([],[])
    return dict(protocol_refusals=len(bad), dtype_refusals=mismatches, shape_refusals=4,
        explicit_ad_refusals=ad, fill_and_write_prefix_rollbacks=1, same_frame_existing_return_references=2,
        version_overflow_executed=False)


def summed(rows):
    keys = ("cases", "bounded", "diagnostics", "native_success", "native_refused",
            "write_prefix_rollbacks", "stale_refusals", "bounded_mismatches", "diagnostic_mismatches")
    return {key:sum(row["counts"][key] for row in rows) for key in keys}


def producer_paths():
    relative = {
        "tests/rankn_triangle_write_v1/" + name for name in
        ("cases.py","native.py","observer.py","replay.py","negative.py","reference.py","reference_rows.py",
         "observe.py","observed_rows.py","reference_custody.py")}
    relative.update(reader.SOURCE_NAMES if hasattr(reader,"SOURCE_NAMES") else ())
    relative.update("tools/current_runtime/rankn_triangle_write_v1/" + name for name in
                    ("build.py","build-edits.json","compose.py","kernels.hepta","recheck.py"))
    relative.update(("tests/rankn_expand_v1/run.py","tests/rankn_expand_v1/fixed_cases.py",
        "tests/rankn_expand_v1/reference.py","tests/rankn_views/observer.py","tests/rankn_views/owner_cas.py",
        "tests/rankn_tensor/observer.py","tests/differentiable_view_native_review/protocol.py",
        "tests/differentiable_view_native_review/owner_client.py",
        "tests/rankn_triangle_v1/cases.py","tests/rankn_triangle_autograd_v1/native.py",
        "tests/rankn_triangle_autograd_v1/replay.py","tests/rankn_triangle_autograd_v1/observer.py",
        "tests/rankn_triangle_autograd_v1/cases.py","tests/rankn_triangle_autograd_v1/reference.py",
        "tests/rankn_triangle_autograd_v1/reference_rows.py"))
    return [ROOT / name for name in sorted(relative)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime","build-report","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--reference",type=Path)
    mode.add_argument("--capture-only",action="store_true")
    args=parser.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "run unoptimized Python -I -S -B")
    binary=args.runtime.resolve(strict=True)
    build_report=args.build_report.resolve(strict=True)
    build=bind(binary,build_report)
    recipes=cases.cases()
    observed,reference=(None,None) if args.capture_only else reader.read(args.reference.resolve(strict=True),recipes)
    s.need(len(recipes)==6660 and sum(row["bounded_contract"] for row in recipes)==5580,
           "all original cases including every predefined diagnostic")
    args.output.mkdir(parents=True,exist_ok=False)
    sources={}
    for path in producer_paths():
        raw=path.read_bytes()
        relative=path.relative_to(ROOT).as_posix()
        sources[relative]=s.sha(raw)
        target=args.output/"producer"/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(raw)
    active=None
    completed,sessions=[],[]
    def finish():
        nonlocal active
        active.finish()
        sessions.append(dict(directory=active.output.name,frames=active.calls,
            owner_observations=active.owners,rollback_frames=active.rollbacks,
            exit_code=active.session.exit_code,stdout_EOF=True,stderr_EOF=True,
            owner_storage=active.cas.report()))
        active=None
    try:
        with (args.output/"cases.jsonl").open("x") as records:
            for index,row in enumerate(recipes):
                if active is None:
                    directory=args.output/f"batch-{len(sessions):04d}"
                    directory.mkdir()
                    active=Runner(binary,directory,owner_cas=True)
                result=execute(active,row,None if observed is None else observed[index])
                result["session"]=active.output.name
                records.write(cases.canonical(result)+"\n")
                records.flush()
                completed.append(result)
                if len(completed)%BATCH==0 or len(completed)==len(recipes):
                    finish()
                    print(cases.canonical(dict(completed=len(completed),planned=len(recipes))),flush=True)
        directory=args.output/"controls"
        directory.mkdir()
        active=Runner(binary,directory,owner_cas=True)
        control_result=controls(active)
        finish()
        counts=summed(completed)
        s.need({key:counts[key] for key in ("cases","bounded","diagnostics","native_success","native_refused",
               "write_prefix_rollbacks","stale_refusals")}==dict(cases=6660,bounded=5580,diagnostics=1080,
               native_success=5580,native_refused=1080,write_prefix_rollbacks=5580,stale_refusals=6660),
               "every entire initial native population denominator")
        post=bind(binary,build_report)
        s.need(post==build,"complete source and both cold builds unchanged after execution")
        s.need(all(s.sha((ROOT/path).read_bytes())==digest for path,digest in sources.items()),
               "every full producer unchanged during execution")
        if observed is not None:
            s.need(reader.read(args.reference,recipes)[1]==reference,"all actual reference bytes unchanged after execution")
        status="PASS_NATIVE_TRIANGLE_WRITE_CAPTURE_ONLY" if args.capture_only else (
            "FAIL_NATIVE_TRIANGLE_WRITE_BOUNDED_DIFFERENTIAL" if counts["bounded_mismatches"] else
            "PASS_NATIVE_TRIANGLE_WRITE_BOUNDED_WITH_COMPLETE_DIAGNOSTICS")
        report=dict(schema="heptatorch.rankn-triangle-write.native.v1",status=status,
            cases=len(completed),planned_cases=6660,population_sha256=cases.digest(recipes),coverage=cases.coverage(recipes),
            counts=counts,controls=control_result,build=build,post_execution_build=post,
            sources=sources,reference=reference,sessions=sessions,
            frames=sum(row["frames"] for row in sessions),
            owner_observations=sum(row["owner_observations"] for row in sessions),
            rollback_frames=sum(row["rollback_frames"] for row in sessions),
            native_executed=True,actual_torch_comparison=observed is not None,
            bounded_numerical_parity_closed=observed is not None and counts["bounded_mismatches"]==0,
            complete_write_population_parity_closed=observed is not None and counts["bounded_mismatches"]==counts["diagnostic_mismatches"]==0,
            diagnostic_population_preserved=True,python_exception_type_message_parity_qualified=False,
            native_external_host_buffer_aliasing_qualified=False,version_overflow_executed=False,
            native_oom_recovery_executed=False,full_original_regression_executed=False,
            full_pytorch_rewrite_complete=False)
        (args.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
        print(cases.canonical({key:report[key] for key in
              ("status","cases","counts","frames","owner_observations","rollback_frames")}))
        if counts["bounded_mismatches"]:
            raise SystemExit(1)
    except BaseException:
        if active is not None:
            active.session.close_input()
            active.frames.close()
            active.witnesses.close()
        (args.output/"failure.json").write_text(json.dumps(dict(completed=len(completed),
            traceback=traceback.format_exc()),indent=2)+"\n")
        raise


if __name__=="__main__":
    main()
