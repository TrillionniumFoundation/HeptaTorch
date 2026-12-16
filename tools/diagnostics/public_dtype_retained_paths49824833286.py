#!/usr/bin/env python3
"""Authenticate the complete failed dtype artifact and diagnose every retained path.

This only compares saved inventory data using fixed current repository source.
The full live reader is not executed and its historical device/inode predicates
are never relabelled as identities on this runner. The original run stays failed.
"""
import argparse
import ast
import gzip
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
ARTIFACT = json.loads(r'''{"id":17015627367,"bytes":507037393,"sha256":"4b273dad90e6989792ff16d008f0a31ff140d3de69e74bd1e4b89776a4c672ff","run_id":49824833286,"job_id":153516834350,"head_sha":"164f6ca7c382509b02ad538d319e21918f1ca9ca","name":"hia-public-dtype-arguments-49824833286-1"}''')
APP = "runner-temp/hia-public-dtype-arguments/application/"
RUN = "runner-temp/hia-public-dtype-arguments/"
TAR_SHA256 = "cce6191da2aed39fbd93b2aea2b3775b701b73aa694e295a71cdf99e0611735e"
SOURCE_PINS = json.loads(r'''{"tests/typed_triangle_int32_binary_family_v1/transport.py":{"bytes":24508,"sha256":"77fb3b15477234f8d15a0cbbfda03fb6ff37c06ef72c5501aaa0b42cf0762421"},"tests/public_dtype_sysv_v1/reference.py":{"bytes":25160,"sha256":"32dfe59f514d14982ba6b73a1d66edbfc2b8db86e5015b8f6d05aa26164712c5"},"tests/public_dtype_arguments_v1/readback.py":{"bytes":26372,"sha256":"f380a429df4cf5d9d9394cc3cf21122654540154c0e53d9a299860f5741779d2"},"tests/public_dtype_arguments_v1/source-edits.json":{"bytes":199546,"sha256":"d13c9a0419de49c8e229b0f216ba2e2ca82f1695c682ec94d1fa0db29e342ff7"},"tests/public_dtype_arguments_v1/check.py":{"bytes":35482,"sha256":"245703af46cf7c7a6137fd24f9547bc88f7c7c3c7a988f7a40abd8e4e73ac84a"},"tests/public_dtype_arguments_v1/host-adapter-check-edits.json":{"bytes":49434,"sha256":"438baee7788b025ae19851709308721771768ef3440e6254e7bfc0e7ed3d71ad"},".github/workflows/hia-public-dtype-arguments.yml":{"bytes":30334,"sha256":"d2b2568b9fe2dd8c843af7901444054d1ca36e52f97a56e5aa1a96f5036f5e93"},"tests/public_dtype_arguments_v1/workflow-edits.json":{"bytes":32978,"sha256":"d5636ba828832e407b1bf68536254c09fcb37b0286bbda5e7ba795e7d72cc5b9"},"tools/current_runtime/public_dtype_argument_runtime_v1/build.py":{"bytes":24624,"sha256":"c9a3ad10e239b60a7b4e4585b6ff245520aaf1be0aaecf66fc5f198f0eef5545"},"reports/public_dtype_retained_paths_v1/job153516834350.log":{"bytes":104159,"sha256":"7aa218d33a260510f23398caf277b6553fb170562fd3bfb2627998dde5dc25be"},"reports/public_dtype_retained_paths_v1/jobs.json":{"bytes":5791,"sha256":"03f43492a58cee7b3e62d4ff5eac361daaf69a5345f3db6d5330a3bfbe945163"},"reports/public_dtype_retained_paths_v1/artifacts.json":{"bytes":790,"sha256":"671fc7de7568cf9cf12d4d944b0edebaa75151c6b4bb9c9657e48d84d2095d1f"}}''')
ORIGINAL_FIXED_SOURCES = json.loads(r'''{"tests/public_dtype_arguments_v1/readback.py":{"bytes":26370,"sha256":"f9e45e033e2ac91bbdc8de082821f77adc01655a78f99e724275409e31a0301e"},"tests/public_dtype_arguments_v1/source-edits.json":{"bytes":199039,"sha256":"04af8b84237f7742a4cf0ed3bed2850e1f3553fd8936a9b00f2f800936af350a"},"tests/public_dtype_arguments_v1/check.py":{"bytes":35482,"sha256":"4c8fdc92327fd0ee793d74efabc7b9173a0b1e4661055d67e6df705f77f62081"},"tests/public_dtype_arguments_v1/host-adapter-check-edits.json":{"bytes":49203,"sha256":"f7ab33777073d691d5a537ec1d1d679294b9487a4e8b8a360bc0d6f763ef265c"},".github/workflows/hia-public-dtype-arguments.yml":{"bytes":30334,"sha256":"f141f90b6fd8ac122202dd5b442ddf12f9e2fb57ddbd0f34ad345efbe4fca195"},"tests/public_dtype_arguments_v1/workflow-edits.json":{"bytes":26349,"sha256":"a3ac3e2db0fd8fb4aff84ccc2f880732d9dc87965b33c732601ca4da3e6beedc"}}''')
DERIVATIONS = json.loads(r'''[{"path":"tests/public_dtype_sysv_v1/reference.py","original":{"bytes":25160,"sha256":"32dfe59f514d14982ba6b73a1d66edbfc2b8db86e5015b8f6d05aa26164712c5"},"edits":[{"before":"ARTIFACT = dict(id=16973302069, bytes=468822207,\n    sha256=\"09bcc3ba73a47434784130d48d1732ff9992569fab88b6ea505237a8be74ee17\",\n    run_id=49742353136, job_id=153233777252,\n    head_sha=\"d982558cb32dcbcfa798c309dfb609915857b70a\")\n","after":"ARTIFACT = dict(id=17015627367, bytes=507037393,\n    sha256=\"4b273dad90e6989792ff16d008f0a31ff140d3de69e74bd1e4b89776a4c672ff\",\n    run_id=49824833286, job_id=153516834350,\n    head_sha=\"164f6ca7c382509b02ad538d319e21918f1ca9ca\")\n","count":1}],"current":{"bytes":25160,"sha256":"2552cd104db24a55b3ca725eca23d71f02b0108635bd8e04acc5c4c008e13ae9"},"scope":"Only the fixed download artifact identity changes. Complete download function and every source byte outside this constant remain identical; only download() is invoked."},{"path":"tests/typed_triangle_int32_binary_family_v1/transport.py","original":{"bytes":24508,"sha256":"77fb3b15477234f8d15a0cbbfda03fb6ff37c06ef72c5501aaa0b42cf0762421"},"edits":[{"before":"    need(set(roots) == {\"workspace\", \"runner-temp\"}, \"both complete original absolute roots\")\n    expected = {\"workspace\": os.environ[\"GITHUB_WORKSPACE\"], \"runner-temp\": os.environ[\"RUNNER_TEMP\"]}\n    for label, value in roots.items():\n        path = Path(value)\n        need(path.is_absolute() and str(path.resolve(strict=True)) == value\n             and path.is_dir() and str(Path(expected[label]).resolve(strict=True)) == value,\n             \"preserve the exact original absolute root: \" + label)\n","after":"    expected = {\"workspace\": os.environ[\"GITHUB_WORKSPACE\"],\n                \"runner-temp\": os.environ[\"RUNNER_TEMP\"],\n                \"upstream\": str(Path(os.environ[\"GITHUB_WORKSPACE\"]) / \"upstream\")}\n    need(roots == expected and all(Path(value).is_absolute() and str(Path(value)) == value\n                                  for value in roots.values()),\n         \"exact archived three-root provenance; no archive source directory is executed or restored\")\n","count":1}],"current":{"bytes":24468,"sha256":"93f58b20a130c935667037dc90aa0823c5bb7e275ce62c3c446751689227e926"},"scope":"Only the complete exact three-root metadata assertion is adapted to this prior failed artifact. Complete all-member byte/mode/link/TAR parsers are identical; no restoration function is invoked."}]''')
READER_EDIT = json.loads(r'''{"before":"    retained = sorted(path.relative_to(application).as_posix() for path in application.rglob(\"*\")\n        if path.is_file() and path != application / \"report.json\" and not path.name.endswith(\".tmp\"))\n","after":"    retained = [path.relative_to(application).as_posix() for path in sorted(application.rglob(\"*\"))\n        if path.is_file() and path != application / \"report.json\" and not path.name.endswith(\".tmp\")]\n","count":1}''')
SOURCE_BYTES = {}
SOURCE_DERIVATIONS = {}


def need(ok, reason):
    if not ok:
        raise ValueError("saved dtype mismatch diagnostic: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        stream.write(canonical(value) + "\n")


def fixed_sources():
    result = {}
    for relative, expected in SOURCE_PINS.items():
        path = ROOT / relative
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode), "ordinary fixed current source: " + relative)
        raw = path.read_bytes()
        need(identity(raw) == expected and path.read_bytes() == raw,
             "entire fixed current reader source identity: " + relative)
        if relative.endswith(".py"):
            ast.parse(raw, filename=str(path))
        if relative in SOURCE_BYTES:
            need(SOURCE_BYTES[relative] == raw, "all current pure reader source bytes unchanged")
        SOURCE_BYTES[relative] = raw
        result[relative] = dict(**expected, mode=format(stat.S_IMODE(before.st_mode), "04o"))
    return result


def module(relative, name, derived=False):
    raw = SOURCE_BYTES[relative]
    source = raw
    if derived:
        rows = [row for row in DERIVATIONS if row["path"] == relative]
        need(len(rows) == 1 and identity(raw) == rows[0]["original"],
             "complete fixed original helper before its one explicit receiving edit")
        row, positions = rows[0], []
        for edit in row["edits"]:
            old, new = edit["before"].encode(), edit["after"].encode()
            need(edit["count"] == 1 and source.count(old) == 1,
                 "one exact complete original helper scope replacement")
            at = source.index(old)
            positions.append(at)
            source = source[:at] + new + source[at + len(old):]
        need(identity(source) == row["current"], "whole receiving helper identity")
        reverse = source
        for edit, at in reversed(list(zip(row["edits"], positions))):
            old, new = edit["before"].encode(), edit["after"].encode()
            need(reverse[at:at + len(new)] == new, "whole positioned original helper inverse")
            reverse = reverse[:at] + old + reverse[at + len(new):]
        need(reverse == raw, "every byte of the original helper restored")
        SOURCE_DERIVATIONS[relative] = dict(row, complete_inverse=True, positions=positions)
    path = ROOT / relative
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(source, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(path.read_bytes() == raw, "loading a fixed current module never alters its source")
    return value


def verify_metadata(value, expected):
    need(value["id"] == expected["id"] and value["size_in_bytes"] == expected["bytes"]
         and value["digest"] == "sha256:" + expected["sha256"] and value["expired"] is False
         and value["workflow_run"]["id"] == expected["run_id"]
         and value["workflow_run"]["head_sha"] == expected["head_sha"],
         "exact complete official metadata for the fixed prior artifact")
    if "name" in expected:
        need(value["name"] == expected["name"], "exact failed producer artifact name")


def complete_archive(zip_path, metadata_path, expected, output, helper, selector, tar_sha=None):
    """All ZIP bytes; all TAR headers/modes/data/links/padding; then selected DATA."""
    need(not output.exists(), "fresh complete archive diagnostic directory")
    output.mkdir(parents=True)
    original_zip = helper.digest_file(zip_path)
    need(original_zip == {key: expected[key] for key in ("bytes", "sha256")},
         "entire original downloaded or nested ZIP identity")
    metadata_raw = metadata_path.read_bytes()
    metadata = json.loads(metadata_raw)
    verify_metadata(metadata, expected)
    payloads, inventory = {}, {}
    with zipfile.ZipFile(zip_path, "r") as bundle:
        infos = bundle.infolist()
        need(len(infos) == 3 and {row.filename for row in infos} ==
             {"native-evidence.tar", "manifest.json", "SHA256SUMS"},
             "complete original ZIP triplet without duplicate or omitted members")
        for info in infos:
            helper.normalized(info.filename)
            mode = (info.external_attr >> 16) & 0xffff
            need(not info.is_dir() and not stat.S_ISLNK(mode) and not info.flag_bits & 1,
                 "ordinary unencrypted complete ZIP member")
            bound = 64 << 30 if info.filename == "native-evidence.tar" else 256 << 20
            need(0 < info.file_size <= bound, "complete bounded original ZIP entry")
            inventory[info.filename] = dict(bytes=info.file_size,
                compressed_bytes=info.compress_size, CRC=info.CRC, mode=mode)
            if info.filename != "native-evidence.tar":
                with bundle.open(info) as stream:
                    raw = stream.read(bound + 1)
                    need(len(raw) == info.file_size and stream.read(1) == b"",
                         "all metadata bytes and ZIP CRC consumed through EOF")
                payloads[info.filename] = raw
                inventory[info.filename]["sha256"] = identity(raw)["sha256"]
        manifest_raw = payloads["manifest.json"]
        manifest = json.loads(manifest_raw)
        need(manifest["archive"]["path"] == "native-evidence.tar"
             and manifest["archive"]["size"] == inventory["native-evidence.tar"]["bytes"],
             "whole original TAR extent agrees with ZIP directory")
        if tar_sha is not None:
            need(manifest["archive"]["sha256"] == tar_sha, "exact officially retained failed TAR digest")
        need(payloads["SHA256SUMS"] == (manifest["archive"]["sha256"] + "  native-evidence.tar\n"
             + identity(manifest_raw)["sha256"] + "  manifest.json\n").encode("ascii"),
             "whole original manifest and TAR checksum list")
        roots, members = helper.roots_and_members(manifest, "join-pure-readback")
        whole = helper.parse_tar(bundle, manifest, members)
        requested = selector(members)
        selected = helper.select(bundle, manifest, members, output, requested)
        need(whole == dict(bytes=manifest["archive"]["size"], sha256=manifest["archive"]["sha256"]),
             "both complete archive passes retain the exact original TAR")
    need(helper.digest_file(zip_path) == original_zip and metadata_path.read_bytes() == metadata_raw,
         "entire ZIP and official metadata remain unchanged after both full passes")
    for name, row in selected.items():
        need(helper.digest_file(Path(row["path"])) == {key: row[key] for key in ("bytes", "sha256")}
             and row["original_mode"] == int(members[name]["mode"], 8),
             "every selected complete data file reread with its original archive mode recorded")
    for name, raw in payloads.items():
        (output / name).write_bytes(raw)
    (output / "official-artifact.json").write_bytes(metadata_raw)
    report = dict(schema="heptatorch.public-dtype.failed-artifact.data-inspection.v1",
        status="PASS_COMPLETE_ORIGINAL_ARTIFACT_BYTES_ONLY", artifact=expected,
        complete_zip=original_zip, complete_tar=whole, complete_manifest=identity(manifest_raw),
        official_metadata=identity(metadata_raw), complete_zip_members=inventory,
        complete_member_count=len(members), complete_original_member_inventory=members,
        original_source_roots=roots, original_requested_inputs=manifest["requested_inputs"],
        original_missing_inputs=manifest["missing_inputs"], selected=selected,
        every_original_member_bytes_modes_and_links_verified=True,
        all_header_padding_and_trailing_TAR_bytes_verified=True,
        original_physical_inodes_not_relabelled=True, source_or_native_restoration=False,
        archived_code_executed=False, native_executed=False, actual_Torch_executed=False)
    dump(output / "archive-report.json", report)
    return report


def selected_members(members):
    required = {APP + "report.json", RUN + "source-preflight.json"}
    required.update("workspace/" + path for path in ORIGINAL_FIXED_SOURCES)
    required.add("workspace/tools/current_runtime/public_dtype_argument_runtime_v1/build.py")
    need(required <= set(members), "complete actual producer, source preflight and all original fixed sources")
    wanted = {name for name, row in members.items() if row["kind"] == "file" and (
        name.startswith(APP) or name.startswith("workspace/") or name.startswith("upstream/")
        or name == RUN + "source-preflight.json")}
    need(required <= wanted, "every required saved source/result is an ordinary file")
    requested = set()
    for name in wanted:
        row = members[name]
        requested.add(row.get("hardlink_to", name))
    need(all(members[name]["kind"] == "file" and "hardlink_to" not in members[name]
             for name in requested), "complete selected original file payloads including hardlink origins")
    return sorted(requested)


def data(archive, name):
    members = archive["complete_original_member_inventory"]
    need(name in members and members[name]["kind"] == "file", "entire saved ordinary file: " + name)
    row = members[name]
    source = row.get("hardlink_to", name)
    need(source in archive["selected"], "complete selected original payload: " + source)
    selected = archive["selected"][source]
    raw = Path(selected["path"]).read_bytes()
    need(identity(raw) == dict(bytes=row["size"], sha256=row["sha256"])
         and identity(raw) == {key: selected[key] for key in ("bytes", "sha256")},
         "every saved data byte agrees with its complete original archive record")
    return raw


def data_json(archive, name):
    return json.loads(data(archive, name))


def source_member(archive, absolute):
    value = PurePosixPath(absolute)
    roots = archive["original_source_roots"]
    matches = [(label, PurePosixPath(root)) for label, root in roots.items()
               if value.is_relative_to(PurePosixPath(root))]
    need(matches, "complete source preflight input belongs to one original archived root: " + absolute)
    label, root = max(matches, key=lambda pair: len(pair[1].parts))
    return label + "/" + value.relative_to(root).as_posix()


def source_proof(archive, producer):
    old = {path: data(archive, "workspace/" + path) for path in ORIGINAL_FIXED_SOURCES}
    for path, expected in ORIGINAL_FIXED_SOURCES.items():
        need(identity(old[path]) == expected, "entire fixed original source identity: " + path)
    reader_path = "tests/public_dtype_arguments_v1/readback.py"
    builder_path = "tools/current_runtime/public_dtype_argument_runtime_v1/build.py"
    before, after = (READER_EDIT[key].encode() for key in ("before", "after"))
    current_reader = SOURCE_BYTES[reader_path]
    need(READER_EDIT["count"] == 1 and old[reader_path].count(before) == 1
         and current_reader.count(after) == 1
         and old[reader_path].replace(before, after) == current_reader
         and current_reader.replace(after, before) == old[reader_path],
         "complete old reader recovered by the one exact two-line ordering correction")
    producer_source = data(archive, "workspace/" + builder_path)
    need(producer_source == SOURCE_BYTES[builder_path], "entire actual producer source remains unchanged")
    ledger_path = "tests/public_dtype_arguments_v1/source-edits.json"
    old_ledger, new_ledger = json.loads(old[ledger_path]), json.loads(SOURCE_BYTES[ledger_path])
    corrected = json.loads(old[ledger_path])
    corrected["current"][reader_path] = identity(current_reader)
    correction = corrected["complete_call_interface_corrections"][reader_path]
    correction["current"] = identity(current_reader)
    correction["edits"].append(READER_EDIT)
    need(canonical(corrected) == canonical(new_ledger), "complete source ledger changes only the reader fact and full inverse")
    check_path = "tests/public_dtype_arguments_v1/check.py"
    check_edit = dict(before='LEDGER_SHA = "' + identity(old[ledger_path])["sha256"] + '"',
        after='LEDGER_SHA = "' + identity(SOURCE_BYTES[ledger_path])["sha256"] + '"', count=1)
    a, b = check_edit["before"].encode(), check_edit["after"].encode()
    need(old[check_path].count(a) == 1 and old[check_path].replace(a, b) == SOURCE_BYTES[check_path],
         "complete source checker changes only its full ledger pin")
    inverse_path = "tests/public_dtype_arguments_v1/host-adapter-check-edits.json"
    updated = json.loads(old[inverse_path])
    updated["current"] = identity(SOURCE_BYTES[check_path])
    updated["edits"].append(check_edit)
    need(canonical(updated) == canonical(json.loads(SOURCE_BYTES[inverse_path])),
         "complete checker inverse retains all old edits and appends the one source-ledger pin")
    workflow_path = ".github/workflows/hia-public-dtype-arguments.yml"
    old_workflow, new_workflow = old[workflow_path].decode(), SOURCE_BYTES[workflow_path].decode()
    def pins(text, name):
        rows = re.findall(r"^          " + name + r" = (\{[^\n]+\})$", text, re.M)
        need(len(rows) == 1, "one complete workflow source pin map: " + name)
        return json.loads(rows[0])
    source_maps = {}
    archived_sources = {}
    for name, count in (("pins", 39), ("shared_pins", 9), ("argument_pins", 26)):
        mapping = pins(old_workflow, name)
        need(len(mapping) == count, "entire original source population: " + name)
        source_maps[name] = mapping
        for path, digest in mapping.items():
            raw = data(archive, "workspace/" + path)
            need(identity(raw)["sha256"] == digest, "all archived original complete source bytes: " + path)
            archived_sources[path] = identity(raw)
        if name != "argument_pins":
            need(mapping == pins(new_workflow, name), "all original scalar/shared pins remain byte-bound")
    current_pins = pins(new_workflow, "argument_pins")
    changed = [path for path in source_maps["argument_pins"]
               if current_pins.get(path) != source_maps["argument_pins"][path]]
    expected_changed = {reader_path, check_path, ledger_path, inverse_path}
    need(set(current_pins) == set(source_maps["argument_pins"]) and set(changed) == expected_changed
         and all(current_pins[path] == identity(SOURCE_BYTES[path])["sha256"] for path in changed),
         "exact four current pin changes and no source removed")
    old_line = re.findall(r"^          argument_pins = \{[^\n]+\}\n", old_workflow, re.M)
    new_line = re.findall(r"^          argument_pins = \{[^\n]+\}\n", new_workflow, re.M)
    need(len(old_line) == len(new_line) == 1
         and old_workflow.replace(old_line[0], new_line[0]) == new_workflow,
         "whole live workflow changes only the complete argument source pin line")
    workflow_inverse_path = "tests/public_dtype_arguments_v1/workflow-edits.json"
    updated = json.loads(old[workflow_inverse_path])
    updated["current"] = identity(SOURCE_BYTES[workflow_path])
    updated["edits"].append(dict(before=old_line[0], after=new_line[0], count=1))
    need(canonical(updated) == canonical(json.loads(SOURCE_BYTES[workflow_inverse_path])),
         "whole workflow inverse preserves every original edit")
    preflight = data_json(archive, RUN + "source-preflight.json")
    need(canonical(preflight) == canonical(producer["source_preflight"])
         and preflight["status"] == "PASS_COMPLETE_NATIVE_ARGUMENT_RUNTIME_SOURCE_ONLY",
         "complete actual producer/source step preflight results agree without a field projection")
    registered = {}
    for absolute, expected in preflight["inputs"].items():
        name = source_member(archive, absolute)
        raw = data(archive, name)
        need(identity(raw) == expected, "every complete actual registered source preflight input")
        registered[absolute] = dict(archive_member=name, **identity(raw))
    return dict(original_fixed_sources=ORIGINAL_FIXED_SOURCES,
        current_fixed_sources={path: SOURCE_PINS[path] for path in ORIGINAL_FIXED_SOURCES},
        exact_complete_reader_edit=READER_EDIT, whole_original_reader_inverse=True,
        complete_producer_source=identity(producer_source), complete_workflow_pin_maps=source_maps,
        complete_archived_pinned_sources=archived_sources, complete_registered_source_inputs=registered,
        complete_actual_source_preflight=preflight, changed_current_pins=changed,
        complete_live_reader_executed=False, source_preflight_reexecuted=False)


def application_data(archive):
    members = archive["complete_original_member_inventory"]
    rows = {name: row for name, row in members.items() if name.startswith(APP)}
    need(rows and all(row["kind"] in ("file", "directory") for row in rows.values()),
         "every application member is an explicit directory or full file; no symlink is ignored")
    for name, row in rows.items():
        if row["kind"] == "file" and "hardlink_to" in row:
            target = Path(archive["selected"][APP + "report.json"]["path"]).parent
            path = target / name[len(APP):]
            need(not path.exists(), "fresh ordinary data copy for each authenticated original hardlink")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data(archive, name))
    application = Path(archive["selected"][APP + "report.json"]["path"]).parent
    expected = {name[len(APP):] for name, row in rows.items() if row["kind"] == "file"}
    actual = {path.relative_to(application).as_posix() for path in application.rglob("*") if path.is_file()}
    need(actual == expected and not any(path.is_symlink() for path in application.rglob("*")),
         "complete application data copies contain every original file and no added or omitted file")
    return application, rows


def retained_assignment(source, name):
    tree = ast.parse(source, filename=name)
    found = [node for node in ast.walk(tree) if isinstance(node, ast.Assign)
             and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
             and node.targets[0].id == "retained"]
    need(len(found) == 1, "one complete fixed reader inventory assignment")
    node = found[0]
    lines = source.splitlines(keepends=True)
    raw = b"".join(lines[node.lineno - 1:node.end_lineno])
    return node, raw


def producer_inventory(source, name):
    tree = ast.parse(source, filename=name)
    matches = []
    for parent in ast.walk(tree):
        body = getattr(parent, "body", None)
        if not isinstance(body, list):
            continue
        for index, node in enumerate(body):
            if (isinstance(node, ast.Assign) and len(node.targets) == 1
                    and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "retained"):
                matches.append(body[index:index + 3])
    need(len(matches) == 1 and len(matches[0]) == 3
         and isinstance(matches[0][1], ast.For) and isinstance(matches[0][2], ast.Assign),
         "one entire original producer initialization, loop and final report assignment")
    nodes = matches[0]
    lines = source.splitlines(keepends=True)
    raw = b"".join(lines[nodes[0].lineno - 1:nodes[-1].end_lineno])
    expected = (
        '        retained = []\n'
        '        for path in sorted(output.rglob("*")):\n'
        '            if path.is_file() and path != output / "report.json" and not path.name.endswith(".tmp"):\n'
        '                inputs.read(path)\n'
        '                retained.append(path.relative_to(output).as_posix())\n'
        '        report["complete_retained_artifact_paths"] = retained\n').encode()
    need(raw == expected, "all complete original producer inventory statements, filters and full reads")
    return nodes, raw


def ordered_differences(expected, actual):
    return [dict(index=index, recorded=expected[index] if index < len(expected) else None,
                 evaluated=actual[index] if index < len(actual) else None)
            for index in range(max(len(expected), len(actual)))
            if index >= len(expected) or index >= len(actual) or expected[index] != actual[index]]


def inventory(archive, producer):
    application, members = application_data(archive)
    recorded = producer["complete_retained_artifact_paths"]
    need(type(recorded) is list and recorded and all(type(path) is str and path
         and str(PurePosixPath(path)) == path and not PurePosixPath(path).is_absolute()
         and all(part not in (".", "..") for part in PurePosixPath(path).parts) for path in recorded),
         "the complete recorded inventory consists of exact original relative paths")
    reader_path = "tests/public_dtype_arguments_v1/readback.py"
    current = SOURCE_BYTES[reader_path]
    original = current.replace(READER_EDIT["after"].encode(), READER_EDIT["before"].encode())
    need(original == data(archive, "workspace/" + reader_path),
         "old assignment derives from fixed current repository source and equals all archived reader bytes")
    original_node, original_statement = retained_assignment(original, reader_path + ":original")
    current_node, current_statement = retained_assignment(current, reader_path + ":corrected")
    need(original_statement == READER_EDIT["before"].encode()
         and current_statement == READER_EDIT["after"].encode(),
         "both complete inventory expressions are exactly the admitted correction")
    class DataInputs:
        def __init__(self):
            self.reads = {}
        def read(self, path):
            relative = path.relative_to(application).as_posix()
            row = members[APP + relative]
            raw = path.read_bytes()
            byte_fact = identity(raw)
            need(byte_fact == dict(bytes=row["size"], sha256=row["sha256"]),
                 "producer inventory rereads every selected full file")
            fact = dict(**byte_fact, mode=int(row["mode"], 8))
            need(relative not in self.reads, "each full inventory file is visited once")
            self.reads[relative] = fact
            return raw
    inputs = DataInputs()
    producer_path = "tools/current_runtime/public_dtype_argument_runtime_v1/build.py"
    producer_nodes, producer_statement = producer_inventory(SOURCE_BYTES[producer_path], producer_path)
    environment = {"__builtins__": {"sorted": sorted}, "output": application,
                   "inputs": inputs, "report": {}}
    exec(compile(ast.Module(body=producer_nodes, type_ignores=[]), producer_path + ":inventory-only",
                 "exec", dont_inherit=True, optimize=0), environment)
    produced = environment["report"]["complete_retained_artifact_paths"]
    evaluated = {}
    for label, node in (("original_reader", original_node), ("corrected_reader", current_node)):
        namespace = {"__builtins__": {"sorted": sorted}, "application": application}
        exec(compile(ast.Module(body=[node], type_ignores=[]), reader_path + ":" + label + "-inventory-only",
                     "exec", dont_inherit=True, optimize=0), namespace)
        evaluated[label] = namespace["retained"]
    all_files = {name[len(APP):]: dict(bytes=row["size"], sha256=row["sha256"], mode=int(row["mode"], 8))
                 for name, row in members.items() if row["kind"] == "file"}
    filtered = {path: fact for path, fact in all_files.items()
                if path != "report.json" and not PurePosixPath(path).name.endswith(".tmp")}
    by_components = sorted(filtered, key=PurePosixPath)
    by_string = sorted(filtered)
    need(produced == by_components and evaluated["corrected_reader"] == by_components
         and evaluated["original_reader"] == by_string and inputs.reads == filtered,
         "complete actual data evaluates both exact source orders and all producer full-file reads")
    positions = {}
    for index, path in enumerate(recorded):
        positions.setdefault(path, []).append(index)
    duplicates = {path: values for path, values in positions.items() if len(values) != 1}
    recorded_set, actual_set = set(recorded), set(filtered)
    missing = sorted(recorded_set - actual_set)
    extra = sorted(actual_set - recorded_set)
    original_differences = ordered_differences(recorded, evaluated["original_reader"])
    corrected_differences = ordered_differences(recorded, evaluated["corrected_reader"])
    producer_differences = ordered_differences(recorded, produced)
    original_root = archive["original_source_roots"]["runner-temp"] + "/hia-public-dtype-arguments/application/"
    input_differences = []
    for relative, fact in filtered.items():
        declared = producer["inputs"].get(original_root + relative)
        if declared != fact:
            input_differences.append(dict(path=relative, recorded_input=declared, actual_complete_file=fact))
    only_order = (not missing and not extra and not duplicates and not input_differences
                  and not corrected_differences and not producer_differences and bool(original_differences))
    return dict(schema="heptatorch.public-dtype.saved-retained-inventory.v1",
        status=("CONFIRMED_COMPLETE_INVENTORY_ORDER_ONLY" if only_order else
                "COMPLETE_DIAGNOSTIC_WITH_UNRESOLVED_INVENTORY_DIFFERENCES"),
        original_failed_run=ARTIFACT["run_id"], original_failure_reclassified=False,
        application_file_count=len(all_files), excluded_original_report_paths=["report.json"],
        excluded_original_tmp_suffix_paths=sorted(path for path in all_files if PurePosixPath(path).name.endswith(".tmp")),
        recorded_path_count=len(recorded), actual_retained_file_count=len(filtered),
        complete_recorded_producer_order=recorded, complete_evaluated_producer_order=produced,
        complete_evaluated_original_reader_order=evaluated["original_reader"],
        complete_evaluated_corrected_reader_order=evaluated["corrected_reader"],
        recorded_duplicate_paths=duplicates, missing_recorded_paths=missing, unrecorded_actual_paths=extra,
        every_original_reader_order_difference=original_differences,
        every_corrected_reader_order_difference=corrected_differences,
        every_producer_order_difference=producer_differences,
        every_recorded_input_identity_difference=input_differences,
        complete_retained_file_identities=filtered, complete_producer_inventory_reads=inputs.reads,
        complete_source_statements=dict(producer=producer_statement.decode(),
            original_reader=original_statement.decode(), corrected_reader=current_statement.decode()),
        statement_sources=dict(producer=identity(SOURCE_BYTES[producer_path]),
            original_reader=identity(original), corrected_reader=identity(current)),
        original_exact_ordered_list_predicate_preserved=True, no_extra_path_ignored=True,
        only_fixed_repository_inventory_statements_evaluated=True,
        complete_producer_executed=False, complete_live_reader_executed=False,
        archived_code_executed=False, native_executed=False, actual_Torch_executed=False,
        historical_device_inode_fields_not_relabelled=True, public_API_qualified=False)


def package_source():
    path = ROOT / "reports/public_dtype_retained_paths_v1/inventory-source-inverses.json"
    raw = path.read_bytes()
    ledger = json.loads(raw)
    own = Path(__file__).read_bytes()
    need(ledger["schema"] == "heptatorch.public-dtype.saved-inventory.source-inverses.v1"
         and ledger["source_pins"] == SOURCE_PINS and ledger["derivations"] == DERIVATIONS
         and ledger["diagnostic"] == identity(own), "complete fixed diagnostic and helper source ledger")
    record = ledger["complete_diagnostic_inverse"]
    original = record["original_text"].encode()
    need(identity(original) == record["original"]
         and record["original"] == dict(bytes=43505,
             sha256="91c1f863bdb194b1b61cd853df9430ea726f77b48bc5160d62116e5565649855"),
         "the complete previously published saved-data diagnostic is the frozen source input")
    current, positions = original, []
    for edit in record["edits"]:
        before, after = edit["before"].encode(), edit["after"].encode()
        need(edit["count"] == 1 and current.count(before) == 1, "one complete diagnostic source edit")
        position = current.index(before)
        positions.append(position)
        current = current[:position] + after + current[position + len(before):]
    need(current == own and identity(current) == record["current"], "all new diagnostic bytes derive from complete original source")
    positioned, global_reverse = current, current
    for edit, position in reversed(list(zip(record["edits"], positions))):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(positioned[position:position + len(after)] == after
             and global_reverse.count(after) == 1, "complete positional and global inverse scopes")
        positioned = positioned[:position] + before + positioned[position + len(after):]
        global_reverse = global_reverse.replace(after, before)
    need(positioned == global_reverse == original, "both complete inverses recover every original source byte")
    def definitions(source):
        lines = source.splitlines(keepends=True)
        return {node.name: b"".join(lines[node.lineno - 1:node.end_lineno])
                for node in ast.parse(source).body if isinstance(node, ast.FunctionDef)}
    old_functions, new_functions = definitions(original), definitions(own)
    for name, expected in record["unchanged_complete_functions"].items():
        need(old_functions[name] == new_functions[name] and identity(new_functions[name]) == expected,
             "entire original complete archive/source helper unchanged: " + name)
    need(Path(__file__).read_bytes() == own and path.read_bytes() == raw,
         "whole diagnostic and source ledger remain stable")
    return dict(diagnostic=identity(own), complete_source_ledger=identity(raw),
        whole_original_inverse=True, whole_position_inverse=True, whole_global_inverse=True,
        edits=len(record["edits"]), unchanged_complete_helpers=record["unchanged_complete_functions"])


def historical_failure():
    prefix = "reports/public_dtype_retained_paths_v1/"
    jobs = json.loads(SOURCE_BYTES[prefix + "jobs.json"])
    selected = [job for job in jobs["jobs"] if job["id"] == ARTIFACT["job_id"]]
    need(len(selected) == 1, "one complete official original job")
    job = selected[0]
    stages = {row["number"]: row for row in job["steps"]}
    need(job["run_id"] == ARTIFACT["run_id"] and job["head_sha"] == ARTIFACT["head_sha"]
         and job["conclusion"] == "failure" and stages[14]["conclusion"] == "success"
         and stages[15]["conclusion"] == "failure",
         "original native/public producer succeeded while the original final reader failed")
    metadata = json.loads(SOURCE_BYTES[prefix + "artifacts.json"])
    found = [row for row in metadata["artifacts"] if row["id"] == ARTIFACT["id"]]
    need(len(found) == 1, "one complete original officially retained artifact")
    verify_metadata(found[0], ARTIFACT)
    log = SOURCE_BYTES[prefix + "job153516834350.log"].decode()
    records = []
    for line in log.splitlines():
        _, separator, value = line.partition("Z ")
        if separator and value.startswith("{") and value.endswith("}"):
            records.append(json.loads(value))
    producer = [row for row in records if row.get("status") ==
                "PASS_COMPLETE_NATIVE_DTYPE_ARGUMENT_RUNTIME_AND_BOUNDED_PUBLIC_BRIDGE"]
    archived = [row for row in records if row.get("status") == "PASS_COMPLETE_MODE_PRESERVING_ARCHIVE_READBACK"]
    need(len(records) == 32 and len(producer) == len(archived) == 1
         and producer[0] == dict(status="PASS_COMPLETE_NATIVE_DTYPE_ARGUMENT_RUNTIME_AND_BOUNDED_PUBLIC_BRIDGE",
            actual_bridge_native_calls=723732, actual_foreign_scalar_calls=538752,
            actual_public_bridge_cases=60372, pure_HIA_CPython_frontend_qualified=False)
         and archived[0]["archive_sha256"] == TAR_SHA256 and archived[0]["members"] == 3415
         and archived[0]["full_payload_bytes"] == 995598862,
         "all complete official JSON records and exact successful producer/archive observations")
    need('line 267, in qualify' in log
         and 'need(retained == report["complete_retained_artifact_paths"],' in log
         and "ValueError: every original/new source, object, library, child, raw word, map and observation file retained" in log,
         "exact original final-reader inventory rejection remains recorded")
    return dict(complete_official_jobs=jobs, complete_official_artifacts=metadata,
        complete_official_log=identity(SOURCE_BYTES[prefix + "job153516834350.log"]),
        complete_lossless_official_log_JSON_records=records,
        producer_status=producer[0], original_job_conclusion="failure",
        original_reader_conclusion="failure", original_failure_reclassified=False,
        complete_archive_observation=archived[0])


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated asserted Python -I -S -B")
    need(os.environ["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch",
         "fixed project read-only saved-inventory diagnostic")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh saved-data diagnostic output")
    output.mkdir(parents=True)
    fixed = fixed_sources()
    package = package_source()
    history = historical_failure()
    helper = module("tests/typed_triangle_int32_binary_family_v1/transport.py",
                    "dtype_retained_complete_three_root_archive_reader", derived=True)
    downloader = module("tests/public_dtype_sysv_v1/reference.py",
                        "dtype_retained_fixed_artifact_download_only", derived=True)
    download = output / "download"
    download.mkdir()
    downloader.download(download)
    outer = complete_archive(download / "artifact.zip", download / "artifact-metadata.json",
        ARTIFACT, output / "original-artifact", helper, selected_members, TAR_SHA256)
    need(outer["complete_member_count"] == 3415, "every original archived member agrees with the official full archive record")
    producer_raw = data(outer, APP + "report.json")
    producer = json.loads(producer_raw)
    need(producer["status"] == "PASS_COMPLETE_NATIVE_DTYPE_ARGUMENT_RUNTIME_AND_BOUNDED_PUBLIC_BRIDGE"
         and producer["actual_foreign_scalar_calls"] == 538752
         and producer["actual_bridge_native_calls"] == 723732
         and producer["actual_public_bridge_cases"] == 60372
         and producer["native_compiler_executed"] is True and producer["cold_builds"] == 2,
         "complete saved actual producer result and both full observed native/public populations")
    final_member = RUN + "qualification.json"
    need(final_member not in outer["complete_original_member_inventory"],
         "no final reader qualification output is invented after the original recorded failure")
    source = source_proof(outer, producer)
    result = inventory(outer, producer)
    dump(output / "complete-retained-inventory.json", result)
    dump(output / "complete-original-producer-report.json", producer)
    dump(output / "complete-original-source-provenance.json", source)
    dump(output / "complete-original-job-evidence.json", history)
    need(package_source() == package and fixed_sources() == fixed,
         "all fixed diagnostic/source/input bytes remain unchanged")
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "no current or retained Torch module is imported")
    report = dict(schema="heptatorch.public-dtype.saved-retained-inventory-diagnostic.v1",
        status=("PASS_COMPLETE_SAVED_RETAINED_INVENTORY_ORDER_DIAGNOSTIC"
                if result["status"] == "CONFIRMED_COMPLETE_INVENTORY_ORDER_ONLY" else
                "COMPLETE_SAVED_INVENTORY_DIAGNOSTIC_WITH_UNRESOLVED_DIFFERENCES"),
        artifact=ARTIFACT, original_job_conclusion="failure", original_reader_conclusion="failure",
        original_failure_reclassified=False, original_producer_report=identity(producer_raw),
        original_producer_status=producer["status"], original_final_reader_output_present=False,
        complete_archive_report=identity((output / "original-artifact/archive-report.json").read_bytes()),
        complete_inventory_report=identity((output / "complete-retained-inventory.json").read_bytes()),
        complete_source_provenance=identity((output / "complete-original-source-provenance.json").read_bytes()),
        complete_official_job_evidence=identity((output / "complete-original-job-evidence.json").read_bytes()),
        source_package=package, fixed_current_sources=fixed, complete_helper_derivations=SOURCE_DERIVATIONS,
        complete_archive_members=outer["complete_member_count"],
        recorded_paths=result["recorded_path_count"], actual_retained_files=result["actual_retained_file_count"],
        original_reader_order_differences=len(result["every_original_reader_order_difference"]),
        corrected_reader_order_differences=len(result["every_corrected_reader_order_difference"]),
        missing_recorded_paths=result["missing_recorded_paths"], unrecorded_actual_paths=result["unrecorded_actual_paths"],
        all_ZIP_TAR_manifest_members_and_payloads_read=True, every_retained_path_and_file_read=True,
        exact_complete_ordered_inventory_predicate_preserved=True, all_order_differences_retained=True,
        original_physical_inodes_not_relabelled=True, complete_live_reader_recheck="NOT_EXECUTED",
        original_source_preflight_reexecuted=False, retained_producer_executed=False,
        archived_code_executed=False, native_executed=False, actual_Torch_executed=False,
        public_API_qualified=False, full_PyTorch_rewrite_complete=False)
    dump(output / "diagnostic.json", report)
    print(canonical(dict(event="COMPLETE_SAVED_RETAINED_INVENTORY_DIAGNOSTIC", **report)), flush=True)
    print(canonical(dict(event="ALL_RECORDED_AND_CURRENT_INVENTORY_DIFFERENCES",
        original_reader=result["every_original_reader_order_difference"],
        corrected_reader=result["every_corrected_reader_order_difference"],
        producer=result["every_producer_order_difference"],
        recorded_duplicates=result["recorded_duplicate_paths"],
        missing_recorded_paths=result["missing_recorded_paths"],
        unrecorded_actual_paths=result["unrecorded_actual_paths"],
        input_identities=result["every_recorded_input_identity_difference"])), flush=True)
    need(result["status"] == "CONFIRMED_COMPLETE_INVENTORY_ORDER_ONLY",
         "all saved paths and identities must agree; only the original reader ordering may differ")


if __name__ == "__main__":
    main()
