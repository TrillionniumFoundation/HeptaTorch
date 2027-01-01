#!/usr/bin/env python3
"""Seal complete already-finished native case bytes; no model/native rerun."""
import argparse,base64,hashlib,io,json,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def version(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"ordinary complete member")
    return[s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b)
    need(p.read_bytes()==b,"whole sealed body readback");return pin(b)
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--case-directory",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20));signal.alarm(60);start=time.monotonic();cpu=time.process_time()
    need(a.case_directory.is_dir()and not a.output.exists(),"exact old case and new output")
    terminal=json.loads((a.case_directory/"process/TERMINAL.json").read_bytes())
    need(terminal["child_reaped"]and terminal["stdout_eof"]and terminal["stderr_eof"]and terminal["process_group_gone"],"actual complete parent terminal before custody")
    paths=sorted(p for p in a.case_directory.rglob("*")if p.is_file());need(paths,"nonempty complete case")
    rows=[];bodies={}
    for p in paths:
        v=version(p);b=p.read_bytes();need(v==version(p)and len(b)==v[6],"complete stable member")
        name=str(p.relative_to(a.case_directory));rows.append(dict(path=name,**pin(b),physical=v));bodies[name]=b
    a.output.mkdir(parents=True)
    mem=io.BytesIO()
    with zipfile.ZipFile(mem,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
        for name,b in bodies.items():
            i=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i.external_attr=0o100644<<16;z.writestr(i,b,compresslevel=9)
    archive=mem.getvalue();put(a.output/"COMPLETE_CASE.zip",archive)
    z=zipfile.ZipFile(io.BytesIO(archive));need(z.testzip()is None and z.namelist()==list(bodies),"complete new ZIP CRC membership")
    for info in z.infolist():
        b=z.read(info);need(b==bodies[info.filename],"exact entire member inverse")
        at=info.header_offset;head=archive[at:at+30];need(head[:4]==b"PK\x03\x04","local header")
        n,e=struct.unpack_from("<2H",head,26);startbody=at+30+n+e;compressed=archive[startbody:startbody+info.compress_size]
        dec=zlib.decompressobj(-15);raw=dec.decompress(compressed);raw+=dec.flush()
        need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and raw==b,"every raw DEFLATE EOF and body")
    parts=[]
    for i,at in enumerate(range(0,len(archive),196608)):
        chunk=archive[at:at+196608];raw=enc(dict(schema="heptatorch.complete-native-case-ZIP-part.v1",index=i,offset=at,whole_ZIP=pin(archive),chunk=pin(chunk),content_base64=base64.b64encode(chunk).decode()))
        rel="part-%04d.json"%i;pp=put(a.output/rel,raw);parts.append(dict(path=rel,**pp,chunk=pin(chunk),offset=at))
    rebuilt=b"".join(base64.b64decode(json.loads((a.output/p["path"]).read_bytes())["content_base64"],validate=True)for p in parts)
    need(rebuilt==archive,"all transport bytes exact inverse")
    for r in rows:
        p=a.case_directory/r["path"];need(version(p)==r["physical"]and p.read_bytes()==bodies[r["path"]],"all original files unchanged")
    index=dict(schema="heptatorch.complete-native-case-custody.v1",case_directory=str(a.case_directory),ZIP=pin(archive),members=rows,member_count=len(rows),decoded_file_bytes=sum(r["bytes"]for r in rows),parts=parts,original_terminal=terminal,whole_CRC_SHA_Git_EOF_inverse=True,native_or_model_rerun=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
    ip=put(a.output/"INDEX.json",enc(index));signal.alarm(0);print(json.dumps(dict(status="PASS_COMPLETE_CASE_CUSTODY_ONLY",members=len(rows),bytes=index["decoded_file_bytes"],ZIP=index["ZIP"],INDEX=ip,parts=len(parts),wall_seconds=time.monotonic()-start),sort_keys=True))
if __name__=="__main__":main()
