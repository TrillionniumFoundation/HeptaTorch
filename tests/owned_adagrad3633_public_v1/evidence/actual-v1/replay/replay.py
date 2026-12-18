#!/usr/bin/env python3
"""Restore the complete Adagrad48 archive and replay its exact saved comparator.

Only ordinary archived files are read. The comparator source is byte-for-byte
unchanged; an explicit Path adapter relocates its recorded absolute file names
to newly restored files. Neither HIA, the archived compiler, nor Torch runs.
"""
import argparse
import base64
import hashlib
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import tarfile

TRANSPORT = dict(bytes=46774, sha256="89851cb56dbf013f15e2d3794e93c596dcccbee5a4f003306ca900f7d999b7f5")
COMPARATOR = dict(bytes=50782, sha256="af008ebc2f5c2b74be6b4ab8bb403edd4c949528621d053dc3de8ade5d40eb5f")
RESULT = dict(bytes=198953, sha256="1e75a49506b7cec4c03bdf02a1a3c92be84ecc3217d4db2078e40a1e095536ae")
INDEX = dict(bytes=519221, sha256="1178af04c05fbb269d94b39aace41c7cb590bd35934d6ace97f266e43f184534")
SOURCE_MANIFEST = dict(bytes=5398, sha256="4f6aa858895d10c96ddce2e00e01ed96b4e0ca715891fb987b7c798828a610ef")
AUDIT = dict(process_attempts=0, Torch_import_attempts=0)
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def audit(event, args):
    if event == "import" and args and str(args[0]).split(".")[0] == "torch":
        AUDIT["Torch_import_attempts"] += 1
        raise RuntimeError("archive replay cannot import Torch")
    if event in ("subprocess.Popen", "os.system", "os.fork", "os.forkpty", "os.posix_spawn", "os.posix_spawnp") or event.startswith(("os.exec", "os.spawn")):
        AUDIT["process_attempts"] += 1
        raise RuntimeError("archive replay cannot start a process")

sys.addaudithook(audit)

def ordinary(path, expected=None):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary complete replay input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in FIELDS),
         "stable complete replay input: " + str(path))
    if expected is not None:
        need(pin(raw) == {k: expected[k] for k in ("bytes", "sha256")}, "whole input identity: " + str(path))
    return raw

def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
    return pin(raw)

def relative_absolute(path):
    parsed = PurePosixPath(path)
    need(parsed.is_absolute() and str(parsed) == path and ".." not in parsed.parts and path != "/",
         "one canonical recorded absolute path")
    return parsed.parts[1:]

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--archive", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--host-label", required=True)
    args = ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated pure saved replay")
    archive_root = args.archive.resolve(strict=True)
    output = args.output.absolute()
    need(not output.exists(), "fresh replay output")
    transport_raw = ordinary(archive_root / "transport.json", TRANSPORT)
    transport = json.loads(transport_raw)
    need(transport["part_count"] == len(transport["parts"]) == 130 and
         transport["files"] == 760 and transport["unique_blobs"] == 441 and
         transport["comparison_inputs"] == 730 and transport["archive_index"] == INDEX and
         transport["comparison"] == RESULT and transport["difference_count"] == 0 and
         transport["original_tar_unchanged"] and transport["same_complete_tar_recompressed"],
         "entire frozen original archive population and identities")
    need(shutil.disk_usage(output.parent if output.parent.exists() else Path("/tmp")).free >
         transport["original_bytes"] + transport["unique_blob_bytes"] + transport["tar"]["bytes"] + (64 << 20),
         "space for all complete independent ordinary restored files")
    output.mkdir(parents=True)
    xz_path = output / "observations.tar.xz"
    offset = 0
    digest = hashlib.sha256()
    part_reads = []
    with xz_path.open("xb") as destination:
        for i, part in enumerate(transport["parts"]):
            need(part["path"] == f"part-{i:04d}.base64" and part["offset"] == offset,
                 "complete ordered transport part census")
            encoded = ordinary(archive_root / part["path"], part["encoded"])
            need(encoded.endswith(b"\n") and b"\n" not in encoded[:-1], "one strict complete base64 line")
            decoded = base64.b64decode(encoded[:-1], validate=True)
            need(pin(decoded) == part["decoded"], "complete decoded transport part")
            destination.write(decoded)
            digest.update(decoded)
            offset += len(decoded)
            part_reads.append(dict(path=part["path"], encoded=pin(encoded), decoded=pin(decoded)))
    need(dict(bytes=offset, sha256=digest.hexdigest()) == transport["xz"], "whole assembled XZ identity")
    compressed = ordinary(xz_path, transport["xz"])
    decompressor = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    tar_path = output / "observations.tar"
    tar_bytes = 0
    tar_digest = hashlib.sha256()
    pending = compressed
    with tar_path.open("xb") as destination:
        while True:
            raw = decompressor.decompress(pending, max_length=1 << 20)
            pending = b""
            tar_bytes += len(raw)
            need(tar_bytes <= transport["tar"]["bytes"], "declared decompressed extent")
            tar_digest.update(raw)
            destination.write(raw)
            if decompressor.eof:
                need(not decompressor.unused_data, "whole single XZ stream EOF and no trailing bytes")
                break
            need(not decompressor.needs_input, "no truncated compressed stream")
    need(dict(bytes=tar_bytes, sha256=tar_digest.hexdigest()) == transport["tar"],
         "whole decoded TAR, XZ integrity check and EOF")
    del compressed
    blob_root = output / "blobs"
    blob_root.mkdir()
    with tarfile.open(tar_path, "r:") as archive:
        members = archive.getmembers()
        need(len(members) == 442 and members[0].name == "archive-index.json", "all regular archived members")
        for member in members:
            need(member.isfile() and not member.pax_headers and member.mode == 0o444 and
                 member.uid == member.gid == member.mtime == 0, "declared ordinary deterministic TAR member")
        index_raw = archive.extractfile(members[0]).read()
        need(pin(index_raw) == INDEX, "whole original file index")
        index = json.loads(index_raw)
        need(len(index["files"]) == 760 and len(index["blobs"]) == 441 and
             index["comparison_inputs"] == 730 and index["comparison"] == RESULT and
             index["source_manifest"] == SOURCE_MANIFEST, "all original complete files, blobs and comparator inputs")
        expected_names = ["archive-index.json"] + [row["path"] for sha, row in sorted(index["blobs"].items())]
        need([m.name for m in members] == expected_names and len(set(expected_names)) == 442,
             "every TAR member present once in its declared order")
        for member in members[1:]:
            need(re.fullmatch(r"blobs/[0-9a-f]{64}", member.name), "literal archive blob member")
            sha = member.name.split("/")[1]
            expected = index["blobs"][sha]
            need(expected["path"] == member.name and expected["sha256"] == sha and member.size == expected["bytes"],
                 "complete blob declaration")
            raw = archive.extractfile(member).read()
            need(pin(raw) == {k: expected[k] for k in ("bytes", "sha256")}, "whole archived blob identity")
            with (blob_root / sha).open("xb") as stream:
                stream.write(raw)
    with (output / "archive-index.json").open("xb") as stream:
        stream.write(index_raw)
    captured = output / "captured"
    captured.mkdir()
    restored = {}
    for original, row in sorted(index["files"].items()):
        relative = relative_absolute(original)
        need(row["blob"] == "blobs/" + row["sha256"] and row["sha256"] in index["blobs"],
             "exact original file blob mapping")
        target = captured.joinpath(*relative)
        target.parent.mkdir(parents=True, exist_ok=True)
        need(not target.exists(), "distinct restored ordinary file")
        shutil.copyfile(blob_root / row["sha256"], target)
        target.chmod(row["mode"])
        raw = ordinary(target, row)
        need(stat.S_IMODE(target.lstat().st_mode) == row["mode"], "every original ordinary file mode preserved")
        restored[original] = dict(**pin(raw), mode=row["mode"])
    need(len(restored) == 760 and sum(row["admitted_comparison_input"] for row in index["files"].values()) == 730,
         "entire archive restored without deduplicating file identities")
    expected_inputs = {path: {k: row[k] for k in ("bytes", "sha256")} for path, row in index["files"].items()
                       if row["admitted_comparison_input"]}
    original_result = ordinary(captured.joinpath(*relative_absolute(index["comparison_path"])), RESULT)
    original_report = json.loads(original_result)
    need(original_report["inputs"] == expected_inputs, "all original comparator input identities restored")
    comparator_path = index["source_root"] + "/compare.py"
    comparator_raw = ordinary(captured.joinpath(*relative_absolute(comparator_path)), COMPARATOR)
    comparator_text = comparator_raw.decode("utf-8")
    observed_reads = {}
    read_counts = {}
    virtual_output = PurePosixPath("/__adagrad_archive_replay__/result")
    replayed = output / "replayed"

    class ArchivePath(PurePosixPath):
        """Lexical original paths with I/O confined to this complete restoration."""
        def real(self, write=False):
            if self == virtual_output or virtual_output in self.parents:
                return replayed.joinpath(*self.relative_to(virtual_output).parts)
            need(not write, "comparator writes only its declared result")
            return captured.joinpath(*relative_absolute(str(self)))
        def lstat(self):
            return self.real().lstat()
        def is_symlink(self):
            return self.real().is_symlink()
        def is_file(self):
            return self.real().is_file()
        def read_bytes(self):
            key = str(self)
            need(key in expected_inputs, "comparator reads only a complete originally admitted input")
            raw = self.real().read_bytes()
            identity = pin(raw)
            need(identity == expected_inputs[key], "every actual replay read matches its complete original input")
            observed_reads[key] = identity
            read_counts[key] = read_counts.get(key, 0) + 1
            return raw
        def rglob(self, pattern):
            need(pattern == "*", "unchanged complete source population scan")
            for real in self.real().rglob(pattern):
                yield ArchivePath("/" + str(real.relative_to(captured)))
        def mkdir(self, mode=0o777, parents=False, exist_ok=False):
            need(self == virtual_output, "single declared comparator result directory")
            return self.real(write=True).mkdir(mode=mode, parents=parents, exist_ok=exist_ok)
        def write_text(self, data, encoding=None, errors=None, newline=None):
            need(self == virtual_output / "report.json", "single complete comparator report")
            return self.real(write=True).write_text(data, encoding=encoding or "utf-8", errors=errors, newline=newline)

    namespace = dict(__name__="adagrad_saved_comparator", __file__=comparator_path)
    exec(compile(comparator_text, comparator_path, "exec"), namespace)
    namespace["Path"] = ArchivePath
    old_argv = sys.argv
    sys.argv = [comparator_path, "--source", index["source_root"], "--native", index["native_root"],
                "--reference", index["reference_root"], "--manifest-sha256", SOURCE_MANIFEST["sha256"],
                "--output", str(virtual_output)]
    try:
        result_code = namespace["main"]()
    finally:
        sys.argv = old_argv
    need(result_code == 0 and observed_reads == expected_inputs and len(observed_reads) == 730,
         "exact original comparator succeeded after reading all 730 original complete inputs")
    actual_raw = ordinary(replayed / "report.json", RESULT)
    need(actual_raw == original_result, "entire replay report byte-identical to original actual comparison")
    need(AUDIT == namespace["AUDIT"] == dict(process_attempts=0, Torch_import_attempts=0),
         "no backend, process launch or Torch import attempted")
    for original, expected in restored.items():
        target = captured.joinpath(*relative_absolute(original))
        ordinary(target, expected)
        need(stat.S_IMODE(target.lstat().st_mode) == expected["mode"], "all restored input modes remain unchanged")
    ledger = dict(schema="heptatorch.adagrad3633.saved-replay-full-read-ledger.v1",
                  restored_files=restored, complete_comparator_reads=observed_reads,
                  comparator_read_counts=read_counts, transport_parts=part_reads)
    ledger_pin = save(output / "replay-ledger.json", ledger)
    report = dict(schema="heptatorch.adagrad3633.complete-archive-saved-replay.v1",
        status="PASS_COMPLETE_760_FILE_RESTORE_AND_BYTE_IDENTICAL_ORIGINAL_COMPARATOR_REPLAY",
        host_label=args.host_label, replay_source=pin(ordinary(Path(__file__))),
        transport=TRANSPORT, original_index=INDEX, xz=transport["xz"], tar=transport["tar"],
        original_comparator=COMPARATOR, unchanged_comparator_source=True,
        filesystem_only_adapter="Recorded absolute paths mapped to fresh complete ordinary files; no live-file fallback; only Path global replaced after loading the exact comparator.",
        original_result=RESULT, replay_result=pin(actual_raw), whole_report_byte_equal=True,
        files_restored=760, unique_blobs=441, all_modes_preserved=True,
        all_restored_files_unchanged=True, all_730_original_inputs_read=True,
        comparison_inputs=730, complete_input_read_operations=sum(read_counts.values()),
        cases=48, cycles=384, counters=original_report["counters"],
        wire_totals=original_report["wire_totals"], difference_count=0,
        source=index["source"], native=index["native"], source_manifest=SOURCE_MANIFEST,
        full_read_ledger=ledger_pin, audit=AUDIT, original_comparator_audit=namespace["AUDIT"],
        native_executed_here=False, Torch_executed_here=False, process_memory_accessed=False,
        original_reference_fields_archived=14, public_fields_compared=12,
        legacy_14_field_Owner_gate_completed=False, qualification_transferred_to_another_image=False)
    save(output / "replay-report.json", report)
    print(json.dumps({k: report[k] for k in ("status", "files_restored", "comparison_inputs", "whole_report_byte_equal",
          "cases", "cycles", "counters", "difference_count", "replay_result")}, sort_keys=True), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
