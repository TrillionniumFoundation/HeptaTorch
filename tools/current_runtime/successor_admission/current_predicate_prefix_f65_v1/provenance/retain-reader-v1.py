"""Retain complete failed reader execution and add the missing explicit checker argument."""
import hashlib,json,os,shutil,stat
from pathlib import Path
P=Path("/tmp/HeptaTorch-predicate-prefix-publication-v1")
N=P/"repository/tools/current_runtime/successor_admission/current_predicate_prefix_f65_v1"
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=sha(b))
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
 return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("x") as f:json.dump(v,f,indent=2,sort_keys=True);f.write("\n");f.flush();os.fsync(f.fileno())
D=N/"development";D.mkdir(exist_ok=False)
items=[("attempt/"+p.relative_to(P/"independent-v1").as_posix(),p) for p in sorted((P/"independent-v1").rglob("*")) if p.is_file()]
items +=[("outer-control/"+p.name,p) for p in sorted((P/"independent-control-v1").iterdir())]
items +=[("source/verify-v1.py",N/"verify.py")]
index=json.loads((N/"archive-manifest.json").read_text())
byname={r["path"]:r for r in index["files"]}
rows=[]
for name,p in items:
 before=physical(p);whole=pin(p);mode=stat.S_IMODE(before["mode"])
 if name.startswith("attempt/originals/"):
  member=name[len("attempt/originals/"):]
  assert {k:byname[member][k] for k in ("bytes","sha256","mode")}==dict(**whole,mode=mode)
  storage=dict(kind="complete-original-member",member=member)
 elif name=="attempt/originals.tar.gz":
  assert whole==json.loads((N/"transport-index.json").read_text())["archive"]
  storage=dict(kind="complete-compressed-archive")
 else:
  target=D/"files"/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target);os.chmod(target,mode)
  assert pin(target)==whole
  storage=dict(kind="published-file",path=target.relative_to(N).as_posix())
 assert physical(p)==before
 rows.append(dict(path=name,source=str(p),**whole,mode=mode,original_physical=before,storage=storage))
save(D/"reader-v1-retention.json",dict(schema="heptatorch.predicate-prefix.reader-development.v1",
 status="FAIL_READER_MISSING_REQUIRED_CHECKER_ARGUMENT",files=rows,member_count=len(rows),
 logical_bytes=sum(r["bytes"] for r in rows),all_original_bytes_available=True,
 qualification_granted=False,rerun_required=True))
path=N/"verify.py";before=path.read_bytes()
needle=b'            argv += ["--output",str(result_dir)]\n'
replacement=b'            if label=="partition":argv += ["--checker",str(work/"source/predicates_kind_partition.py")]\n'+needle
assert before.count(needle)==1
after=before.replace(needle,replacement);path.write_bytes(after)
assert after.replace(replacement,needle)==before
save(D/"reader-v1-to-v2-inverse.json",dict(before=dict(bytes=len(before),sha256=sha(before)),
 after=dict(bytes=len(after),sha256=sha(after)),edits=[dict(offset=before.index(needle),before=needle.decode(),after=replacement.decode())],
 whole_forward_and_inverse_byte_equality=True,change="Pass the unchanged partition runner's required --checker argument. No assertion or budget change."))
print(json.dumps(dict(retained_files=len(rows),retained_bytes=sum(r["bytes"] for r in rows),reader=pin(path)),sort_keys=True))
