#!/usr/bin/env python3
"""Prepare a physical private oracle and unchanged checkout; execute no Torch or native program."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import traceback
import types

BLOCK = 1024 * 1024
CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
COMMON = "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
WHEEL = "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
BASE_ENV = {"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
TOP_PINS = {
 "tools/current_runtime/canonical1009_activations/project.py": "ae047a3ad9414f49aa48db937dfcbe70f03a5f9de5fa054e0bd0f7c57501a419",
 "tools/current_runtime/canonical1009_activations/source-contract.json": "a93348e2254e511154cb3a4e15908878ad21a5874aa6d0b2fa59b84cbfb4b8b6",
 "tools/current_runtime/canonical1009_activations/source_inverse.py": "344ba167a325e95f3ff162b3df3486c1b93efd07a5a46421495b78adc5862cf1",
 "tools/current_runtime/successor_admission/prepare_portable_census_v3.py": "fe6d49f3ec5c8aef0282e3d44aaaf385ba2baf33d42e3a0dd37434678b953a29",
 "tools/current_runtime/successor_admission/run_original35_scoped.py": "8abe2f2e7bc1fc03dee634128d2a8a3bad754758ce9270521f1ddb7303a398d1",
 "tools/current_runtime/successor_admission/run_f64.py": "36ac8b582f9f361060e2506c15fa643538b37de70d2722625a9b7da8612dc4c5",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("private strict oracle preparation: " + message)


def ident(st):
    return dict(device=st.st_dev, inode=st.st_ino, mode=st.st_mode, links=st.st_nlink,
                bytes=st.st_size, mtime_ns=st.st_mtime_ns, ctime_ns=st.st_ctime_ns)


def physical(path):
    path = Path(path).absolute()
    need(path == path.resolve(strict=True), "physical normalized path: " + str(path))
    return path


def census(root, omitted=()):
    rows = {}
    stack = [(root, Path("."))]
    while stack:
        directory, relative = stack.pop()
        for entry in sorted(os.scandir(directory), key=lambda e:e.name, reverse=True):
            child = relative / entry.name
            if child.parts[0] in omitted:
                continue
            path = Path(entry.path)
            st = path.lstat()
            row = dict(physical=ident(st), mode=stat.S_IMODE(st.st_mode))
            if stat.S_ISREG(st.st_mode):
                row["kind"] = "file"
            elif stat.S_ISDIR(st.st_mode):
                row["kind"] = "directory"
                stack.append((path, child))
            elif stat.S_ISLNK(st.st_mode):
                row.update(kind="symlink", target=os.readlink(path))
                target = path.resolve(strict=True)
                need(target == root or root in target.parents,
                     "source link remains within this explicitly copied tree: " + str(path))
                row["resolved_relative"] = target.relative_to(root).as_posix()
            else:
                raise ValueError("unsupported source entity: " + str(path))
            rows[child.as_posix()] = row
    return dict(sorted(rows.items()))


def hash_file(path, expected=None):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "regular physical file")
    if expected is not None:
        need(ident(before) == expected, "source identity before complete read: " + str(path))
    digest = hashlib.sha256()
    length = 0
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    with os.fdopen(fd, "rb") as stream:
        need(ident(os.fstat(stream.fileno())) == ident(before), "opened same physical source")
        while True:
            raw = stream.read(BLOCK)
            if not raw:
                break
            digest.update(raw)
            length += len(raw)
        need(ident(os.fstat(stream.fileno())) == ident(before), "opened source remained stable")
    need(ident(path.lstat()) == ident(before) and length == before.st_size, "full stable source read")
    return digest.hexdigest()


def copy_file(source, target, expected):
    need(ident(source.lstat()) == expected and not target.exists(), "new copy destination and original entity")
    target.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    length = 0
    fd = os.open(source, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    with os.fdopen(fd, "rb") as original, target.open("xb") as copied:
        need(ident(os.fstat(original.fileno())) == expected, "copy reads the admitted original inode")
        while True:
            raw = original.read(BLOCK)
            if not raw:
                break
            copied.write(raw)
            digest.update(raw)
            length += len(raw)
        copied.flush()
        os.fsync(copied.fileno())
        need(ident(os.fstat(original.fileno())) == expected, "source unchanged through copy")
    target.chmod(stat.S_IMODE(expected["mode"]))
    need(ident(source.lstat()) == expected and length == expected["bytes"], "complete unchanged source during copy")
    now = target.lstat()
    need(now.st_nlink == 1 and (now.st_dev, now.st_ino) != (expected["device"], expected["inode"]),
         "new single-link physical inode")
    need(stat.S_IMODE(now.st_mode) == stat.S_IMODE(expected["mode"]) and now.st_size == length,
         "exact copied mode and length")
    need(hash_file(target) == digest.hexdigest() == hash_file(source, expected),
         "complete copied bytes and independent source tail read")
    return dict(bytes=length, sha256=digest.hexdigest(), source_physical=expected,
                destination_physical=ident(now), source=str(source), destination=str(target))


def dump(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    return raw


def copy_tree(source, destination, label, evidence, omitted=()):
    source = physical(source)
    before = census(source, omitted)
    need(not destination.exists() or not any(destination.iterdir()), "new empty target tree")
    destination.mkdir(parents=True, exist_ok=True)
    rows = {}
    for relative, row in before.items():
        target = destination / relative
        original = source / relative
        if row["kind"] == "directory":
            target.mkdir(parents=True, exist_ok=False)
            rows[relative] = dict(row, source=str(original), destination=str(target))
        elif row["kind"] == "file":
            rows[relative] = dict(kind="file", **copy_file(original, target, row["physical"]))
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            mapped = destination / row["resolved_relative"]
            spelling = os.path.relpath(mapped, target.parent)
            os.symlink(spelling, target)
            rows[relative] = dict(row, destination_target=spelling,
                                  source=str(original), destination=str(target))
    for relative, row in reversed(list(before.items())):
        if row["kind"] == "directory":
            (destination / relative).chmod(row["mode"])
    destination.chmod(stat.S_IMODE(source.stat().st_mode))
    need(census(source, omitted) == before, "complete original tree inventory unchanged during copy: " + label)
    for relative, row in rows.items():
        target = destination / relative
        if row["kind"] == "file":
            need(hash_file(source / relative, row["source_physical"]) == row["sha256"] == hash_file(target),
                 "whole tree original and destination tail bytes: " + relative)
        elif row["kind"] == "symlink":
            need(target.resolve(strict=True) == destination / row["resolved_relative"],
                 "link resolves only within the private copied tree")
    need(census(source, omitted) == before, "complete final source tree inventory: " + label)
    report = dict(schema="heptatorch.private-oracle.physical-tree-copy.v1", source=str(source),
        destination=str(destination), omitted_root_entries=list(omitted), entries=rows,
        original_inventory_before=before, original_inventory_after=before,
        source_inventory_unchanged=True, whole_source_and_copy_bytes_read=True,
        original_modes_preserved=True, regular_files_copied_to_new_single_link_inodes=True,
        symlinks_rebased_only_inside_private_tree=True,
        copied_files=sum(r["kind"] == "file" for r in rows.values()),
        copied_bytes=sum(r["bytes"] for r in rows.values() if r["kind"] == "file"))
    raw = dump(evidence / (label + ".json"), report)
    compressed = gzip.compress(raw, compresslevel=9, mtime=0)
    need(gzip.decompress(compressed) == raw, "complete copy inventory lossless gzip")
    (evidence / (label + ".json.gz")).write_bytes(compressed)
    print(json.dumps(dict(stage=label, status="COPIED_COMPLETE_SOURCE_BYTES_AND_MODES",
          files=report["copied_files"], bytes=report["copied_bytes"], manifest_sha256=sha(raw))), flush=True)
    return report, raw


def execute(argv, directory, cwd, supervisor):
    directory.mkdir(exist_ok=False)
    receipt = supervisor.execute(argv, directory, 1800, cwd=cwd, mirror_stderr=False)
    dump(directory / "process.json", receipt)
    need(receipt["started"] is True and receipt["exit_code"] == 0 and
         receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True and
         receipt["stderr_bytes"] == 0 and receipt["forced_cleanup"] is False and
         not receipt.get("timed_out") and not receipt.get("error") and
         not receipt.get("execution_error") and receipt["cleanup_errors"] == [] and
         receipt["running_descendants_after_cleanup"] == [] and
         receipt["terminated_process_groups"] == [], "exact original successful complete process receipt")
    return receipt


def load(path, role, expected):
    raw = path.read_bytes()
    need(sha(raw) == expected, "fixed original pure source module: " + str(path))
    module = types.ModuleType(role)
    module.__file__ = str(path)
    sys.modules[role] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("repository", "python-base", "oracle", "output", "first-build", "second-build"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--first-build-sha256", required=True)
    parser.add_argument("--second-build-sha256", required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "isolated source-only operator")
    repo, python_base, old_oracle = map(physical, (args.repository, args.python_base, args.oracle))
    output = args.output.absolute()
    need(not output.exists() and repo not in output.parents and old_oracle not in output.parents,
         "fresh isolated tree outside originals")
    output.mkdir()
    evidence = output / "preparation"
    evidence.mkdir()
    result = dict(schema="heptatorch.private-strict-oracle.preparation.v1", status="RUNNING",
        original_repository=str(repo), original_python_base=str(python_base), original_oracle=str(old_oracle),
        original_sources_modified=False, new_numerical_execution_performed=False,
        historical_numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    try:
        for relative, expected in TOP_PINS.items():
            need(hash_file(repo / relative) == expected, "complete sealed canonical1009 original35/F64 top-level source")
        supervisor = load(repo / "tests/current_runtime_process.py", "private_oracle_original_supervisor",
                          "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
        private_repo = output / "HeptaTorch"
        private_base = output / "python-base"
        private_oracle = output / "oracle"
        snapshots = {}
        source_tree, raw = copy_tree(repo, private_repo, "repository", evidence, (".git", "build"))
        snapshots["repository"] = dict(sha256=sha(raw), files=source_tree["copied_files"], bytes=source_tree["copied_bytes"])
        # The frozen original35 preparer executes real git ls-files. Copy its
        # actual complete Git metadata, and verify its unchanged tracked census.
        git_dir = physical(repo / ".git")
        git_tree, git_raw = copy_tree(git_dir, private_repo / ".git", "git-metadata", evidence)
        snapshots["git-metadata"] = dict(sha256=sha(git_raw), files=git_tree["copied_files"], bytes=git_tree["copied_bytes"])
        git_argv = ["/usr/bin/git", "ls-files", "-z", "--", "tools", "tests", "compatibility", "validation"]
        git_before = subprocess.check_output(git_argv, cwd=repo, env=BASE_ENV)
        git_private = subprocess.check_output(git_argv, cwd=private_repo, env=BASE_ENV)
        need(git_before == git_private and git_before.endswith(b"\0"), "entire real Git tracked inventory is unchanged")
        need(subprocess.check_output(["/usr/bin/git", "rev-parse", "--show-toplevel"], cwd=private_repo, env=BASE_ENV).decode().strip()
             == str(private_repo), "private Git worktree resolves to its actual copied repository")
        dump(evidence / "real-git-tracked-census.json", dict(argv=git_argv,
             original_repository=str(repo), private_repository=str(private_repo),
             tracked_raw_sha256=sha(git_before), tracked_paths=[p.decode() for p in git_before.split(b"\0") if p],
             copied_complete_git_metadata_sha256=sha(git_raw), complete_raw_bytes_equal=True,
             numerical_qualification_transferred=False))
        base_tree, raw = copy_tree(python_base, private_base, "python-base", evidence)
        snapshots["python-base"] = dict(sha256=sha(raw), files=base_tree["copied_files"], bytes=base_tree["copied_bytes"])
        creation = [str(private_base / "bin/python3.12"), "-I", "-B", "-m", "venv",
                    "--copies", "--without-pip", str(private_oracle)]
        created = execute(creation, evidence / "create-private-venv", private_repo, supervisor)
        original_site = old_oracle / "lib/python3.12/site-packages"
        private_site = private_oracle / "lib/python3.12/site-packages"
        site_tree, raw = copy_tree(original_site, private_site, "site-packages", evidence)
        snapshots["site-packages"] = dict(sha256=sha(raw), files=site_tree["copied_files"], bytes=site_tree["copied_bytes"])
        private_build = private_repo / "build"
        private_build.mkdir()
        selected = {}
        for name in ("pytorch-reference-wheel.whl", "pytorch-install.json", "pytorch-reference-support-install.json"):
            source = repo / "build" / name
            selected[name] = copy_file(source, private_build / name, ident(source.lstat()))
        need(selected["pytorch-reference-wheel.whl"]["sha256"] == WHEEL and
             selected["pytorch-reference-wheel.whl"]["bytes"] == 209530490, "complete independent official wheel")
        dump(evidence / "original-wheel-and-install-reports.json", selected)
        preparation_code = """
import hashlib, importlib.metadata as metadata, json, sys, types
from pathlib import Path
repo, base, oracle = map(Path, sys.argv[1:4])
assert "torch" not in sys.modules
assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
assert Path(sys.prefix) == oracle and Path(sys.base_prefix) == base
assert Path(sys.executable) == oracle/"bin/python" and not Path(sys.executable).is_symlink()
assert all(Path(p) == base or base in Path(p).parents or Path(p) == oracle or oracle in Path(p).parents for p in sys.path)
assert metadata.distribution("torch").locate_file("").resolve() == oracle/"lib/python3.12/site-packages"
assert "include-system-site-packages = false" in (oracle/"pyvenv.cfg").read_text()
path=repo/"tests/pinned_reference_custody.py";raw=path.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
module=types.ModuleType("unchanged_private_installed_custodian");module.__file__=str(path)
exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
proof=module.prepare_installed(repo,wheel=repo/"build/pytorch-reference-wheel.whl")
assert proof["installed_members"]==12567 and proof["installed_bytes"]==751277549
assert proof["Torch_executed"] is False and proof["native_executed"] is False and "torch" not in sys.modules
print(json.dumps(dict(status="PREPARED_ALL12567_PRIVATE_OFFICIAL_MEMBER_BYTES_ONLY",
    python=sys.executable,base_prefix=sys.base_prefix,prefix=sys.prefix,sys_path=sys.path,
    distribution_root=str(metadata.distribution("torch").locate_file("").resolve()),proof=proof,
    Torch_imported=False,native_executed=False),sort_keys=True))
"""
        command = [str(private_oracle / "bin/python"), "-I", "-B", "-c", preparation_code,
                   str(private_repo), str(private_base), str(private_oracle)]
        installed = execute(command, evidence / "prepare-private-official-installed", private_repo, supervisor)
        installed_record = json.loads((evidence / "prepare-private-official-installed/runner.stdout").read_bytes())
        need(installed_record["status"] == "PREPARED_ALL12567_PRIVATE_OFFICIAL_MEMBER_BYTES_ONLY", "complete private installed preparation")
        common = load(private_repo / "tools/current_runtime/unified_cpu/qualify.py", "private_oracle_original_build_reader", COMMON)
        builds = []
        build_inputs = {}
        for directory, expected in ((args.first_build, args.first_build_sha256),
                                    (args.second_build, args.second_build_sha256)):
            directory = physical(directory)
            need(hash_file(directory / "build.json") == expected, "explicit actual cold build receipt identity")
            built, inputs = common.admit_build(private_repo, directory)
            for path, raw in inputs.items():
                if str(path) in build_inputs:
                    need(build_inputs[str(path)]["sha256"] == sha(raw), "same original physical build input bytes")
                build_inputs[str(path)] = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(path.stat().st_mode))
            builds.append(built)
        need(args.first_build.resolve() != args.second_build.resolve() and
             builds[0]["source_sha256"] == builds[1]["source_sha256"] and
             builds[0]["native_sha256"] == builds[1]["native_sha256"] and
             builds[0]["units"] == builds[1]["units"] and
             builds[0]["functions"] == builds[1]["functions"] == 1009,
             "two distinct complete actual1009 build/source/object/ELF proofs through unchanged reader")
        for path, row in build_inputs.items():
            need(hash_file(Path(path)) == row["sha256"] and stat.S_IMODE(Path(path).stat().st_mode) == row["mode"],
                 "whole actual native pair source and object input tail bytes")
        dump(evidence / "actual-native-pair-admission.json", dict(builds=builds, inputs=build_inputs,
             original_admit_build_executed=True, native_executed=False, numerical_qualification_transferred=False))
        source_binding = load(private_repo / "tools/current_runtime/successor_admission/profile.py",
            "private_oracle_complete_source_binding",
            "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55")
        source_inputs = source_binding.Inputs()
        projector = load(private_repo / "tools/current_runtime/canonical1009_activations/project.py",
            "private_oracle_actual1009_source_inverse", TOP_PINS["tools/current_runtime/canonical1009_activations/project.py"])
        actual_source = source_inputs.bind(args.first_build / "runtime.hepta", builds[0]["source_sha256"])
        canonical800, source_proof = projector.verify_source(actual_source, source_inputs.bind)
        need(source_proof["whole_actual_to_original800_source_chain_verified"] is True
             and source_proof["source_sha256"] == builds[0]["source_sha256"]
             and source_proof["functions"] == 1009
             and source_proof["numerical_qualification_transferred"] is False
             and source_proof["native_execution_performed"] is False
             and sha(canonical800) == source_proof["canonical800_source_sha256"] ==
                 "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c",
             "actual complete1009 to original800 source inverse in the real private checkout")
        for relative, expected in TOP_PINS.items():
            source_inputs.bind(private_repo / relative, expected)
        source_inputs.recheck()
        inverse_raw = dump(evidence / "actual-native-source-inverse.json", dict(proof=source_proof,
            physical_source_inputs=source_inputs.records, Torch_executed=False, native_executed=False))
        inverse_gzip = gzip.compress(inverse_raw, compresslevel=9, mtime=0)
        need(gzip.decompress(inverse_gzip) == inverse_raw, "complete private source admission gzip")
        (evidence / "actual-native-source-inverse.json.gz").write_bytes(inverse_gzip)
        print(json.dumps(dict(stage="actual-private1009-to800-source-inverse", status="PASS_SOURCE_ONLY",
            functions=1009, source_sha256=builds[0]["source_sha256"], proof_sha256=sha(inverse_raw))), flush=True)
        old_inodes = set()
        for tree in (source_tree, base_tree, site_tree, git_tree):
            for row in tree["entries"].values():
                if row["kind"] == "file":
                    original = row["source_physical"]
                    old_inodes.add((original["device"], original["inode"]))
        for row in selected.values():
            old_inodes.add((row["source_physical"]["device"], row["source_physical"]["inode"]))
        private_entities = {}
        for label, tree in (("HeptaTorch", private_repo), ("python-base", private_base), ("oracle", private_oracle)):
            entries = census(tree)
            for relative, row in entries.items():
                key = label + "/" + relative
                path = tree / relative
                if row["kind"] == "file":
                    st = path.lstat()
                    need(st.st_nlink == 1 and (st.st_dev, st.st_ino) not in old_inodes,
                         "every private regular file is new and shares no original inode: " + key)
                    row["sha256"] = hash_file(path, row["physical"])
                private_entities[key] = row
        for label, tree in (("HeptaTorch", source_tree), ("python-base", base_tree), ("oracle-site", site_tree), ("git-metadata", git_tree)):
            for row in tree["entries"].values():
                if row["kind"] == "file":
                    destination = Path(row["destination"])
                    need(hash_file(destination) == row["sha256"] and
                         stat.S_IMODE(destination.stat().st_mode) == stat.S_IMODE(row["source_physical"]["mode"]),
                         "all copied original source bytes and modes remain exact after private preparation")
        need(hash_file(private_oracle / "bin/python") ==
             hash_file(python_base / "bin/python3.12"), "actual private Python ELF equals the original fixed interpreter")
        private_manifest = dump(evidence / "private-physical-inventory.json", private_entities)
        private_gzip = gzip.compress(private_manifest, compresslevel=9, mtime=0)
        need(gzip.decompress(private_gzip) == private_manifest, "whole private inventory gzip roundtrip")
        (evidence / "private-physical-inventory.json.gz").write_bytes(private_gzip)
        need(subprocess.check_output(git_argv, cwd=repo, env=BASE_ENV) == git_before
             and subprocess.check_output(git_argv, cwd=private_repo, env=BASE_ENV) == git_before,
             "complete real Git inventories unchanged after all source and build reads")
        lock = output / "strict-oracle.lock"
        with lock.open("xb"):
            pass
        result.update(status="PREPARED_PRIVATE_ORACLE_AND_ACTUAL_TWO_COLD_SOURCE_ONLY",
            repository=str(private_repo), python=str(private_oracle / "bin/python"),
            python_base=str(private_base), oracle_lock=str(lock), source_copies=snapshots,
            original_top_level_source_pins=TOP_PINS, installed_preparation=installed_record,
            source_sha256=builds[0]["source_sha256"], native_sha256=builds[0]["native_sha256"],
            functions=1009, source_units=len(builds[0]["units"]),
            both_original_generic_build_admissions_executed=True,
            complete_source_inverse_project_admission_executed=True,
            complete_source_inverse_proof_sha256=sha(inverse_raw),
            independent_eleven_Torch_checks_executed=False,
            original_all12567_immutable_member_bytes_verified=True,
            private_inventory_sha256=sha(private_manifest), private_inventory_bytes=len(private_manifest),
            private_regular_files=sum(row["kind"] == "file" for row in private_entities.values()),
            old_and_private_regular_inode_sets_disjoint=True, all_private_regular_files_single_link=True,
            original_python_ELF_bytes_reproduced=True,
            venv_creation_receipt=created, installed_preparation_receipt=installed,
            numerical_execution_requires_new_actual_supervision_and_full_source_admission=True)
    except BaseException:
        result.update(status="FAIL_PRIVATE_ORACLE_PREPARATION", error=traceback.format_exc())
    dump(output / "report.json", result)
    print(json.dumps({k:result[k] for k in ("status","new_numerical_execution_performed",
          "historical_numerical_qualification_transferred")},sort_keys=True),flush=True)
    if result["status"] != "PREPARED_PRIVATE_ORACLE_AND_ACTUAL_TWO_COLD_SOURCE_ONLY":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
