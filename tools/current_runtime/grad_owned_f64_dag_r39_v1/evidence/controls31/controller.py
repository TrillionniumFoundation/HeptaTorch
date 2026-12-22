import json,os,sys,stat,hashlib,subprocess,time,copy
from pathlib import Path
D=json.load(sys.stdin);root=Path(D["root"]);assert not root.exists() and root.is_absolute();root.mkdir(mode=0o700)
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def nine(s):return {k:str(getattr(s,k))for k in FIELDS}
def sha(b):return hashlib.sha256(b).hexdigest()
def jb(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 p.chmod(0o600)
watch={}
def read(p,pin=None):
 p=Path(p);a=p.lstat();assert p.is_absolute() and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not any(q.is_symlink()for q in (p,*p.parents)),str(p)
 b=p.read_bytes();s=nine(p.lstat());assert nine(a)==s
 if pin:assert len(b)==pin["bytes"]and sha(b)==pin["sha256"],str(p)
 item=dict(path=str(p),bytes=len(b),sha256=sha(b),physical9=s)
 if str(p)in watch:assert watch[str(p)]==item
 else:watch[str(p)]=item
 return b
put(root/"controller.py",D["controller_source"].encode());put(root/"input.json",jb({k:v for k,v in D.items()if k!="controller_source"}))
profile=copy.deepcopy(D["profile"]);baseline={}
for name,p in D["baselines"].items():baseline[name]=json.loads(read(p["path"],p))
for e in D["guards"]:read(e["path"],e)
for e in D["products"].values():read(e["path"],e)
profile["products"]=D["products"];profile["variant"]="old-frontend-owned-gradient-f64-dag-r39"
put(root/"native-only.profile.json",jb(profile))
client=root/"client/heptatorch";client.mkdir(parents=True,mode=0o700)
old_root=Path(profile["bindings"])
for name,pin in profile["modules"].items():
 raw=read(old_root/name,pin)
 if name=="_tensor.py":raw=read(D["gradient_frontend"]["path"],D["gradient_frontend"])
 put(client/name,raw)
profile["bindings"]=str(client);profile["modules"]["_tensor.py"]={k:D["gradient_frontend"][k]for k in("bytes","sha256")}
profile["variant"]="gradient-only-frontend-owned-gradient-f64-dag-r39"
put(root/"owned.profile.json",jb(profile));put(root/"inputs-before.json",jb(watch))
runs=[("native-only13",D["probe13"],D["plan13"],root/"native-only.profile.json","native13"),("owned13",D["probe13"],D["plan13"],root/"owned.profile.json","owned13"),("owned5",D["probe5"],D["plan5"],root/"owned.profile.json","owned5")]
steps=[];reports={};compared=[]
def semantic(row):return {k:v for k,v in row.items()if k!="transport"}
for name,probe,plan,pp,reference_name in runs:
 out=root/name;cmd=[sys.executable,"-I","-S","-B",probe,"--profile",str(pp),"--plan",plan,"--output",str(out)]
 put(root/(name+".command.json"),jb(cmd));t=time.monotonic()
 p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":""},timeout=240)
 put(root/(name+".stdout"),p.stdout);put(root/(name+".stderr"),p.stderr)
 term=dict(name=name,returncode=p.returncode,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(p.stdout),stdout_sha256=sha(p.stdout),stderr_bytes=len(p.stderr),stderr_sha256=sha(p.stderr),elapsed_seconds=time.monotonic()-t)
 put(root/(name+".process.json"),jb(term));steps.append(term)
 assert p.returncode==0 and p.stderr==b"",term
 raw=(out/"report.json").read_bytes();r=json.loads(raw);reports[name]=dict(path=str(out/"report.json"),bytes=len(raw),sha256=sha(raw))
 rows=r["cases"];ref=baseline[reference_name]["cases"];assert len(rows)==len(ref)
 assert r["whole_source_bytes_and_nine_fields_unchanged"]and r["Torch_executed"]is False
 for x,y in zip(rows,ref,strict=True):
  assert semantic(x)==semantic(y),(name,x.get("id",x.get("case",{})))
  for key in ("frames","commands","requests","responses"):assert x["transport"][key]==y["transport"][key],(name,key)
  assert x["audit_before"]is True and x["audit_after"]is True and not x.get("errors",[])
  if name!="native-only13":assert all(z["status"]=="REJECTED"and z["native_status"]==1 for z in x["revocation"])
 compared.append(dict(name=name,cases=len(rows),all_semantic_fields_exact=True,all_complete_request_and_response_frames_exact=True))
 print(json.dumps(dict(step=name,status="PASS",cases=len(rows))),flush=True)
after={}
for path,old in list(watch.items()):
 b=read(path,old);after[path]=watch[path];assert after[path]==old
put(root/"inputs-after.json",jb(after))
report=dict(schema="heptatorch.owned-gradient-f64-dag-controls.r39.v1",status="PASS",
 native_image=D["products"]["image"],frontend=D["gradient_frontend"],fixed_unique_constructor_and_repeat_cases=18,
 native_only_constructor_controls=13,total_native_sessions=31,all_31_sessions_exit0_and_complete_frames=True,
 all18_owned_frontend_released_handles_revoked_status1=True,all_audits_true=True,
 all_original_semantic_observations_and_wire_frames_exact=True,whole_input_bytes_and_current9_unchanged=True,
 original_fixed_probes_and_populations_unchanged=True,comparisons=compared,reports=reports,steps=steps,
 Torch_executed=False,numerical_qualification=False,full_rewrite_complete=False,all17_global_gates="HOLD")
put(root/"report.json",jb(report));print(json.dumps({k:v for k,v in report.items()if k not in("comparisons","reports","steps","frontend","native_image")},sort_keys=True))
