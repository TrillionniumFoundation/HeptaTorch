#!/usr/bin/env python3
"""Archive all original output paths once, with one shared build and unchanged full PAX readback."""
import argparse
import hashlib
import json
import os
import shutil
import stat
import sys
import tarfile
import traceback
import types
from decimal import Decimal
from pathlib import Path, PurePosixPath

PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/"
SELF_PATH = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/native-workflow-v1/archive_outputs.py"
INPUT_PATH = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/native-workflow-v1/archive-input.json"
ORIGINAL_ARCHIVE = json.loads(r'''{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/archive_outputs.py","blob_sha":"288a4b26cd65f8c0951370bd64893f2885b24876","bytes":15545,"sha256":"a7ca8b7928b3c0741f48d9582e1e2fed3a644100aebcddea00eb51be78f2dd6f"}''')
COMMON_FIXTURE = json.loads(r'''{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/fixture-input.json","blob_sha":"9bf5e25b20b6033c9e4ab3028e2883a279ee08d2","bytes":341745,"sha256":"0c9912eac936c40ad7e2d21fdea75688be1f2e82000437859fa5153e542e3376"}''')
HELPER = json.loads(r'''{"path":"tools/archive_evidence.py","blob_sha":"4419019b27ec187040e0252e89b864539e2b5a37","bytes":10190,"sha256":"5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796"}''')

def readback_complete_archive(helper, target, roots, manifest):
    sequence = manifest["members"]
    seen, payload_bytes = {}, 0
    with tarfile.open(target / "native-evidence.tar","r:") as archive:
        for index, member in enumerate(archive):
            assert index < len(sequence)
            row = sequence[index]
            assert row["path"] == member.name
            assert row["mode"] == format(member.mode,"04o")
            assert row["uid"] == member.uid and row["gid"] == member.gid
            assert row["mtime_ns"] == int(Decimal(member.pax_headers["mtime"])*Decimal(1000000000))
            if member.isreg():
                assert row["kind"] == "file" and member.size == row["size"]
                state, size = hashlib.sha256(), 0
                with archive.extractfile(member) as stream:
                    for block in iter(lambda: stream.read(1<<20),b""):
                        state.update(block)
                        size += len(block)
                assert size == row["size"] and state.hexdigest() == row["sha256"]
                root_label, relative = member.name.split("/",1)
                original = roots[root_label] / relative
                assert stat.S_IMODE(original.lstat().st_mode) == member.mode
                assert helper.sha256_file(original) == state.hexdigest()
                payload_bytes += size
            elif member.isdir():
                assert row["kind"] == "directory" and member.size == 0
            elif member.issym():
                assert row["kind"] == "symlink" and row["target"] == member.linkname
                assert row["target_sha256"] == hashlib.sha256(os.fsencode(member.linkname)).hexdigest()
            elif member.islnk():
                assert row["kind"] == "file" and row["hardlink_to"] == member.linkname
                assert member.linkname in seen
                assert all(row[key] == seen[member.linkname][key] for key in ("size","sha256"))
            else:
                raise AssertionError("unsupported archived member")
            seen[member.name] = row
    assert len(seen) == len(sequence)
    assert helper.sha256_file(target / "native-evidence.tar") == manifest["archive"]["sha256"]
    print(json.dumps(dict(status="PASS_COMPLETE_MODE_PRESERVING_ARCHIVE_READBACK",
        qualification="transport-only", members=len(seen), full_payload_bytes=payload_bytes,
        archive_sha256=manifest["archive"]["sha256"]),sort_keys=True))
    return dict(members=len(seen), full_payload_bytes=payload_bytes,
                archive_sha256=manifest["archive"]["sha256"])


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())


def need(value, message):
    if not value:
        raise ValueError("complete unified archive: "+message)


def read_fixed(root, pin):
    path = root / pin["path"]
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "canonical fixed archive input")
    before = path.stat()
    raw = path.read_bytes()
    fields = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
    need(len(raw) == before.st_size
         and all(getattr(before,k) == getattr(path.stat(),k) for k in fields)
         and identity(raw) == {k:pin[k] for k in ("blob_sha","bytes","sha256")},
         "whole fixed archive source identity")
    return raw


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "whole archive transport receipt")
    need(path.read_bytes() == raw, "complete transport receipt readback")
    return dict(path=str(path), **identity(raw))


def physical_inventory(roots, includes):
    counts = []
    payload_inodes = set()
    complete_paths = set()
    payload, headers = 0, 0
    for included in includes:
        label, relative = included.split("/",1)
        total = dict(path=included, files=0, directories=0, symlinks=0,
                     complete_regular_bytes=0, distinct_inode_payload_bytes=0)
        pending = [(roots[label] / relative, included)]
        while pending:
            path, name = pending.pop()
            need(name not in complete_paths, "every physical evidence pathname occurs once")
            complete_paths.add(name)
            item = path.lstat()
            headers += 1
            if stat.S_ISDIR(item.st_mode):
                total["directories"] += 1
                with os.scandir(path) as members:
                    children = sorted((entry.name for entry in members), key=os.fsencode)
                pending.extend((path / child, name+"/"+child) for child in reversed(children))
            elif stat.S_ISLNK(item.st_mode):
                total["symlinks"] += 1
            elif stat.S_ISREG(item.st_mode):
                total["files"] += 1
                total["complete_regular_bytes"] += item.st_size
                inode = (item.st_dev,item.st_ino)
                if inode not in payload_inodes:
                    payload_inodes.add(inode)
                    payload += item.st_size
                    total["distinct_inode_payload_bytes"] += item.st_size
            else:
                raise ValueError("unsupported original archive evidence kind: "+str(path))
        counts.append(total)
    return dict(complete_selected_paths=counts, complete_members=headers,
                distinct_inode_payload_bytes=payload,
                conservative_pax_storage_estimate=payload+headers*4096+(1<<20),
                byte_identical_distinct_original_files_deduplicated=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--fixture-sha256", required=True)
    parser.add_argument("--archive-input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--status", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual isolated CPython3.12 complete transport")
    workspace = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
    runner = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    public = args.repository.absolute()
    need(public == workspace / ".frontend" and Path.cwd().resolve(strict=True) == public,
         "exact immutable same-commit public checkout")
    target, status = args.output.absolute(), args.status.absolute()
    need(target.parent.resolve(strict=True) == target.parent and target.parent == runner
         and not target.exists() and not target.is_symlink()
         and status.parent.resolve(strict=True) == status.parent and status.parent == runner
         and status.is_dir() and not status.is_symlink() and target != status,
         "fresh separate original PAX output and complete archive receipts")
    report = dict(schema="heptatorch.tracked-common.build-complete-archive.v1",
        status="ENTERED", qualification="transport-only", actual_CPython=True,
        actual_native=False, actual_Torch=False, full_PyTorch_qualification=False,
        build_failure_reclassified=False, original_complete_PAX_helper_preserved=True,
        original_complete_PAX_readback_preserved=True,complete_original_raw_evidence_removed=False)
    primary = None
    try:
        input_path = public / INPUT_PATH
        input_raw = input_path.read_bytes()
        need(hashlib.sha256(input_raw).hexdigest() == args.archive_input_sha256
             and input_path.read_bytes() == input_raw, "whole exact final archive input")
        archive_input = json.loads(input_raw)
        need(archive_input["schema"] == "heptatorch.public-logical.complete-integrated-archive-input.v1"
             and archive_input["original_archive"] == ORIGINAL_ARCHIVE
             and archive_input["common_fixture"] == COMMON_FIXTURE
             and archive_input["program"]["path"] == SELF_PATH
             and archive_input["workflow_path"] == ".github/workflows/hia-public-logical-tracked-canonical-native.yml"
             and archive_input["qualification"] == "transport-only"
             and read_fixed(public, archive_input["program"]) == Path(__file__).read_bytes(),
             "exact independent final aggregator and unchanged common program identities")
        original_archive_raw = read_fixed(public, ORIGINAL_ARCHIVE)
        fixture_path = public / COMMON_FIXTURE["path"]
        fixture_raw = read_fixed(public, COMMON_FIXTURE)
        need(hashlib.sha256(fixture_raw).hexdigest() == args.fixture_sha256
             and fixture_path.read_bytes() == fixture_raw, "whole exact current fixture")
        fixture = json.loads(fixture_raw)
        need(fixture["programs"]["archive"]["path"] == PREFIX + "archive_outputs.py"
             and fixture["programs"]["archive"] == ORIGINAL_ARCHIVE
             and read_fixed(public, fixture["programs"]["archive"]) == original_archive_raw
             and fixture["programs"]["original_archive_helper"] == HELPER,
             "entire current archive and unchanged original PAX source")
        helper_raw = read_fixed(public, HELPER)
        helper = types.ModuleType("original_complete_evidence_archive")
        helper.__file__ = str(public / HELPER["path"])
        exec(compile(helper_raw, helper.__file__, "exec", dont_inherit=True, optimize=0), helper.__dict__)
        roots = {"runner-temp": runner, "workspace": workspace}
        requested = []
        def add(label, path):
            path = Path(path).absolute()
            part = path.relative_to(roots[label])
            need(part.parts and all(x not in ("", ".", "..") for x in part.parts), "exact complete archive path")
            requested.append(label + "/" + part.as_posix())
        for name in ("MSE4005_SCOPE", "MSE4005_AUX_SCOPE"):
            add("workspace", Path(os.environ[name]))
        for name in ("UNION_SCOPE", "HIA_COMMON_SOURCE_DIR", "HIA_CANONICAL_NATIVE_SOURCE_DIR"):
            add("runner-temp", Path(os.environ[name]))
        run_attempt = os.environ["GITHUB_RUN_ID"] + "-" + os.environ["GITHUB_RUN_ATTEMPT"]
        public_scope = runner / "hia-training4005-scalar-public" / run_attempt
        need(os.environ.get("MSE4005_PUBLIC_SCOPE", str(public_scope)) == str(public_scope),
             "exact original optional public scope or its explicit whole absent path")
        add("runner-temp", public_scope)
        add("runner-temp", runner / ("heptatorch-logical-current-finite-" + run_attempt))
        f64_scope = runner / ("hia-public4019-f64-metadata-owner-native-" + run_attempt)
        need(os.environ.get("F64_SOURCE_SCOPE", str(f64_scope)) == str(f64_scope),
             "exact original F64 SOURCE and retained transport scope")
        add("runner-temp", f64_scope)
        for name in (".frontend", ".native-active"):
            add("workspace", workspace / name)
        for name in ("build/pytorch-reference-wheel.whl", "build/pytorch-reference-installed",
                     "build/pytorch-install.json", "build/pytorch-reference-support-install.json"):
            add("workspace", workspace / name)
        add("workspace", input_path)
        add("workspace", public / SELF_PATH)
        for name in ("hia-dtype-properties-runtime", "hia-public-dtype-frontend",
                     "hia-public-dtype-sysv-archive", "hia-public-dtype-object"):
            add("runner-temp", runner / name)
        for name in (".canonical-source", "heptatorch", "heptatorch_optimizer.py"):
            add("workspace", workspace / name)
        for name in ("build/pytorch-reference-wheel.whl", "build/pytorch-reference-installed",
                     "build/pytorch-install.json", "build/pytorch-reference-support-install.json",
                     "tools/public_tensor_training3997_workflow_v1",
                     "tools/public_tensor_training4005_view44_workflow_v1",
                     "tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1",
                     "tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1",
                     ".github/workflows/hia-unified3997-f64-mse-reductions-loan-native.yml"):
            add("workspace", workspace / ".native-active" / name)
        for pin in fixture["files"]:
            read_fixed(public, pin)
            add("workspace", public / pin["path"])
        add("workspace", fixture_path)
        add("workspace", workspace / ".native-active" / fixture["base_native"]["path"])
        add("workspace", public / ".github/workflows/hia-public-logical-tracked-canonical-native.yml")
        unique = sorted(set(requested), key=lambda name:(len(PurePosixPath(name).parts), name))
        selected, covered = [], []
        for name in unique:
            ancestor = next((old for old in selected if PurePosixPath(old) in PurePosixPath(name).parents), None)
            if ancestor is None:
                selected.append(name)
            else:
                covered.append(dict(requested=name, retained_whole_under=ancestor))
        need(all(sum(name == keep or PurePosixPath(keep) in PurePosixPath(name).parents
                     for keep in selected) == 1 for name in unique),
             "every complete requested output is preserved exactly once")
        present, missing = [], []
        for name in selected:
            label, relative = name.split("/", 1)
            (present if os.path.lexists(roots[label] / relative) else missing).append(name)
        need(present, "nonempty complete failure or success evidence")
        plan = physical_inventory(roots, present)
        disk = shutil.disk_usage(runner)
        custody = dict(schema="heptatorch.tracked-common.build-archive-plan.v1",
            requested_complete_paths=requested, unique_requested_complete_paths=unique,
            selected_disjoint_complete_paths=selected, covered_only_by_complete_ancestor=covered,
            present_complete_paths=present, absent_paths_preserved=missing,
            complete_current_fixture=dict(path=str(fixture_path), **identity(fixture_raw)),
            complete_integrated_archive_input=dict(path=str(input_path), **identity(input_raw)),
            complete_original_archive_source=dict(pin=ORIGINAL_ARCHIVE, identity=identity(original_archive_raw)),
            complete_original_F64_SOURCE_scope=str(f64_scope),
            exact_original_PAX_helper=HELPER, original_PAX_parent_source=fixture["programs"]["original_archive_parent"],
            all_original_SOURCE_and_current_build_paths_retained_whole=True,
            all_original_baseline_and_toolchain_paths_retained_whole=True,
            output_volume_inventory=plan, available_disk_bytes_before_archive=disk.free,
            qualification="transport-only", complete_numeric_files_not_replaced_by_digests=True,
            distinct_original_pathnames_and_metadata_preserved=True)
        save(status / "archive-plan.json", custody)
        fallback = [str(roots[name.split("/",1)[0]] / name.split("/",1)[1]) for name in present]
        (status / "complete-fallback-paths.txt").write_text("\n".join(fallback)+"\n", encoding="utf-8")
        need(disk.free >= plan["conservative_pax_storage_estimate"],
             "all raw files preserved if a complete additional PAX bundle lacks disk space")
        manifest = helper.pack(target, roots, present)
        need(manifest["missing_inputs"] == [], "every present declared original root archived completely")
        readback = readback_complete_archive(helper, target, roots, manifest)
        need(read_fixed(public, archive_input["program"]) == Path(__file__).read_bytes()
             and read_fixed(public, ORIGINAL_ARCHIVE) == original_archive_raw
             and read_fixed(public, COMMON_FIXTURE) == fixture_raw
             and input_path.read_bytes() == input_raw, "all complete archive programs and inputs unchanged")
        report.update(status="PASS_COMMON_BUILD_COMPLETE_ORIGINAL_PAX_READBACK_TRANSPORT_ONLY",
            complete_readback=readback, complete_archive=manifest["archive"],
            complete_archive_plan=dict(path=str(status/"archive-plan.json"),
                                       **identity((status/"archive-plan.json").read_bytes())),
            absent_paths_preserved=missing, complete_requested_root_count=len(unique),
            selected_disjoint_root_count=len(selected))
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_COMMON_BUILD_COMPLETE_ARCHIVE_TRANSPORT"
        report["complete_error"] = dict(type=type(error).__qualname__, message=str(error),
                                        traceback="".join(traceback.format_exception(error)))
    finally:
        try:
            save(status / "archive-report.json", report)
        except BaseException as secondary:
            if primary is not None:
                primary.add_note("whole archive terminal persistence also failed: "+repr(secondary))
                raise primary from secondary
            raise
    if primary is not None:
        raise primary


if __name__ == "__main__":
    main()
