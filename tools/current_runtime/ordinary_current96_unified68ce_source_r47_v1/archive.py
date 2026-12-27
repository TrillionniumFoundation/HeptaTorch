"""Lossless bounded-parts storage for exact recorded files."""
import base64,collections,hashlib,json,zlib
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(p):return {k:p[k]for k in("bytes","sha256")}
def unique(pairs):
    out={}
    for k,v in pairs:need(k not in out,"duplicate archive key");out[k]=v
    return out
def parse(b):return json.loads(b,object_pairs_hook=unique)
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def record_key(p):return p["sha256"]+"-"+str(p["bytes"])
def payload(raw,name,write):
    packed=zlib.compress(raw,9);text=base64.b64encode(packed);parts=[]
    for i in range(0,len(text),48000):
        rel="data/"+name+".%05d.b64"%(i//48000);chunk=text[i:i+48000]
        write(rel,chunk);parts.append(dict(path=rel,**pin(chunk)))
    need(zlib.decompress(base64.b64decode(text,validate=True))==raw,"complete new archive inverse")
    return dict(raw=pin(raw),zlib=pin(packed),base64=pin(text),parts=parts)
def pack(entries,read,scratch,write):
    """Every input is read and checked before content-addressed deduplication."""
    scratch.mkdir(parents=True,exist_ok=False)
    records={};paths={};chunks={}
    for path,p in sorted(entries.items()):
        b=read(p);need(pin(b)==identity(p),"original complete record")
        key=record_key(p);paths[path]=dict(record=key,**identity(p))
        if key in records:continue
        segments=[]
        for at in range(0,len(b),2097152):
            raw=b[at:at+2097152];cp=pin(raw);ck=record_key(cp);segments.append(ck)
            if ck not in chunks:
                target=scratch/ck
                with target.open("xb")as f:f.write(raw)
                need(target.read_bytes()==raw,"complete stored chunk")
                chunks[ck]=dict(**cp)
        records[key]=dict(**identity(p),segments=segments)
    bundles={};chunkmap={};pending=[];size=0
    def flush():
        nonlocal pending,size
        if not pending:return
        number=len(bundles);name="bundle-%05d"%number
        data=b"".join((scratch/k).read_bytes()for k in pending);need(len(data)==size,"bundle exact length")
        at=0
        for k in pending:
            row=chunks[k];chunkmap[k]=dict(**row,bundle=name,offset=at);at+=row["bytes"]
        bundles[name]=payload(data,name,write);pending=[];size=0
    for key,row in chunks.items():
        if pending and size+row["bytes"]>8388608:flush()
        pending.append(key);size+=row["bytes"]
    flush()
    table=dict(schema="heptatorch.exact-record-bundles.v1",records=records,source_paths=paths,chunks=chunkmap,bundles=bundles,
               maximum_chunk_bytes=2097152,maximum_bundle_bytes=8388608)
    raw=encoded(table);index=payload(raw,"record-index",write)
    return dict(schema="heptatorch.exact-record-bundle-envelope.v1",index=index,
                physical_part_limit=48000,records=len(records),source_paths=len(paths),chunks=len(chunkmap),bundles=len(bundles),
                logical_bytes=sum(x["bytes"]for x in records.values())),table
class Archive:
    def __init__(self,envelope,read_member):
        need(envelope["schema"]=="heptatorch.exact-record-bundle-envelope.v1"and envelope["physical_part_limit"]==48000,"archive envelope")
        self.member=read_member;self.cache=collections.OrderedDict()
        self.table=parse(self.decode(envelope["index"]))
        need(self.table["schema"]=="heptatorch.exact-record-bundles.v1","archive table")
        for key in("records","source_paths","chunks","bundles"):need(len(self.table[key])==envelope[key],"archive cardinality")
        need(self.table["maximum_chunk_bytes"]==2097152 and self.table["maximum_bundle_bytes"]==8388608,"archive chunk bounds")
        assigned={name:[]for name in self.table["bundles"]}
        for key,row in self.table["chunks"].items():
            need(key==record_key(row)and 0<row["bytes"]<=2097152,"chunk identity")
            assigned[row["bundle"]].append(row)
        for name,rows in assigned.items():
            at=0
            for row in sorted(rows,key=lambda x:x["offset"]):
                need(row["offset"]==at,"complete contiguous bundle");at+=row["bytes"]
            need(at==self.table["bundles"][name]["raw"]["bytes"]<=8388608,"bundle extent")
        for key,row in self.table["records"].items():
            need(key==record_key(row)and sum(self.table["chunks"][s]["bytes"]for s in row["segments"])==row["bytes"],"record segment coverage")
        for path,row in self.table["source_paths"].items():
            need(identity(row)==identity(self.table["records"][row["record"]]),"path/record binding")
    def decode(self,p):
        parts=[]
        for row in p["parts"]:
            b=self.member(row["path"]);need(len(b)<=48000 and pin(b)==identity(row),"complete physical part");parts.append(b)
        text=b"".join(parts);need(pin(text)==p["base64"],"full base64 identity")
        packed=base64.b64decode(text,validate=True);need(pin(packed)==p["zlib"],"full compressed identity")
        z=zlib.decompressobj();b=z.decompress(packed,p["raw"]["bytes"]+1)
        need(len(b)==p["raw"]["bytes"]and z.eof and not z.unused_data and not z.unconsumed_tail,"strict complete stream")
        need(pin(b)==p["raw"],"complete decoded identity");return b
    def bundle(self,name):
        if name in self.cache:
            value=self.cache.pop(name);self.cache[name]=value;return value
        value=self.decode(self.table["bundles"][name]);self.cache[name]=value
        if len(self.cache)>16:self.cache.popitem(last=False)
        return value
    def record(self,key):
        row=self.table["records"][key];parts=[]
        for name in row["segments"]:
            s=self.table["chunks"][name];b=self.bundle(s["bundle"])[s["offset"]:s["offset"]+s["bytes"]]
            need(pin(b)==identity(s),"complete chunk identity");parts.append(b)
        raw=b"".join(parts);need(pin(raw)==identity(row),"complete logical identity");return raw
    def pin_path(self,path):
        row=self.table["source_paths"][str(path)];return dict(path=str(path),**identity(row))
    def read(self,p):
        row=self.table["source_paths"][p["path"]];need(identity(row)==identity(p),"exact original path pin")
        return self.record(row["record"])
