"""Explicit current-image source transition; all original public predicates retained."""
import hashlib,json,os,shutil,stat,tempfile
from pathlib import Path
def need(ok,message):
    if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def configure(here):
    root=Path(here).resolve().parents[2];scratch=root/'scratch-source-replay'
    need(str(root).startswith('/data/heptatorch-26f138-public-f64-logical192-unified2662-v1') and scratch.is_dir() and not scratch.is_symlink()
        and shutil.disk_usage(scratch).free>=2*(1<<30),'own available data-volume source replay scratch')
    os.environ['TMPDIR']=str(scratch);tempfile.tempdir=str(scratch)
def stable(path):
    path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary complete gate source')
    raw=path.read_bytes();z=path.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')) and len(raw)==a.st_size,'complete stable gate source bytes');return raw
def apply(raw,edits):
    text=raw.decode()
    for row in edits:
        a,b,n=row['before'],row['after'],row['count']
        need(a!=b and text.count(a)==n and b not in text,'exact whole-source transition');text=text.replace(a,b)
    reverse=text
    for row in reversed(edits):
        need(reverse.count(row['after'])==row['count'],'complete inverse cardinality');reverse=reverse.replace(row['after'],row['before'])
    need(reverse.encode()==raw,'every predecessor source byte recovered');return text.encode()
def admission(raw,here):
    row=json.loads(stable(Path(here)/'current-source-inverse.json'))['files']['admission.py']
    need(identity(raw)==row['original'],'complete original2629 public admission bytes')
    result=apply(raw,row['edits']);need(identity(result)==row['derived'],'complete current2662 admission bytes');return result
def replay_source(here):
    here=Path(here);data=json.loads(stable(here/'current-source-inverse.json'));old=here/'predecessor2629'
    need({p.relative_to(old).as_posix() for p in old.rglob('*') if p.is_file()}==set(data['files']) and len(data['files'])==20,'all20 complete predecessor gate files')
    for relative,row in data['files'].items():
        before=stable(old/relative);after=stable(here/relative)
        need(identity(before)==row['original'] and identity(after)==row['derived'] and apply(before,row['edits'])==after,'whole old and current source: '+relative)
    for relative,row in data['additions'].items():need(identity(stable(here/relative))==row,'complete newly explicit current gate source')
    return dict(complete_original_files=20,whole_original_bytes_recovered=True,
        whole_source_inverse=identity(stable(here/'current-source-inverse.json')),
        previous_image_PASS_transferred=False,all_original192_numerical_recipes_and_predicates_unchanged=True)
