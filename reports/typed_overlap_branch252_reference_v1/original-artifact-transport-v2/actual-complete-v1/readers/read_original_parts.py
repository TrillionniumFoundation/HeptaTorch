#!/usr/bin/env python3
"""Read complete official wrapper ZIPs and unchanged parts; never execute numerical code."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import traceback
import zipfile

BLOCK=1<<20
ORIGINAL=dict(bytes=698953419,sha256="8e8078fa2c1fd34ef9eee30fc00710ce63df86cf43bf7019ff76f5d21bf8e946")
LIMIT=134217728

def need(value,message):
    if not value:raise ValueError(message)

def digest(stream,combined=None):
    size=0;sha=hashlib.sha256()
    while True:
        block=stream.read(BLOCK)
        if not block:break
        size+=len(block);sha.update(block)
        if combined is not None:combined.update(block)
    return dict(bytes=size,sha256=sha.hexdigest())

def stable(path):
    before=path.lstat();need(stat.S_ISREG(before.st_mode),"regular complete physical input")
    with path.open("rb") as stream:identity=digest(stream)
    after=path.lstat()
    fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
    need(all(getattr(before,x)==getattr(after,x) for x in fields),"input stable throughout complete hash")
    return identity,{x:getattr(after,x) for x in fields}

def validate_index(index):
    need(index["schema"]=="heptatorch.branch252.original-artifact-parts.v1"
         and index["source"]==index["expected_source"]==ORIGINAL
         and index["source_matches_expected"] is True
         and index["reference_run"]==50251042279 and index["artifact_id"]==17206034707
         and index["chunk_limit"]==LIMIT and len(index["parts"])==6
         and index["numerical_execution_added"] is False,"exact complete original part index")
    offset=0
    for number,row in enumerate(index["parts"]):
        need(row["number"]==number and row["offset"]==offset
             and row["directory"]=="part-%02d"%number
             and row["file"]=="original-artifact.zip.part-%02d.bin"%number
             and row["bytes"]==min(LIMIT,ORIGINAL["bytes"]-offset)
             and re.fullmatch("[0-9a-f]{64}",row["sha256"]),"complete contiguous original partition")
        offset+=row["bytes"]
    need(offset==ORIGINAL["bytes"],"all original bytes represented exactly once")

def verify_part(path,expected,number,index,index_raw,combined=None):
    need(0<=number<6,"one of the six exact original parts")
    before,physical=stable(path)
    need(before==expected,"whole official part-artifact identity")
    row=index["parts"][number];name=row["file"]
    with zipfile.ZipFile(path) as archive:
        names=[x.filename for x in archive.infolist()]
        need(len(names)==2 and set(names)=={name,"complete-join-index.json"},"exact part wrapper members")
        with path.open("rb") as stream:
            need(before["bytes"]>=22+len(archive.comment),"complete ZIP footer")
            stream.seek(-(22+len(archive.comment)),os.SEEK_END)
            footer=stream.read(22)
            need(footer[:4]==b"PK\x05\x06"
                 and int.from_bytes(footer[20:22],"little")==len(archive.comment)
                 and stream.read()==archive.comment,"ZIP footer reaches exact physical EOF")
        for info in archive.infolist():
            kind=stat.S_IFMT(info.external_attr>>16)
            need(not info.is_dir() and not (info.flag_bits&1)
                 and kind in (0,stat.S_IFREG),"ordinary unencrypted part wrapper files")
            with archive.open(info) as stream:
                record=digest(stream,combined if info.filename==name else None)
            need(record["bytes"]==info.file_size,"complete member CRC and byte length")
            if info.filename==name:
                need(record==dict(bytes=row["bytes"],sha256=row["sha256"]),"whole unchanged original part")
        need(archive.read("complete-join-index.json")==index_raw,"entire same original join manifest")
    after,physical_after=stable(path)
    need(after==before and physical_after==physical,"part archive unchanged after complete read")
    return dict(number=number,official_archive=before,original_part=row,
        physical_before=physical,physical_after=physical_after,
        whole_ZIP_CRC_EOF=True,exact_common_index=True)

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--index",type=Path,required=True)
    ap.add_argument("--index-sha256",required=True)
    ap.add_argument("--wrappers",type=Path,required=True,
        help="JSON list of exact artifact wrapper paths, numbers, bytes and SHA256")
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--join",action="store_true")
    a=ap.parse_args();need(not a.output.exists(),"new immutable part readback record")
    a.output.parent.mkdir(parents=True,exist_ok=True)
    result=dict(schema="heptatorch.branch252.original-parts-readback.v1",status="FAIL",
        Torch_HIA_native_executed=False,reference_restarted=False,
        complete_original_join_read=False,verified_parts=[])
    error=None
    try:
        initial_index,index_physical=stable(a.index)
        need(initial_index["sha256"]==a.index_sha256,"trusted full small-evidence index")
        raw=a.index.read_bytes();index=json.loads(raw);validate_index(index)
        wrappers_initial,wrappers_physical=stable(a.wrappers)
        rows=json.loads(a.wrappers.read_bytes())
        need(isinstance(rows,list) and rows,"nonempty explicit wrapper population")
        numbers=[row["number"] for row in rows]
        need(len(numbers)==len(set(numbers)),"one read per original part in this record")
        if a.join:need(numbers==list(range(6)),"join consumes all six original parts in order")
        joined=hashlib.sha256() if a.join else None
        for row in rows:
            path=Path(row["path"])
            expected=dict(bytes=row["bytes"],sha256=row["sha256"])
            result["verified_parts"].append(verify_part(path,expected,row["number"],index,raw,joined))
        need(stable(a.index)==(initial_index,index_physical)
             and stable(a.wrappers)==(wrappers_initial,wrappers_physical),
             "complete index and physical wrapper list unchanged")
        if a.join:
            whole=dict(bytes=sum(x["original_part"]["bytes"] for x in result["verified_parts"]),
                       sha256=joined.hexdigest())
            need(whole==ORIGINAL,"full streamed concatenation equals original official artifact")
            result["complete_original_join_read"]=True
            result["joined_original"]=whole
        result.update(status="PASS_COMPLETE_ORIGINAL_PARTS_READBACK",index=initial_index,
                      wrappers=wrappers_initial,parts=len(rows))
    except BaseException:
        error=traceback.format_exc();result["error"]=error
    with a.output.open("x") as stream:json.dump(result,stream,indent=2,sort_keys=True);stream.write("\n")
    print(json.dumps(dict(status=result["status"],parts=len(result["verified_parts"]),
                         complete_original_join_read=result["complete_original_join_read"],error=error)))
    return 1 if error else 0
if __name__=="__main__":raise SystemExit(main())
