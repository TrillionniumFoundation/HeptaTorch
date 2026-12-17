import hashlib,json,stat,subprocess,traceback
from pathlib import Path
I=Path("/tmp/heptatorch-full35-joint-final-source-inputs-c10d-v1.json")
O=Path("/tmp/heptatorch-full35-joint-final-driver-mode-c10d-v1.json")
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
raw=I.read_bytes();need(sha(raw)=="1982c89e8cab32eb85eb686f9486d5bbbc1233ca4016f476941af5b856bc837b","complete fixed input")
d=json.loads(raw);R=Path(d["repository"]).resolve(strict=True)
names=sorted(set(d["expected_source_files"])|set(d["additional_sources"]))
commit=d["commit"]
need(type(commit) is str and len(commit)==40 and all(c in "0123456789abcdef" for c in commit),"complete fixed Git commit")
G=Path("/tmp/heptatorch-full35-joint-final-git-preparation-c10d-v1")
need(not G.exists(),"one new complete Git preparation record")
G.mkdir()
commands=[
 ("fetch",["/usr/bin/git","-C",str(R),"fetch","--depth","1","origin",commit],None),
 ("sparse",["/usr/bin/git","-C",str(R),"sparse-checkout","set","--no-cone","--stdin"],("\n".join("/"+n for n in names)+"\n").encode()),
 ("checkout",["/usr/bin/git","-C",str(R),"checkout","--detach",commit],None)]
for label,argv,stdin in commands:
 folder=G/label;folder.mkdir()
 (folder/"request.json").write_text(json.dumps(dict(argv=argv,timeout_seconds=180),indent=2)+"\n")
 child=subprocess.run(argv,input=stdin,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
 (folder/"stdout").write_bytes(child.stdout);(folder/"stderr").write_bytes(child.stderr)
 (folder/"terminal.json").write_text(json.dumps(dict(argv=argv,exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(child.stdout),stdout_sha256=sha(child.stdout),stderr_bytes=len(child.stderr),stderr_sha256=sha(child.stderr)),indent=2)+"\n")
 need(child.returncode==0,"complete actual Git preparation: "+label)
head=subprocess.run(["/usr/bin/git","-C",str(R),"rev-parse","HEAD"],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
need(head.stdout.decode().strip()==commit and not head.stderr,"actual fixed Git checkout")
r=subprocess.run(["/usr/bin/git","-C",str(R),"ls-files","-s","--",*names],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
need(not r.stderr,"whole index output");index={}
for line in r.stdout.decode().splitlines():
 meta,name=line.split("\t",1);mode,blob,stage=meta.split();need(stage=="0" and name not in index,"unique index")
 index[name]=(int(mode,8),blob)
need(set(index)==set(names),"complete source closure")
rows=[]
for name in names:
 p=R/name;b=p.read_bytes();f=p.lstat();git=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
 need(p.resolve(strict=True)==p and stat.S_ISREG(f.st_mode) and f.st_nlink==1,"own isolated regular clone")
 mode,blob=index[name];need(stat.S_ISREG(mode) and git==blob,"complete actual index bytes")
 expected=d["expected_source_files"].get(name)
 if expected:need((len(b),sha(b),stat.S_IMODE(mode),git)==tuple(expected[k]for k in ("bytes","sha256","mode","git_sha1")),"complete fixed bytes and original mode: "+name)
 rows.append(dict(path=str(p),bytes=len(b),sha256=sha(b),git_sha1=git,before_mode=stat.S_IMODE(f.st_mode),git_mode=stat.S_IMODE(mode),normalized=False))
report=dict(schema="heptatorch.owned-isolated-git-mode-restoration.v1",status="RUNNING",rows=rows,source_bytes_modified=False,only_this_new_owned_clone_modified=True,native_executed=False,Torch_executed=False)
need(not O.exists(),"one new mode report")
try:
 for row in rows:
  p=Path(row["path"]);need(sha(p.read_bytes())==row["sha256"],"same source before mode")
  p.chmod(row["git_mode"]);need(stat.S_IMODE(p.stat().st_mode)==row["git_mode"] and sha(p.read_bytes())==row["sha256"],"complete bytes stable after mode")
  row["normalized"]=True
 report["status"]="PASS_ALL_FIXED_SOURCE_BYTES_AND_GIT_MODES_RESTORED"
except BaseException:
 report["status"]="FAIL";report["error"]=traceback.format_exc()
with O.open("x")as f:json.dump(report,f,indent=2,sort_keys=True);f.write("\n")
print(json.dumps(dict(status=report["status"],files=len(rows),actual_mode_changes=sum(x["before_mode"]!=x["git_mode"]for x in rows),error=report.get("error"))),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS")else 1)
