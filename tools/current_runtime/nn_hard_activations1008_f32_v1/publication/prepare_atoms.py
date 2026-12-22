import hashlib,json,os,stat,sys,tarfile,time
from pathlib import Path,PurePosixPath
F=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def phy(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return {k:str(getattr(s,k))for k in F}
def read(p,w=None):
 ph=phy(p);b=p.read_bytes();assert phy(p)==ph and len(b)==int(ph["st_size"])
 if w:assert pin(b)==w,str(p)
 return b,ph
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return pin(b)
def safe(n):
 p=PurePosixPath(n);assert str(p)==n and n and not p.is_absolute()and "\\"not in n and all(x not in(".","..")for x in p.parts)
 return n
D=json.loads(sys.stdin.read());out=Path(D["output"]);out.mkdir(mode=0o700,parents=True,exist_ok=False);save(out/"request.json",enc(D));save(out/"prepare_atoms.py",Path(__file__).read_bytes()) if "__file__" in globals() and Path(__file__).is_file() else None
parent=Path(D["parent_restore"]);pr,pp=read(parent/"manifest.json",D["parent_manifest"]);pm=json.loads(pr);assert pm["schema"]=="heptatorch.abs-softplus-logsigmoid-joint.scientific-base.v1";pa={}
for r in pm["files"]:
 if r["sha256"]in pa:assert pa[r["sha256"]]==r["bytes"]
 pa[r["sha256"]]=r["bytes"]
assert len(pm["files"])==96765 and sum(r["bytes"]for r in pm["files"])==2237663503
summaries=[]
for spec in D["scopes"]:
 started=time.monotonic();base=out/spec["name"];base.mkdir();atoms=base/"atoms";atoms.mkdir();archive=Path(spec["archive"]["path"]);ar,aph=read(archive,{k:spec["archive"][k]for k in("bytes","sha256")})
 invraw,iph=read(Path(spec["inventory"]["path"]),{k:spec["inventory"][k]for k in("bytes","sha256")});hr,hph=read(Path(spec["handoff"]["path"]),{k:spec["handoff"][k]for k in("bytes","sha256")});inv=json.loads(invraw);handoff=json.loads(hr)
 assert len(inv["files"])==spec["files"]and sum(r["bytes"]for r in inv["files"])==spec["bytes"]
 expected={safe(r["relative"]):r for r in inv["files"]};assert len(expected)==spec["files"];seen=set();catalog={};normalized=[];shared_reads={}
 with tarfile.open(archive,"r:xz")as t:
  for member in t:
   name=safe(member.name);assert member.isfile()and name not in seen;seen.add(name);b=t.extractfile(member).read();assert len(b)==member.size
   if name=="scientific-inputs.json":assert b==invraw
   elif name=="handoff.json":assert b==hr
   else:
    r=expected[name];assert pin(b)=={k:r[k]for k in("bytes","sha256")}and member.mode==stat.S_IMODE(int(r["physical"]["st_mode"]))
    source=r.get("original_path",r["path"]);assert Path(source).is_absolute();relative="originals/"+source.lstrip("/");safe(relative)
    row={"source":source,"current_source_at_handoff":r["path"],"path":relative,"bytes":r["bytes"],"sha256":r["sha256"],"mode":member.mode,"historical_physical":{k:str(r["physical"][k])for k in F},"archive_member":name}
    normalized.append(row)
    sha=r["sha256"]
    if sha in catalog:assert catalog[sha]["bytes"]==len(b)
    elif sha in pa:
     assert pa[sha]==len(b);pb,pbh=read(parent/"atoms"/sha,{"bytes":len(b),"sha256":sha});assert pb==b
     shared_reads[sha]={"path":str(parent/"atoms"/sha),"physical":pbh};catalog[sha]={"sha256":sha,"bytes":len(b),"origin":"immutable_joint3892"}
    else:save(atoms/sha,b);catalog[sha]={"sha256":sha,"bytes":len(b),"origin":"this_packet"}
 assert seen==set(expected)|{"scientific-inputs.json","handoff.json"}and len({r["source"]for r in normalized})==len(normalized)
 auxiliary=[]
 for name,p,w in [("metadata/scientific-inputs.json",Path(spec["inventory"]["path"]),spec["inventory"]),("metadata/handoff.json",Path(spec["handoff"]["path"]),spec["handoff"]),*[(n,Path(v["path"]),v)for n,v in spec["auxiliary"].items()]]:
  b,bph=read(p,{k:w[k]for k in("bytes","sha256")});q={"path":safe(name),**pin(b),"mode":stat.S_IMODE(int(bph["st_mode"]))};auxiliary.append(q);sha=q["sha256"]
  if sha not in catalog:
   if sha in pa:
    pb,pbh=read(parent/"atoms"/sha,{"bytes":len(b),"sha256":sha});assert pb==b;shared_reads[sha]={"path":str(parent/"atoms"/sha),"physical":pbh};catalog[sha]={"sha256":sha,"bytes":len(b),"origin":"immutable_joint3892"}
   else:save(atoms/sha,b);catalog[sha]={"sha256":sha,"bytes":len(b),"origin":"this_packet"}
 manifest={"schema":"heptatorch.activation-scientific-manifest.v1","scope":spec["name"],"files":normalized,"source_archive":{k:spec["archive"][k]for k in("bytes","sha256")},"historical_physical_identities_separate_from_current":True,"private_operator_SDK_included":False}
 mp=save(base/"manifest.json",enc(manifest));cp=save(base/"catalog.json",enc({"schema":"heptatorch.activation-shared-atoms.v1","parent_namespace":D["parent_tree"],"parent_manifest":D["parent_manifest"],"manifest":mp,"atoms":list(catalog.values())}));ap=save(base/"auxiliary-index.json",enc({"schema":"heptatorch.activation-auxiliary.v1","files":auxiliary}))
 archive_out=base/"scientific-atoms.tar.xz"
 with tarfile.open(archive_out,"x:xz",preset=6)as t:
  for n in("manifest.json","catalog.json","auxiliary-index.json"):t.add(base/n,arcname=n,recursive=False)
  for sha,r in sorted(catalog.items()):
   if r["origin"]=="this_packet":t.add(atoms/sha,arcname="atoms/"+sha,recursive=False)
 observed=set()
 with tarfile.open(archive_out,"r:xz")as t:
  for m in t:
   assert m.isfile()and m.name not in observed;observed.add(m.name);b=t.extractfile(m).read()
   if m.name.startswith("atoms/"):assert pin(b)=={k:catalog[m.name[6:]][k]for k in("bytes","sha256")}
   else:assert b==(base/m.name).read_bytes()
 assert observed=={"manifest.json","catalog.json","auxiliary-index.json"}|{"atoms/"+s for s,r in catalog.items()if r["origin"]=="this_packet"}
 for sha,v in shared_reads.items():assert read(Path(v["path"]),{"bytes":pa[sha],"sha256":sha})[1]==v["physical"]
 assert read(archive)==(ar,aph)and read(Path(spec["inventory"]["path"]))==(invraw,iph)and read(Path(spec["handoff"]["path"]))==(hr,hph)
 report={"status":"PASS_COMPLETE_ARCHIVE_TO_SHARED_ATOMS_WITH_FULL_MEMBER_READBACK","scope":spec["name"],"files":spec["files"],"scientific_bytes":spec["bytes"],"archive":{**pin(archive_out.read_bytes()),"path":str(archive_out)},"manifest":mp,"catalog":cp,"auxiliary_index":ap,"auxiliary_files":len(auxiliary),"unique_atoms":len(catalog),"local_atoms":sum(r["origin"]=="this_packet"for r in catalog.values()),"shared_atoms":len(shared_reads),"local_atom_bytes":sum(r["bytes"]for r in catalog.values()if r["origin"]=="this_packet"),"shared_atom_bytes":sum(r["bytes"]for r in catalog.values()if r["origin"]=="immutable_joint3892"),"all_original_member_bytes_and_modes_preserved":True,"all_original_current_physical9_unchanged":True,"new_native_Torch_compiler_execution":False,"seconds":time.monotonic()-started}
 save(base/"report.json",enc(report));summaries.append(report);print(json.dumps(report,sort_keys=True),flush=True)
assert read(parent/"manifest.json",D["parent_manifest"])==(pr,pp)
save(out/"report.json",enc({"status":"PASS_BOTH_COMPLETE_SCIENTIFIC_POPULATIONS_TO_SHARED_ATOMS","scopes":summaries}))
