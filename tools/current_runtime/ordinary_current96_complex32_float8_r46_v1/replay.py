"""Replay frozen pure controllers using explicit archive I/O.
The source/body checks remain exact. Historical filesystem receipts are retained
as historical records; this module does not claim to re-observe old inodes.
"""
import ast,contextlib,hashlib,io,json
from pathlib import Path

def need(ok,why):
    if not ok:raise ValueError(why)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(p):return {k:p[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def functions(raw):
    lines=raw.decode().splitlines(keepends=True)
    return {n.name:"".join(lines[n.lineno-1:n.end_lineno]).encode()
            for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def adapt(raw,kind):
    text=raw.decode();edits=[]
    def one(before,after,label):
        nonlocal text
        need(text.count(before)==1,"unique archive I/O span: "+label)
        at=text.index(before);text=text[:at]+after+text[at+len(before):]
        edits.append(dict(label=label,offset=at,before_utf8=before,after_utf8=after))
    def function(name,replacement):
        source=functions(text.encode())[name].decode()
        one(source,replacement.rstrip("\n")+("\n"if source.endswith("\n")else""),"function:"+name)
    if kind=="root_static":
        function("read","def read(e):\n return _read(e)")
        function("put","def put(rel,b):\n return _emit(rel,b)")
        old='raw=sys.stdin.buffer.read();q=json.loads(raw);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);request=put("REQUEST.raw.json",raw)'
        one(old,'raw=_request;q=json.loads(raw);O=Path(q["output"]);request=put("REQUEST.raw.json",raw)',"fixed request/output")
        io_functions={"read","put"}
    elif kind=="scalar6714":
        function("read",'def read(e):\n b=_read(e);seen[e["path"]]=dict(path=e["path"],**pin(b));return b')
        function("file",'def file(p):\n return _path_pin(str(p))')
        function("put",'def put(n,v):\n return _emit(n,v)')
        old='raw=sys.stdin.buffer.read();q=json.loads(raw);O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False)'
        one(old,'raw=_request;q=json.loads(raw);O=pathlib.Path(q["output"])',"fixed request/output")
        one('packed=p.read_bytes();d=lzma.LZMADecompressor();b=d.decompress(packed)',
            'packed=_read(_path_pin(str(p)));d=lzma.LZMADecompressor();b=d.decompress(packed)',
            "complete archived Owner bytes")
        # This suffix only makes a second transport of already checked records.
        # All original comparison loops, failure checks, T/V, authorities and the
        # complete PRODUCT_EFFECTS/REPORT outputs above it still run unchanged.
        marker='transport_inputs.update({"final/authority":ap,"final/report":rp,"product/inverse":H["inverse"],"execution/inverse":repair["control_inverse"]})'
        start=text.index(marker);tail=text[start:]
        need("for role,e in transport_inputs.items():"in tail and 'print(json.dumps({"status":"PASS_TWO_CLIENTS_FIXED6714_NATIVE"'in tail,"known transport-only suffix")
        need(not any(isinstance(n,ast.Assert)for n in ast.walk(ast.parse(tail))),"transport suffix has no assertions")
        one(tail,"# Original secondary transport is preserved as bytes, not regenerated.\n","secondary transport output")
        io_functions={"read","file","put"}
    elif kind=="final_six":
        function("read",'def read(e):\n b=_read(e);p=str(Path(e["path"]));row=_historical_watch[p]\n assert pin(b)=={k:row[k]for k in("bytes","sha256")}\n assert p not in watched or watched[p]==row\n watched[p]=row;return b')
        function("raw",'def raw(p):\n return read(_path_pin(str(p)))')
        function("put",'def put(name,b):\n return _emit(name,b)')
        old='rawq=sys.stdin.buffer.read();q=json.loads(rawq);out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)'
        one(old,'rawq=_request;q=json.loads(rawq);out=Path(q["output"])',"fixed request/output")
        one('cp=put("COLLECTOR.py",sys.orig_argv[-1].encode())','cp=put("COLLECTOR.py",_controller)',"original controller identity first")
        # The original controller appears a second time in the complete inverse.
        one('span_inverse(read(q["original_collector"]),sys.orig_argv[-1].encode())','span_inverse(read(q["original_collector"]),_controller)',"original controller identity inverse")
        old='for path,e in watched.items():assert e["physical"]=={k:str(getattr(Path(path).lstat(),k))for k in F}'
        one(old,'for path,e in watched.items():assert e==_historical_watch[path]',"historical receipt preservation")
        io_functions={"read","raw","put"}
    elif kind=="fp8_reference":
        function("read",'def read(e):\n b=_read(e);inputs[e["path"]]=pin(b,e["path"]);return b')
        function("put",'def put(name,raw):\n if type(raw)is not bytes:raw=encoded(raw)\n files[name]=_emit(name,raw);return files[name]')
        one('raw_request=sys.stdin.buffer.read()','raw_request=_request',"fixed original request")
        one('out.mkdir(parents=True,exist_ok=False)','assert _historical_python is not None',"no output mutation")
        one('"python":sys.version','"python":_historical_python',"explicit historical Python metadata")
        io_functions={"read","put"}
    else:raise ValueError("unknown frozen replay")
    after=text.encode()
    reverse=text
    for e in reversed(edits):
        i=e["offset"];x=e["before_utf8"];y=e["after_utf8"]
        need(reverse[i:i+len(y)]==y,"archive adapter inverse offset")
        reverse=reverse[:i]+x+reverse[i+len(y):]
    need(reverse.encode()==raw,"complete adapter inverse")
    bf,af=functions(raw),functions(after)
    need(set(bf)==set(af)and all(bf[n]==af[n]for n in bf if n not in io_functions),
         "all non-I/O original functions byte-identical")
    return after,dict(kind=kind,before=pin(raw),after=pin(after),
        whole_before_utf8=raw.decode(),whole_after_utf8=text,edits=edits,
        unchanged_non_IO_functions=sorted(set(bf)-io_functions),
        recorded_filesystem_receipts_only=True,compiler_executed=False,
        native_executed=False,Torch_executed=False)

def replay(kind,controller,request,read,path_pin,historical_watch=None,expected_stdout=None,historical_python=None):
    """read(pin) and path_pin(absolute) are strict, prebound archive lookups."""
    adapted,derivation=adapt(controller,kind);q=json.loads(request);output=Path(q["output"])
    generated={};reads={}
    def archive_read(p):
        b=read(p);need(pin(b)==identity(p),"complete original input identity")
        reads[p["path"]]=dict(path=p["path"],**pin(b));return b
    def archive_pin(path):
        p=path_pin(path);need(p["path"]==path,"exact original path binding");return p
    def emit(name,value):
        b=value if isinstance(value,bytes)else enc(value)
        path=str(output/name);p=archive_pin(path)
        need(archive_read(p)==b,"whole original pure output: "+path)
        generated[name]=p;return p
    ns=dict(__name__="recorded_only_"+kind,_read=archive_read,_emit=emit,
        _path_pin=archive_pin,_request=request,_controller=controller,
        _historical_watch=historical_watch,_historical_python=historical_python)
    stream=io.StringIO()
    with contextlib.redirect_stdout(stream):
        exec(compile(adapted,"<fixed-recorded-"+kind+">","exec"),ns)
    stdout=stream.getvalue().encode()
    if expected_stdout is not None:need(stdout==expected_stdout,"whole original pure terminal")
    if kind=="root_static":
        summary=dict(counts=ns["AC"],functions=list(ns["changes"]),units=len(ns["AU"]),
                     pure_fill_cases=ns["word_count"],added_functions=len(ns["added"]))
    elif kind=="scalar6714":
        summary=dict(runs=ns["runs"],effects=ns["effects"],authority_count=len(ns["authorities"]))
    elif kind=="fp8_reference":
        summary=dict(report=ns["R"],qualification="unchanged pure interpreter replay only")
    else:
        need(ns["watched"]==historical_watch,"all historical read receipts covered")
        summary=dict(observations=ns["observed"],authority_count=len(ns["A"]))
    return dict(summary=summary,derivation=derivation,generated=generated,
                original_input_pins=reads,stdout=stdout)

def verify_item_overlay(read,old_index_pin,final_index_pin,index_inverse_pin,item_handoff_pin):
    old=json.loads(read(old_index_pin));new_raw=read(final_index_pin);new=json.loads(new_raw)
    H=json.loads(read(item_handoff_pin));I=json.loads(read(index_inverse_pin))
    need(I["whole_before_utf8"].encode()==read(old_index_pin)and I["whole_after_utf8"].encode()==new_raw,"whole index endpoints")
    b,a=I["whole_before_utf8"].encode(),I["whole_after_utf8"].encode()
    need(pin(b)==I["before"]and pin(a)==I["after"],"index identities")
    i=I["before_offset"];j=I["after_offset"];x=I["removed_utf8"].encode();y=I["inserted_utf8"].encode()
    need(i==j and b[i:i+len(x)]==x and a[j:j+len(y)]==y and b[:i]+y+b[i+len(x):]==a and a[:j]+x+a[j+len(y):]==b,"whole index forward/inverse")
    need(new["parent_source_index"]==old_index_pin and new["item_overlay_handoff"]==item_handoff_pin,"explicit overlay parent")
    need(set(new)==set(old)|{"parent_source_index","item_overlay_handoff"},"overlay fields")
    need(all(new[k]==v for k,v in old.items()if k not in("canonical_client14","client14","schema","status")),"all source82/counts/limits unchanged")
    need(new["schema"]=="heptatorch.remaining-storage-final-item-overlay.r46.v1"and new["status"]=="PASS_EXACT_ITEM_CLIENT_OVERLAY_ONLY","honest overlay scope")
    import types
    T=types.ModuleType("original_item_T");V=types.ModuleType("original_item_V")
    exec(compile(read(H["transform"]),H["transform"]["path"],"exec"),T.__dict__)
    exec(compile(read(H["verifier"]),H["verifier"]["path"],"exec"),V.__dict__)
    whole=json.loads(read(H["whole_client_inverse"]));effects={};clients={}
    for kind,key in(("canonical","canonical_client14"),("matching","client14")):
        row=whole[kind];before={r:s.encode()for r,s in row["before"].items()};after={r:s.encode()for r,s in row["after"].items()}
        need(len(before)==len(after)==14 and set(before)==set(after)==set(old[key])==set(new[key]),"two complete14 memberships")
        for rel in before:
            need(before[rel]==read(old[key][rel])and after[rel]==read(new[key][rel]),"whole14 identities")
            if rel!="heptatorch/_tensor.py":need(before[rel]==after[rel],"other13 unchanged")
        need(T.forward(before["heptatorch/_tensor.py"])==after["heptatorch/_tensor.py"]and T.inverse(after["heptatorch/_tensor.py"])==before["heptatorch/_tensor.py"],"original item whole T inverse")
        effects[kind]=V.verify(before["heptatorch/_tensor.py"],after["heptatorch/_tensor.py"])
        clients[kind]=after
    need(effects==json.loads(read(H["effects"])),"original item effects")
    return dict(index=new,clients=clients,effects=effects)
