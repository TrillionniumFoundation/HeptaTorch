import base64,hashlib,json,os,pathlib,stat,sys,zlib
P=pathlib.Path;B=P(sys.argv[1]);out=B/"review-v2";assert not out.exists();out.mkdir()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,e=None):
 p=P(p);assert not any(v.is_symlink()for v in(p,*p.parents))
 with p.open("rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;b=f.read();a=os.fstat(f.fileno())
 t=p.stat();assert all(getattr(s,k)==getattr(a,k)==getattr(t,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 if e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 return b
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(n,b):
 p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
raw={};checked={};groups=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
def record(p,e=None):
 b=read(p,e);n=str(P(p).relative_to(B));raw[n]=dict(**pin(b),text_utf8=b.decode());return json.loads(b)
actual=record(B/"actual-v1/FINAL_REPORT.json")
assert actual["status"]=="PASS_ACTUAL_THREE_PHASE_PORTABLE_HALF_RELEASE_SOURCE_ONLY"
for p in sorted((B/"actual-v1").rglob("*")):
 if p.is_file():
  b=read(p);raw[str(p.relative_to(B))]=dict(**pin(b),text_utf8=b.decode())
prep=record(B/"PREPARATION.json")
for e in prep["files"].values():read(e["path"],e)
for p in sorted((B/"execution-v1").iterdir()):
 b=read(p);raw[str(p.relative_to(B))]=dict(**pin(b),text_utf8=b.decode())
repo=P(prep["repository"]);cfg=json.loads(read(repo/"tools/current_runtime/composed_half_release_portable_r47_v1/INPUTS.json"))
for phase in actual["stages"]:
 h=record(phase["handoff"]["path"],phase["handoff"]);R=record(h["report"]["path"],h["report"])
 assert R["status"]==cfg["phase_statuses"][phase["phase"]]and R["all_inputs_unchanged"]
 receipt=record(phase["actual_receipt"]["path"],phase["actual_receipt"]);assert receipt["exit_code"]==0 and receipt["observation_check"]and receipt["output_complete"]and receipt["timeout_seconds"]==180 and receipt["memory_max_bytes"]==2147483648
 for key in("request","launch","observed_cgroup","unit_before","unit_after","stdout","stderr"):
  e=receipt[key];read(e["path"],e)
 obs=json.loads(read(receipt["observed_cgroup"]["path"]));assert obs["actual_command"]==receipt["command"]and obs["runtime_max_seconds"]==180 and obs["memory_max"]=="2147483648"
 if phase["phase"]=="prepare":
  record(R["recovery_report"]["path"],R["recovery_report"]);continue
 root=P(h["assembly"]).parent;SH=record(root/"HANDOFF.json");S=record(SH["report"]["path"],SH["report"]);I=record(SH["source_index"]["path"],SH["source_index"])
 oldpath=R["frozen_parent_index"];old=json.loads(read(oldpath["path"],oldpath))
 req=json.loads(read(receipt["request"]["path"]));argv=req["command"];base=P(argv[argv.index("--base-assembly")+1]);before={};after={}
 for g,d,c in groups:
  assert len(I[g])==c;before[g]={};after[g]={}
  for n,e in I[g].items():
   after[g][n]=read(e["path"],e);before[g][n]=read(base/d/n,old[g][n])
 inv=S["full_source_inverse"];packed=read(inv["file"]["path"],inv["file"]);dec=zlib.decompress(packed);assert pin(dec)==inv["decoded"];V=json.loads(dec)
 assert V["before_index"]==old and V["after_index"]==I
 if phase["phase"]=="compose":assert V["schema"]=="r47.retained93-high196-selected267.complete110-inverse.v1"and V["complete82_forward_inverse"]is True and V["complete28_forward_inverse"]is True
 else:assert V["schema"]=="r47.high-half-view-release.complete110-inverse.v1"and V["whole_forward_inverse"]is True
 for g,d,c in groups:
  assert len(V["groups"][g])==c
  for n,row in V["groups"][g].items():
   assert row["before_utf8"].encode()==before[g][n]and row["after_utf8"].encode()==after[g][n]
   assert pin(before[g][n])==row["before"]and pin(after[g][n])==row["after"]
 checked[phase["phase"]]=dict(source_index=SH["source_index"],full_inverse=inv,complete110_before_after_and_inverse_read=True)
 for p,e in R["source_proofs_fully_read"].items():read(p,e)
 for p,e in R["all_fixed_inputs"].items():read(p,e)
for e in prep["files"].values():read(e["path"],e)
archive=enc(dict(schema="r47.portable-half-release.raw-records.v1",files=raw));compressed=zlib.compress(archive,9);transport=base64.b64encode(compressed).decode();parts={}
for i in range(0,len(transport),60000):
 n="data/records-%03d.b64"%(i//60000);e=put(n,(transport[i:i+60000]+"\n").encode());parts[n]={k:e[k]for k in("bytes","sha256")}
index=dict(schema="r47.portable-half-release.raw-records-index.v1",record_count=len(raw),records={n:{k:e[k]for k in("bytes","sha256")}for n,e in raw.items()},decoded=pin(archive),compressed=pin(compressed),parts=parts)
ip=put("RECORDS_INDEX.json",enc(index));rp=put("REPORT.json",enc(dict(status="PASS_COMPLETE_THREE_PHASE_RECORD_AND_SOURCE_INVERSE_READBACK",record_count=len(raw),all138_repository_files_unchanged=True,actual_source_phases=checked,records=ip,original_source_and_resource_profiles_unchanged=True,native_executed=False,old_native_qualification_transferred=False)))
hp=put("HANDOFF.json",enc(dict(status="PASS_COMPLETE_THREE_PHASE_RECORD_AND_SOURCE_INVERSE_READBACK",report=rp,records=ip,parts=parts)))
print(json.dumps(dict(status="PASS_COMPLETE_THREE_PHASE_RECORD_AND_SOURCE_INVERSE_READBACK",handoff=hp,records=len(raw),parts=len(parts)),sort_keys=True),flush=True)
