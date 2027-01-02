import pathlib,hashlib,json,os,stat,resource,signal,time
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
root=pathlib.Path("/home/qq/HeptaTorch-work/polynomial-a79-integration-r68-v1")
parent=pathlib.Path("/home/qq/HeptaTorch-work/root-a79-recovery-r68-v1/installed")
assert not root.exists();root.mkdir();(root/"frozen").mkdir()
checks=[("ENTRY.py",11421,"1d56a08302ddd0b94bf60baa584237680b2ab0a651e7d62fa3ad4ae18461c743"),("package/PROFILE.json",95663,"218aee28fcd8988e583d6771fea16d39cd151cd2d4bbc6a4ee1b34b7d3f59710"),("package/source82/tools/current_runtime/source/runtime.hepta",16319537,"a79df63b3cced8f984d7b64284a66887917775521b783c0f1b6b2e82b547358a")]
fields=("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
rows=[]
for name,size,sha in checks:
 p=parent/name;assert all(not x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 assert stat.S_ISREG(a.st_mode)and len(b)==size and hashlib.sha256(b).hexdigest()==sha
 assert tuple(getattr(a,k)for k in fields)==tuple(getattr(z,k)for k in fields)==tuple(getattr(p.stat(),k)for k in fields)
 rows.append(dict(path=str(p),bytes=size,sha256=sha,physical={k:str(getattr(a,k))for k in fields}))
report=dict(schema="heptatorch.a79-polynomial.remote-source-presence.v1",status="PASS_FIXED_THREE_SOURCE_INPUTS_ONLY",files=rows,original60494_replayed=False,root_parent_modified=False,native_or_VM_executed=False)
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();p=root/"PARENT_PRESENCE.json";p.write_bytes(raw);assert p.read_bytes()==raw
print(json.dumps(report,sort_keys=True),flush=True)
