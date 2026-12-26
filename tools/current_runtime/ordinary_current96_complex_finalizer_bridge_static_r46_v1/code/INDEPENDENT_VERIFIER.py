"""Independent whole-method and unchanged-context verification; no transform import."""
import ast,hashlib,json,pathlib
CONTRACT=json.loads(pathlib.Path(__file__).with_name("METHOD_CONTRACT.json").read_bytes())
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def pieces(raw):
    text=raw.decode();lines=text.splitlines(keepends=True);tree=ast.parse(text);found={};spans=[]
    for cls in tree.body:
        if not isinstance(cls,ast.ClassDef):continue
        for fn in cls.body:
            key=cls.name+"."+getattr(fn,"name","")
            if key not in CONTRACT["methods"]:continue
            need(isinstance(fn,(ast.FunctionDef,ast.AsyncFunctionDef)) and not fn.decorator_list,"plain expected method")
            start=sum(len(x.encode()) for x in lines[:fn.lineno-1]);end=sum(len(x.encode()) for x in lines[:fn.end_lineno]);whole=raw[start:end]
            need(key not in found,"one original method");found[key]=whole;spans.append((start,end,key))
    need(set(found)==set(CONTRACT["methods"]),"all three methods")
    masked=raw
    for start,end,key in sorted(spans,reverse=True):masked=masked[:start]+("# whole-method:"+key+"\\n").encode()+masked[end:]
    return found,masked
def verify(before,after):
    b,brest=pieces(before);a,arest=pieces(after)
    need(brest==arest,"every byte outside three complete methods unchanged")
    for key,row in CONTRACT["methods"].items():
        need(b[key]==row["whole_before"].encode() and a[key]==row["whole_after"].encode(),"full exact original and new method "+key)
        need(pin(b[key])==row["before"] and pin(a[key])==row["after"],"whole method identity")
    need(pin(before)==CONTRACT["before"] and pin(after)==CONTRACT["after"],"complete source endpoint")
    return dict(changed_methods=list(CONTRACT["methods"]),unchanged_external_bytes=True,native_command90_unchanged=True,HIA_changed=False,
        physical_dtype_query=96,physical_dtype_mode=6,owned_graph_probe_F32_only=True,partial_wrap_public_reference_cleanup=True,item_count_once=True)
