import hashlib,json,os,resource,signal,stat,sys,time,zlib
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(30)
start=time.monotonic()
cpu_start=time.process_time()
request=json.loads(sys.stdin.buffer.read(8193))
if set(request)!={"schema","path","compressed","decoded"} or request["schema"]!="heptatorch.member-json-readonly-validation.v1":
    raise ValueError("exact request schema")
path=request["path"]
if path!="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r53-canonical15-proof-transport-v1/original-compressed/COMPLETE110_BEFORE_AFTER_INVERSE.json.zlib":
    raise ValueError("fixed input path")
if request["compressed"]!={"bytes":10705128,"sha256":"dada34dea9c3a133dd5edae1fa26dbb697c1c6eaac1bfb495a9a27a8fb81b5b7"} or request["decoded"]!={"bytes":66562390,"sha256":"1a5bab2ba7e9a35dd05007afd477d261e9bef5b7e1f2078ee65d3df6af87559b"}:
    raise ValueError("fixed identities")
def identity(s):
    return {k:str(getattr(s,"st_"+k)) for k in ("dev","ino","mode","nlink","uid","gid","size","mtime_ns","ctime_ns")}
def pin(b):
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def validate(raw):
    text=raw.decode("utf-8","strict")
    counters={"objects":0,"integers":0,"noninteger_numbers":0}
    last_keys=[]
    def pairs(rows):
        nonlocal last_keys
        keys=set()
        for k,v in rows:
            if k in keys:
                raise ValueError("duplicate JSON key")
            keys.add(k)
        counters["objects"]+=1
        last_keys=[k for k,v in rows]
        return None
    def integer(s):
        counters["integers"]+=1
        return None
    def real(s):
        counters["noninteger_numbers"]+=1
        return None
    def invalid_constant(s):
        raise ValueError("non-JSON constant")
    json.loads(text,object_pairs_hook=pairs,parse_int=integer,parse_float=real,parse_constant=invalid_constant)
    return dict(counters,top_level_keys=last_keys,strict_utf8=True,complete_json=True,duplicate_keys=False,numeric_values_reserialized=False)
valid=[b'{}',b'[]',b'{"x":18446744073709551615}',b'{"x":[true,false,null,-1.2e+3]}',b'{"x":"\\u4e2d"}']
invalid=[b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":Infinity}',b'1 2',b'[1,]',b'01',b'{"x":}',b'"\xff"',b'"\xc0\xaf"',b'"\xed\xa0\x80"',b'"\xf4\x90\x80\x80"',b'{"x":"\n"}',b'{"x":"\\uZZZZ"}',b'{"x":1e+}']
for raw in valid:
    validate(raw)
for raw in invalid:
    try:
        validate(raw)
    except (ValueError,UnicodeError):
        pass
    else:
        raise ValueError("invalid control accepted")
components=path.split("/")
if components[0] or any(x in ("",".","..") for x in components[1:]):
    raise ValueError("absolute normalized path")
flags=os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW
parent=os.open("/",flags|os.O_DIRECTORY)
fd=None
try:
    for component in components[1:-1]:
        child=os.open(component,flags|os.O_DIRECTORY,dir_fd=parent)
        os.close(parent)
        parent=child
    parent_before=identity(os.fstat(parent))
    fd=os.open(components[-1],flags,dir_fd=parent)
    st=os.fstat(fd)
    before=identity(st)
    entry_before=identity(os.stat(components[-1],dir_fd=parent,follow_symlinks=False))
    if not stat.S_ISREG(st.st_mode) or st.st_size!=request["compressed"]["bytes"] or before!=entry_before:
        raise ValueError("regular fixed input")
    with os.fdopen(os.dup(fd),"rb") as f:
        compressed=f.read(request["compressed"]["bytes"]+1)
    if pin(compressed)!=request["compressed"]:
        raise ValueError("whole compressed identity")
    decoder=zlib.decompressobj()
    decoded=decoder.decompress(compressed,request["decoded"]["bytes"]+1)
    if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail or pin(decoded)!=request["decoded"]:
        raise ValueError("bounded complete zlib identity")
    if not decoded.lstrip().startswith(b"{"):
        raise ValueError("expected original object document")
    syntax=validate(decoded)
    after=identity(os.fstat(fd))
    entry_after=identity(os.stat(components[-1],dir_fd=parent,follow_symlinks=False))
    parent_after=identity(os.fstat(parent))
    if before!=after or before!=entry_after or parent_before!=parent_after:
        raise ValueError("input or parent changed")
finally:
    if fd is not None:
        os.close(fd)
    os.close(parent)
report={
    "schema":"heptatorch.member-json-readonly-validation-result.v1",
    "status":"PASS_COMPLETE_MEMBER_ZLIB_UTF8_JSON",
    "input":dict(path=path,**request["compressed"]),
    "decoded":request["decoded"],
    "file_before":before,"file_after":after,
    "directory_entry_before":entry_before,"directory_entry_after":entry_after,
    "parent_before":parent_before,"parent_after":parent_after,
    "strict_zlib_eof_and_checksum":True,"json":syntax,
    "controls":{"valid":len(valid),"invalid":len(invalid),"all_passed":True},
    "resource":{"cpu_seconds":15,"alarm_seconds":30,"timeout_seconds":35,"memory_max_bytes":536870912},
    "elapsed_seconds":time.monotonic()-start,
    "cpu_seconds":time.process_time()-cpu_start,
    "maximum_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    "object_pairs_discarded_after_validation":True,
    "semantic_relations_recomputed":False,"SOURCE_executed":False,
    "compiler_or_native_executed":False,"new_qualification":None
}
encoded=json.dumps(report,sort_keys=True,indent=2)+"\n"
if len(encoded.encode("utf-8"))>16384:
    raise ValueError("bounded report")
sys.stdout.write(encoded)
