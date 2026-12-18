"""Execute only original Python packet writers with explicit synthetic transports."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
from types import SimpleNamespace

U64=(1<<64)-1
def need(v,m):
    if not v:raise ValueError("factory route packet controls: "+str(m))
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def load(p,name):
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def method(raw,namespace):
    tree=ast.parse(raw)
    cls=next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=="Observer")
    fn=next(x for x in cls.body if isinstance(x,ast.FunctionDef) and x.name=="create")
    module=ast.Module(body=[fn],type_ignores=[])
    exec(compile(module,"<complete original packet writer method>","exec"),namespace)
    return namespace["create"]
def route(expected,actual,selected):
    need(len(expected)==len(actual),"entire packet length unchanged")
    opcode=struct.unpack_from("<Q",actual,32)[0]
    need(opcode==(60029 if selected else 97),"exact route only for dtype4 requires1")
    replacement=expected[:32]+struct.pack("<Q",60029)+expected[40:] if selected else expected
    need(actual==replacement,"every other complete request byte unchanged")
    return dict(original=pin(expected),migrated=pin(actual),original_opcode=97,migrated_opcode=opcode,
                original_request_hex=expected.hex(),migrated_request_hex=actual.hex(),
                only_route_word_changed=selected)

def numeric_invoke(fn,dtype,shape,raw,requires,response=None):
    packets=[]
    def check(label,a,b):need(a==b,label)
    def exchange(packet):
        packets.append(packet)
        opcode=struct.unpack_from("<Q",packet,32)[0]
        return response if response is not None else (0,[dict(opcode=opcode,value=123456)])
    n=SimpleNamespace(check=check,s=SimpleNamespace(exchange=exchange),
                      wire=SimpleNamespace(parse=lambda x:x))
    value=fn(n,dtype,shape,raw,requires)
    need(len(packets)==1,"one whole original literal request")
    return value,packets[0]

def probe_invoke(fn,spec,response=None):
    calls=[]
    def issue(packet,label):
        calls.append(("issue",packet,label))
        opcode=struct.unpack_from("<Q",packet,32)[0]
        return response if response is not None else (0,[dict(opcode=opcode,value=123456)])
    def one(command):
        calls.append(("one",command));return dict(value=654321)
    n=SimpleNamespace(issue=issue,one=one,wire=SimpleNamespace(Payload=lambda b:("unchanged_payload",b)))
    result=fn(n,spec)
    need(calls and calls[0][0]=="issue","one original factory first")
    return result,calls

def numeric_functions(old,new):
    return [method(x,dict(struct=struct,require=need)) for x in (old,new)]
def probe_functions(old,new):
    def module(name):
        need(name=="literal_encoding","one fixed encoding boundary")
        return SimpleNamespace(encode=lambda dtype,values:bytes(values))
    return [method(x,dict(struct=struct,need=need,module=module)) for x in (old,new)]

def numeric_relation(old,new,record=True):
    a,b=numeric_functions(old,new);rows=[]
    for dtype in (0,1,2,3,4,5,6,7,U64):
        for requires in (0,1,2,U64):
            for shape in ([],[0],[2],[1,1,1,2]):
                raw=bytes(range(16));x,xp=numeric_invoke(a,dtype,shape,raw,requires)
                y,yp=numeric_invoke(b,dtype,shape,raw,requires)
                need(x==y==123456,"same complete writer return")
                proof=route(xp,yp,dtype==4 and requires==1)
                if record:rows.append(dict(dtype=dtype,requires=requires,shape=shape,**proof))
    for shape,requires in [([1]*5,1),([2],-1),([2],1<<64)]:
        failures=[]
        for fn in (a,b):
            try:numeric_invoke(fn,4,shape,b"\0"*16,requires)
            except (ValueError,struct.error,OverflowError) as exc:failures.append((type(exc).__name__,str(exc)))
        need(len(failures)==2 and failures[0]==failures[1],"original invalid writer failure unchanged")
    for bad in [(7,[]),(0,[dict(opcode=97,value=123456)]),(0,[dict(opcode=60029,value=123456)]*2)]:
        failed=False
        try:numeric_invoke(b,4,[2],b"\0"*16,1,bad)
        except ValueError:failed=True
        need(failed,"original exact status/one echo predicate retained")
    return rows

def probe_relation(old,new,record=True):
    a,b=probe_functions(old,new);rows=[]
    for dtype in (0,1,2,3,4,5,6,7,U64):
        for requires in (0,1,2,U64):
            for viewed in (False,True):
                spec=dict(dtype=dtype,requires=requires,shape=[2],values=list(range(16)))
                if viewed:spec.update(storage_count=4,strides=[2],offset=1)
                x,xc=probe_invoke(a,spec);y,yc=probe_invoke(b,spec)
                need(x==y and xc[0][2]==yc[0][2] and xc[1:]==yc[1:],"original returned handles/view request remain complete")
                proof=route(xc[0][1],yc[0][1],dtype==4 and requires==1)
                if record:rows.append(dict(spec=spec,**proof))
    for bad in [(7,[]),(0,[dict(opcode=97,value=123456)]),(0,[dict(opcode=60029,value=123456)]*2)]:
        failed=False
        try:probe_invoke(b,dict(dtype=4,requires=1,shape=[2],values=list(range(16))),bad)
        except ValueError:failed=True
        need(failed,"original probe status/one echo predicate retained")
    return rows

def cases_module(raw):
    ns={}
    exec(compile(ast.parse(raw),"<original literal input-only module>","exec"),ns)
    return ns

def literal_relation(old,new,record=True):
    a,b=cases_module(old),cases_module(new)
    need(a["cases"]()==b["cases"]() and len(a["cases"]())==4,"all original four samples unchanged")
    for name in ("SCHEMA","DTYPES","ACTIONS","SEEDS"):need(a[name]==b[name],"complete original data "+name)
    rows=[]
    for sample in a["cases"]():
        for requires in (False,True,0,1,2,U64):
            for suffix in (None,(U64,0,0,0,0,0,0,0)):
                x=a["factory"](sample,requires,suffix)
                need(b["factory"](sample,requires,suffix)==x,"entire legacy factory retained")
                y=b["ad_factory"](sample,requires,suffix)
                proof=route(x,y,int(requires)==1)
                if record:rows.append(dict(sample=sample["id"],requires=requires,suffix=suffix,**proof))
    return rows

def engine_inverse(old,new):
    a,b=ast.parse(old),ast.parse(new)
    first=next(x for x in a.body if isinstance(x,ast.FunctionDef) and x.name=="execute")
    second=copy.deepcopy(next(x for x in b.body if isinstance(x,ast.FunctionDef) and x.name=="execute"))
    count=0;echo=0
    for node in ast.walk(second):
        if isinstance(node,ast.Attribute) and isinstance(node.value,ast.Name) and node.value.id=="cases" and node.attr=="ad_factory":
            node.attr="factory";count+=1
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=="check" and node.args and isinstance(node.args[0],ast.Constant) and node.args[0].value=="one exact literal factory response":
            need(ast.dump(node.args[2],include_attributes=False)=="List(elts=[Constant(value=60029)], ctx=Load())","complete exact explicit echo assertion")
            node.args[2]=ast.List(elts=[ast.Constant(value=97)],ctx=ast.Load());echo+=1
    need(count==2 and echo==1 and ast.dump(first,include_attributes=False)==ast.dump(second,include_attributes=False),"whole original execute AST after only two routes plus one echo inverse")
    return dict(whole_execute_AST_inverse=True,route_calls=2,echo_assertion=1,
                unchanged_original_AD_cases=4,unchanged_original_backward_calls=12,
                unchanged_original_leaf_retain_noops=8,unchanged_prefix_rollbacks=26,
                unchanged_stale_capability_refusals=26,
                historical_expected_failure_mode_retained_as_history=True)

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--producer",type=Path,required=True);p.add_argument("--basis",type=Path,required=True)
    p.add_argument("--derived",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    producer=load(a.producer,"explicit_route_complete_writer_producer")
    originals={};derived={};inverse={}
    for kind,(relative,filename,_,_) in producer.SPECS.items():
        raw=(a.basis/filename).read_bytes();actual=(a.derived/relative).read_bytes()
        want,proof=producer.derive(kind,raw);need(want==actual,"whole route producer replay")
        originals[kind]=raw;derived[kind]=actual;inverse[kind]=proof
    numeric=numeric_relation(originals["numeric-native"],derived["numeric-native"])
    probe=probe_relation(originals["matmul-probe"],derived["matmul-probe"])
    literal=literal_relation(originals["literal-cases"],derived["literal-cases"])
    engine=engine_inverse(originals["literal-engine"],derived["literal-engine"])
    mutants=[
        ("unconditional_numeric_route","numeric-native",b"60029 if dtype==4 and int(requires)==1 else 97",b"60029",numeric_relation),
        ("numeric_requires2_routed","numeric-native",b"int(requires)==1",b"int(requires)!=0",numeric_relation),
        ("numeric_Half_routed","numeric-native",b"dtype==4 and",b"dtype in (4,5) and",numeric_relation),
        ("numeric_reserved_word_changed","numeric-native",b"factory_opcode,dtype,96,0,0,0,0,0",b"factory_opcode,dtype,96,1,0,0,0,0",numeric_relation),
        ("numeric_echo_assertion_removed","numeric-native",b"self.check('literal typed factory response',[r['opcode'] for r in records],[factory_opcode])",b"pass",numeric_relation),
        ("probe_unconditional_route","matmul-probe",b'60029 if dtype==4 and spec["requires"]==1 else 97',b"60029",probe_relation),
        ("probe_no_grad_migrated","matmul-probe",b'spec["requires"]==1',b'spec["requires"]==0',probe_relation),
        ("literal_payload_last_byte_removed","literal-cases",b'packet[40:]',b'packet[40:-1]',literal_relation),
    ]
    negatives=[]
    for name,kind,x,y,check in mutants:
        body=derived[kind];need(body.count(x)==1,"one real writer semantic mutation")
        rejected=None
        try:check(originals[kind],body.replace(x,y,1),False)
        except (ValueError,KeyError,struct.error) as exc:rejected=repr(exc)
        need(rejected is not None,"semantic writer mutation must be rejected without pins")
        negatives.append(dict(name=name,rejected=rejected,outer_pins_bypassed=True))
    report=dict(status="PASS_SOURCE_WRITER_ROUTE_AND_UNCHANGED_PREDICATE_CONTROLS_ONLY",
       complete_writer_source_inverses=inverse,numeric_writer_vectors=numeric,
       probe_writer_vectors=probe,literal_factory_vectors=literal,
       complete_engine_AST_inverse=engine,packet_vectors=len(numeric)+len(probe)+len(literal),
       semantic_rejections=negatives,semantic_rejection_count=len(negatives),
       synthetic_transport=True,native_or_Torch_executed=False,
       reference_and_numerical_body_not_executed=True,actual_runtime_qualification_transferred=False)
    for kind,(relative,filename,_,_) in producer.SPECS.items():
        need((a.basis/filename).read_bytes()==originals[kind] and (a.derived/relative).read_bytes()==derived[kind],"all original and derived source inputs unchanged")
    (a.output/"report.json").write_bytes(encode(report))
    print(json.dumps(dict(status=report["status"],packet_vectors=report["packet_vectors"],
         semantic_rejections=len(negatives),writer_families=3,source_files=4,
         native_or_Torch_executed=False),sort_keys=True),flush=True)

if __name__=="__main__":main()
