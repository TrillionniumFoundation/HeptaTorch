"""Stable bytes, exact producer population and raw-word geometry; no Torch import."""
import hashlib
import json
from pathlib import Path
import stat
import types

HERE=Path(__file__).resolve().parent
PRODUCERS=("README.md","casegen.py","cases.json","collect.py","read_record.py","reference.py","support.py")


def need(value,message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path=Path(path)
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),
         "ordinary singly-linked input: "+str(path))
    raw=path.read_bytes()
    after=path.lstat()
    need(all(getattr(before,k)==getattr(after,k) for k in
        ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable complete input")
    return raw


def identity(path):
    raw=read(path)
    return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(Path(path).stat().st_mode))


def unique(pairs):
    result={}
    for key,value in pairs:
        need(key not in result,"duplicate JSON key")
        result[key]=value
    return result


def document(raw):
    return json.loads(raw,object_pairs_hook=unique)


def save(path,value):
    with Path(path).open("x") as stream:
        json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False)
        stream.write("\n")


def load(path,name,expected=None):
    path=Path(path)
    raw=read(path)
    need(expected is None or sha(raw)==expected,"whole pinned producer: "+str(path))
    module=types.ModuleType(name)
    module.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module


def producer_inventory():
    actual={str(p.relative_to(HERE)) for p in HERE.rglob("*") if p.is_file()}
    need(actual==set(PRODUCERS),"exact whole producer population")
    return {name:identity(HERE/name) for name in PRODUCERS}


def geometry(layout):
    g,z,offset=layout["groups"],layout["zero_axis"],layout["offset"]
    shape=[1,1,1,g,2] if z==4 else [1,1,1,2,g]
    view_stride=[g,g,g,1,0] if z==4 else [g,g,g,0,1]
    contiguous=[]
    stride=1
    for count in reversed(shape):
        contiguous.append(stride)
        stride*=count
    contiguous=list(reversed(contiguous))
    if layout["seed"]=="step2":
        seed_stride=[2*x for x in contiguous]
    elif layout["seed"]=="broadcast":
        seed_stride=[0,0,0,0,1] if z==4 else [0,0,0,1,0]
    else:
        seed_stride=contiguous
    return dict(base_shape=[1,1,1,1,2*g+offset],view_shape=shape,
        view_stride=view_stride,view_offset=offset,seed_stride=seed_stride,
        reduction_shape=shape[:z]+shape[z+1:])


def input_words(pair,layout):
    a,b=int(pair["a"],16),int(pair["b"],16)
    g,z=layout["groups"],layout["zero_axis"]
    logical=[a,b]*g if z==4 else [a]*g+[b]*g
    if layout["seed"]=="broadcast":
        storage=[a,b]
    elif layout["seed"]=="step2":
        storage=[value for word in logical for value in (word,0x3555)]
    else:
        storage=logical
    return logical,storage


def words(raw_hex,width):
    raw=bytes.fromhex(raw_hex)
    need(len(raw)%width==0,"whole raw words")
    return [int.from_bytes(raw[i:i+width],"little") for i in range(0,len(raw),width)]


def nan16(value,dtype):
    exponent,mantissa=(0x7c00,0x03ff) if dtype=="Half" else (0x7f80,0x007f)
    return value&exponent==exponent and value&mantissa!=0


def nan32(value):
    return value&0x7f800000==0x7f800000 and value&0x007fffff!=0
