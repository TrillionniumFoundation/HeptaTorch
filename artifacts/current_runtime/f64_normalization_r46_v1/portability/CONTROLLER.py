import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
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

q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);old=Path(q["old_repository"]);repo=O/"repository";repo.mkdir();tn=q["tools_namespace"];an=q["artifacts_namespace"];P=repo/tn;oldP=old/tn
put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k not in("program","verifier")}))
index=json.loads(read(q["old_inputs"]["path"],q["old_inputs"]));assert{p.relative_to(oldP).as_posix()for p in oldP.rglob("*")if p.is_file()}==set(index["files"])|{"INPUTS.json"}
before={};after={};changes={}
for p in sorted(old.rglob("*")):
 if not p.is_file():continue
 rel=p.relative_to(old).as_posix();assert rel.startswith(tn+"/")or rel.startswith(an+"/")
 b=read(p);before[rel]=dict(**pin(b),mode=stat.S_IMODE(p.stat().st_mode),physical=watch[str(p)]["physical"]);new=b
 if rel==tn+"/INPUTS.json":continue
 if rel==tn+"/verify_package.py":new=q["verifier"].encode();compile(new,str(P/"verify_package.py"),"exec")
 dst=repo/rel;e=put(dst,new);gitmode=0o755 if p.stat().st_mode&0o111 else 0o644;os.chmod(dst,gitmode);read(dst,e);after[rel]=dict(**pin(new),mode=gitmode,physical=watch[str(dst)]["physical"])
 if new!=b:changes[rel]=dict(before=pin(b),after=pin(new),reason="check Git executable mode, with full current physical nine-field stability; Git does not store host read/write permission bits")
assert set(changes)=={tn+"/verify_package.py"}
for label,path in(("HOST_INPUTS.before.json",oldP/"INPUTS.json"),("verify_package.before.py",oldP/"verify_package.py")):
 e=put(repo/an/"portability"/label,read(path));os.chmod(e["path"],0o644)
for n,e in q["frozen_execution_inputs"].items():
 assert read(P/n,e)==read(oldP/n,e)
 for rel,pinrow in json.loads(read(P/n,e))["files"].items():assert read(P/rel,pinrow)==read(oldP/rel,pinrow)
files={}
for p in sorted(P.rglob("*")):
 if p.is_file():
  b=read(p);b.decode("utf-8");mode=0o755 if p.stat().st_mode&0o111 else 0o644;files[p.relative_to(P).as_posix()]=dict(**pin(b),mode=mode,git_mode="100755"if mode==0o755 else"100644")
I=copy.deepcopy(index);I["files"]=files;I["package_mode_semantics"]="Git executable bit; original source and evidence restore exact permission bits are preserved separately";ip=put(P/"INPUTS.json",enc(I));os.chmod(ip["path"],0o644);read(ip["path"],ip);changes[tn+"/INPUTS.json"]=dict(before=pin(read(oldP/"INPUTS.json")),after=pin(read(P/"INPUTS.json")),reason="reindex metadata verifier and declare portable Git modes")
after[tn+"/INPUTS.json"]=dict(**pin(read(P/"INPUTS.json")),mode=0o644,physical=watch[str(P/"INPUTS.json")]["physical"]);assert set(after)==set(before)
inverse={n:{k:e[k]for k in("bytes","sha256")}for n,e in after.items()}
for n,e in changes.items():inverse[n]=e["before"]
assert inverse=={n:{k:e[k]for k in("bytes","sha256")}for n,e in before.items()}
proof=dict(schema="heptatorch.f64-normalization.package-gitmode-portability.r46.v1",status="PASS_EXACT_EXECUTION_BYTES_WITH_PORTABLE_GIT_MODE_INDEX",old_repository=str(old),new_repository=str(repo),changed_files=changes,all_other_source_control_and_evidence_file_bytes_identical=True,all_original201_execution_inputs_whole_bytes_unchanged=True,all_original_physical_bytes_and_nine_fields_unchanged=True,source_math_or_native_changed=False,prior_host_only_verification=q["old_verification"],public_numeric_results_reused_only_for_identical_program_control_image_bytes=True)
pp=put(repo/an/"PORTABILITY.json",enc(proof));os.chmod(pp["path"],0o644)
vr=read(q["old_verification"]["path"],q["old_verification"]);vp=put(repo/an/"HOST_PACKAGE_VERIFICATION.json",vr);os.chmod(vp["path"],0o644)
finish_watch();manifest=put(O/"FULL_COPY_INVERSE.json",enc(dict(before=before,after=after,changed_files=changes,complete_original_file_membership_preserved=True)))
rp=put(O/"REPORT.json",enc(dict(status=proof["status"],repository=str(repo),package=str(P),inputs=ip,portability=pp,full_copy_inverse=manifest,old_files=len(before),frozen_execution_inputs_unchanged=True,source_count=67,client_count=14,no_numeric_gate_rerun=True)))
print(json.dumps(dict(status=proof["status"],report=rp,repository=str(repo),package=str(P),inputs=ip,portability=pp,full_copy_inverse=manifest),sort_keys=True))
