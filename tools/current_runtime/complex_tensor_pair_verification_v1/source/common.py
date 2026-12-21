"""Shared file accounting and explicitly frozen component comparison policy."""
import hashlib,json,math,os,stat,struct
from pathlib import Path

DTYPES={"float32":(0,4,"f",1),"bool":(1,1,"?",1),"int64":(2,8,"q",1),
        "float64":(4,8,"d",1),"complex64":(7,8,"f",2),"complex128":(8,16,"d",2)}
FIELDS=("shape","strides","numel","dtype","requires_grad","is_leaf","incarnation",
        "storage_key","version_id","version","storage_offset","storage_bytes","words")
SHARED_FIELDS=("shape","strides","numel","dtype","requires_grad","is_leaf","storage_offset","storage_bytes")

def encode(x):
    return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def physical(path):
    p=Path(path);s=p.lstat()
    assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink(),str(p)
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(path,wanted=None):
    p=Path(path);before=physical(p);raw=p.read_bytes()
    assert before==physical(p),str(p)
    if wanted is not None:assert pin(raw)==wanted,(str(p),pin(raw),wanted)
    return raw,dict(**pin(raw),physical=before)
def save(path,raw):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:
        f.write(raw);f.flush();os.fsync(f.fileno())
    return read(p)[1]
def snapshot(paths):
    return {str(Path(p)):read(p)[1] for p in paths}
class Reader:
    def __init__(self):self.inputs={}
    def read(self,path,wanted=None):
        p=Path(path);raw,identity=read(p,wanted)
        assert str(p) not in self.inputs or self.inputs[str(p)]==identity
        self.inputs[str(p)]=identity;return raw
    def json(self,path,wanted=None):return json.loads(self.read(path,wanted))
    def finish(self):
        for path,identity in self.inputs.items():assert read(path)[1]==identity,path

def broadcast(left,right):
    size=max(len(left),len(right));a=[1]*(size-len(left))+list(left);b=[1]*(size-len(right))+list(right)
    result=[]
    for x,y in zip(a,b,strict=True):
        if x==y:result.append(x)
        elif x==1:result.append(y)
        elif y==1:result.append(x)
        else:raise ValueError("incompatible broadcast")
    return result

def classify(raw):
    width=len(raw);bits=int.from_bytes(raw,"little")
    fraction_bits,exponent_bits=(23,8) if width==4 else (52,11)
    exponent=(bits>>fraction_bits)&((1<<exponent_bits)-1);fraction=bits&((1<<fraction_bits)-1)
    negative=bool(bits>>(width*8-1))
    kind=("nan" if fraction else "infinity") if exponent==(1<<exponent_bits)-1 else ("zero" if exponent==fraction==0 else "finite")
    result=dict(word=raw.hex(),kind=kind,negative=negative)
    if kind=="finite":result["hex_float"]=struct.unpack("<f" if width==4 else "<d",raw)[0].hex()
    return result

def compare_component(actual,wanted):
    # Exact policy copied from the complete, pinned IEEE640 verifier.
    reason=None;ulps=None
    if actual["kind"]!=wanted["kind"]:reason="classification"
    elif wanted["kind"]!="nan":
        if actual["negative"]!=wanted["negative"]:reason="sign"
        elif wanted["kind"]=="finite":
            ulps=abs(int.from_bytes(bytes.fromhex(actual["word"]),"little")-int.from_bytes(bytes.fromhex(wanted["word"]),"little"))
            if ulps>4:reason="finite_ulp_distance"
    return dict(passed=reason is None,reason=reason,ulps=ulps,
                exact_word_equal=actual["word"]==wanted["word"],actual=actual,reference=wanted)

def descriptors(raw,dtype):
    if dtype in ("bool","int64"):return []
    _,width,fmt,lanes=DTYPES[dtype];component=width//lanes
    assert len(raw)%width==0
    return [classify(raw[i:i+component]) for i in range(0,len(raw),component)]

def flatten_python(value,shape):
    if not shape:return [value]
    assert isinstance(value,list) and len(value)==shape[0]
    return [item for child in value for item in flatten_python(child,shape[1:])]

def pack_python(values,dtype):
    _,_,fmt,lanes=DTYPES[dtype]
    items=[part for value in values for part in (value.real,value.imag)] if lanes==2 else values
    return struct.pack("<"+str(len(items))+fmt,*items)

def check_python_values(raw,values,dtype):
    other=pack_python(values,dtype);assert len(other)==len(raw)
    if dtype in ("bool","int64"):assert other==raw
    else:
        for a,b in zip(descriptors(other,dtype),descriptors(raw,dtype),strict=True):
            if b["kind"]=="nan":assert a["kind"]=="nan"
            else:assert a["word"]==b["word"],(a,b)

def logical_words(spec):
    if spec["kind"]=="literal":return bytes.fromhex(spec["words"])
    if spec["kind"]=="view":
        base=bytes.fromhex(spec["base"]["words"]);width=DTYPES[spec["dtype"]][1];out=bytearray()
        for linear in range(math.prod(spec["shape"])):
            n=linear;address=spec["offset"]
            for size,stride in reversed(list(zip(spec["shape"],spec["strides"],strict=True))):
                n,coordinate=divmod(n,size);address+=coordinate*stride
            out.extend(base[address*width:(address+1)*width])
        assert len(out)==math.prod(spec["shape"])*width
        return bytes(out)
    if spec["kind"]=="scalar_result":
        raw=logical_words(spec["real"]);fmt=DTYPES[spec["real"]["dtype"]][2]
        scalar=struct.unpack("<2"+fmt,bytes.fromhex(spec["scalar_words"]))
        assert scalar==(1.0,2.0) and spec["scalar_operation"]=="add"
        values=struct.unpack("<"+str(len(raw)//struct.calcsize(fmt))+fmt,raw)
        return b"".join(struct.pack("<2"+fmt,x+scalar[0],scalar[1]) for x in values)
    raise AssertionError(spec["kind"])

def observation_key(row):
    return json.dumps({k:row[k] for k in FIELDS},sort_keys=True,separators=(",",":"))
