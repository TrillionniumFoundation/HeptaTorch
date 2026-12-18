"""Archive only the completed local source increment and focused file controls."""
import hashlib,json,os,stat,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'custody'
OUT.mkdir()
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def row(path):
 s=path.lstat();r=dict(mode=stat.S_IMODE(s.st_mode),physical_identity={k:getattr(s,k) for k in FIELDS})
 if stat.S_ISREG(s.st_mode):raw=path.read_bytes();r['kind']='file'
 elif stat.S_ISLNK(s.st_mode):raw=os.readlink(path).encode();r['kind']='symlink'
 elif stat.S_ISDIR(s.st_mode):raw=b'';r['kind']='directory'
 else:raise ValueError('unexpected archive input type')
 if {k:getattr(path.lstat(),k) for k in FIELDS}!=r['physical_identity']:raise ValueError('changed input')
 r.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
 return r,raw
paths=[]
for base,dirs,files in os.walk(ROOT,followlinks=False):
 dirs[:]=sorted(n for n in dirs if Path(base)/n!=OUT)
 for name in dirs+sorted(files):paths.append(Path(base)/name)
before={str(p.relative_to(ROOT)):row(p)[0] for p in paths}
manifest=dict(schema='heptatorch.E48.isolated-profile.complete-focused-originals.v1',
 scope='complete focused source increment and filesystem-control originals; not all512 physical deployment',
 entries=before,source_files=512,full512_deployment_executed=False,
 native_or_binding_executed=False,original206_materialized=False,original221_materialized=False,
 original33_source_gates_passed=False,full_original35_qualified=False,
 symlink_targets_stored_as_original_bytes=True,
 inode_metadata_is_historical_evidence_not_recreated_qualification=True)
mraw=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode()
archive=OUT/'complete-source-and-controls.zip'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for p in paths:
  relative=str(p.relative_to(ROOT));r,b=row(p)
  if r!=before[relative]:raise ValueError('whole input before packaging')
  name=relative+('/' if r['kind']=='directory' else '')
  info=zipfile.ZipInfo(name);info.create_system=3
  info.external_attr=(r['physical_identity']['st_mode']&0xffff)<<16
  info.compress_type=zipfile.ZIP_DEFLATED
  z.writestr(info,b,compresslevel=9)
 z.writestr('COMPLETE-MANIFEST.json',mraw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(archive) as z:
 expected={name+('/' if r['kind']=='directory' else '') for name,r in before.items()}|{'COMPLETE-MANIFEST.json'}
 if len(z.infolist())!=len(expected) or set(z.namelist())!=expected:raise ValueError('complete archive entry set')
 if z.read('COMPLETE-MANIFEST.json')!=mraw:raise ValueError('whole manifest')
 for relative,r in before.items():
  name=relative+('/' if r['kind']=='directory' else '');info=z.getinfo(name)
  b=z.read(info)
  if len(b)!=r['bytes'] or hashlib.sha256(b).hexdigest()!=r['sha256']:raise ValueError('complete member bytes/CRC/EOF')
  if ((info.external_attr>>16)&0xffff)!=(r['physical_identity']['st_mode']&0xffff):raise ValueError('whole mode/type')
 if z.testzip() is not None:raise ValueError('CRC')
after={str(p.relative_to(ROOT)):row(p)[0] for p in paths}
if before!=after:raise ValueError('all source and control originals physically unchanged')
raw=archive.read_bytes()
report=dict(status='PASS_COMPLETE_FOCUSED_ORIGINALS_ARCHIVE_AND_READBACK',
 archive=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),
 entries=len(before)+1,regular_files=sum(r['kind']=='file' for r in before.values()),
 symlinks=sum(r['kind']=='symlink' for r in before.values()),
 complete_original_manifest_bytes=len(mraw),complete_original_manifest_sha256=hashlib.sha256(mraw).hexdigest(),
 all_member_payloads_modes_types_CRC_EOF_verified=True,all_original_physical_records_unchanged=True,
 full512_physical_deployment_executed=False,native_or_binding_executed=False,
 original206_materialized=False,original221_materialized=False,
 original33_source_gates_passed=False,full_original35_qualified=False)
(OUT/'complete-file-manifest.json').write_bytes(mraw)
(OUT/'report.json').write_bytes((json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(report,sort_keys=True),flush=True)
