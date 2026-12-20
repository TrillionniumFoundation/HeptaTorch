#!/usr/bin/env python3
"""Recover every original live32 report byte; this is not raw-frame replay."""
import argparse,hashlib,json,os,stat,tarfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise ValueError(message)
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    raw=(HERE/"index.json").read_bytes()
    need(len(raw)==17213 and hashlib.sha256(raw).hexdigest()=="2d59e699bdf5b0e112fa10c5acaa66ed8e7b329612ba5ee8225bc2a9e85b3cc4","complete original capture index")
    idx=json.loads(raw);archive=HERE/"complete-reports.tar.xz"
    data=archive.read_bytes();need(len(data)==idx["archive"]["bytes"]==656496 and hashlib.sha256(data).hexdigest()==idx["archive"]["sha256"],"complete original compressed report archive")
    out=a.output.absolute();need(not out.exists(),"fresh destination");out.mkdir(parents=True)
    total=0;rows=[]
    with tarfile.open(archive,"r|xz")as tar:
        for row in idx["original_files"]:
            m=tar.next();p=Path(row["path"])
            need(not p.is_absolute()and".."not in p.parts and m is not None and m.isfile()and m.name==row["path"]and m.size==row["bytes"]and m.mode==row["mode"],"complete ordered original member")
            target=out/p;target.parent.mkdir(parents=True,exist_ok=True)
            h=hashlib.sha256();n=0;source=tar.extractfile(m)
            with target.open("xb")as dest:
                while block:=source.read(1<<20):dest.write(block);h.update(block);n+=len(block)
                dest.flush();os.fsync(dest.fileno())
            target.chmod(row["mode"])
            need(n==row["bytes"]and h.hexdigest()==row["sha256"],"entire restored original member")
            whole=target.read_bytes();need(len(whole)==n and hashlib.sha256(whole).hexdigest()==row["sha256"]and stat.S_IMODE(target.stat().st_mode)==row["mode"],"full restored reread and mode")
            rows.append({k:row[k]for k in("path","bytes","sha256","mode")});total+=n
        need(tar.next()is None,"no additional archive members")
    need(len(rows)==10,"all ten original report/process records")
    math=json.loads((out/"original-math-report.json").read_bytes());outer=json.loads((out/"outer-report.json").read_bytes())
    need(math["cases"]==math["expected_cases"]==len(math["rows"])==32 and math["failed_cases"]==0 and math["status"]=="PASS","complete preserved original32 results")
    need(outer["status"]=="PASS_ALL_ORIGINAL32_AND_COMPLETE_PHYSICAL_REPLAY","preserved outer original reader result")
    result=dict(schema="heptatorch.original-live32.complete-report-restoration.v1",status="PASS_ALL_TEN_ORIGINAL_REPORT_BYTES_AND_MODES",files=rows,total_bytes=total,native_or_Torch_executed_here=False,full_raw_frame_archive_pending=True,whole35_status="OPEN",full_pytorch_rewrite_complete=False)
    (out/"restoration.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:result[k]for k in("status","total_bytes","full_raw_frame_archive_pending")}),flush=True)
if __name__=="__main__":main()
