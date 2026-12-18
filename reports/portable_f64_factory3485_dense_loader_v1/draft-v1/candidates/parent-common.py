"""Whole-byte custody helpers for a new, explicitly source-only directory."""
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys

FIELDS = ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def git(raw):
    return hashlib.sha1(('blob %d\0'%len(raw)).encode()+raw).hexdigest()

def same(left, right):
    return json.dumps(left,sort_keys=True,separators=(',',':'),allow_nan=False)==json.dumps(right,sort_keys=True,separators=(',',':'),allow_nan=False)

def json_bytes(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def parse_json(raw):
    def pairs(items):
        result={}
        for key,value in items:
            need(key not in result,'duplicate JSON key '+key)
            result[key]=value
        return result
    def constant(value):
        raise AssertionError('non-finite JSON constant '+value)
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)

def relative(value):
    need(type(value) is str and value and '\\' not in value,'nonempty POSIX path')
    path=PurePosixPath(value)
    need(str(path)==value and not path.is_absolute() and '..' not in path.parts,'canonical relative path')
    return path

def identity(path):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path,'canonical absolute physical path')
    value=path.lstat()
    need(stat.S_ISREG(value.st_mode) and value.st_nlink==1,'regular, single-link physical input')
    return {name:getattr(value,name)for name in FIELDS}

def read(path, expected=None, mode=None):
    path=Path(path);before=identity(path)
    with path.open('rb')as stream:
        opened={name:getattr(os.fstat(stream.fileno()),name)for name in FIELDS}
        need(opened==before,'opened input identity')
        raw=stream.read()
        need({name:getattr(os.fstat(stream.fileno()),name)for name in FIELDS}==before,'stable open input')
    need(identity(path)==before and len(raw)==before['st_size'],'stable full physical input')
    if expected is not None:
        need(type(expected['bytes']) is int and expected['bytes']>=0 and same(pin(raw),{k:expected[k]for k in('bytes','sha256')}),'entire input bytes and SHA')
    if mode is not None:
        need(type(mode) is int and stat.S_IMODE(before['st_mode'])==mode,'complete input mode')
    return raw,dict(path=str(path),**pin(raw),mode=stat.S_IMODE(before['st_mode']),physical_identity=before)

def save(path, raw, mode=0o644):
    path=Path(path)
    need(type(raw) is bytes and type(mode) is int and mode in(0o500,0o600,0o644,0o700,0o755),'explicit complete file bytes and mode')
    path.parent.mkdir(parents=True,exist_ok=True)
    need(path.parent.resolve(strict=True)==path.parent and not path.exists() and not path.is_symlink(),'fresh canonical output')
    with path.open('xb')as stream:
        stream.write(raw)
    path.chmod(mode)
    restored,row=read(path,pin(raw),mode)
    need(restored==raw,'complete write/readback equality')
    return row

def population(root):
    root=Path(root)
    need(root.is_dir() and root.resolve(strict=True)==root,'canonical source directory')
    files=set()
    for current,dirs,names in os.walk(root,followlinks=False):
        for name in dirs:
            p=Path(current)/name
            need(not p.is_symlink() and p.is_dir(),'no linked directory')
        for name in names:
            p=Path(current)/name
            identity(p);files.add(p.relative_to(root).as_posix())
    return files

def census(root, manifest):
    need(population(root)==set(manifest),'exact bidirectional source file population')
    result={}
    for name,want in manifest.items():
        relative(name)
        raw,row=read(Path(root)/name,want,want['mode'])
        need(git(raw)==want['git_blob'],'complete Git source object identity')
        result[name]=row
    return result

def module(path, name):
    path=Path(path);raw,_=read(path)
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec)
    sys.modules[name]=value
    _explicit_dense_loader.execute(raw, path, value.__dict__, compile_defaults=True)
    return value

def save_report(path, value):
    raw=json_bytes(value);packed=gzip.compress(raw,mtime=0)
    row=save(path,packed)
    observed=gzip.decompress(read(path)[0])
    need(observed==raw and same(parse_json(observed),value),'whole result JSON and gzip readback')
    return dict(compressed=row,uncompressed=pin(raw))

def source_only_audit():
    observed=[]
    def hook(event,args):
        forbidden=event in('subprocess.Popen','os.system','os.exec','os.fork','os.forkpty','os.posix_spawn','ctypes.dlopen','socket.__new__')
        forbidden=forbidden or(event=='import'and str(args[0]).split('.')[0]in('torch','numpy','ctypes'))
        if forbidden:
            observed.append(event)
            raise AssertionError('SOURCE_ONLY forbids '+event)
    sys.addaudithook(hook)
    return observed
