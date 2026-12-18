from pathlib import Path
import hashlib,json,os,stat,shutil,time
OLD=Path('/tmp/HeptaTorch-empty3368-complete-primary-v1')
NEW=Path('/run/HeptaTorch-empty3368-complete-primary-v2')
S=Path('/tmp/HeptaTorch-empty3368-complete-reader-source-v1')
T=Path('/run/HeptaTorch-empty3368-complete-reader-source-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.is_file() and not p.is_symlink() and p.read_bytes()==b and p.stat().st_mode&0o7777==mode
 else:
  with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
  p.chmod(mode)
def transform(name,edits):
 original=(S/name).read_bytes();candidate=original
 for a,b in edits:
  assert candidate.count(a)==1,(name,a,candidate.count(a))
  candidate=candidate.replace(a,b)
 recovered=candidate
 for a,b in reversed(edits):
  assert recovered.count(b)==1
  recovered=recovered.replace(b,a)
 assert recovered==original
 compile(candidate,str(T/name),'exec')
 put(T/name,candidate)
 put(T/('basis-'+name),original)
 return dict(path=name,original=pin(original),successor=pin(candidate),whole_original_source_inverse=True,edits=[dict(before=a.decode(),after=b.decode(),count=1) for a,b in edits])
sv=os.statvfs('/run');assert sv.f_bavail*sv.f_frsize>=512<<20
ledger=json.loads((OLD/'transfer-ledger.json').read_bytes());assert not ledger['complete'] and ledger['complete_prefix_bytes']==131072
rows=[];offset=0
for r in ledger['complete_ranges']:
 assert r['offset']==offset and r['version']=='2050:43403622:1836930:1797560799301970131:1797560799301970131'
 q=OLD/'chunks'/('%012d.bin'%offset);raw=q.read_bytes();assert pin(raw)==dict(bytes=r['next_offset']-offset,sha256=r['chunk_sha256'])
 for rel in ['chunks/'+q.name,'ranges/'+('%012d.json'%offset)]:
  p=OLD/rel;st=p.stat();assert p.is_file() and not p.is_symlink()
  data=p.read_bytes();put(NEW/rel,data,stat.S_IMODE(st.st_mode));rows.append(dict(relative=rel,old=str(p),new=str(NEW/rel),complete=pin(data),mode=stat.S_IMODE(st.st_mode),old_device=st.st_dev,old_inode=st.st_ino,old_mtime_ns=st.st_mtime_ns))
 offset=r['next_offset']
assert offset==131072
put(NEW/'transfer-ledger.json',(OLD/'transfer-ledger.json').read_bytes())
edits=[(str(OLD).encode(),str(NEW).encode())]
proofs=[transform('read_complete.py',edits),transform('receive.py',edits+[(b"os.statvfs('/tmp')",b"os.statvfs('/run')")])]
for name in ['reader-derivation.json','receiver-derivation.json']:
 put(T/('prior-'+name),(S/name).read_bytes())
report=dict(schema='heptatorch.empty3368.complete-raw-run-relocation.v2',status='PASS_EXACT_SOURCE_INVERSE_AND_COMPLETE_TWO_RANGE_PREFIX_COPY',physical_destination_changed_only=True,original_tmp_files_unchanged=True,reserve_bytes=512<<20,complete_prefix_bytes=offset,files=rows,sources=proofs,archive_not_yet_complete=True,source_original_H_version_unchanged=True,native_or_Torch_executed=False)
put(T/'relocation-proof.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(report,sort_keys=True))

