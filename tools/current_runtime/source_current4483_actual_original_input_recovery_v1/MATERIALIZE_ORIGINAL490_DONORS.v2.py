#!/usr/bin/env python3
"""Create exact fixed donor bytes for the unchanged original648 byte reader."""
import hashlib,json,os,resource,signal,stat,subprocess,sys,time
from pathlib import Path
ROOT=Path("/tmp/heptatorch-source-original648-fixed-donors-v1")
CACHE=Path("/tmp/heptatorch-source-remote-current4483-v1/original-stage-v14-v2/source-cache.git")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gid(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def fields(s):return[getattr(s,k)for k in FIELDS]
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
start=time.monotonic();cpu=time.process_time();raw=sys.stdin.buffer.read(1048577)
need(pin(raw)==dict(bytes=90405,sha256="651ee51e3004d2d10dc87512bcb7e8fcfb274e2d5a5cf341c782dfa3c0ec71f1"),"entire frozen fixed donor input list")
q=json.loads(raw);need(q["schema"]=="heptatorch.source147.original648.exact490-donor-fetch.v1"and len(q["rows"])==490,"complete fixed donor population")
need(not ROOT.exists(),"new create-only donor recovery root");ROOT.mkdir(mode=0o700)
def emit(name,b):
 p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 with p.open("rb")as f:
  before=os.fstat(f.fileno());actual=f.read();after=os.fstat(f.fileno())
 need(actual==b and fields(before)==fields(after)==fields(p.stat())and stat.S_ISREG(before.st_mode),"complete stable created donor entity")
 return dict(path=str(p),**pin(b),git_blob_sha=gid(b),nine_fields=fields(after),complete_EOF=True)
emit("FIXED490_GIT_INPUTS.json",raw)
env=dict(os.environ,GIT_NO_LAZY_FETCH="1",GIT_TERMINAL_PROMPT="0")
def run(args,data=None,timeout=15):
 return subprocess.run(["git","--git-dir",str(CACHE),*args],input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=timeout)
def refs():
 r=run(["show-ref"]);need(r.returncode in(0,1)and not r.stderr,"complete own refs including empty set");return(r.returncode,r.stdout)
before_refs=refs();all_rows=sorted(q["rows"]+[q["bootstrap"]],key=lambda r:r["git_blob_sha"]);ids=[r["git_blob_sha"]for r in all_rows]
need(len(ids)==491 and ids==sorted(set(ids)),"all490 donor identities plus the original bootstrap identity")
batch=run(["cat-file","--batch-check"],("\n".join(ids)+"\n").encode())
emit("BEFORE_BATCH.stdout",batch.stdout);emit("BEFORE_BATCH.stderr",batch.stderr);need(batch.returncode==0 and not batch.stderr,"complete local object census")
lines=batch.stdout.decode().splitlines();need(len(lines)==491,"one local observation per requested donor and original bootstrap")
missing=[]
for sha,line,row in zip(ids,lines,all_rows):
 v=line.split();need(v[0]==sha,"ordered exact object census")
 if v==[sha,"missing"]:missing.append(sha)
 else:need(v==[sha,"blob",str(row["bytes"])],"local donor type and full length")
fetch=None
if missing:
 argv=["git","-c","fetch.parallel=1","-c","pack.threads=1","--git-dir",str(CACHE),"fetch","--no-tags","--no-write-fetch-head","--filter=blob:none","origin",*missing]
 emit("FETCH_REQUEST.json",enc(dict(argv=argv,original_fixed_commit=q["fixed_commit"],missing_ids=missing,reference_snapshot=dict(returncode=before_refs[0],stdout=before_refs[1].decode()))))
 r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=80)
 fetch=dict(returncode=r.returncode,stdout=emit("FETCH.stdout",r.stdout),stderr=emit("FETCH.stderr",r.stderr))
 emit("FETCH_TERMINAL.json",enc(fetch));need(r.returncode==0,"one successful exact immutable object fetch")
need(refs()==before_refs,"no own refs changed; shared repository read only")
written=[]
for row in q["rows"]:
 r=run(["cat-file","blob",row["git_blob_sha"]]);need(r.returncode==0 and not r.stderr,"whole fixed Git donor available")
 need(gid(r.stdout)==row["git_blob_sha"]and pin(r.stdout)=={k:row[k]for k in("bytes","sha256")},"entire fixed donor GitSHA/length/SHA256")
 written.append(emit("Git-objects/"+row["git_blob_sha"],r.stdout))
bootstrap=run(["cat-file","blob",q["bootstrap"]["git_blob_sha"]]);need(bootstrap.returncode==0 and not bootstrap.stderr,"bootstrap full object")
need(gid(bootstrap.stdout)==q["bootstrap"]["git_blob_sha"]and pin(bootstrap.stdout)=={k:q["bootstrap"][k]for k in("bytes","sha256")},"complete original Actions bootstrap")
emit("ACTION_INPUTS.original.json",bootstrap.stdout);boot=json.loads(bootstrap.stdout)
names=set();bootstrap_entities=[]
for row in boot["inputs"]:
 rel=Path(row["relative_path"]);need(not rel.is_absolute()and".."not in rel.parts and str(rel)not in names,"one safe explicit bootstrap path");names.add(str(rel))
 b=(ROOT/"Git-objects"/row["git_blob_sha"]).read_bytes()
 need(pin(b)=={k:row[k]for k in("bytes","sha256")}and gid(b)==row["git_blob_sha"],"entire exact bootstrap body")
 bootstrap_entities.append(emit("bootstrap/"+str(rel),b))
need(len(written)==490 and len(bootstrap_entities)==38,"all fixed original bodies and roles")
inventory=emit("COMPLETE490_DONOR_ENTITIES.json",enc(dict(schema="heptatorch.original648.new-donor-entities.v1",fields=list(FIELDS),objects=written,bootstrap=bootstrap_entities,previous_entities_inherited=False)))
report=dict(status="PASS_ALL490_WHOLE_FIXED_GIT_DONORS_AND38_ORIGINAL_BOOTSTRAP_ROLES",unique_fixed_objects=len(written),whole_fixed_bytes=sum(x["bytes"]for x in written),bootstrap_roles=len(bootstrap_entities),newly_fetched_objects=len(missing),fetch=fetch,inventory=inventory,elapsed_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu,resource=dict(CPU_seconds=90,alarm_seconds=120,address_space_bytes=1073741824),source_executed=False,model_executed=False,native_executed=False,refs_modified=False,full_SOURCE_admission=None)
rp=emit("REPORT.json",enc(report));print(json.dumps(dict(report=rp,status=report["status"],newly_fetched_objects=len(missing),source_executed=False),sort_keys=True))
