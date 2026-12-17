#!/usr/bin/env python3
"""Restore every fixed source/cold original from the complete captured packet."""
import argparse
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import sys
import tarfile

HERE=Path(__file__).resolve().parent
COMMON_SHA="a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471"
raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!=COMMON_SHA:raise AssertionError("complete fixed common")
spec=importlib.util.spec_from_file_location("typed2748_restore_common",HERE/"common.py")
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--packet",type=Path,required=True)
    p.add_argument("--manifest-sha256",required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    C.need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,"real isolated restore")
    packet=a.packet.resolve(strict=True)
    manifest_raw=C.read(packet/"manifest.json")
    C.need(hashlib.sha256(manifest_raw).hexdigest()==a.manifest_sha256,"whole caller-fixed original manifest")
    manifest=json.loads(manifest_raw)
    archive=packet/manifest["archive"]["name"]
    archive_before=C.identity(archive)
    C.need(C.simple(archive_before)==C.simple(manifest["archive"]),"whole compressed packet before decode")
    rows=manifest["files"]
    C.need(len(rows)==manifest["files_count"] and len({row["archive_path"] for row in rows})==len(rows),"all unique original members")
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    originals={}
    with lzma.open(archive,"rb") as decoded:
        with tarfile.open(fileobj=decoded,mode="r|") as tar:
            for index,row in enumerate(rows):
                member=tar.next()
                C.need(member is not None and member.isfile() and not member.issym() and not member.islnk()
                    and member.name==row["archive_path"] and member.size==row["bytes"]
                    and member.mode==row["mode"],"entire ordered original member and physical mode")
                target=out/C.safe(member.name);target.parent.mkdir(parents=True,exist_ok=True)
                reader=tar.extractfile(member);C.need(reader is not None,"regular member stream")
                sha=hashlib.sha256();count=0
                with target.open("xb") as destination:
                    while chunk:=reader.read(1048576):
                        destination.write(chunk);sha.update(chunk);count+=len(chunk)
                C.need(count==row["bytes"] and sha.hexdigest()==row["sha256"],"all raw original bytes through member EOF")
                target.chmod(row["mode"])
                observed=C.identity(target)
                C.need(C.simple(observed)==C.simple(row) and observed["mode"]==row["mode"] and observed["nlink"]==1,"whole independently restored byte/mode identity")
                originals[row["original_path"]]=dict(path=str(target),**C.simple(observed),mode=observed["mode"])
            C.need(tar.next() is None,"no unindexed tar member")
            while chunk:=tar.fileobj.read(1048576):
                C.need(not any(chunk),"only original zero tar padding through decoded EOF")
        C.need(decoded.read()==b"","complete XZ decode through footer/EOF")
    C.need(C.identity(archive)==archive_before and C.read(packet/"manifest.json")==manifest_raw,"complete packet inputs unchanged")
    C.need(set(C.physical_files(out))=={row["archive_path"] for row in rows},"exact restored physical population")
    report=dict(status="PASS_COMPLETE_TYPED2748_SOURCE_COLD_PACKET_RESTORE_ONLY",
        files=len(rows),logical_bytes=sum(row["bytes"] for row in rows),originals=originals,
        packet_archive=C.simple(archive_before),manifest_sha256=a.manifest_sha256,
        all_bytes_and_modes_equal=True,original_absolute_paths_read=False,
        qualification_replayed=False,native_executed=False,Torch_executed=False)
    C.save(a.report,report)
    print(json.dumps({k:report[k] for k in ("status","files","logical_bytes","all_bytes_and_modes_equal","qualification_replayed")},sort_keys=True))
if __name__=="__main__":main()
