#!/usr/bin/env python3
"""Restore twenty complete reports and forty-seven frozen qualification producers."""
import argparse
import base64
import gzip
import hashlib
import io
import json
import lzma
from pathlib import Path,PurePosixPath
import tarfile

HERE=Path(__file__).resolve().parent
ARCHIVE="158d6a9fc5d3585ab65bf971601eda21395d9911e4f64797f20cac865bc46c4a"
MANIFEST="162e17f3ca0a9b1fe6d3318f5165f5175a933c13760db2da300f05e03606049d"
PRODUCERS="eadeee132625fcce028e4f1ff1b395038b41045fb25115020afae81261548e9c"

def need(ok,message):
    if not ok: raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def parts(rows):
    result=bytearray()
    for row in rows:
        name=row["name"]
        need(Path(name).name==name,"plain immutable part filename")
        text=(HERE/name).read_bytes()
        need(identity(text)==row["text"],"whole encoded part bytes")
        raw=base64.b64decode(text.rstrip(b"\n"),validate=True)
        need(identity(raw)==row["decoded"] and row["offset"]==len(result),"whole decoded contiguous part")
        result.extend(raw)
    return bytes(result)

def xz_restore(packed,pin,target):
    dec=lzma.LZMADecompressor()
    size=0;digest=hashlib.sha256();first=True
    with target.open("xb") as stream:
        while True:
            data=dec.decompress(packed if first else b"",max_length=1048576)
            first=False;size+=len(data);digest.update(data);stream.write(data)
            if dec.eof:
                need(not dec.unused_data,"one complete XZ stream with no trailing data")
                break
            need(not dec.needs_input,"complete untruncated XZ stream")
    need(dict(bytes=size,sha256=digest.hexdigest())=={k:pin[k] for k in ("bytes","sha256")},
         "entire restored original report")
    return dict(name=pin["name"],bytes=size,sha256=digest.hexdigest(),complete_xz_eof=True)

def restore(output,index_path=None,archive_path=None,producer_archive=None):
    need((archive_path is None)==(producer_archive is None),"both direct Library archives or neither")
    index=json.loads((Path(index_path) if index_path else HERE/"report-index.json").read_bytes())
    need(index["schema"]=="heptatorch.f64-shared-vml2475.complete-report-transfer.v1"
         and index["complete_reports"]==20 and index["original_report_bytes"]==686812736,
         "exact complete report population")
    need(index["archive"]["sha256"]==ARCHIVE and index["manifest"]["sha256"]==MANIFEST,
         "fixed archive and whole original manifest")
    archive=Path(archive_path).read_bytes() if archive_path else parts(index["parts"])
    need(identity(archive)==index["archive"],"complete original report archive")
    output=Path(output).absolute();output.mkdir(parents=True,exist_ok=False)
    reportdir=output/"reports";reportdir.mkdir()
    with tarfile.open(fileobj=io.BytesIO(archive),mode="r:") as tar:
        members=tar.getmembers()
        need(len(members)==21 and all(m.isfile() for m in members),"all twenty compressed reports and manifest")
        names=[m.name for m in members]
        need(len(set(names))==21 and all(Path(n).name==n for n in names),"unique plain archive names")
        raw=tar.extractfile("manifest.json").read()
        need(identity(raw)==index["manifest"],"whole original manifest bytes")
        manifest=json.loads(raw)
        need(manifest["files"]==index["files"] and len(manifest["files"])==20,"complete original manifest join")
        (output/"original-manifest.json").write_bytes(raw)
        need(set(names)=={"manifest.json"}|{r["compressed"]["name"] for r in manifest["files"]},
             "no missing or additional report member")
        restored=[]
        for row in manifest["files"]:
            name=row["name"];need(Path(name).name==name,"plain original filename")
            packed=tar.extractfile(row["compressed"]["name"]).read()
            need(identity(packed)=={k:row["compressed"][k] for k in ("bytes","sha256")},
                 "whole compressed original report")
            restored.append(xz_restore(packed,row,reportdir/name))
    source=Path(producer_archive).read_bytes() if producer_archive else parts(index["source_payload"]["parts"])
    need(identity(source)==index["source_payload"]["decoded"] and hashlib.sha256(source).hexdigest()==PRODUCERS,
         "complete immutable producer bundle")
    bundle=json.loads(gzip.decompress(source))
    need(bundle["schema"]=="heptatorch.complete-frozen-producer-bundle.v1"
         and len(bundle["files"])==index["source_payload"]["files"]==47,"all forty-seven frozen producers")
    names=set()
    for row in bundle["files"]:
        relative=PurePosixPath(row["path"])
        need(not relative.is_absolute() and ".." not in relative.parts and str(relative) not in names,
             "unique bounded relative producer path")
        names.add(str(relative));raw=base64.b64decode(row["base64"],validate=True)
        need(identity(raw)=={k:row[k] for k in ("bytes","sha256")},"whole frozen producer bytes")
        target=output/"source"/str(relative);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
    need(sum(r["bytes"] for r in restored)==686812736,"all original report bytes")
    result=dict(status="PASS_COMPLETE_20_REPORT_AND_47_PRODUCER_RESTORATION",
        reports=20,original_report_bytes=686812736,producer_files=47,files=restored,
        native_executed=False,Torch_executed=False,original_failures_modified=False,
        raw_native_directories_included=False,archive=identity(archive))
    (output/"restoration.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    return result

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--index",type=Path)
    parser.add_argument("--archive",type=Path)
    parser.add_argument("--producer-archive",type=Path)
    args=parser.parse_args()
    value=restore(args.output,args.index,args.archive,args.producer_archive)
    print(json.dumps({k:v for k,v in value.items() if k!="files"},sort_keys=True))
