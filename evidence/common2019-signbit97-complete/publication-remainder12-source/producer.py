import hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-signbit97-publication-v1")
ARCH=Path("/home/qian-qi/heptatorch-1b03-signbit97-archive-v2")
OUT=ROOT/"remainder12-v1";PREFIX="evidence/common2019-signbit97-complete/"
def need(v,m):
 if not v:raise AssertionError(m)
def fact(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary immutable source")
 h=hashlib.sha256()
 with p.open("rb") as f:
  while b:=f.read(1<<20):h.update(b)
 z=p.lstat();need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable source")
 return dict(bytes=a.st_size,sha256=h.hexdigest())
def save(p,v):
 with p.open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n");f.flush();os.fsync(f.fileno())
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated preparation")
v=os.statvfs(ROOT);need(v.f_bavail*v.f_frsize>=10*(1<<30),"10 GiB free before bounded extra100330316B transport")
os.umask(0o077);OUT.mkdir(exist_ok=False);(OUT/"producer.py").open("x").write(sys.argv[1])
need(fact(ROOT/"publisher.py")["sha256"]=="f83a9c3f508ab1dd09aa5de0bf95fc6ec55b0a34f7a2cca3671577d348d92bd9","original publisher unchanged")
need(fact(ARCH/"report.json")==dict(bytes=2296,sha256="a122a69dd680e0aa8af89fb2e08b065894fabf0e662ecc69f35fa0350cd7a9ea"),"complete original archive pass")
archive=json.loads((ARCH/"report.json").read_bytes());need(archive["raw_files"]==3619 and archive["member_count"]==3620 and archive["all_raw_member_bytes_sha256_mode_and_unique_census_rechecked"],"whole original census")
pins=[fact(Path(p["path"]))for p in archive["parts"]]
need(pins==[{k:p[k]for k in("bytes","sha256")}for p in archive["parts"]],"all original four parts unchanged")
need(fact(ARCH/"complete.tar.xz")==dict(bytes=234548044,sha256="ae51fad58cb2a7ea4b8ec4e38a4f44253a425514daea855b967aa9870815319d"),"same original whole XZ")
first=json.loads((ROOT/"run-phase00/report.json").read_bytes());reconciled=json.loads((ROOT/"reconcile-phase01-v1/report.json").read_bytes())
need(first["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"and first["remote_readback"]=="019cfd342f84c7ccacbb58aca366ea0593f4bad1","first original part actual publication")
need(reconciled["status"]=="PASS_EXACT_ORIGINAL_PREPARED_COMMIT_RECONCILED_AND_READ_BACK"and reconciled["remote_after"]==reconciled["commit"]=="ad41f633b808312d6b102d6b6d1f19e5f3856d2e"and reconciled["original_failure_not_rewritten"],"second part exact prepared reconciliation retained")
need(fact(ROOT/"run-phase01-v2/report.json")["sha256"]=="a8e99cbb834bfa105a114077688debae6abbd2a488c873aeb022de5e6206e32b","original actual failed publisher unchanged")
for name in("run-phase02","run-phase03","run-phase04"):
 need(not(ROOT/name).exists(),"original remaining planned publishers have not executed")
selected=[];total=hashlib.sha256();phases=[];offset=0
with (ARCH/"complete.tar.xz").open("rb")as f:
 for i in range(2):
  data=f.read(67108864);p=archive["parts"][i]
  need(len(data)==p["bytes"]and hashlib.sha256(data).hexdigest()==p["sha256"],"original published prefix matches complete archive")
  total.update(data);selected.append(dict(path=PREFIX+"archive/"+Path(p["path"]).name,source=p["path"],offset=offset,bytes=len(data),sha256=p["sha256"],already_published=True));offset+=len(data)
 i=0
 while data:=f.read(12*(1<<20)):
  path=OUT/("tail-%03d"%i)
  with path.open("xb")as dst:dst.write(data);dst.flush();os.fsync(dst.fileno())
  identity=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest());need(fact(path)==identity,"complete new bounded part byte readback")
  total.update(data);row=dict(path=PREFIX+"transport-remainder12/"+path.name,source=str(path),**identity)
  selected.append(dict(**row,offset=offset,already_published=False));offset+=len(data)
  manifest=OUT/("phase-%02d.json"%i);save(manifest,dict(files=[row]));phases.append(dict(phase=i,manifest=str(manifest),files=1,bytes=len(data),kind="original_archive_remainder_piece"));i+=1
need(i==8 and offset==234548044 and total.hexdigest()=="ae51fad58cb2a7ea4b8ec4e38a4f44253a425514daea855b967aa9870815319d","all original XZ bytes exactly reconstructed from two original prefixes plus8 bounded remainder pieces")
joined=hashlib.sha256()
for p in selected:
 with Path(p["source"]).open("rb")as f:
  while b:=f.read(1<<20):joined.update(b)
need(joined.hexdigest()==total.hexdigest(),"all10 actual parts independently reread")
transport=dict(schema="heptatorch.signbit97.same-archive-remainder-transport.v1",whole_archive=archive["archive"],selected_parts=selected,original_four_parts=archive["parts"],new_remainder_parts=8,new_remainder_bytes=100330316,first_two_original_parts_already_remote=True,original_parts_preserved=True,all10_parts_full_byte_readback=True,no_archive_member_changed=True,no_archive_recompression=True,original_phase01_http408_preserved=True,original_phase01_unknown_request_fenced=True,original_phases02_to04_not_executed=True)
save(OUT/"transport.json",transport)
metadata=json.loads((ROOT/"phase-04.json").read_bytes())["files"];need(len(metadata)==53 and sum(p["bytes"]for p in metadata)==3641304,"all original53 metadata preserved")
for p in metadata:need(fact(p["source"])=={k:p[k]for k in("bytes","sha256")},"all original metadata exact")
def add(path,relative):metadata.append(dict(path=PREFIX+relative,source=str(path),**fact(path)))
add(OUT/"producer.py","publication-remainder12-source/producer.py");add(OUT/"transport.json","transport-remainder12/transport.json")
plan=dict(schema="heptatorch.signbit97.same-archive-remainder-publication-plan.v1",status="PREPARED_EXACT_REMAINDER_PARTS_AND_ORIGINAL_METADATA",parent="ad41f633b808312d6b102d6b6d1f19e5f3856d2e",branch="codex/hia-signbit97-full-raw-20261215",archive=archive["archive"],transport=fact(OUT/"transport.json"),archive_phases=phases,metadata_files_before_plan=len(metadata),native_executed=False,application_qualification_claimed=False)
save(OUT/"publication-plan.json",plan);add(OUT/"publication-plan.json","publication-remainder12-source/publication-plan.json")
need(len({p["path"]for p in metadata})==len(metadata)==56,"exact distinct metadata population")
manifest=OUT/"phase-08.json";save(manifest,dict(files=metadata));phases.append(dict(phase=8,manifest=str(manifest),files=len(metadata),bytes=sum(p["bytes"]for p in metadata),kind="all_original_metadata_and_transport_proof"))
need([fact(Path(p["path"]))for p in archive["parts"]]==pins,"all original parts unchanged after staging")
report=dict(status="PASS_SAME_ARCHIVE_TWO_ORIGINAL_PREFIXES_EIGHT12MIB_REMAINDERS_AND_ALL_METADATA",phases=phases,initial_parent=plan["parent"],branch=plan["branch"],original_archive_sha256=total.hexdigest(),original_archive_bytes=offset,total_new_files=sum(p["files"]for p in phases),total_new_bytes=sum(p["bytes"]for p in phases),original_metadata_files=53,final_metadata_files=56,original_archive_members=3620,archive_rebuilt=False,publication_executed=False)
save(OUT/"manifest-preparation.json",report);print(json.dumps(report,sort_keys=True),flush=True)
