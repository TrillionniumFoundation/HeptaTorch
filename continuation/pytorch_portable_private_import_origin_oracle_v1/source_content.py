#!/usr/bin/env python3
"""Complete relocated source, materialization, wheel and dependency verification."""
import configparser
import hashlib
import os
from pathlib import Path, PurePosixPath
import re
import stat
import tarfile
import zipfile


def verify_artifact_archive(A, origin, archive_path, custody):
    archive_path = A.plain(archive_path)
    fact = custody.fact(archive_path, limit=64 << 30)
    A.need(fact["sha256"] == origin["artifact"]["archive_sha256"],
           "complete externally pinned downloaded artifact archive")
    expected = {row["path"]: row for row in origin["members"]}
    A.need(len(expected) == len(origin["members"]) and expected,
           "unique externally pinned whole artifact members")
    allowed_directories = set()
    for name in expected:
        path = PurePosixPath(A.relative(name).as_posix())
        allowed_directories.update(str(parent) for parent in path.parents if str(parent) != ".")
    seen, directories, total = set(), set(), 0
    with zipfile.ZipFile(archive_path) as archive:
        for item in archive.infolist():
            if item.is_dir():
                name = item.filename[:-1]
                A.relative(name)
                A.need(name in allowed_directories and name not in directories
                       and item.file_size == 0, "only complete member ancestor directory records")
                directories.add(name)
                A.need(archive.read(item) == b"", "complete empty directory CRC")
                continue
            name = item.filename
            A.relative(name)
            mode = item.external_attr >> 16
            A.need(name in expected and name not in seen
                   and not stat.S_ISLNK(mode)
                   and stat.S_IFMT(mode) in (0, stat.S_IFREG),
                   "exact regular original artifact ZIP member")
            pin = expected[name]
            A.need(type(pin["bytes"]) is int and item.file_size == pin["bytes"]
                   and 0 <= item.file_size <= 16 << 30,
                   "complete artifact member size remains within original retained bound")
            h1 = hashlib.sha1(b"blob " + str(item.file_size).encode() + b"\0", usedforsecurity=False)
            h2, count = hashlib.sha256(), 0
            with archive.open(item) as handle:
                while True:
                    block = handle.read(1 << 20)
                    if not block:
                        break
                    count += len(block)
                    A.need(count <= item.file_size, "complete bounded artifact decompression")
                    h1.update(block)
                    h2.update(block)
            actual = dict(blob_sha=h1.hexdigest(), bytes=count, sha256=h2.hexdigest())
            A.need(A.same(actual, A.simple(pin)), "full CRC-checked artifact content matches external manifest")
            seen.add(name)
            total += count
            A.need(total <= 128 << 30, "fixed whole expanded artifact population bound")
    A.need(seen == set(expected), "every externally bound artifact member is present")
    custody.stable()
    return dict(archive=fact, complete_members=len(seen), complete_member_bytes=total,
                complete_directory_entries=len(directories),
                every_member_CRC_and_three_identities_verified=True,
                artifact_run_identity_from_externally_fixed_origin=True)

class ExportFiles:
    def __init__(self, A, O, origin, artifact_root, custody):
        self.A, self.O, self.origin, self.root, self.custody = A, O, origin, A.plain(artifact_root), custody
        self.members = {p["path"]: p for p in origin["members"]}
        self.output = self.root / A.relative(origin["layout"]["output"])
        self.original_output = Path(origin["producer"]["output_root"])
        A.need(self.original_output.is_absolute(), "original producer output is an absolute historical path")

    def path(self, name):
        relative = (self.A.relative(self.origin["layout"]["output"]) / self.A.relative(name)).as_posix()
        self.A.need(relative in self.members, "every complete source artifact role has an external content pin")
        return self.root / self.A.relative(relative), self.members[relative]

    def fact(self, name, limit=None):
        path, pin = self.path(name)
        return self.custody.fact(path, pin, self.O.ARCHIVE_LIMIT if limit is None else limit)

    def read(self, name, limit=None):
        path, pin = self.path(name)
        return self.custody.read(path, pin, self.O.REPORT_LIMIT if limit is None else limit)

    def json(self, name, limit=None):
        return self.A.decode(self.read(name, limit))

    def historical_name(self, path):
        path = Path(path)
        self.A.need(path.is_absolute() and path.is_relative_to(self.original_output), "historical path is in original output")
        relative = path.relative_to(self.original_output).as_posix()
        self.A.relative(relative)
        return relative

    def historical(self, fact, *, raw=False, limit=None):
        name = self.historical_name(fact["path"])
        current = self.fact(name, limit)
        self.A.need(self.A.same(self.O.simple(current), self.O.simple(fact)), "relocated complete content matches history")
        return (self.read(name, limit), current) if raw else current

def snapshot_contract(A, O, I, snapshot):
    A.need(snapshot["schema"] == "heptatorch.frozen-pytorch-source.complete-snapshot.v1"
           and snapshot["root_commit"] == I["source"]["commit"]
           and snapshot["root_tree"] == I["source"]["tree"], "exact frozen source snapshot")
    repositories = snapshot["repositories"]
    A.need(type(repositories) is list and 0 < len(repositories) == snapshot["repository_count"] <= 512,
           "complete bounded recursive repository population")
    queue, by_prefix, count, total, entries_by_prefix = [
        ("", I["source"]["commit"], I["source"]["repository"])], {}, 0, 0, {}
    for repo in repositories:
        A.need(queue, "every complete repository comes from an original Gitlink")
        prefix, commit, url = queue.pop(0)
        A.need(repo["relative"] == prefix and repo["commit"] == commit and repo["url"] == url
               and prefix not in by_prefix, "exact original breadth-first Gitlink checkout")
        by_prefix[prefix] = repo
        if prefix:
            A.relative(prefix)
        body = bytes.fromhex(repo["commit_object_hex"])
        A.need(O.identity(body, "commit")["blob_sha"] == repo["commit"]
               and body.splitlines()[0].decode() == "tree " + repo["tree"],
               "complete original source commit and root tree")
        tree, trees = O.tree_identity(repo["entries"])
        A.need(tree == repo["tree"], "all original source tree entries reconstruct exact tree")
        entries = {r["path"]: r for r in repo["entries"]}
        A.need(len(entries) == len(repo["entries"]), "unique source tree entries")
        entries_by_prefix[prefix] = entries
        files = {r["relative"]: r for r in repo["files"]}
        A.need(len(files) == len(repo["files"])
               and set(files) == {p for p, r in entries.items() if r["mode"] != "160000"},
               "all canonical source blobs represented")
        for name, row in files.items():
            item = entries[name]
            A.need(row["mode"] == item["mode"] in ("100644", "100755", "120000")
                   and row["fact"]["blob_sha"] == item["object"]
                   and type(row["fact"]["bytes"]) is int and 0 <= row["fact"]["bytes"] <= O.FILE_LIMIT,
                   "complete tracked source identity and mode")
            count += 1
            total += row["fact"]["bytes"]
            A.need(count <= 1000000 and total <= O.SOURCE_LIMIT, "unchanged complete source population bounds")
        for row in repo["entries"]:
            if row["mode"] == "160000":
                nested = row["path"] if not prefix else prefix + "/" + row["path"]
                A.need(row["path"] in repo["submodule_urls"]
                       and len(PurePosixPath(nested).parts) <= 32, "every recursive Gitlink URL and depth")
                queue.append((nested, row["object"], repo["submodule_urls"][row["path"]]))
        if not prefix:
            A.need(tree == I["source"]["tree"], "fixed upstream source root")
            for name, expected in I["source"]["subtree_roots"].items():
                A.need(trees[name] == expected, "fixed complete source subtree " + name)
            links = sorted((dict(path=r["path"], commit=r["object"]) for r in repo["entries"]
                            if r["mode"] == "160000"), key=lambda r: r["path"])
            A.need(A.same(links, I["source"]["direct_gitlinks"]), "all36 fixed root Gitlinks")
            for name, expected in I["source"]["fixed_source_blobs"].items():
                A.need(files[name]["fact"]["blob_sha"] == expected, "fixed original source inventory file")
            for expected in I["source"]["subtree_counts"]:
                rows = [r for r in repo["entries"] if r["path"].startswith(expected["path"] + "/")]
                A.need(sum(r["mode"] != "160000" for r in rows) == expected["blobs"]
                       and sum(r["mode"] == "160000" for r in rows) == expected["gitlinks"],
                       "complete original source subtree count")
            for expected in I["upstream_files"]:
                A.need(A.same(O.simple(files[expected["upstream_path"]]["fact"]), O.simple(expected["pin"])),
                       "all fixed official source fixtures")
    A.need(not queue and count == snapshot["complete_file_count"] and total == snapshot["complete_file_bytes"],
           "complete recursive source inventory and all bytes")
    return by_prefix

def source_archive(A, O, path, snapshot, repositories):
    expected = {}
    for repo in snapshot["repositories"]:
        for row in repo["files"]:
            name = row["relative"] if not repo["relative"] else repo["relative"] + "/" + row["relative"]
            A.need(name not in expected, "unique complete source archive path")
            expected[name] = row
    modules, seen = {}, set()
    with tarfile.open(path, "r|gz") as archive:
        for member in archive:
            A.need(member.name in expected and member.name not in seen, "complete exact archived source member")
            seen.add(member.name)
            row = expected[member.name]
            A.need(member.uid == member.gid == 0 and member.uname == member.gname == ""
                   and member.mtime == 0, "original canonical source archive header")
            if row["mode"] == "120000":
                A.need(member.issym() and member.mode == 0o777, "original source symlink")
                actual = O.identity(os.fsencode(member.linkname))
            else:
                A.need(member.isfile() and member.size == row["fact"]["bytes"]
                       and member.mode == (0o755 if row["mode"] == "100755" else 0o644),
                       "complete original regular source member and mode")
                handle = archive.extractfile(member)
                h1 = hashlib.sha1(b"blob " + str(member.size).encode() + b"\0", usedforsecurity=False)
                h2, total = hashlib.sha256(), 0
                is_modules = PurePosixPath(member.name).name == ".gitmodules"
                saved = bytearray()
                while True:
                    block = handle.read(1 << 20)
                    if not block:
                        break
                    total += len(block)
                    h1.update(block)
                    h2.update(block)
                    if is_modules:
                        A.need(len(saved) + len(block) <= 1 << 20, "whole tracked submodule descriptor bound")
                        saved.extend(block)
                actual = dict(blob_sha=h1.hexdigest(), bytes=total, sha256=h2.hexdigest())
                if is_modules:
                    modules[member.name] = bytes(saved)
            A.need(A.same(actual, O.simple(row["fact"])), "every complete archived source matches all three identities")
    A.need(seen == set(expected), "no omitted canonical source byte")
    for prefix, repo in repositories.items():
        expected_links = {r["path"] for r in repo["entries"] if r["mode"] == "160000"}
        if not expected_links:
            A.need(repo["submodule_urls"] == {}, "no fictitious submodule URLs without Gitlinks")
            continue
        name = ".gitmodules" if not prefix else prefix + "/.gitmodules"
        A.need(name in modules, "every Gitlink has a complete archived tracked descriptor")
        config = configparser.ConfigParser(interpolation=None, strict=True)
        config.read_string(modules[name].decode())
        urls = {}
        for section in config.sections():
            A.need(section.startswith('submodule "') and section.endswith('"'), "canonical original submodule section")
            relative, url = config.get(section, "path"), config.get(section, "url")
            A.relative(relative)
            A.need(relative not in urls, "unique original submodule path")
            urls[relative] = url
        A.need(expected_links <= set(urls) and A.same(urls, repo["submodule_urls"]),
               "all recursive source URLs derive from their full archived .gitmodules")
    return dict(complete_members=len(seen), complete_bytes=snapshot["complete_file_bytes"],
                all_commit_tree_gitlink_and_archived_blob_identities_verified=True)

def materializations(A, O, E, after, processes):
    summary = E.json("checkout-materialization.json")
    summary_fact = E.fact("checkout-materialization.json", O.REPORT_LIMIT)
    A.need(summary["schema"] == "heptatorch.frozen-source.canonical-materializations.v1"
           and summary["complete_source_inventory_finished"] is True
           and summary["materialized_files"] == len(summary["records"])
           and summary["actual_CPU_compilation"] is False
           and summary["exact_source_oracle_qualification"] is False, "original complete materialization report")
    repos = {r["relative"]: r for r in after["repositories"]}
    seen = set()
    for ordinal, descriptor in enumerate(summary["records"]):
        base = "checkout-materialization/%06d/" % ordinal
        raw = E.read(base + "record.json")
        row = A.decode(raw)
        E.historical(descriptor["record"], limit=O.REPORT_LIMIT)
        A.need(E.historical_name(descriptor["record"]["path"]) == base + "record.json"
               and row["schema"] == "heptatorch.frozen-source.canonical-materialization.v1"
               and row["status"] == "COMPLETE_PINNED_GIT_BLOB_MATERIALIZED"
               and row["ordinal"] == ordinal and row["actual_CPU_compilation"] is False
               and row["exact_source_oracle_qualification"] is False, "complete original materialization record")
        prefix, name = row["repository_relative"], row["relative"]
        A.need(prefix in repos and (prefix, name) not in seen, "unique original tracked materialization")
        seen.add((prefix, name))
        repo = repos[prefix]
        entries = {x["path"]: x for x in repo["entries"]}
        files = {x["relative"]: x for x in repo["files"]}
        A.need(name in entries and row["commit"] == repo["commit"]
               and row["expected_git_blob"] == entries[name]["object"]
               and row["mode"] == entries[name]["mode"] in ("100644", "100755"),
               "materialization remains bound to exact original source tree")
        original = E.read(base + "worktree-before", O.FILE_LIMIT)
        E.historical(row["retained_original"], limit=O.FILE_LIMIT)
        A.need(E.historical_name(row["retained_original"]["path"]) == base + "worktree-before"
               and A.same(O.identity(original), O.simple(row["original_worktree"]))
               and O.identity(original)["blob_sha"] != row["expected_git_blob"],
               "complete actual historical worktree preimage")
        observed_raw = E.read(base + "observed.json")
        observed = A.decode(observed_raw)
        expected = {k: v for k, v in row.items()
                    if k not in ("canonical_blob", "canonical_process_stdout", "materialized_worktree", "crlf_to_lf_only")}
        expected["status"] = "OBSERVED_CHECKOUT_BYTE_DIFFERENCE"
        A.need(A.same(observed, expected), "complete original before and final materialization fields")
        if ordinal == 0:
            A.need(E.read("checkout-materialization-first.json") == observed_raw, "whole first mismatch original")
        index = row["original_git_process_index"]
        A.need(type(index) is int and 0 <= index < len(processes), "original canonical Git process index")
        process = processes[index]
        canonical, current = E.historical(process["stdout"], raw=True, limit=O.STREAM_LIMIT)
        directory = E.original_output / "work/source"
        if prefix:
            directory /= A.relative(prefix)
        A.need(process["argv"] == ["/usr/bin/git", "cat-file", "blob", row["expected_git_blob"]]
               and process["cwd"] == str(directory) and process["stage"] == "complete-source-before"
               and process["timeout_seconds"] == 120 and process["returncode"] == 0
               and process["fully_waited"] is True and process["timed_out"] is False
               and process["stream_limit_exceeded"] is False and process["process_group_cleanup"] is False
               and A.same(process["stdout"], row["canonical_process_stdout"])
               and A.same(O.simple(current), row["canonical_blob"])
               and current["blob_sha"] == row["expected_git_blob"], "full original stopped Git canonical bytes")
        target = directory / A.relative(name)
        final = files[name]["fact"]
        A.need(A.same(O.simple(final), row["canonical_blob"])
               and A.same(O.simple(row["materialized_worktree"]), row["canonical_blob"])
               and row["original_worktree"]["path"] == str(target)
               and row["materialized_worktree"]["path"] == str(target)
               and final["path"] == str(target)
               and bool(final["stat"]["st_mode"] & 0o111) == (row["mode"] == "100755")
               and row["crlf_to_lf_only"] == (original.replace(b"\r\n", b"\n") == canonical),
               "full canonical archived source and preserved historical physical distinction")
    return dict(report=summary_fact, complete_materialized_files=len(seen),
                complete_original_worktree_and_canonical_Git_bytes_read=True,
                original_live_source_inodes_recreated=False)

def dependencies(A, O, E, I):
    historical = E.json("dependencies.json")
    A.need(historical["schema"] == "heptatorch.frozen-pytorch-source.dependencies.v1"
           and A.same(historical["direct_requirements"], I["requirements"])
           and historical["dependency_versions_pinned_before_acquisition"] is False
           and historical["direct_versions_pinned_before_acquisition"] is True
           and historical["transitive_versions_and_all_hashes_frozen_before_build"] is True,
           "original full dependency acquisition/freeze boundary")
    by_name, details, filenames = {}, [], set()
    for old in historical["complete_wheels"]:
        name = E.historical_name(old["file"]["path"])
        A.need(Path(name).parent.as_posix() == "dependency-wheels" and name.endswith(".whl"),
               "original exact dependency wheel path")
        path, _ = E.path(name)
        now = O.wheel_details(path, include_members=True)
        E.historical(old["file"], limit=4 << 30)
        A.need(A.same({k: v for k, v in now.items() if k not in ("file", "members")},
                      {k: v for k, v in old.items() if k not in ("file", "members")})
               and old["members"] == [], "all CRC-checked dependency members and original complete metadata")
        key = O.canonical_name(now["metadata"]["name"])
        A.need(key not in by_name and key != "torch", "one frozen version per dependency; no replacement Torch")
        by_name[key] = now
        details.append(now)
        filenames.add(Path(name).name)
    directory = E.output / "dependency-wheels"
    A.need(set(A.inventory(directory)) == filenames and filenames, "complete dependency wheel directory")
    for requirement in I["requirements"]:
        name, version = requirement.split("==")
        A.need(by_name[O.canonical_name(name)]["metadata"]["version"] == version, "all exact direct dependency versions")
    lock = ("\n".join("%s==%s --hash=sha256:%s" % (
        row["metadata"]["name"], row["metadata"]["version"], row["file"]["sha256"])
        for _, row in sorted(by_name.items())) + "\n").encode()
    A.need(E.read("dependencies.lock") == lock
           and E.read("build-requirements.txt") == ("\n".join(I["requirements"]) + "\n").encode(),
           "complete direct requirements and all frozen wheel hashes")
    names = {"pip", "setuptools", "filelock", "typing-extensions", "sympy",
             "networkx", "jinja2", "fsspec", "numpy", "intel-openmp"}
    A.need(names <= set(by_name), "all original runtime dependency roots")
    pending = list(names)
    while pending:
        name = pending.pop()
        for requirement in by_name[name]["metadata"]["requires_dist"]:
            match = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9_.-]*)", requirement)
            A.need(match is not None, "original dependency metadata package name")
            other = O.canonical_name(match.group(1))
            if other in by_name and other not in names:
                names.add(other)
                pending.append(other)
    runtime = ("\n".join("%s==%s --hash=sha256:%s" % (
        by_name[name]["metadata"]["name"], by_name[name]["metadata"]["version"],
        by_name[name]["file"]["sha256"]) for name in sorted(names)) + "\n").encode()
    A.need(E.read("runtime-dependencies.lock") == runtime
           and historical["runtime_distribution_names"] == sorted(names), "original exact frozen runtime closure")
    E.historical(historical["dependencies_lock"], limit=O.REPORT_LIMIT)
    E.historical(historical["runtime_lock"], limit=O.REPORT_LIMIT)
    return dict(complete_wheels=details, complete_wheel_count=len(details),
                dependencies_lock=E.fact("dependencies.lock"), runtime_lock=E.fact("runtime-dependencies.lock"),
                runtime_distribution_names=sorted(names),
                runtime_versions={name: by_name[name]["metadata"]["version"] for name in sorted(names)})

def pip_report(A, O, raw, allowed):
    value = A.decode(raw)
    A.need(value["version"] == "1" and type(value["install"]) is list, "whole pip installation report")
    seen = set()
    for row in value["install"]:
        name = O.canonical_name(row["metadata"]["name"])
        A.need(name in allowed and name not in seen
               and row["metadata"]["version"] == allowed[name]["version"],
               "every actual installed distribution belongs to frozen wheels")
        seen.add(name)
        info = row["download_info"]
        A.need(info["archive_info"]["hashes"]["sha256"] == allowed[name]["sha256"]
               and info["url"] == allowed[name]["uri"], "actual offline wheel source and hash")
    return value

def historical_private_import_origins(A, O, probe, installed, environment, contract, wheel):
    wheel_members = {row["path"]: row for row in wheel["members"]}
    A.need(len(wheel_members) == len(wheel["members"]), "whole built-wheel member paths are unique")
    A.need(contract["schema"] == "heptatorch.frozen-pytorch.private-import-origins.v1"
         and contract["source_commit"] == probe["version"]["git_version"],
         "fixed private import contract and exact source identity")
    A.need(A.same(probe["import_origin_contract"], contract)
         and probe["import_origin_scan_complete"] is True,
         "complete original private namespace inspection")
    owners = probe["import_origin_owner_files"]
    A.need(set(owners) == set(contract["source_files"]), "exact frozen namespace owner population")
    site = environment / "lib/python3.12/site-packages"
    for name, descriptor in contract["source_files"].items():
        relative_name = descriptor["relative"]
        expected = installed["files"][relative_name]
        A.need(A.same(owners[name], expected)
             and expected["path"] == str(site / relative_name)
             and A.same(O.simple(expected), descriptor["identity"])
             and relative_name in wheel_members
             and A.same(O.simple(wheel_members[relative_name]), descriptor["identity"]),
             "whole stopped namespace owner and installed wheel membership: " + name)
    synthetic = probe["synthetic_torch_modules"]
    A.need(set(synthetic) == set(contract["synthetic_namespaces"]),
         "exact complete synthetic namespace population")
    for name, spec in contract["synthetic_namespaces"].items():
        expected = dict(owner=spec["owner"], class_name=spec["class_name"],
                        export_name=spec["export_name"], torch_attribute=spec["torch_attribute"],
                        sentinel=spec["sentinel"], owner_file=owners[spec["owner"]],
                        exact_registered_object=True, exact_owner_class=True,
                        class_filename_sentinel=True, no_physical_loader_origin=True)
        A.need(A.same(synthetic[name], expected), "complete stopped synthetic namespace origin: " + name)
    imported = probe["imported_torch_modules"]
    A.need(isinstance(imported, dict) and set(owners) <= set(imported),
         "all frozen physical owner modules remain in the ordinary import roster")
    for name, location in imported.items():
        A.need((name == "torch" or name.startswith("torch.")) and name not in synthetic,
             "ordinary and synthetic namespace populations are distinct")
        path = Path(location)
        A.need(path.is_absolute() and str(path) == location and ".." not in path.parts and path.is_relative_to(site),
             "every ordinary imported Torch file is privately installed: " + name)
        relative_name = str(path.relative_to(site))
        A.need(relative_name in installed["files"]
             and installed["files"][relative_name]["path"] == location,
             "every ordinary imported Torch file belongs to the whole verified wheel: " + name)
    for name, role in (("torch", "torch_init"), ("torch._C", "torch_extension"),
                       ("torch.version", "torch_version")):
        A.need(imported[name] == probe["files"][role]["path"],
             "ordinary import roster retains each original identity file: " + name)
    return dict(ordinary_modules=len(imported), synthetic_namespaces=len(synthetic),
                whole_frozen_owner_files=len(owners), every_ordinary_file_in_complete_wheel=True)


def verify_content(A, O, I, origin, artifact_root, custody):
    E = ExportFiles(A, O, origin, artifact_root, custody)
    report, readback = E.json("REPORT.json"), E.json("READBACK.json")
    A.need(report["status"] == O.PASS and report["exact_source_oracle_qualification"] is True
           and readback["status"] == "PASS_COMPLETE_EXACT_FROZEN_CPU_SOURCE_BUILD_READBACK"
           and readback["exact_source_oracle_qualification"] is True
           and readback["actual_Torch_executed"] is True, "successful exact-source identity readback, never failed retention")
    before, after = E.json("source-before.json"), E.json("source-after.json")
    repositories = snapshot_contract(A, O, I, before)
    snapshot_contract(A, O, I, after)
    A.need(A.same(O.semantic_source(before), O.semantic_source(after)), "all source and submodules unchanged by original compilation")
    archive = E.historical(report["source_archive"], limit=O.ARCHIVE_LIMIT)
    A.need(E.historical_name(report["source_archive"]["path"]) == "source-tracked-complete.tar.gz",
           "complete original canonical source archive")
    archived = source_archive(A, O, Path(archive["path"]), before, repositories)
    expected_archive = {k: archived[k] for k in ("complete_members", "complete_bytes")}
    A.need(A.same(expected_archive, readback["archive"]), "original full archive readback agrees with relocated whole read")
    changes = materializations(A, O, E, after, report["processes"])
    original_changes = report["source_materializations"]
    A.need(A.same(O.simple(changes["report"]), O.simple(original_changes["report"]))
           and changes["complete_materialized_files"] == original_changes["complete_materialized_files"]
           and original_changes["complete_original_worktree_and_canonical_Git_bytes_read"] is True,
           "all historical canonicalization evidence retained without pretending to recreate old files")
    old_wheel = E.json("wheel.json")
    wheel_name = E.historical_name(old_wheel["file"]["path"])
    A.need(Path(wheel_name).parent.as_posix() == "wheels" and wheel_name.endswith(".whl")
           and A.inventory(E.output / "wheels") == [Path(wheel_name).name], "unique actual built wheel; no guessed filename")
    wheel_path, _ = E.path(wheel_name)
    wheel = O.wheel_details(wheel_path, include_members=True)
    E.historical(old_wheel["file"], limit=4 << 30)
    A.need(A.same({k: v for k, v in wheel.items() if k != "file"},
                  {k: v for k, v in old_wheel.items() if k != "file"})
           and O.canonical_name(wheel["metadata"]["name"]) == "torch"
           and wheel["metadata"]["version"] == I["build_version"]
           and A.same(report["built_wheel"], old_wheel["file"])
           and A.same(readback["complete_built_wheel"], old_wheel["file"]),
           "entire actual built wheel, CRC members and full historical binding")
    summary = E.json("wheel-summary.json")
    A.need(A.same(summary, {k: old_wheel[k] for k in ("file", "metadata", "complete_member_count", "complete_payload_bytes")}),
           "original complete wheel summary")
    frozen = dependencies(A, O, E, I)
    A.need(E.read("source-wheel.lock") == (
        "torch @ " + Path(old_wheel["file"]["path"]).as_uri() +
        " --hash=sha256:" + old_wheel["file"]["sha256"] + "\n").encode(), "original source-wheel URI lock remains historical")
    historical_installed = E.json("installed-files.json")
    expected = {r["path"]: r for r in old_wheel["members"] if not r["path"].endswith(".dist-info/RECORD")}
    A.need(set(historical_installed["files"]) == set(expected)
           and historical_installed["complete_compared_members"] == len(expected)
           and readback["installed_members"] == len(expected)
           and len(historical_installed["installer_rewritten"]) == 1, "complete original installed Torch payload record")
    for name, pin in historical_installed["files"].items():
        A.need(A.same(O.simple(pin), O.simple(expected[name]))
               and Path(pin["path"]) == E.original_output / "work/installed/lib/python3.12/site-packages" / A.relative(name),
               "historical installed content remains bound to exact wheel member")
    old_probe = E.json("identity.json")
    old_request = E.json("identity-request.json", 1 << 20)
    A.need(old_probe["status"] == "PASS_EXACT_FROZEN_COMMIT_CPU_IDENTITY_ONLY"
           and old_probe["actual_Torch_executed"] is True
           and A.same(old_probe["version"], readback["identity"])
           and old_probe["version"]["git_version"] == I["source"]["commit"]
           and old_probe["version"]["version"] == I["build_version"]
           and old_probe["version"]["debug"] is False
           and all(old_probe["version"][k] is None for k in ("cuda", "hip", "rocm", "xpu"))
           and A.same(old_request["context"], report["context"])
           and A.same(old_request["wheel"], old_wheel["file"]), "complete historical original installed identity")
    for old in old_probe["files"].values():
        path = Path(old["path"])
        base = E.original_output / "work/installed/lib/python3.12/site-packages"
        A.need(path.is_relative_to(base), "original imported file belongs to original installed wheel")
        relative = path.relative_to(base).as_posix()
        A.need(relative in expected and A.same(O.simple(old), O.simple(expected[relative])),
               "all original imported contents tied to the full wheel")
    private_origins = historical_private_import_origins(
        A, O, old_probe, historical_installed, E.original_output / "work/installed",
        I["private_import_origins"], wheel)
    A.need(A.same(private_origins, readback["private_import_origins"]),
           "entire original stopped private-origin summary matches relocated complete source and wheel evidence")
    cache = E.read("build-records/CMakeCache.txt")
    configured = O.verify_cache(cache, I["cmake_expected"])
    for name, wanted in I["build_environment"].items():
        A.need(report["build_environment"][name] == wanted, "all exact original CPU build settings")
    A.need(report["build_environment"]["PYTORCH_BUILD_VERSION"] == I["build_version"]
           and report["build_environment"]["PYTORCH_BUILD_NUMBER"] == "1"
           and report["build_environment"]["PIP_NO_INDEX"] == "1", "original offline exact-source CPU build version")
    source = dict(commit=after["root_commit"], tree=after["root_tree"], repositories=after["repository_count"],
                  files=after["complete_file_count"], bytes=after["complete_file_bytes"])
    A.need(A.same(source, readback["source"]), "complete source population equals original successful readback")
    custody.stable()
    return dict(schema="heptatorch.portable-source.complete-content.v1",
                status="PASS_COMPLETE_RELOCATED_SOURCE_AND_WHEEL_CONTENT",
                source=source, complete_source_archive=archive, archive_read=archived,
                original_materialization_read=changes, source_before=E.fact("source-before.json"),
                source_after=E.fact("source-after.json"), built_wheel=wheel, dependencies=frozen,
                historical_identity=old_probe, historical_installed_members=len(expected),
                historical_private_import_origins=private_origins,
                exact_cpu_configuration=configured,
                historical_original_live_files_recreated=False,
                actual_Torch_executed=False, native_numeric_qualification=False,
                full_PyTorch_qualification=False)
