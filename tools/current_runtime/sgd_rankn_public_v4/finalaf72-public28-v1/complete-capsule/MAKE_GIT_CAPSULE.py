#!/usr/bin/env python3
"""Create bounded reversible Git carriers of the complete original28 archive."""
import base64,hashlib,json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    assert p.read_bytes()==b
body=(ROOT/"HeptaTorch_af72_Public28_Complete_Original_Capture.zip").read_bytes()
assert len(body)==17331434 and hashlib.sha256(body).hexdigest()=="bdee190fd9637621dcb016371c6601b0911e03a676730b5d138df77c13bbba98"
dest=ROOT/"git-capsule";dest.mkdir(exist_ok=False);rows=[]
for offset in range(0,len(body),196608):
    chunk=body[offset:offset+196608];name="ARCHIVE_PART_%03d.json"%(offset//196608)
    carrier=enc(dict(schema="heptatorch.complete-original28-archive-part.v1",archive_sha256=hashlib.sha256(body).hexdigest(),offset=offset,decoded=pin(chunk),base64=base64.b64encode(chunk).decode()))
    put(dest/name,carrier);rows.append(dict(path=name,offset=offset,decoded=pin(chunk),**pin(carrier)))
index=(ROOT/"COMPLETE_CAPTURE_INDEX.json").read_bytes();put(dest/"COMPLETE_CAPTURE_INDEX.json",index)
manifest=dict(schema="heptatorch.complete-original28-git-capsule.v1",archive=pin(body),part_count=len(rows),parts=rows,complete_member_index=pin(index),all_original_cases=28,original_resource_failed_cases=[22,23],source_population_qualified=False,new_model_execution=False)
put(dest/"CAPSULE.json",enc(manifest))
print(json.dumps(dict(archive=manifest["archive"],parts=len(rows),files=len(rows)+2,manifest=pin(enc(manifest))),sort_keys=True))
