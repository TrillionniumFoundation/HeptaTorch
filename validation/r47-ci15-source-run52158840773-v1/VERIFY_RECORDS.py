#!/usr/bin/env python3
"""Verify exact plaintext and compressed records of CI15 run 52158840773."""
import argparse,base64,hashlib,json,os,stat,sys,zlib
from pathlib import Path,PurePosixPath
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def bp(p):return {k:p[k]for k in("bytes","sha256")}
def pairs(rows):
    d={}
    for k,v in rows:
        need(k not in d,"duplicate JSON key");d[k]=v
    return d
def parse(b):return json.loads(b.decode("utf-8"),object_pairs_hook=pairs)
def enc(x):return(json.dumps(x,sort_keys=True,ensure_ascii=False,indent=2)+"\n").encode()
def name(n):
    p=PurePosixPath(n)
    need(type(n)is str and n and "\\"not in n and not p.is_absolute()
         and".."not in p.parts and p.as_posix()==n,"canonical relative name")
    return n
def read(p,expected=None):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link member")
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,"rb")as f:
        s=os.fstat(f.fileno());b=f.read();t=os.fstat(f.fileno())
    need(all(getattr(a,k)==getattr(s,k)==getattr(t,k)for k in
             ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_nlink"))
         and len(b)==a.st_size,"stable complete read")
    if expected is not None:need(pin(b)==bp(expected),"complete member digest")
    return b
def verify(root):
    root=Path(root).absolute();L=parse(read(root/"LOCK.json"))
    M=parse(read(root/"PACKAGE_MANIFEST.json",L["manifest"]))
    actual=set()
    for d,dirs,files in os.walk(root,followlinks=False):
        for n in dirs:need(not(Path(d)/n).is_symlink(),"no directory symlinks")
        for n in files:actual.add((Path(d)/n).relative_to(root).as_posix())
    need(actual==set(M["files"])|{"PACKAGE_MANIFEST.json","LOCK.json"},"exact package members")
    for n,p in M["files"].items():read(root/name(n),p)
    I=parse(read(root/"RECORDS_INDEX.json"))
    need(I["schema"]=="r47.ci15.full-plaintext-and-compressed-records.v1"
         and I["run_id"]==52158840773 and I["head"]=="a2a6e58e6d682e1f047d64a0f6122dab4fe7813d",
         "exact run identity")
    records={}
    for n,row in I["records"].items():
        name(n);raw=b"".join(read(root/name(p["path"]),p)for p in row["plaintext_parts"])
        need(pin(raw)==bp(row["original"]),"whole original plaintext digest")
        raw.decode("utf-8");records[n]=raw
    pieces=[]
    for i,p in enumerate(I["archive"]["parts"]):
        need(p["path"]=="archive/part_%04d.b64"%i,"ordered archive pieces")
        b=read(root/p["path"],p)
        need(b.count(b"\n")==1 and b.endswith(b"\n")and 0<len(b)-1<=49152,"bounded base64")
        pieces.append(b[:-1])
    text=b"".join(pieces);packed=base64.b64decode(text,validate=True)
    need(base64.b64encode(packed)==text and pin(packed)==I["archive"]["compressed"],"compressed digest")
    limit=I["archive"]["decoded"]["bytes"]
    need(limit<=16777216,"bounded metadata decode")
    z=zlib.decompressobj();raw=z.decompress(packed,limit+1)
    need(z.eof and not z.unused_data and not z.unconsumed_tail
         and pin(raw)==I["archive"]["decoded"],"one complete decoded stream")
    B=parse(raw)
    need(B["schema"]=="r47.ci15.complete-original-raw-records.v1"
         and set(B["records"])==set(records),"complete original record population")
    for n,row in B["records"].items():
        need(row["whole_utf8"].encode("utf-8")==records[n]
             and row["original"]==I["records"][n]["original"],"compressed/plaintext equality")
    R=parse(records["readback/REPORT.json"])
    P=parse(records["readback/FIFTEEN_RECEIPTS_REPORT.json"])
    F=parse(records["original/FINAL_REPORT.json"])
    C=parse(records["readback/ACTUAL_RECORDS.json"])
    need(R["status"]=="PASS_COMPLETE_CI15_ARTIFACT_READBACK_ONLY"
         and R["member_count"]==2860 and R["logical_bytes"]==919494704
         and R["artifact_index_rows"]==2858 and R["capacity_110_difference_count"]==0,
         "complete original ZIP readback facts")
    need(P["status"]=="PASS_EXACT_FIFTEEN_RECORDED_SOURCE_RECEIPTS_ONLY"
         and P["complete_records"]==105 and P["source_stages"]==15
         and P["full_commands_resources_environments_scripts_and_effective_cgroups_checked"]is True,
         "complete actual fifteen receipt readback")
    need(F["status"]=="PASS_NEW_CI_ORIGINAL13_AND_LEAF_CAPACITY_SOURCE_ONLY"
         and len(F["stages"])==15 and all(s["status"]=="PASS"for s in F["stages"])
         and F["identity"]["run_id"]=="52158840773"and F["identity"]["commit"]==I["head"],
         "original successful CI15")
    need(pin(records["readback/REPORT.json"])==bp(P["complete_artifact_report"])
         and pin(records["readback/ACTUAL_RECORDS.json"])==bp(P["actual_records"])==
         bp(R["actual_records"])and len(C["records"])==105,"whole evidence links")
    members={r["member"]:bp(r)for r in R["members"]}
    need(len(members)==2860 and sum(p["bytes"]for p in members.values())==919494704,"all member hashes")
    for member,row in C["records"].items():
        raw=row["whole_utf8"].encode()
        need(raw==records["actual/"+name(member)]
             and pin(raw)==bp(row)==members[member],"all105 original plaintext records")
    for member,p in R["selected"].items():
        need(pin(records["original/"+name(member)])==bp(p)==members[member],"all selected original texts")
    S=parse(records["original/capacity/STATIC_SOURCE_INDEX.json"])
    E=parse(records["proof/FROZEN_CAPACITY_SOURCE_INDEX.json"])
    output=Path(F["artifacts"]["path"]).parent
    count=0
    for role,n in(("source82",82),("client14",14),("canonical_client14",14)):
        need(set(S[role])==set(E[role])and len(S[role])==n,"whole110 member sets")
        for logical,p in S[role].items():
            member=Path(p["path"]).relative_to(output).as_posix()
            need(bp(p)==bp(E[role][logical])==members[member],"whole110 fixed content")
            count+=1
    need(count==110 and S["limits"]==E["limits"]and len(S["limits"])==14,"original14 and all110")
    for k,v in{"functions":4453,"blocks":44641,"instructions":210852,"external_calls":25222,"unit_count":64}.items():
        need(S[k]==E[k]==R["counts"][k]==v,"original exact source metrics")
    return dict(schema="r47.ci15.permanent-records-verify.v1",
                status="PASS_COMPLETE_CI15_RECORDS_AND_ARCHIVE_ONLY",run_id=I["run_id"],head=I["head"],
                original_record_count=len(records),original_record_bytes=sum(map(len,records.values())),
                package_members=len(actual),original_ZIP_members=2860,logical_ZIP_bytes=919494704,
                complete_actual_records=105,original_source_stages=15,source110_differences=0,
                source_index=pin(records["original/capacity/STATIC_SOURCE_INDEX.json"]),
                compressed=I["archive"]["compressed"],decoded=I["archive"]["decoded"],
                ZIP_body_included=False,all2860_member_bodies_included=False,
                new_CI_execution=False,source_gate_executed=False,compiler_executed=False,
                linker_executed=False,native_executed=False,Torch_executed=False),records
def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize,"invoke -I -S -B without -O")
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output");a=p.parse_args()
    result,records=verify(Path(__file__).resolve().parent)
    if a.output:
        out=Path(a.output).absolute();out.mkdir(parents=False,exist_ok=False)
        for n,b in records.items():
            f=out/name(n);f.parent.mkdir(parents=True,exist_ok=True)
            with f.open("xb")as s:s.write(b)
            need(read(f)==b,"exact restored bytes")
        (out/"RESTORE_REPORT.json").write_bytes(enc(result))
    print(json.dumps(result,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
