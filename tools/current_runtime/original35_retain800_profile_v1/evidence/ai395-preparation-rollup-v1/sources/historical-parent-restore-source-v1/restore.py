import argparse,hashlib,json,os,stat,sys,tarfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def physical(p):
 s=p.lstat();return{k:getattr(s,k)for k in('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')}
def whole(p):
 before=physical(p);need(p.resolve(strict=True)==p and stat.S_ISREG(before['st_mode'])and before['st_nlink']==1,'ordinary unique whole source')
 h=hashlib.sha256();size=0
 with p.open('rb')as stream:
  while b:=stream.read(1048576):size+=len(b);h.update(b)
 need(physical(p)==before and size==before['st_size'],'complete stable whole source')
 return dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(before['st_mode']),physical=before)
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--lock-sha256',required=True);a=p.parse_args()
need(__debug__ and sys.implementation.name=='cpython'and sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated CPython3.12 version contract')
lockraw=(HERE/'source-lock.json').read_bytes();need(pin(lockraw)['sha256']==a.lock_sha256,'whole source lock');lock=json.loads(lockraw)
need({p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}=={r['path']for r in lock['files']}|{'source-lock.json'},'entire frozen restore package')
for row in lock['files']:need(pin((HERE/row['path']).read_bytes())=={k:row[k]for k in('bytes','sha256')},'each entire frozen source')
raw=(HERE/'origin-index.json').read_bytes();need(pin(raw)==dict(bytes=1898,sha256='91ddbc8996684d19c515ac55a22e039c9962e0f05eaec976dda98fdb12e4ccf1'),'whole original desktop source index, no numeric rewriting')
index=json.loads(raw);need(index['file_count']==2 and index['file_bytes']==23018398,'both original complete parent populations')
archive=a.archive.absolute();archive_row=whole(archive);need({k:archive_row[k]for k in('bytes','sha256')}=={k:index['archive'][k]for k in('bytes','sha256')},'entire transmitted archive')
out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);os.umask(0o022);rows={};expected={r['path']:r for r in index['files']}
with tarfile.open(archive,'r:xz')as tar:
 for info in tar:
  q=Path(info.name);need(info.isfile()and not q.is_absolute()and '..'not in q.parts and info.name in expected and info.name not in rows,'exact whole expected source member only')
  wanted=expected[info.name];need(info.size==wanted['bytes']and info.mode==wanted['mode'],'entire source size and mode')
  target=out/'original'/q;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb')as stream,tar.extractfile(info)as source:
   while b:=source.read(1048576):stream.write(b)
  target.chmod(info.mode);got=whole(target);need({k:got[k]for k in('bytes','sha256','mode')}=={k:wanted[k]for k in('bytes','sha256','mode')},'whole restored parent bytes and modes')
  rows[info.name]=dict(path=str(target),**got)
need(set(rows)==set(expected),'both complete parents restored')
for name,row in rows.items():need(whole(Path(row['path']))=={k:row[k]for k in('bytes','sha256','mode','physical')},'both complete parent sources independently reread')
need(whole(archive)==archive_row,'whole archive bytes and actual ai395 physical identity unchanged')
(out/'origin-index.json').write_bytes(raw);(out/'origin-index.json').chmod(0o644)
(out/'complete-current-source-files.json').write_bytes(enc(rows));(out/'complete-current-source-files.json').chmod(0o644)
report=dict(status='PASS_BOTH_COMPLETE_HISTORICAL_PARENT_SOURCES_RESTORED_ON_AI395_ONLY',source_files=2,source_bytes=23018398,original_index=pin(raw),actual_archive=archive_row,current_sources=rows,source_lock=pin(lockraw),historical_physical_qualification_transferred=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
(out/'report.json').write_bytes(enc(report));(out/'report.json').chmod(0o644)
print(json.dumps(dict(status=report['status'],source_files=2,source_bytes=23018398,root=str(out/'original'),report=pin((out/'report.json').read_bytes())),sort_keys=True))
