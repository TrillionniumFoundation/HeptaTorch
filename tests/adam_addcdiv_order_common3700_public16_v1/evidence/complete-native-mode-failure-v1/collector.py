import gzip,hashlib,io,json,stat,sys,tarfile
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
SOURCE=Path('/tmp/HeptaTorch-adam-addcdiv-order-common3700-public16-H-v3/native-sampled-v1')
OUTPUT=Path('/tmp/HeptaTorch-adam-order3700-native-failure74c3-complete-H-v1')
EXPECTED={'bytes':2221,'sha256':'7259eb13980098ecf9aef2e614beda94ddddfe307d2fabadae0f0bb6a0a36cb7'}
KEYS=('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path,wanted=None):
 a=path.lstat();b=path.read_bytes();z=path.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink() and len(b)==a.st_size and
  all(getattr(a,k)==getattr(z,k) for k in KEYS),'stable complete original')
 if wanted is not None:need(pin(b)=={k:wanted[k] for k in ('bytes','sha256')},'whole original identity')
 return b,{k:getattr(a,k) for k in KEYS}
original,identity=read(SOURCE/'report.json',EXPECTED);d=json.loads(original)
need(d['status']=='FAIL_RETAINED' and d['process']['exit_code']==1 and d['process']['timeout_seconds']==1200 and
 d['process']['stderr_bytes']==2070 and not d['process']['forced_cleanup'] and not d['process']['running_descendants_after_cleanup'],
 'retain actual non-timeout original source-mode failure')
paths=list(SOURCE.rglob('*'));need(all(not p.is_symlink() for p in paths),'entire original tree without links')
inventory={p.relative_to(SOURCE).as_posix():p for p in paths if p.is_file()}
need('native/report.json' not in inventory and not any(n.startswith('native/cases/') for n in inventory),
 'original failure preceded any public native observation')
selected={n:p for n,p in inventory.items() if not n.endswith('.hepta')}
omitted={n:p for n,p in inventory.items() if n not in selected}
OUTPUT.mkdir(parents=True,exist_ok=False);archive=OUTPUT/'complete-original-failure-records.tar.gz';records={};source_copies={};total=0
for name,path in sorted(omitted.items()):
 raw,physical=read(path);source_copies[name]={**pin(raw),'original_identity':physical,'original_mode':stat.S_IMODE(physical['st_mode'])}
with archive.open('xb') as stream:
 with gzip.GzipFile(filename='',mode='wb',fileobj=stream,mtime=0,compresslevel=9) as packed:
  with tarfile.open(fileobj=packed,mode='w|',format=tarfile.USTAR_FORMAT) as tar:
   for name,path in sorted(selected.items()):
    raw,physical=read(path);row=tarfile.TarInfo(name);row.size=len(raw);row.mode=stat.S_IMODE(physical['st_mode']);row.mtime=0;row.uid=0;row.gid=0
    tar.addfile(row,io.BytesIO(raw));total+=len(raw);need(total<32*1024*1024,'original bounded complete-record transport')
    records[name]={**pin(raw),'original_identity':physical,'original_mode':row.mode,'actual_source_path':str(path)}
archive.chmod(0o644)
need({p.relative_to(SOURCE).as_posix() for p in SOURCE.rglob('*') if p.is_file()}==set(inventory),'whole original file population unchanged')
for name,row in {**records,**source_copies}.items():
 raw,physical=read(inventory[name],row);need(physical==row['original_identity'],'every original source identity unchanged')
need(read(SOURCE/'report.json',EXPECTED)[0]==original,'whole original terminal report unchanged')
decoded={}
with tarfile.open(archive,'r:gz') as tar:
 for member in tar:
  need(member.isfile() and member.name in records and member.name not in decoded,'one complete declared original')
  raw=tar.extractfile(member).read();row=records[member.name]
  need(pin(raw)=={k:row[k] for k in ('bytes','sha256')} and member.mode==row['original_mode'],'full original archive member bytes and mode')
  decoded[member.name]=pin(raw)
need(set(decoded)==set(records),'every entire original record decoded')
packet=dict(schema='heptatorch.adam-order3700.native74c3-complete-failure.v1',
 status='PASS_COMPLETE_ORIGINAL_PREFLIGHT_FAILURE_RECORDS_RETAINED',original_failure_report=EXPECTED,source_root=str(SOURCE),
 complete_file_count=len(inventory),archived_file_count=len(records),archived_original_bytes=total,archive=pin(archive.read_bytes()),
 members=records,whole_HIA_sources_omitted_only_from_transport=source_copies,all_complete_source_copies_actually_reread=True,
 all_original_full_bytes_modes_and_physical_identities_unchanged=True,all_archive_members_fully_decoded=True,
 numerical_observations_collected=False,native_executed=False,Torch_executed=False,original_failure_overwritten=False,full_PyTorch_rewrite_complete=False)
raw=(json.dumps(packet,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
with (OUTPUT/'report.json').open('xb') as stream:stream.write(raw)
(OUTPUT/'report.json').chmod(0o644)
print(json.dumps(dict(status=packet['status'],files=len(records),source_copies=len(source_copies),original_bytes=total,archive=packet['archive'],report=pin(raw))),flush=True)
