#!/usr/bin/env python3
import argparse,base64,hashlib,json,stat
from pathlib import Path
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--offset",type=int,required=True);a=p.parse_args()
path=Path("/dev/shm/heptatorch-ng6-sub36-complete-r153-v2/restored-v1/report.json")
s=path.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not path.is_symlink() and path.resolve()==path
raw=path.read_bytes();z=path.lstat();assert all(getattr(s,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))
assert len(raw)==880938 and hashlib.sha256(raw).hexdigest()=="25c2885627247fe1452d61fa184b4b79477b5a5d0b44e7425e023c608c87d556"
assert 0<=a.offset<len(raw) and a.offset%65536==0
part=raw[a.offset:a.offset+65536]
print(json.dumps(dict(offset=a.offset,next_offset=a.offset+len(part),total=len(raw),eof=a.offset+len(part)==len(raw),sha256=hashlib.sha256(part).hexdigest(),data_base64=base64.b64encode(part).decode())))
