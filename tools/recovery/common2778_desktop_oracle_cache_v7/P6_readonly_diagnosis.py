import hashlib,importlib.util,json,os,stat,sys,time,traceback
from pathlib import Path
P=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v6")
O=Path("/tmp/HeptaTorch-common2778-P6-immutable-diagnosis-v1");O.mkdir(exist_ok=False)
def need(x,m):
    if not x:raise ValueError(m)
def load(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def ident(path):
    s=path.stat();h=hashlib.file_digest(path.open("rb"),"sha256").hexdigest();t=path.stat()
    need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_mode),"changed file")
    return dict(bytes=t.st_size,sha256=h,mode=stat.S_IMODE(t.st_mode),device=t.st_dev,inode=t.st_ino,mtime_ns=t.st_mtime_ns,ctime_ns=t.st_ctime_ns)
def save(name,v):(O/name).write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
inputs=[P/"source/tests/pinned_reference_custody.py",P/"source/tests/rankn_float_unary_v1/reference_identity.py",P/"source/compatibility/pytorch-official-wheel-members.json",P/"failure.json",P/"verify.py",P/"install_dependencies.py"]
before={str(x):ident(x) for x in inputs}
custody=load(inputs[0],"original_exact_installed_member_mode");identity=load(inputs[1],"original_exact_file_identity")
anchor=json.loads(inputs[2].read_bytes());need(hashlib.sha256(inputs[2].read_bytes()).hexdigest()==custody.WHEEL_MEMBERS,"whole original anchor")
members=custody.immutable_members(anchor);need(len(members)==12567,"all original immutable members")
site=P/"environment/lib/python3.12/site-packages"
need((site/anchor["dist_info"]).is_dir(),"actual installed original distribution")
rows={};diffs=[];modepairs={};start=time.monotonic()
for name,expected in sorted(members.items()):
    actual=identity.file_identity(site/name);wanted=dict(bytes=expected["bytes"],sha256=expected["sha256"],mode=custody.installed_mode(expected))
    row=dict(actual=actual,expected=wanted);rows[name]=row
    fields=[k for k in wanted if wanted[k]!=actual[k]]
    if fields:diffs.append(dict(path=name,fields=fields,actual={k:actual[k] for k in fields},expected={k:wanted[k] for k in fields}))
    key=f'{actual["mode"]:04o}/{wanted["mode"]:04o}';modepairs[key]=modepairs.get(key,0)+1
need(all(ident(Path(p))==old for p,old in before.items()),"all original inputs unchanged")
save("all-installed-members.json",rows);save("all-differences.json",diffs)
result=dict(status="COMPLETE_READ_ONLY_ORIGINAL_MEMBER_DIAGNOSIS",members=len(rows),differences=len(diffs),
    content_mismatches=sum(any(k in ("bytes","sha256") for k in d["fields"]) for d in diffs),
    mode_only=sum(d["fields"]==["mode"] for d in diffs),mode_pairs=modepairs,
    first=diffs[0] if diffs else None,elapsed_seconds=time.monotonic()-start,
    diagnostic_current_process_umask=next((x.split(":",1)[1].strip() for x in Path("/proc/self/status").read_text().splitlines() if x.startswith("Umask:")),None),
    original_installation_umask_not_recorded=True,original_failure_retained=True,
    original_inputs=before,full_members=ident(O/"all-installed-members.json"),full_differences=ident(O/"all-differences.json"),
    Oracle_qualification=False,Torch_imports=0,native_processes=0)
save("report.json",result)
print(json.dumps(result,sort_keys=True),flush=True)
