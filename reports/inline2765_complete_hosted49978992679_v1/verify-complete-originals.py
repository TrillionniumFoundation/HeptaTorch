#!/usr/bin/env python3
"""Read every original CI archive byte directly from its eight official ZIPs."""
import gzip
import hashlib
import io
import json
from pathlib import Path
import tarfile
import zipfile
import time

ROOT = Path(__file__).resolve().parent
def need(value, message):
    if not value:
        raise ValueError(message)
def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def file_pin(path):
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return dict(bytes=path.stat().st_size, sha256=digest)

with zipfile.ZipFile(ROOT / "HeptaTorch_Inline2765_CI_49978992679_Transport.zip") as transport:
    manifest_raw = transport.read("hia-inline2765-artifact/evidence.tar.gz.manifest.jsonl.gz")
    verification_raw = transport.read("hia-inline2765-artifact/evidence.tar.gz.verification.json")
    split_raw = transport.read("hia-inline2765-parts/part-01/split-manifest.json")
verification, split = json.loads(verification_raw), json.loads(split_raw)
need(verification["status"] == "PASS_COMPLETE_EVIDENCE_TAR_READBACK"
    and verification["entries"] == 31714 and verification["files"] == 28483,
    "the complete original population")
need(pin(manifest_raw) == {k:verification["manifest"][k] for k in ("bytes","sha256")},
    "entire original inventory")
original = {}
for line in gzip.decompress(manifest_raw).splitlines():
    row=json.loads(line)
    name=row.pop("path")
    need(name not in original,"unique original inventory member")
    original[name]=row
need(len(original)==31714,"every original inventory entry")
need(len(split["parts"])==8 and split["source_files"]["archive"]["sha256"] ==
     verification["archive"]["sha256"],"one fixed original split archive")

class Parts(io.RawIOBase):
    def __init__(self):
        self.index=0
        self.source=None
        self.zip=None
        self.digest=hashlib.sha256()
        self.size=0
        self.parts=[]
        self.complete=False
    def readable(self):
        return True
    def open_next(self):
        if self.index==len(split["parts"]):
            self.complete=True
            return False
        row=split["parts"][self.index]
        need(row["offset"]==self.size,"contiguous exact original offset")
        path=ROOT / ("HeptaTorch_Inline2765_CI_49978992679_Part%02d.zip"%(self.index+1))
        expected=json.loads((ROOT/"official-archive-identities.json").read_bytes())[str(row["index"])]
        need(file_pin(path)==expected,"whole official uploaded archive")
        self.zip=zipfile.ZipFile(path)
        need(set(self.zip.namelist())=={row["filename"],"original.manifest.jsonl.gz",
            "original.verification.json","split-manifest.json"},"complete exact official ZIP member set")
        need(self.zip.read("original.manifest.jsonl.gz")==manifest_raw
            and self.zip.read("original.verification.json")==verification_raw
            and self.zip.read("split-manifest.json")==split_raw,
            "all original metadata byte-identical in every part")
        self.source=self.zip.open(row["filename"])
        self.part_digest=hashlib.sha256()
        self.part_size=0
        return True
    def readinto(self, buffer):
        if self.complete:
            return 0
        if self.source is None and not self.open_next():
            return 0
        data=self.source.read(len(buffer))
        if data:
            size=len(data)
            self.part_digest.update(data);self.digest.update(data)
            self.part_size+=size;self.size+=size
            buffer[:size]=data
            return size
        row=split["parts"][self.index]
        need(dict(bytes=self.part_size,sha256=self.part_digest.hexdigest())==
             {k:row[k] for k in ("bytes","sha256")},"whole exact original split member")
        self.parts.append(dict(index=row["index"],bytes=self.part_size,
                               sha256=self.part_digest.hexdigest()))
        self.source.close();self.zip.close()
        self.source=None;self.zip=None;self.index+=1
        return self.readinto(buffer)

start=time.monotonic()
parts=Parts()
observed={}
selected={}
with io.BufferedReader(parts,buffer_size=1024*1024) as raw:
    with gzip.GzipFile(fileobj=raw,mode="rb") as expanded:
        with tarfile.open(fileobj=expanded,mode="r|") as archive:
            for member in archive:
                need(member.name in original and member.name not in observed,"one complete original archive member")
                row=dict(mode=member.mode)
                if member.isfile():
                    with archive.extractfile(member) as stream:
                        digest=hashlib.file_digest(stream,"sha256").hexdigest()
                    row.update(type="file",bytes=member.size,sha256=digest)
                elif member.isdir():
                    row.update(type="directory")
                elif member.issym():
                    row.update(type="symlink",target=member.linkname)
                else:
                    raise ValueError("unaccepted original entry type: "+member.name)
                need(row==original[member.name],"every original byte, mode and link: "+member.name)
                observed[member.name]=row
        while expanded.read(1024*1024):
            pass
    while raw.read(1024*1024):
        pass
need(parts.complete and len(parts.parts)==8 and observed==original,
     "every part, original member, compressed footer and EOF")
need(dict(bytes=parts.size,sha256=parts.digest.hexdigest())==
     {k:verification["archive"][k] for k in ("bytes","sha256")},"entire ordered original PAX archive")
report=dict(schema="heptatorch.inline2765.hosted.complete-root-readback.v1",
    status="PASS_ALL_EIGHT_OFFICIAL_ZIPS_AND_COMPLETE_ORIGINAL_ARCHIVE",
    run_id=49978992679,commit="45a326d8312a9ac2f11af3cd92d3f1b6caa7a362",
    actual_archive_bytes=parts.size,actual_archive_sha256=parts.digest.hexdigest(),
    entries=len(observed),files=sum(x["type"]=="file" for x in observed.values()),
    original_bytes=sum(x.get("bytes",0) for x in observed.values()),
    original_modes_and_links_identical=True,complete_crc_and_EOF=True,
    all_original_metadata_identical_in_each_part=True,parts=parts.parts,
    original_verification=verification,elapsed_seconds=time.monotonic()-start,
    new_native_or_Torch_execution=False,qualification_added_by_packaging=False)
(ROOT/"complete-root-readback.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:report[k] for k in ("status","entries","files","original_bytes",
    "actual_archive_bytes","actual_archive_sha256","elapsed_seconds")}),flush=True)
