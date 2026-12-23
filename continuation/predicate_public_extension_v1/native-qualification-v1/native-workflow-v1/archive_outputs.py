#!/usr/bin/env python3
"""Archive all five finite predicate outputs once, with one common build and unchanged full PAX readback."""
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

FIXED=json.loads(r'''{"helper":{"path":"tools/archive_evidence.py","blob_sha":"4419019b27ec187040e0252e89b864539e2b5a37","bytes":10190,"sha256":"5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796"},"baseline_configuration":{"path":"tools/public_tensor_training4005_view44_workflow_v1/downstream-inputs.json","blob_sha":"38c08c969d5602ecac93599d67fb0e5114b92a33","bytes":212034,"sha256":"f16d4a03d0d7b5ded83935b2f6303073e2c10fcf80beae262c4c80f93f0da696"},"finite_gate":{"path":"continuation/predicate_public_extension_v1/native-qualification-v1/native-workflow-v1/verify_native.py","blob_sha":"544e8e22cbe1a8200822b4ae0bc0fe254de41633","bytes":42183,"sha256":"3abf71e560351ee153aeb82f98846b7c369edc0428a828c99bbcaa9e2c73743d"},"common_build_fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/fixture-input.json","blob_sha":"3acfe5f004f2d4892a2b99f61b906941a63a6d90","bytes":145292,"sha256":"ca9ceac827aa95138d33cc772bad6e7e91d3aba4192ce3384798dca13ac83f36"},"numeric_fixtures":{"isnan":{"path":"continuation/predicate_public_extension_v1/native-qualification-v1/isnan/fixture-input.json","blob_sha":"7d70a7f483e7eab3d80c812401f3e53889ee72c2","bytes":274525,"sha256":"3757227f3b19486be9ac011251d397345a5ae90bb77e86eb5f6fd11e0d468b94"},"isinf":{"path":"continuation/predicate_public_extension_v1/native-qualification-v1/isinf/fixture-input.json","blob_sha":"0f52761bf1f3f1499db635401226fa382383cb7d","bytes":274525,"sha256":"53b18313c7cea3f381a7d85cada447835856066a3fae17d6002ebf4508cf8fb0"},"isposinf":{"path":"continuation/predicate_public_extension_v1/native-qualification-v1/isposinf/fixture-input.json","blob_sha":"23a9db168e70639d3296ba3280e0779cf0ad8bc0","bytes":274534,"sha256":"622497c56e25fcae346923b38415a5df6434c51fd74c08204ebaab557d0bbfed"},"isneginf":{"path":"continuation/predicate_public_extension_v1/native-qualification-v1/isneginf/fixture-input.json","blob_sha":"6e29949defe129c0561e7798a0c5de63102f4b81","bytes":274534,"sha256":"be6cabe1e1eec14c1e7083810ae998794cdf03ee26656ffd1f0c815ccf12efc6"},"signbit":{"path":"continuation/predicate_public_extension_v1/native-qualification-v1/signbit/fixture-input.json","blob_sha":"8fa01ad36f93ed520b5e6e94c80ad5df6ed94deb","bytes":274531,"sha256":"92b6baa5524eb156aeb9e9535945f67abcd9a949d424c4cc4366b63e53e4148a"}},"five_operation_join":{"path":"continuation/predicate_public_extension_v1/native-qualification-v1/native-workflow-v1/join_five.py","blob_sha":"6a97789944928bff812ee4638721f472a572a324","bytes":20008,"sha256":"6ec70cbcc78a37a97fe3667dffb9ef592d10b3b8d68a2d616cff6ef291c216f6"}}''')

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
    parser.add_argument("--inventory", required=True)
    parser.add_argument("--inventory-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--status", type=Path, required=True)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "actual isolated CPython3.12")
    workspace = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
    runner = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    public = args.repository.absolute()
    active = workspace / ".native-active"
    scope = Path(os.environ["UNION_SCOPE"]).absolute()
    target, status = args.output.absolute(), args.status.absolute()
    need(public == workspace / ".frontend" and Path.cwd().resolve(strict=True) == public,
         "the same complete current frontend checkout")
    scope.relative_to(runner)
    target.relative_to(runner)
    status.relative_to(runner)
    need(scope.resolve(strict=True) == scope and not target.exists()
         and status.resolve(strict=True) == status and status.is_dir()
         and target not in scope.parents and scope not in target.parents
         and status not in scope.parents and scope not in status.parents,
         "archive and live archive receipts are outside every collected original output")
    report = dict(schema="heptatorch.public-predicate-extension.complete-archive.v1",
        status="ENTERED", actual_CPython=True, qualification="transport-only",
        actual_native=False, actual_Torch=False, numeric_result_reclassified=False,
        full_PyTorch_qualification=False, same_common_build_archived_once=True,
        original_numerical_evidence_removed=False, complete_original_PAX_algorithm_retained=True)
    primary = None
    try:
        inventory_path = public / args.inventory
        before = inventory_path.stat()
        inventory_raw = inventory_path.read_bytes()
        need(len(inventory_raw) == before.st_size
             and hashlib.sha256(inventory_raw).hexdigest() == args.inventory_sha256
             and inventory_path.read_bytes() == inventory_raw,
             "whole fixed unified checkout declaration")
        inventory = json.loads(inventory_raw)
        need(inventory["schema"] == "heptatorch.public4019-unified-native.checkout-input.v1",
             "this fixed unified complete source inventory")
        helper_raw = read_fixed(workspace, FIXED["helper"])
        helper = types.ModuleType("original_complete_evidence_archive")
        helper.__file__ = str(workspace / FIXED["helper"]["path"])
        exec(compile(helper_raw,helper.__file__,"exec",dont_inherit=True,optimize=0),helper.__dict__)
        config = json.loads(read_fixed(active, FIXED["baseline_configuration"]))
        need(config["source_files_count"] == len(config["source_files"]) == 447,
             "every original fixed baseline SOURCE input remains in the archive")
        roots = {"runner-temp":runner, "workspace":workspace}
        requested = []
        def add(label, path):
            part = Path(path).absolute().relative_to(roots[label])
            need(part.parts and ".." not in part.parts, "fixed physical archive root")
            requested.append(label+"/"+part.as_posix())
        for name in ("MSE4005_SCOPE","MSE4005_AUX_SCOPE"):
            add("workspace",Path(os.environ[name]))
        add("runner-temp",scope)
        add("runner-temp",Path(os.environ["MSE4005_PUBLIC_SCOPE"]))
        for relative in ("hia-dtype-properties-runtime","hia-public-dtype-frontend","hia-public-dtype-sysv-archive"):
            add("runner-temp",runner / relative)
        for relative in (
                "heptatorch","heptatorch_optimizer.py",
                ".native-active/build/pytorch-reference-wheel.whl",
                ".native-active/build/pytorch-reference-installed",
                ".native-active/build/pytorch-install.json",
                ".native-active/build/pytorch-reference-support-install.json",
                ".native-active/tools/public_tensor_training3997_workflow_v1",
                ".native-active/tools/public_tensor_training4005_view44_workflow_v1",
                ".native-active/tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1",
                ".native-active/tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1",
                ".native-active/.github/workflows/hia-unified3997-f64-mse-reductions-loan-native.yml"):
            add("workspace",workspace / relative)
        for relative in ("continuation/upstream_source_transport_v1/transport-v1/transport.py",
                         "continuation/upstream_source_transport_v1/transport-v1/transport-inputs.json"):
            add("workspace",public / relative)
        for pin in config["source_files"] + inventory["files"]:
            relative = PurePosixPath(pin["path"])
            need(not relative.is_absolute() and str(relative) == pin["path"]
                 and all(part not in ("",".","..") for part in relative.parts),
                 "complete source-owned relative archive path")
            add("workspace",public / relative)
        add("workspace",inventory_path)
        add("workspace",public / inventory["workflow_path"])
        add("workspace",public / "continuation/public_tensor_isfinite_v1")
        add("workspace",public / "continuation/predicate_public_extension_v1")
        unique = sorted(set(requested), key=lambda name:(len(PurePosixPath(name).parts),name))
        selected, covered = [], []
        for name in unique:
            ancestor = next((old for old in selected if PurePosixPath(old) in PurePosixPath(name).parents),None)
            if ancestor is None:
                selected.append(name)
            else:
                covered.append(dict(requested=name, retained_whole_under=ancestor))
        need(all(sum(name == keep or PurePosixPath(keep) in PurePosixPath(name).parents
                     for keep in selected) == 1 for name in unique),
             "each complete requested evidence path belongs to exactly one archive selection")
        present, missing = [], []
        for name in selected:
            label, relative = name.split("/",1)
            (present if os.path.lexists(roots[label] / relative) else missing).append(name)
        common_build = scope / "native"
        common_archive = "runner-temp/"+scope.relative_to(runner).as_posix()
        need(common_archive in present and sum(
             keep == common_archive or PurePosixPath(keep) in PurePosixPath(common_archive).parents
             for keep in present) == 1, "one complete shared source/build/suites archive scope")
        gate_raw = read_fixed(public, FIXED["finite_gate"])
        compile(gate_raw,str(public/FIXED["finite_gate"]["path"]),"exec",dont_inherit=True,optimize=0)
        join_raw = read_fixed(public, FIXED["five_operation_join"])
        compile(join_raw,str(public/FIXED["five_operation_join"]["path"]),"exec",dont_inherit=True,optimize=0)
        bindings = []
        operations = ("isnan", "isinf", "isposinf", "isneginf", "signbit")
        need(list(FIXED["numeric_fixtures"]) == list(operations),
             "all five complete independently bound finite inputs")
        source_fixture = None
        for operation in operations:
            numeric = json.loads(read_fixed(public, FIXED["numeric_fixtures"][operation]))
            need(numeric["schema"] == "heptatorch.public-predicate-extension.finite-native-input.v1"
                 and numeric["operation"] == operation
                 and numeric["common_build_fixture"] == FIXED["common_build_fixture"],
                 "exact separately versioned predicate input and current c7 build fixture")
            if source_fixture is None:
                source_fixture = numeric["public_source_fixture"]
            need(numeric["public_source_fixture"] == source_fixture,
                 "all five complete inputs name the same canonical public admission")
            manifest_path = scope / operation / "qualification/candidate-copy-manifest.json"
            if manifest_path.exists():
                copied_raw = manifest_path.read_bytes()
                copied = json.loads(copied_raw)
                profile = copied["candidate_profile"]
                need(copied["public_source_fixture"] == numeric["public_source_fixture"]
                     and profile["fixture"] == numeric["public_source_fixture"]
                     and profile["build"] == str(common_build),
                     "every present predicate package references the one exact same-job complete common build")
                bindings.append(dict(key="public-"+operation+"79-two-forms",
                    manifest=dict(path=str(manifest_path),**identity(copied_raw)),
                    common_build=profile["build"],complete_build_report=profile["complete_build_report"]))
        plan = physical_inventory(roots,present)
        disk = shutil.disk_usage(runner)
        custody = dict(schema="heptatorch.public-predicate-extension.archive-source-custody.v1",
            requested_complete_paths=requested, unique_requested_complete_paths=unique,
            selected_disjoint_complete_paths=selected, covered_only_by_complete_ancestor=covered,
            present_complete_paths=present, absent_paths_preserved=missing,
            original_baseline_source_count=447, current_fixed_source_count=len(inventory["files"]),
            complete_unified_collector_scope=str(scope), common_build_directory=str(common_build),
            complete_present_package_build_bindings=bindings,
            single_common_build_archive_root=common_archive,
            all_fifteen_finite_child_raw_scopes_retained_whole=True,
            finite_operation_count=5, each_operation_recipes79_call_forms2=True,
            output_volume_inventory=plan, available_disk_bytes_before_archive=disk.free,
            exact_original_PAX_helper=FIXED["helper"], qualification="transport-only",
            complete_numeric_files_not_replaced_by_digests=True,
            distinct_original_pathnames_and_metadata_preserved=True)
        save(status / "archive-plan.json",custody)
        fallback = [str(roots[name.split("/",1)[0]] / name.split("/",1)[1]) for name in present]
        (status / "complete-fallback-paths.txt").write_text("\n".join(fallback)+"\n",encoding="utf-8")
        need(disk.free >= plan["conservative_pax_storage_estimate"],
             "complete original raw evidence retained; insufficient free space for an additional complete PAX bundle")
        manifest = helper.pack(target,roots,present)
        need(manifest["missing_inputs"] == [], "every declared present complete evidence root archived")
        readback = readback_complete_archive(helper,target,roots,manifest)
        report.update(status="PASS_COMPLETE_SINGLE_COMMON_BUILD_MODE_PRESERVING_ARCHIVE_READBACK",
                      complete_readback=readback, complete_archive=manifest["archive"],
                      complete_archive_plan=dict(path=str(status/"archive-plan.json"),
                                                 **identity((status/"archive-plan.json").read_bytes())),
                      complete_requested_root_count=len(unique), selected_disjoint_root_count=len(selected),
                      same_common_build_package_reference_count=len(bindings))
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_COMPLETE_UNIFIED_ARCHIVE_TRANSPORT"
        report["complete_error"] = dict(type=type(error).__qualname__,message=str(error),
                                        traceback="".join(traceback.format_exception(error)))
    finally:
        save(status / "archive-report.json",report)
    if primary is not None:
        raise primary


if __name__ == "__main__":
    main()
