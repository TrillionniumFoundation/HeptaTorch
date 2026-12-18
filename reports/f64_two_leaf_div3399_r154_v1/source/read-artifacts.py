#!/usr/bin/env python3
import argparse,base64,hashlib,json,stat
from pathlib import Path
FILES={"source-admission.json":{"bytes":8548,"sha256":"0200a79db1929e33703f570b080530e73e9b6253ade56a77d80678bbe22b34d2"},"whole-function-inverses.json":{"bytes":94625,"sha256":"09d7adfc56b6960413518ef7bde3b5b887d578adb4960121b0d89419c3cedce9"},"function-provenance.json":{"bytes":1210076,"sha256":"19d12549bc62b8326a4cdcf349fba23de7e746496e37c19ad154f1258c76a137"},"aggregate.hepta.gz.b64":{"bytes":2393917,"sha256":"7852ed62f4c07cd42d72a3c4fa40999ba359b9f22779a076596766dadded5eb8"}}
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--name",choices=FILES,required=True);p.add_argument("--offset",type=int,required=True);a=p.parse_args()
path=Path("/dev/shm/heptatorch-ng6-f64div-r154-v1/out-v1")/a.name
s=path.lstat();assert path.resolve()==path and not path.is_symlink() and stat.S_ISREG(s.st_mode) and s.st_nlink==1
raw=path.read_bytes();z=path.lstat();assert all(getattr(s,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))
assert len(raw)==FILES[a.name]["bytes"] and hashlib.sha256(raw).hexdigest()==FILES[a.name]["sha256"]
assert 0<=a.offset<len(raw) and a.offset%65536==0
b=raw[a.offset:a.offset+65536]
print(json.dumps(dict(name=a.name,offset=a.offset,next_offset=a.offset+len(b),size=len(raw),eof=a.offset+len(b)==len(raw),sha256=hashlib.sha256(b).hexdigest(),data_base64=base64.b64encode(b).decode())))
