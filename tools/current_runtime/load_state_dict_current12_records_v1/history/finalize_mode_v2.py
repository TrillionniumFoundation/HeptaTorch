#!/usr/bin/env python3
"""Make a fresh 0644 public projection; retain the 0600 operator copy unchanged."""
import hashlib,json,os,shutil,stat
from pathlib import Path
ROOT=Path('/var/tmp/HeptaTorch-loadstate-current12-records-v1')
OLD=ROOT/'public-v1';NEW=ROOT/'public-v2'
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
def phys(p):
 s=os.lstat(p);return {k:str(getattr(s,k)) for k in FIELDS}
def sha(b):return hashlib.sha256(b).hexdigest()
def js(p,v):
 b=(json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode();p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:assert f.write(b)==len(b)
def copy(src,dst):
 dst.parent.mkdir(parents=True,exist_ok=True);b=src.read_bytes()
 with dst.open('xb') as f:assert f.write(b)==len(b)
 os.chmod(dst,0o644);assert dst.read_bytes()==b
 return {'source':str(src),'path':str(dst.relative_to(NEW)),'bytes':len(b),'sha256':sha(b),'source_physical':phys(src),'new_physical':phys(dst)}
NEW.mkdir(exist_ok=False)
expected=json.loads((ROOT/'prepared-rows.json').read_bytes());copies=[]
assert len(expected)==44
for row in expected:
 s=OLD/row['path'];assert phys(s)==row['physical'];b=s.read_bytes()
 assert (len(b),sha(b))==(row['bytes'],row['sha256'])
 copies.append(copy(s,NEW/row['path']))
assert all(int(r['source_physical']['st_mode'])&0o777==0o600 for r in copies)
history=[]
for src,rel in [(OLD/'files.json','history/public-v1-files.json'),
                (ROOT/'prepared-rows.json','history/public-v1-prepared-rows.json'),
                (ROOT/'finalization-report.json','history/finalization-report-v1.json'),
                (Path(__file__),'history/finalize_mode_v2.py')]:
 history.append(copy(src,NEW/rel))
for src in sorted((ROOT/'finalize-control-v1').iterdir()):
 if src.is_file():history.append(copy(src,NEW/'history/finalize-control-v1'/src.name))
report={'schema':'heptatorch.current12.public-mode-projection.v1','status':'PASS',
        'reason':'H operator files were 0600 while the public Git inventory correctly declares 100644. A separate public-v2 projection has actual 0644 files.',
        'old_public_v1_and_all_source_records_unchanged':True,'selected_records_payload_unchanged':True,
        'old_files_json_preserved_at':'history/public-v1-files.json','files_json_rebuilt_for_new_history':True,
        'copied_stage':copies,'history':history,'no_native_Torch_compiler_or_prior_reader_execution':True}
js(NEW/'publication-mode-derivation.json',report)
files=[]
for p in sorted(NEW.rglob('*')):
 if not p.is_file() or p==NEW/'files.json':continue
 os.chmod(p,0o644);b=p.read_bytes();b.decode('utf-8')
 files.append({'path':str(p.relative_to(NEW)),'bytes':len(b),'sha256':sha(b),'git_oid':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),'mode':'100644'})
b=(json.dumps({'schema':'heptatorch.loadstate.current12.public-files.v1','files':files},sort_keys=True,separators=(',',':'))+'\n').encode()
(NEW/'files.json').write_bytes(b);os.chmod(NEW/'files.json',0o644)
files.append({'path':'files.json','bytes':len(b),'sha256':sha(b),'git_oid':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),'mode':'100644'})
rows=[{**r,'source_path':str(NEW/r['path']),'physical':phys(NEW/r['path'])} for r in files]
for r in expected:assert phys(OLD/r['path'])==r['physical']
js(ROOT/'prepared-rows-v2.json',rows)
summary={'status':'PASS','files':len(files),'bytes':sum(r['bytes'] for r in files),'package':str(NEW),
         'all_old_inputs_physical_unchanged':True,'all_public_modes':0o644,
         'prepared_rows_sha256':sha((ROOT/'prepared-rows-v2.json').read_bytes()),
         'prepared_rows_bytes':(ROOT/'prepared-rows-v2.json').stat().st_size}
js(ROOT/'finalization-report-v2.json',summary);print(json.dumps(summary,sort_keys=True))
