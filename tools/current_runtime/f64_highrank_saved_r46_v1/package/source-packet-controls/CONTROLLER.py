import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in (p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def tree(root,pins):
 root=Path(root);assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(pins),str(root)
 return {n:read(root/n,e)for n,e in pins.items()}
def finish_watch():
 for p,v in list(watch.items()):read(p,v)

import io,tarfile
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);P=O/"package";P.mkdir();put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc(q))
S=json.loads(read(q["source"]["path"],q["source"]));A=json.loads(read(S["parent"]["path"],S["parent"]));R=json.loads(read(q["cold_report"]["path"],q["cold_report"]));assert S["status"]=="PASS_SOURCE_ONLY"and S["complete62_inverse"]and S["complete14_inverse"]and S["all_ABIs_preserved"]and S["all14limits_unchanged"]and S["functions"]==4148 and S["unit_count"]==44 and S["external_calls_after"]==21193
base=tree(A["candidate"],S["before"]);final=tree(S["candidate"],S["after"]);active=tree(S["client14"],S["client_after"]);assert len(base)==len(final)==62 and len(active)==14
H=json.loads(read(q["controls"]["path"],q["controls"]));controlpins={x["relative"]:{k:x[k]for k in("bytes","sha256")}for x in H["files"]};controls=tree(H["package"],controlpins);oldclient={ "heptatorch/"+n:read(Path(q["original57_client14"])/"heptatorch"/n,p)for n,p in H["client"].items()};assert len(oldclient)==14
assert R["source"]==q["source"]and R["native"]==q["native"]and R["functions"]==4148 and R["units"]==44 and R["processes"]==45 and R["external_calls"]==21193
members={"source62/"+n:b for n,b in base.items()}|{"client14/"+n:b for n,b in active.items()}|{"original57-client14/"+n:b for n,b in oldclient.items()}
def packed(data):
 stream=io.BytesIO()
 with tarfile.open(fileobj=stream,mode="w:xz",format=tarfile.USTAR_FORMAT,preset=6)as tar:
  for name,raw in sorted(data.items()):
   info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o444;info.uid=info.gid=info.mtime=0;info.uname=info.gname="";tar.addfile(info,io.BytesIO(raw))
 raw=stream.getvalue()
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:xz")as tar:
  rows=tar.getmembers();assert len(rows)==len(data)and{m.name for m in rows}==set(data)
  for m in rows:assert m.isfile()and tar.extractfile(m).read()==data[m.name]
 return raw
put(P/"source-base.tar.xz",packed(members));put(P/"original72-controls.tar.xz",packed(controls));put(P/"composition.py",read(q["composition"]["path"],q["composition"]))
changes={}
for n,c in S["changed_functions"].items():
 b=read(c["before"]["path"],c["before"]);a=read(c["after"]["path"],c["after"]);before_name="delta/"+n+".before.hepta";after_name="delta/"+n+".after.hepta";put(P/before_name,b);put(P/after_name,a);changes[n]=dict(before=before_name,after=after_name,unit="tools/current_runtime/source/units/"+c["owner"]+".hepta",owner=c["owner"],reason=c["reason"],before_pin=pin(b),after_pin=pin(a))
put(P/"delta/manifest.after.json",final["tools/current_runtime/source/manifest.json"])
D=Path(R["native"]["path"]).parent
for n,p in R["products"].items():read(p["path"],p)
contract=dict(schema="heptatorch.f64-highrank.portable-source-contract.r46.v1",source=q["source"],parent_source=S["parent"],qualified_private_native=q["native"],before_source62=S["before"],after_source62=S["after"],active_client14=S["client_after"],original57_client14={n:pin(b)for n,b in oldclient.items()},archive_members={n:pin(b)for n,b in members.items()},original72_controls={n:pin(b)for n,b in controls.items()},changes=changes,changed_units=S["changed_units"],native={k:q["native"][k]for k in("bytes","sha256")},products={n:{k:p[k]for k in("bytes","sha256")}for n,p in R["products"].items()},link_request=pin(read(D/"link.request.bin")),tools={n:{k:v[k]for k in("bytes","sha256")}for n,v in q["tools"].items()},limits=S["limits"],functions=4148,units=44,processes=45,external_calls_before=21190,external_calls_after=21193,complete_source_and_client_inverse_required=True,all_other4146_functions_unchanged=True,full_pytorch_rewrite_complete=False)
put(P/"SOURCE_CONTRACT.json",enc(contract))
for n,b in q["scripts"].items():compile(b,n,"exec");put(P/n,b.encode())
files={p.relative_to(P).as_posix():pin(read(p))for p in sorted(P.rglob("*"))if p.is_file()};ip=put(P/"SOURCE_INPUTS.json",enc(dict(schema="heptatorch.f64-highrank.source-inputs.r46.v1",files=files)))
finish_watch();report=put(O/"REPORT.json",enc(dict(status="PASS_COMPLETE_PORTABLE_SOURCE_PACKET_ONLY",package=str(P),source_inputs=ip,source=q["source"],native=q["native"],files=files,source_archive_members=len(members),control_archive_members=len(controls),complete_archives_verified=True,all_input_bytes_and_nine_fields_unchanged=True,inputs=watch,public_entry_execution_pending=True)))
print(json.dumps(dict(status="PASS_COMPLETE_PORTABLE_SOURCE_PACKET_ONLY",report=report,package=str(P),source_inputs=ip,files=len(files)+1,source_archive=files["source-base.tar.xz"],controls_archive=files["original72-controls.tar.xz"],members=len(members),controls=len(controls))),flush=True)
