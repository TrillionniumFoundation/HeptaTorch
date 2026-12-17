#!/usr/bin/env python3
"""Preserve every new complete-96 numerical record with explicit upstream dependencies."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import zipfile

CHUNK = 1 << 20
REPORTS = {
    "actual-reference96/report.json": (61841, "78ff0cec5058eeeb642309f8a5b40145a5e402e295c94f34c60508ff3f928c7e"),
    "native96/coordinator-report.json": (38106, "d93fa54988dae3d4719fcb9c492478ea36021868feb7c139f7037b19265173c0"),
    "native96-complete-pure/coordinator-report.json": (23438, "1e02534cf4d3b63075b61013c6db67f9a5955be046a4e78ae975a49eea2c639f"),
    "execution-report.json": (33048, "3f76d88be1381bcd6d48d0ed5dabd56e34e1fa1a5df045277ef2b9601a1dff6d"),
}

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(path):
    value = path.lstat()
    need(stat.S_ISREG(value.st_mode) and value.st_nlink == 1, "ordinary single-link file: " + str(path))
    return [value.st_dev, value.st_ino, value.st_size, value.st_mode, value.st_mtime_ns, value.st_ctime_ns]

def digest(path):
    before = identity(path)
    with path.open("rb") as stream:
        value = hashlib.file_digest(stream, "sha256").hexdigest()
    need(identity(path) == before, "stable entire input: " + str(path))
    return dict(bytes=before[2], sha256=value, mode=stat.S_IMODE(before[3]), identity=before)

def small(path):
    value = digest(path)
    return {key: value[key] for key in ("bytes", "sha256")}

def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def write_json(path, value):
    with path.open("xb") as stream:
        stream.write(json_bytes(value))

def walk(root, excluded=()):
    out = []
    for directory, dirs, files in os.walk(root, followlinks=False):
        at = Path(directory)
        kept = []
        for name in sorted(dirs):
            child = at / name
            need(not child.is_symlink(), "no directory symlink in complete capture")
            if child not in excluded:
                kept.append(name)
        dirs[:] = kept
        for name in sorted(files):
            child = at / name
            identity(child)
            out.append(child)
    return sorted(out)

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated unoptimized preservation")
    root = args.root.resolve(strict=True)
    execution = root / "execution-v1"
    repo = root / "HeptaTorch"
    output = args.output.absolute()
    output.mkdir(exist_ok=False)
    need(shutil.disk_usage(root).free >= 25 * (1 << 30), "complete original 25 GiB floor")
    config = json.loads((root / "desktop-complete96-v5-config.json").read_bytes())
    for relative, (size, sha) in REPORTS.items():
        need(small(execution / relative) == dict(bytes=size, sha256=sha),
             "whole actual final report: " + relative)
    pipeline = json.loads((execution / "execution-report.json").read_bytes())
    native = json.loads((execution / "native96/coordinator-report.json").read_bytes())
    pure = json.loads((execution / "native96-complete-pure/coordinator-report.json").read_bytes())
    reference = json.loads((execution / "actual-reference96/report.json").read_bytes())
    need(pipeline["status"] == "PASS_COMPLETE_ORIGINAL_REFERENCE_AND_2776_NATIVE96_AND_PURE"
         and pipeline["complete_reference_qualified"] and pipeline["native96_qualified"]
         and pipeline["complete_raw_replay_qualified"]
         and not pipeline["prior_physical_qualification_transferred"]
         and not pipeline["full_pytorch_rewrite_complete"], "actual final complete qualification and scope")
    need(native["frames"] == pure["frames"] == 5232 and native["owners"] == pure["owners"] == 7152
         and native["complete_logical_owner_bytes"] == pure["complete_logical_owner_bytes"] == 4999419648,
         "same complete numerical and physical Owner population")
    need(native["source"] == pure["source"] == config["source_sha256"]
         and native["native"] == pure["native"] == config["native_sha256"]
         and pure["cases"] == 96 and pure["children_started_by_pure_reader"] == 0
         and not pure["Torch_executed"] and not pure["actual_native_executed"],
         "same complete fixed ELF, with zero pure numerical children")
    need(reference["installation_files"] == 17467 and reference["wheel_members"] == 12567
         and reference["entire_before_after_custody_equal"]
         and reference["complete_source_inputs_unchanged"] and reference["new_physical_environment"]
         and not reference["old_actual_or_native_PASS_transferred"], "complete new actual reference")
    for name, receipt in pipeline["processes"].items():
        need(receipt["exit_code"] == 0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
             and receipt["stderr_bytes"] == 0 and not receipt["forced_cleanup"]
             and not receipt["running_descendants_after_cleanup"], "whole actual process: " + name)
        directory = execution / (name + "-process")
        need(json.loads((directory / "runner.json").read_bytes()) == receipt, "entire persisted process receipt")
        for channel in ("stdout", "stderr"):
            need(small(directory / ("runner." + channel)) ==
                 dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]),
                 "complete process stream: " + name + "/" + channel)
    resources = execution / "native96-complete-pure/pure96-v1/complete-case-resource-observations.jsonl"
    need(small(resources) == dict(bytes=1249791,
         sha256="0aad3d877737423616e87b748d00e0405a41443e603fe552936b8233b3632ea2"), "whole resource stream")
    rows = [json.loads(line) for line in resources.read_bytes().splitlines()]
    phases = ["case-start", "all-original-finish-predicates-passed", "only-checked-byte-cache-released"]
    need(len(rows) == 288, "every complete case resource observation")
    for index in range(96):
        group = rows[index * 3:index * 3 + 3]
        need([row["phase"] for row in group] == phases
             and all(row["case"] == "case-%04d" % index for row in group), "ordered complete-case cleanup")
    peak = max(row["resources"]["maximum_rss_kib"] for row in rows)
    need(peak == pure["maximum_replay_rss_kib"] == 397104, "actual bounded replay maximum RSS")
    del rows
    source_inputs = json.loads((execution / "complete-source-inputs.json").read_bytes())
    for name, expected in source_inputs.items():
        actual = digest(Path(name))
        need(actual == {key: expected[key] for key in actual} and expected["nlink"] == 1,
             "every frozen executed producer and physical identity")
    environment = execution / "complete-environment/environment"
    private = environment / "private"
    manifest = json.loads((environment / "complete-private-manifest.json").read_bytes())
    need(len(manifest) == 17467, "all original private manifest members")
    private_paths = walk(private)
    need({p.relative_to(private).as_posix() for p in private_paths} == set(manifest),
         "whole original private path census with no omitted or extra member")
    private_bytes = 0
    for relative, expected in sorted(manifest.items()):
        path = private / relative
        need(expected["path"] == str(path) and digest(path) ==
             {key: expected[key] for key in ("bytes", "sha256", "mode", "identity")}
             and expected["nlink"] == 1, "every original private byte/mode/physical identity")
        private_bytes += expected["bytes"]
    need(private_bytes == 1143467578, "whole excluded original private extent")
    del manifest, private_paths
    downloads = environment / "official-downloads"
    official = []
    for row in config["artifacts"]:
        path = downloads / (row["name"] + ".zip")
        need(small(path) == dict(bytes=row["bytes"], sha256=row["sha256"]),
             "whole immutable upstream Library ZIP")
        official.append(dict(path=str(path), bytes=row["bytes"], sha256=row["sha256"],
                             library_file_id=row["library_file_id"], original_name=row["name"]))
    need({p.name for p in walk(downloads)} == {row["name"] + ".zip" for row in config["artifacts"]},
         "every upstream ZIP, no hidden omission")
    included = {}
    def add(path, name):
        need(name not in included and not name.startswith("/") and ".." not in Path(name).parts,
             "unique safe complete archive member")
        included[name] = path
    for path in walk(execution, (private, downloads)):
        add(path, "execution/" + path.relative_to(execution).as_posix())
    for row in config["source_pins"]:
        path = repo / row["path"]
        raw = path.read_bytes()
        need(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == row["sha"],
             "every exact original Git producer")
        add(path, "producer-repository/" + row["path"])
    control = [
        "desktop-complete96-v5.py", "desktop-complete96-v5-resources2.py",
        "desktop-complete96-v5-config.json", "all-three-official-artifact-readback.json",
        "complete-fixed-source-copy.json", "bounded-v5-producer-overlay.json",
        "complete-pipeline-preflight.json", "v5-execution-authority.json",
        "v5-complete-qualification-launch.json",
    ]
    for name in control:
        add(root / name, "control/" + name)
    for path in sorted((root / "official-artifacts").iterdir()):
        if path.is_dir() and path.name.endswith(".zip.process"):
            for child in walk(path):
                add(child, "control/official-artifacts/" + child.relative_to(root / "official-artifacts").as_posix())
        elif path.is_file() and path.suffix != ".zip":
            add(path, "control/official-artifacts/" + path.name)
    authority = root.parent
    for suffix in ("stdout", "stderr", "terminal.json"):
        add(authority / ("desktop96-v5-authority." + suffix), "control/authority." + suffix)
    terminal = json.loads((authority / "desktop96-v5-authority.terminal.json").read_bytes())
    need(terminal["state"] == "succeeded" and terminal["exit_code"] == 0
         and terminal["output_complete"] and terminal["output_durable"]
         and terminal["terminal_publication_confirmed"] and not terminal["timed_out"]
         and all(terminal["log_synced"].values()) and not any(terminal["log_truncated"].values()),
         "authoritative durable host terminal with complete streams")
    need(small(authority / "desktop96-v5-authority.stdout") ==
         dict(bytes=144554, sha256="bb8c63be67ca42386195ff55ee3b967eb619278c7d402cfff1496762fba17c17")
         and small(authority / "desktop96-v5-authority.stderr") ==
         dict(bytes=0, sha256=hashlib.sha256(b"").hexdigest()), "whole authoritative original streams")
    add(Path(__file__).resolve(), "control/archive_desktop_complete96.py")
    inventory = {name: dict(path=str(path), **digest(path)) for name, path in sorted(included.items())}
    scope = dict(schema="heptatorch.typed-view2776.desktop-complete96-archive.v5",
        status="PRESERVING_ALL_COMPLETE_NEW_REFERENCE_NATIVE_AND_PURE_RECORDS",
        entire_new_reference_native_and_pure_raw_files_included=True,
        all_115_executed_repository_sources_included=len(config["source_pins"]) == 115,
        cases=96, frames=5232, owners=7152, complete_logical_owner_bytes=4999419648,
        complete_resource_observations=288, maximum_replay_rss_kib=peak,
        explicit_excluded_reconstructible_directories=[
            dict(path=str(private), files=17467, bytes=private_bytes,
                 complete_current_hash_mode_identity_and_census_rechecked=True,
                 complete_manifest_in_archive="execution/complete-environment/environment/complete-private-manifest.json"),
            dict(path=str(downloads), files=4, bytes=sum(r["bytes"] for r in official),
                 entire_upstream_files=official)],
        external_frozen_build=dict(binary=config["binary"], report=config["build_report"],
            binding=config["build_binding"], source_sha256=config["source_sha256"],
            native_sha256=config["native_sha256"], complete_actual_build_before_after_in_raw=True),
        external_original_normal4=dict(root=config["basis_restored"], complete_original_files=2293,
            complete_original_bytes=505889723, original_required_helpers_copied_into_native_source=True),
        complete_private_physical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False, files=inventory)
    manifest_bytes = json_bytes(scope)
    archive = output / "HeptaTorch_TypedView2776_DesktopFresh96_CompleteNativeAndPureRaw_v5.zip"
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as bundle:
        bundle.writestr("archive-manifest.json", manifest_bytes)
        for name, path in sorted(included.items()):
            wanted = inventory[name]
            need(identity(path) == wanted["identity"], "every source identity before archive")
            info = zipfile.ZipInfo(name)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = (wanted["identity"][3] & 0xffff) << 16
            value = hashlib.sha256()
            count = 0
            with path.open("rb") as src, bundle.open(info, "w", force_zip64=True) as dst:
                while True:
                    block = src.read(CHUNK)
                    if not block:
                        break
                    value.update(block); count += len(block); dst.write(block)
            need(count == wanted["bytes"] and value.hexdigest() == wanted["sha256"]
                 and identity(path) == wanted["identity"], "every complete original archived byte")
    with zipfile.ZipFile(archive) as bundle:
        infos = bundle.infolist()
        need(len(infos) == len(inventory) + 1 and len({i.filename for i in infos}) == len(infos)
             and set(bundle.namelist()) == set(inventory) | {"archive-manifest.json"},
             "complete ZIP member census")
        need(bundle.read("archive-manifest.json") == manifest_bytes, "complete manifest readback")
        for info in infos:
            if info.filename == "archive-manifest.json":
                continue
            wanted = inventory[info.filename]
            need(info.file_size == wanted["bytes"] and
                 (info.external_attr >> 16) & 0xffff == wanted["identity"][3],
                 "complete archived size and POSIX mode")
            with bundle.open(info) as stream:
                value = hashlib.file_digest(stream, "sha256").hexdigest()
                need(stream.read() == b"", "whole member through CRC and EOF")
            need(value == wanted["sha256"], "every archived byte independently read back")
    write_json(output / "archive-manifest.json", scope)
    proof = dict(status="PASS_ALL_COMPLETE_NEW96_RAW_FILES_ARCHIVED_AND_READ_BACK",
        archive=dict(path=str(archive), **small(archive)),
        manifest=small(output / "archive-manifest.json"), files=len(inventory),
        file_bytes=sum(r["bytes"] for r in inventory.values()), zip_members=len(inventory)+1,
        every_member_size_sha256_mode_and_crc_checked=True, complete_archive_EOF=True,
        excluded_private_files_rechecked=17467, excluded_official_ZIPs_rechecked=4,
        runtime_qualification_from_preservation=False, full_pytorch_rewrite_complete=False)
    write_json(output / "complete-readback.json", proof)
    print(json.dumps(proof, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
