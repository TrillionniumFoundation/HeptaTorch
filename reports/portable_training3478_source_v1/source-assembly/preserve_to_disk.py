import hashlib,json,os,shutil,stat
from pathlib import Path
root=Path(__file__).resolve().parent
dest=Path('/workspace/scratch/c10d27f434b9/heptatorch-portable3478-source-c10d-v1-preserved')
dest.mkdir(exist_ok=False)
heavy=['actual-materialization-v2','actual-materialization-v3','actual-materialization-v4','selected-source-capsule','selected-source-capsule-v2','selected-source-capsule-v3','source-archive3470','source-archive3476','source-archive3478','actual2960-readback-v2']
def record(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and p.resolve()==p
 h=hashlib.sha256();n=0
 with p.open('rb')as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block);n+=len(block)
 b=p.lstat();keys=('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns');assert all(getattr(a,k)==getattr(b,k)for k in keys)and n==a.st_size
 return dict(bytes=n,sha256=h.hexdigest(),mode=stat.S_IMODE(a.st_mode),physical_identity={k:getattr(a,k)for k in keys})
rows={};retired=[];links={}
for path in sorted(root.rglob('*')):
 rel=path.relative_to(root).as_posix()
 if rel in('preservation.stdout','preservation.stderr'):continue
 if path.is_symlink():
  assert rel.startswith('controls-v1/physical/');links[rel]=os.readlink(path);new=dest/rel;new.parent.mkdir(parents=True,exist_ok=True);new.symlink_to(links[rel]);continue
 if not path.is_file():continue
 row=record(path);new=dest/rel;new.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,new);copied=record(new)
 assert {k:row[k]for k in('bytes','sha256','mode')}=={k:copied[k]for k in('bytes','sha256','mode')};rows[rel]=dict(original=row,preserved_copy=copied,physical_qualification_transferred=False)
for name in heavy:
 path=root/name;actual={p.relative_to(root).as_posix()for p in path.rglob('*')if p.is_file()}
 assert actual and actual<=set(rows)
 for rel in actual:
  assert record(root/rel)==rows[rel]['original']
  assert record(dest/rel)==rows[rel]['preserved_copy']
 shutil.rmtree(path);retired.append(name)
report=dict(schema='heptatorch.portable3478.exact-disk-preservation.v1',status='PASS_FULL_BYTES_MODES_CURRENT_COPIES_AND_OWNED_RAM_CACHE_RETIREMENT',files=rows,synthetic_control_links=links,retired_owned_ram_directories=retired,physical_qualification_transferred=False,native_or_Torch_executed=False)
(dest/'preservation.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=report['status'],files=len(rows),bytes=sum(x['original']['bytes']for x in rows.values()),retired=retired,destination=str(dest))),flush=True)
