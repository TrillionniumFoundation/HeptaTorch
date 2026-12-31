#!/usr/bin/env python3
"""Read the exact original Owner-v9 formal archive without executing its code."""
import argparse, hashlib, json, os, stat, zipfile, zlib
from pathlib import Path, PurePosixPath
EXPECTED_BYTES=239660211
EXPECTED_SHA256="163486394f239d0fa426b62151428ed60fec9afaa5a2257af73a5ddd75865e9e"
def need(v,m):
    if not v: raise ValueError(m)
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def version(s):return tuple(getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
def main():
    p=argparse.ArgumentParser();p.add_argument("--archive",type=Path,required=True);p.add_argument("--output",type=Path,required=True);q=p.parse_args()
    need(not q.output.exists(),"fresh audit output");q.output.mkdir(parents=True)
    before=q.archive.stat();h=hashlib.sha256();count=0
    with q.archive.open("rb")as f:
        for b in iter(lambda:f.read(1<<20),b""):h.update(b);count+=len(b)
    need(count==EXPECTED_BYTES and h.hexdigest()==EXPECTED_SHA256,"entire original ZIP pin")
    rows={};total=0
    with zipfile.ZipFile(q.archive)as z:
        infos=z.infolist();need(len(infos)==14396 and len({i.filename for i in infos})==len(infos),"complete unique original inventory")
        for i in infos:
            n=i.filename;r=PurePosixPath(n)
            need(n==str(r)and not r.is_absolute()and ".."not in r.parts and "\\"not in n and not i.is_dir(),"complete canonical file member")
            need(not stat.S_ISLNK(i.external_attr>>16)and not i.flag_bits&1,"ordinary unencrypted archive file")
            h=hashlib.sha256();crc=0;length=0
            with z.open(i)as f:
                for b in iter(lambda:f.read(1<<20),b""):
                    length+=len(b);need(length<=i.file_size,"bounded declared member");h.update(b);crc=zlib.crc32(b,crc)
            need(length==i.file_size and crc&0xffffffff==i.CRC,"entire member CRC and exact EOF")
            rows[n]={"bytes":length,"sha256":h.hexdigest(),"CRC32":"%08x"%(crc&0xffffffff)}
            total+=length
    need(total==1182770078 and version(before)==version(q.archive.stat()),"whole inventory and physical ZIP unchanged")
    raw=enc({"schema":"heptatorch.query-journal-v9.complete-archive-audit.v1","status":"PASS_COMPLETE_ARCHIVE_TRANSPORT_ONLY","run":52906211096,"head":"cb1fbf9d133d26a8be25eed025079cf3f4a76a60","artifact":18308435984,"archive":{"bytes":EXPECTED_BYTES,"sha256":EXPECTED_SHA256},"files":rows,"file_count":len(rows),"complete_bytes":total,"native_execution_performed":False,"original3043_qualification":None})
    (q.output/"COMPLETE_ARCHIVE_INVENTORY.json").write_bytes(raw)
    print(json.dumps({"status":"PASS_COMPLETE_ARCHIVE_TRANSPORT_ONLY","files":len(rows),"bytes":total,"inventory":{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}},sort_keys=True))
if __name__=="__main__":main()
