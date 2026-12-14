#!/usr/bin/env python3
"""Stream all native/reference originals into xz and verify every member."""
import argparse
import hashlib
import io
import json
import lzma
from pathlib import Path
import stat
import tarfile

HERE = Path(__file__).resolve().parent


def need(value, message):
    if not value:
        raise AssertionError(message)


def digest_stream(stream):
    digest, count = hashlib.sha256(), 0
    for block in iter(lambda: stream.read(1 << 20), b""):
        digest.update(block)
        count += len(block)
    return dict(bytes=count, sha256=digest.hexdigest())


def identity(path):
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode), "ordinary canonical original")
    with path.open("rb") as stream:
        value = digest_stream(stream)
    after = path.lstat()
    attrs = ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")
    need(all(getattr(before,k) == getattr(after,k) for k in attrs) and value["bytes"] == before.st_size,
         "entire original stable during hashing")
    return dict(value, mode=stat.S_IMODE(before.st_mode))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "references", "output", "report"):
        p.add_argument("--" + name, type=Path, required=True)
    args = p.parse_args()
    args.native, args.references = args.native.resolve(strict=True), args.references.resolve(strict=True)
    args.output, args.report = args.output.resolve(), args.report.resolve()
    need(args.output.name.endswith(".tar.xz"), "explicit xz tar output")
    sidecar = args.output.with_name(args.output.name.removesuffix(".tar.xz") + ".manifest.json.xz")
    roots = [("native",args.native), ("reference",args.references),
             ("repository/tests/rankn_combined_float_v1",HERE)]
    originals = {}
    for prefix, root in roots:
        for path in sorted(root.rglob("*")):
            if path == args.report:
                continue
            if path.is_dir():
                need(not path.is_symlink(), "original directory has no symlink")
                continue
            need(path.is_file(), "only ordinary source/raw-evidence files")
            name = prefix + "/" + str(path.relative_to(root))
            need(name not in originals and not Path(name).is_absolute() and ".." not in Path(name).parts,
                 "one safe exact original archive name")
            originals[name] = path
    inventory = {}
    for number, (name,path) in enumerate(sorted(originals.items()),1):
        inventory[name] = identity(path)
        if number % 10000 == 0:
            print(json.dumps(dict(stage="hash-originals",files=number)),flush=True)
    manifest = dict(schema="heptatorch.rankn-combined-float.raw-evidence.v1",
        files=inventory, original_files=len(inventory), original_bytes=sum(v["bytes"] for v in inventory.values()),
        no_reference_or_native_original_rewritten=True, failed_f64_historical_entry_retained=True,
        interrupted_attempt_record_retained=True,
        full_combined_build_archive=dict(name="unified1839-combined1877-evidence.tar.xz",
            sha256="b5d4e28f5def08197c0a919ee15db7eec6d233325b0dc32ba4e2a01c893e9896"))
    raw = (json.dumps(manifest,sort_keys=True,separators=(",",":")) + "\n").encode()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("xb") as raw_output, lzma.LZMAFile(raw_output,"wb",preset=3) as compressed:
        with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as archive:
            first=tarfile.TarInfo("MANIFEST.json")
            first.size,first.mode,first.mtime=len(raw),0o644,0
            archive.addfile(first,io.BytesIO(raw))
            for number,(name,path) in enumerate(sorted(originals.items()),1):
                info=tarfile.TarInfo(name)
                info.size,info.mode,info.mtime=inventory[name]["bytes"],inventory[name]["mode"],0
                with path.open("rb") as stream:
                    archive.addfile(info,stream)
                if number % 10000 == 0:
                    print(json.dumps(dict(stage="archive-originals",files=number)),flush=True)
    seen=set()
    with lzma.open(args.output,"rb") as compressed, tarfile.open(fileobj=compressed,mode="r|") as archive:
        for member in archive:
            need(member.isfile() and member.name not in seen,"one exact ordinary archive member")
            seen.add(member.name)
            stream=archive.extractfile(member)
            if member.name == "MANIFEST.json":
                need(stream.read() == raw, "complete original manifest roundtrip")
                continue
            need(member.name in inventory,"no additional archive payload")
            observed=digest_stream(stream)
            need(observed == {k:inventory[member.name][k] for k in ("bytes","sha256")}
                 and member.mode == inventory[member.name]["mode"],"entire original member byte/mode roundtrip")
    need(seen == set(inventory) | {"MANIFEST.json"},"all complete original files independently read back")
    sidecar.open("xb").write(lzma.compress(raw,preset=3))
    need(lzma.decompress(sidecar.read_bytes()) == raw,"complete separate manifest roundtrip")
    artifact, manifest_file = identity(args.output), identity(sidecar)
    receipt=dict(schema="heptatorch.rankn-combined-float.raw-evidence-readback.v1",
        status="PASS_ALL_ORIGINAL_FLOAT_EVIDENCE_ARCHIVED_AND_READ_BACK",
        artifact=dict(name=args.output.name,**artifact),manifest_file=dict(name=sidecar.name,**manifest_file),
        manifest_raw=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),
        original_files=len(inventory),original_bytes=manifest["original_bytes"],
        archive_members=len(seen),every_original_byte_sha256_verified=True,
        every_original_mode_verified=True,full_original_name_inventory_verified=True,
        compression="xz preset 3; sequential, bounded streaming",
        source_sha256=identity(Path(__file__).resolve())["sha256"],
        existing_combined_build_archive=manifest["full_combined_build_archive"],
        native_executed=False,torch_executed=False,full_pytorch_rewrite_complete=False)
    args.report.parent.mkdir(parents=True,exist_ok=True)
    with args.report.open("x") as stream:stream.write(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
    print(json.dumps(receipt,sort_keys=True),flush=True)


if __name__ == "__main__":
    main()

