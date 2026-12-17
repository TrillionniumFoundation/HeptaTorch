"""Verify the actual unchanged original official-NumPy private installation."""
from pathlib import Path
import hashlib,json,stat
PREFIX=Path('/data/heptatorch-1b03-f64-reference-official-numpy-v1/private')
MANIFEST=Path('/data/heptatorch-1b03-f64-reference-official-numpy-target-v3/private-installation-manifest.json')
MANIFEST_SHA='1bc42a8aace60150295862f442593fea47e5d136f2f1023e8a4a96efcf372166'
KNOWN_WHEEL_ALIAS=Path('/data/heptatorch-26f138-signbit97-unknown2504-v4/repository/build/pytorch-reference-wheel.whl')
def need(v,m):
    if not v:raise ValueError(m)
def physical(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def verify(prefix):
    prefix=Path(prefix).resolve(strict=True);need(prefix==PREFIX,'actual original official-NumPy installation prefix')
    before=MANIFEST.lstat();need(stat.S_ISREG(before.st_mode) and not MANIFEST.is_symlink(),'ordinary fixed complete private manifest')
    raw=MANIFEST.read_bytes();need(physical(before)==physical(MANIFEST.stat()) and len(raw)==14947197
        and hashlib.sha256(raw).hexdigest()==MANIFEST_SHA,'whole original private installation manifest')
    expected=json.loads(raw);need(len(expected)==17481,'entire fixed installation population')
    observed={};lock_seen=False;wheel_alias=None
    for p in sorted(prefix.rglob('*')):
        s=p.lstat();need(not stat.S_ISLNK(s.st_mode),'no private installation symlink')
        if stat.S_ISDIR(s.st_mode):continue
        name=p.relative_to(prefix).as_posix()
        need(stat.S_ISREG(s.st_mode),'ordinary private file: '+name)
        if name=='pytorch-reference-wheel.whl':
            alias=KNOWN_WHEEL_ALIAS.lstat()
            need(stat.S_ISREG(alias.st_mode) and not KNOWN_WHEEL_ALIAS.is_symlink()
                and s.st_nlink==2 and physical(alias)==physical(s),
                'exact original wheel and preserved version4 preparer hardlink')
        else:
            need(s.st_nlink==1,'ordinary unique private file: '+name)
        if name=='strict-oracle.lock':
            need(s.st_size==0,'existing empty private reference lock');lock_seen=True;continue
        need(name in expected,'no untracked private installation input: '+name)
        h=hashlib.sha256();size=0
        with p.open('rb') as stream:
            while True:
                chunk=stream.read(1024*1024)
                if not chunk:break
                h.update(chunk);size+=len(chunk)
        need(physical(s)==physical(p.stat()) and size==s.st_size,'complete stable private input: '+name)
        pin=dict(bytes=size,mode=stat.S_IMODE(s.st_mode),sha256=h.hexdigest())
        need(pin=={k:expected[name][k] for k in pin},'exact original private installed bytes/mode: '+name)
        observed[name]=pin
        if name=='pytorch-reference-wheel.whl':
            need(physical(s)==physical(KNOWN_WHEEL_ALIAS.lstat()),'whole fixed wheel alias unchanged while reading')
            wheel_alias=dict(path=str(KNOWN_WHEEL_ALIAS),device=s.st_dev,inode=s.st_ino,
                nlink=s.st_nlink,mode=stat.S_IMODE(s.st_mode),bytes=size,sha256=h.hexdigest())
    need(lock_seen and wheel_alias is not None and set(observed)==set(expected),'all private files, exact wheel alias, and existing lock are present')
    need(MANIFEST.read_bytes()==raw,'whole original installation manifest unchanged')
    return dict(status='PASS_ALL17481_ACTUAL_OFFICIAL_NUMPY_PRIVATE_INSTALLATION_MEMBERS',prefix=str(prefix),
        manifest=dict(path=str(MANIFEST),bytes=len(raw),sha256=MANIFEST_SHA),files=len(observed),
        complete_file_bytes=sum(v['bytes'] for v in observed.values()),inventory=observed,
        exact_preserved_preparer_wheel_alias=wheel_alias,original_installation_reconstructed=False,private_files_modified=False,Torch_executed=False)
