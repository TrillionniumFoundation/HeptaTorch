#!/usr/bin/env python3
"""Restore exact c8e33ae4 complete113 from fixed df393480 and lossless full relation."""
import argparse,base64,hashlib,json,os,resource,signal,time,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,w):
 assert not p.is_symlink()
 a=p.stat();b=p.read_bytes();c=p.stat()
 assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns)
 assert pin(b)==w
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--parent-package",required=True);ap.add_argument("--parent-entry",required=True);ap.add_argument("--source-relation",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);t=time.monotonic();cpu=time.process_time()
 assert os.nice(0)==19
 root=Path(a.source_relation);ip=root/"INDEX.json";index=json.loads(read(ip,dict(bytes=7965,sha256="4ee1338147480a0e4236bb56eda2ff61d45003e139fb1563b02667de1f621caf",git_blob_sha="f2ad0f21c7869077752f6896dbcf7372add8cd24")))
 parts=[]
 for n,row in enumerate(index["parts"]):
  j=json.loads(read(root/row["path"],row["content"]));b=base64.b64decode(j["base64"],validate=True);assert pin(b)==row["decoded"]==j["content"]and j["index"]==n and j["offset"]==sum(map(len,parts));parts.append(b)
 wire=b"".join(parts);assert pin(wire)==index["payload"];d=zlib.decompressobj();raw=d.decompress(wire)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail
 assert pin(raw)==dict(bytes=2933321,sha256="66eb3e5076d0a01210ec674c4a2007d76db1dced94c26795aedb69fb24351a20",git_blob_sha="a60931082529c666d694a0b61f2bd321c85ba460")
 r=json.loads(raw);parent=Path(a.parent_package);out=Path(a.output);assert not out.exists()
 expected={x["path"]:x for x in r["all113_files"]};assert len(expected)==113
 assert set(expected)=={p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}
 data={p:read(parent/p,x["before"])for p,x in expected.items()};entry=Path(a.parent_entry).read_bytes();assert entry==r["full_ENTRY_before"].encode()
 rt="source82/tools/current_runtime/source/runtime.hepta";change=r["patch"]["changed"];assert len(change)==1 and not r["patch"]["new_functions"];f=change[0]
 assert data[rt].count(f["before"].encode())==1
 runtime=data[rt].replace(f["before"].encode(),f["after"].encode(),1);assert pin(runtime)==r["candidate_runtime"]and runtime.replace(f["after"].encode(),f["before"].encode(),1)==data[rt]
 u=r["changed_unit"];assert data[u["path"]]==u["before"].encode()
 mp=json.loads(data["PROFILE.json"])["source_manifest"]
 assert data[mp]==r["full_manifest_before"].encode()and data["PROFILE.json"]==r["full_PROFILE_before"].encode()
 changed={rt:runtime,u["path"]:u["after"].encode(),mp:r["full_manifest_after"].encode(),"PROFILE.json":r["full_PROFILE_after"].encode()}
 assert len(changed)==4 and sum(not x["unchanged"]for x in expected.values())==4
 new={**data,**changed};assert all(pin(new[p])==x["after"]for p,x in expected.items())
 out.mkdir();rows=[]
 for p,b in sorted(new.items()):
  put(out/"package"/p,b);s=(out/"package"/p).stat();rows.append(dict(path=p,content=pin(b),physical_decimal_strings={k:str(getattr(s,k))for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_mode")}))
 put(out/"ENTRY.py",r["full_ENTRY_after"].encode())
 assert all((out/"package"/p).read_bytes()==new[p]for p in new)and len(rows)==113
 assert all(read(parent/p,expected[p]["before"])==data[p]for p in data)and Path(a.parent_entry).read_bytes()==entry
 used=time.process_time()-cpu;wall=time.monotonic()-t;assert used<=10 and wall<=15
 report=dict(schema="heptatorch.c8e33ae4.portable-complete113-lossless-restore.v1",status="PASS_EXACT_113_AND_ENTRY_BYTE_RESTORATION",limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),CPU_seconds=used,wall_seconds=wall,maxrss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,runtime=pin(runtime),PROFILE=pin(new["PROFILE.json"]),ENTRY=pin(r["full_ENTRY_after"].encode()),files=rows,complete_forward_reverse=True,parent_unchanged=True,new_physical_identity=True,source_gate_rerun=False,native_VM_Torch_executed=False,construction_auxiliary_import_census_not_used=True)
 put(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps(dict(status=report["status"],files=113,CPU_seconds=used,wall_seconds=wall,REPORT=pin(enc(report))),sort_keys=True),flush=True)
if __name__=="__main__":main()
