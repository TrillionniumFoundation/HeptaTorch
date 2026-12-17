"""Ten exact old Half47 requests with explicit current numerical, view and alias contracts."""
import ast,hashlib,json,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ORIGINAL_CONTROLS="5ea842f9ffcde2bab021773d61e78ea33023b64ad37bbcd7a7a52b6f112bb25b"
DTYPES={5:"float16",6:"bfloat16"}
def require(ok,message):
    if not ok:raise ValueError(message)
def canonical(value):return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def source_contract():
    path=Path(__file__).with_name("original")/"controls.py";raw=path.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==ORIGINAL_CONTROLS,"entire unchanged original239 control recipe")
    functions=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=="entry_controls"]
    require(len(functions)==1,"one original entry function")
    n=functions[0];entry=b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
    require(len(entry)==7497,"whole original239 entry source extent")
    return dict(path=str(path),source_sha256=ORIGINAL_CONTROLS,entry_sha256=hashlib.sha256(entry).hexdigest(),entry_bytes=7497)
CASES=[]
for dtype in(5,6):
    for kind,label in(("sqrt","unsupported-half%d-sqrt"%dtype),("detach","unsupported-half%d-detach"%dtype),("data","unsupported-half%d-data-alias"%dtype),("view","half-view-%d-111"%dtype),("factory-view","same-frame-half-FE-view-%d"%dtype)):
        words=[1,2]if kind=="factory-view"else[0x3c00 if dtype==5 else 0x3f80,0x8000]
        base=dict(dtype=dtype,shape=[2],words=words)
        operations=[]if kind in("sqrt","detach","data")else[dict(operation="view",name="view",source="root",shape=[2],strides=[1],offset=0)]
        CASES.append(dict(index=len(CASES),kind=kind,legacy_label=label,base=base,operations=operations,
            legacy_same_frame=kind=="factory-view",original_expected_status=7,current_expected_status=0))
LABELS=tuple(r["legacy_label"]for r in CASES)
CASE_SHA256=hashlib.sha256(canonical(CASES)).hexdigest()
def raw_input(spec):return struct.pack("<2H",*spec["base"]["words"])
def view_config():return struct.pack("<10Q",1,2,0,0,0,1,0,0,0,0)
def packet(wire,spec,source=None):
    if spec["kind"]=="sqrt":return wire.packet([(3,11,source)])
    if spec["kind"]in("detach","data"):return wire.packet([(19 if spec["kind"]=="detach"else 55,source)])
    if spec["kind"]=="view":return wire.packet([(111,source,wire.Payload(view_config()),80)])
    raw=raw_input(spec);config=struct.pack("<8Q",1,0,2,0,0,0,224,len(raw))
    first=struct.pack("<8Q",97,spec["base"]["dtype"],160,0,0,0,0,0)
    padding=bytes((-len(raw))%8);at=224+len(raw)+len(padding)
    second=struct.pack("<8Q",111,wire.reference(1),at,80,0,0,0,0)
    return b"HTORCH03"+struct.pack("<3Q",2,at+80,0)+first+second+config+raw+padding+view_config()
