#!/usr/bin/env python3
"""Reconstruct and verify the complete evidence archive without running native tests."""
import argparse, base64, hashlib, io, json, tarfile, zlib
from pathlib import Path, PurePosixPath
def need(ok, message):
    if not ok:
        raise ValueError(message)
def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + bytes([0]) + raw).hexdigest())
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    here=Path(__file__).resolve().parent
    manifest=json.loads((here/"MANIFEST.json").read_bytes())
    need(manifest["schema"]=="heptatorch.original-sums.complete-qualification-archive.r43.v1","archive schema")
    chunks=[]
    for row in manifest["parts"]:
        p=PurePosixPath(row["path"])
        need(not p.is_absolute() and ".." not in p.parts and len(p.parts)==2 and p.parts[0]=="parts","bounded archive part")
        raw=(here/str(p)).read_bytes()
        need(pin(raw)=={k:row[k] for k in ("bytes","sha256","git_blob_sha")},"complete archive part")
        chunks.append(raw)
    packed=base64.b64decode(b"".join(chunks),validate=True)
    need(pin(packed)==manifest["gzip"],"whole gzip identity")
    dec=zlib.decompressobj(31);raw=dec.decompress(packed)+dec.flush()
    need(dec.eof and not dec.unused_data and not dec.unconsumed_tail,"single complete gzip stream")
    need(pin(raw)==manifest["tar"],"whole uncompressed archive identity")
    expected=manifest["members"]
    with tarfile.open(fileobj=io.BytesIO(raw),mode="r:") as archive:
        rows=archive.getmembers()
        need(len(rows)==len(expected) and len({m.name for m in rows})==len(rows)
             and {m.name for m in rows}==set(expected),"exact complete member inventory")
        for m in rows:
            p=PurePosixPath(m.name)
            need(m.isfile() and not p.is_absolute() and ".." not in p.parts and p.parts
                 and m.size==expected[m.name]["bytes"],"ordinary complete member")
        out=args.output.absolute()
        need(not out.exists(),"fresh independent output required")
        out.mkdir(parents=True,exist_ok=False)
        count=0
        for m in rows:
            value=archive.extractfile(m).read()
            need(pin(value)=={k:expected[m.name][k]for k in ("bytes","sha256","git_blob_sha")},"complete member bytes")
            p=out/m.name;p.parent.mkdir(parents=True,exist_ok=True)
            with p.open("xb") as stream:
                need(stream.write(value)==len(value),"complete member write")
            p.chmod(0o644)
            need(p.read_bytes()==value,"complete saved member readback")
            count+=len(value)
    result=dict(status="PASS_COMPLETE_EVIDENCE_ARCHIVE_READBACK",members=len(expected),member_bytes=count,
                original35_qualified=False,native_executed=False)
    print(json.dumps(result,sort_keys=True))
if __name__=="__main__":
    main()
