#!/usr/bin/env python3
"""Recover the exact original60002 compact artifact without executing any captured source."""
import argparse,gzip,hashlib,io,json,os,stat,tarfile,zipfile
from pathlib import Path,PurePosixPath
ZIP_PIN=(26387108,"c1169928521302b0d96bdde83420bb03060f0f431519d46fdf3dbae033c3196a")
TAR_PIN=(9998647,"e57001f3dc0821963e0be5c8cc38f5341832525fae720291b091400c16190a19")
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def checked(b,p):need((len(b),hashlib.sha256(b).hexdigest())==p,"exact frozen original bytes")
def relative(s):
    p=PurePosixPath(s);need(not p.is_absolute() and str(p)==s and all(x not in ("",".","..") for x in p.parts),"canonical member path")
    return p
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b)
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--zip",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    raw=a.zip.read_bytes();checked(raw,ZIP_PIN);out=a.output.absolute();need(not out.exists() and out.parent.resolve(strict=True)==out.parent,"new canonical output");out.mkdir()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        need(z.namelist()==["compact-reference.tar.gz","archive-report.json"] and z.testzip() is None,"whole ZIP members/CRC")
        tb=z.read("compact-reference.tar.gz");ar=z.read("archive-report.json")
    checked(tb,TAR_PIN);archive=json.loads(ar);save(out/"original-archive-report.json",ar);save(out/"original-compact.tar.gz",tb)
    need(archive["status"]=="PASS_COMPLETE_AND_EXPLICIT_COMPACT_ARCHIVE" and archive["missing_expected_compact_roots"]==[],"original archive result")
    rows={};reg=total=0;syms={};facts={}
    with tarfile.open(fileobj=io.BytesIO(tb),mode="r:gz") as t:
        ms=t.getmembers();need(len(ms)==158 and len({m.name for m in ms})==158,"complete distinct TAR members")
        cb=t.extractfile("input-census.json").read();checked(cb,(19988862,"e2ab103592030217493ff2c23176ad3b225fa7e1c88974602023b40bb8f5991d"))
        census=json.loads(cb);save(out/"original-input-census.json",cb)
        need(census["complete_original_census"]==archive["original_entries"],"complete original37527 census identity")
        need(set(census["entries"])|set(census["omitted_entries"])==set(census["complete_original_census"]) and not set(census["entries"])&set(census["omitted_entries"]),"exact included/omitted partition")
        need(sorted(census["explicit_omitted_roots"])==sorted(archive["compact_omitted_top_roots"])==["private-reference","reference","wheels"],"explicit binary omissions")
        need(census["all_original_observations_and_processes_included"] is True and census["missing_expected_compact_roots"]==[],"all recorded sources/processes")
        for m in ms:
            if m.name=="input-census.json":continue
            need(m.name.startswith("payload/"),"payload root");rel=m.name[8:];relative(rel);need(rel in census["entries"],"declared member")
            row=census["entries"][rel];need(row==census["complete_original_census"][rel],"original member identity")
            need((m.mode,m.uid,m.gid)==(row["mode"],row["uid"],row["gid"]),"entire original member metadata")
            need(row["physical"][2]&4095==row["mode"],"mode agrees original lstat")
            dest=out/"payload"/rel
            if m.isfile():
                need(row["kind"]=="file" and m.size==row["bytes"],"ordinary file size/type")
                b=t.extractfile(m).read();need(len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"],"entire original member")
                save(dest,b);os.chmod(dest,m.mode);facts[rel]=pin(b);reg+=1;total+=len(b)
            elif m.isdir():
                need(row["kind"]=="directory" and m.size==0,"directory type");dest.mkdir(parents=True,exist_ok=True)
            elif m.issym():
                need(row["kind"]=="symlink" and m.size==0 and m.linkname==row["target"],"original link target")
                syms[rel]=m.linkname # Preserve exactly, never create/follow original external links.
            else:raise AssertionError("unsupported original TAR member")
            rows[rel]=row
    need(rows==census["entries"] and len(rows)==157 and reg==113 and total==37780365,"entire payload census/counts")
    need(archive["compact_readback"]==dict(bytes=total,entries=len(rows),full_readback=True,product_executed=False,regular_files=reg,symlink_targets_preserved_without_following=True),"original archive summary")
    obsgz=(out/"payload/capture/reference/observations.jsonl.gz").read_bytes();obs=gzip.decompress(obsgz);need(len(obs)<16000000 and obs.endswith(b"\n"),"bounded full observation stream")
    lines=obs.splitlines(keepends=True);need(len(lines)==144,"all original lifecycle rows")
    parsed=[json.loads(x) for x in lines];save(out/"observations.jsonl",obs)
    before=(out/"payload/capture/reference/private-installation-before.json").read_bytes()
    after=(out/"payload/capture/reference/private-installation-after.json").read_bytes()
    need(before==after,"entire immutable before/after12567 installation inventory")
    result=dict(schema="heptatorch.narrow60002.original-compact-recovery.v1",status="PASS_ENTIRE_ORIGINAL_COMPACT_BYTES",zip=pin(raw),tar=pin(tb),archive_report=pin(ar),input_census=pin(cb),entries=len(rows),files=reg,payload_bytes=total,all_original_entries=len(census["complete_original_census"]),original_members=rows,files_recovered=facts,symlinks_preserved_not_followed=syms,observations=pin(obs),observation_rows=len(parsed),observations_gzip=pin(obsgz),before_after_whole_equal=True,omitted_roots=census["explicit_omitted_roots"],boundary="All compact bytes and historical metadata recovered. Physical metadata stays historical; restored paths have new inodes. Full wheel/private Python/installation bytes were omitted from compact. No captured source or product executed, no native comparison.",native_executed=False,Torch_executed=False)
    save(out/"recovery-report.json",(json.dumps(result,sort_keys=True,indent=2)+"\n").encode())
    print(json.dumps({k:v for k,v in result.items() if k not in ("original_members","files_recovered")},sort_keys=True))
if __name__=="__main__":main()

