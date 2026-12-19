#!/usr/bin/env python3
"""Restore and verify every original byte in the command/full33/external-nine packet."""
import argparse,hashlib,json,lzma,os,stat,tarfile
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def need(ok,msg):
    if not ok:raise AssertionError(msg)
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--packet",type=Path,default=Path(__file__).resolve().parent);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    root=a.packet.resolve();out=a.output.resolve();need(not out.exists(),"new independent output required")
    t=json.loads((root/"transport-index.json").read_bytes());out.mkdir(parents=True)
    archive=out/"complete-records.tar.xz"
    with archive.open("xb") as f:
        offset=0
        for p in t["parts"]:
            b=(root/p["path"]).read_bytes();need(p["offset"]==offset and len(b)==p["bytes"] and sha(b)==p["sha256"],"complete transport part "+p["path"]);f.write(b);offset+=len(b)
    b=archive.read_bytes();need(len(b)==t["archive"]["bytes"] and sha(b)==t["archive"]["sha256"],"complete archive")
    z=(root/"index.json.xz").read_bytes();need(len(z)==t["compressed_index"]["bytes"] and sha(z)==t["compressed_index"]["sha256"],"complete compressed index")
    ib=lzma.decompress(z);need(len(ib)==t["index"]["bytes"] and sha(ib)==t["index"]["sha256"],"whole unchanged original index");(out/"index.json").write_bytes(ib);idx=json.loads(ib)
    need(idx["member_count"]==522 and idx["member_bytes"]==106830759,"whole original population")
    expected={p["path"]:p for p in idx["files"]};need(len(expected)==522,"unique complete catalog")
    records=[];seen=set();target=out/"original";target.mkdir()
    with tarfile.open(archive,"r:xz") as tf:
        for ti in tf:
            need(ti.isfile() and ti.name in expected and ti.name not in seen,"only unique declared regular members")
            rel=Path(ti.name);need(not rel.is_absolute() and ".." not in rel.parts,"safe relative original member")
            p=expected[ti.name];b=tf.extractfile(ti).read();need(ti.size==len(b)==p["bytes"] and sha(b)==p["sha256"] and blob(b)==p["git_blob"] and stat.S_IMODE(ti.mode)==p["mode"],"whole member bytes/SHA/Git blob/mode "+ti.name)
            dst=target/rel;dst.parent.mkdir(parents=True,exist_ok=True)
            with dst.open("xb") as f:f.write(b)
            dst.chmod(p["mode"]);q=dst.read_bytes();need(q==b and stat.S_IMODE(dst.stat().st_mode)==p["mode"],"complete independent readback "+ti.name)
            records.append(dict(path=ti.name,bytes=len(q),sha256=sha(q),git_blob=blob(q),mode=stat.S_IMODE(dst.stat().st_mode)));seen.add(ti.name)
    need(seen==set(expected) and sum(p["bytes"] for p in records)==106830759,"all 522 originals restored")
    report=dict(schema="heptatorch.original35.command-full33-records-independent-restore.v1",status="PASS_ALL522_FULL_BYTES_SHA_GIT_BLOB_AND_MODES",original_count=522,original_bytes=106830759,files=records,archive=dict(bytes=archive.stat().st_size,sha256=sha(archive.read_bytes())),index=dict(bytes=len(ib),sha256=sha(ib)),original33_status=idx["original33"],original_light7=idx["original_light7"],external_nine=idx["external_nine_v1"],Torch_executed=False,native_executed=False,numerical_qualification=False,formal_original35_gate="OPEN",unchanged_basis_copies_are_explicitly_catalogued_and_separately_archived=True)
    rb=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(out/"restore-report.json").write_bytes(rb)
    print(json.dumps(dict(status=report["status"],members=522,bytes=106830759,report=dict(bytes=len(rb),sha256=sha(rb))),sort_keys=True))
if __name__=="__main__":main()

