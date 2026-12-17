#!/usr/bin/env python3
"""Source inverses plus complete synthetic Owner corruption controls; no native/Torch."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def load(path,name):
    raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    if path.read_bytes()!=raw:raise ValueError("complete input changed during import")
    return value
def function(path,name):
    raw=path.read_bytes();lines=raw.decode().splitlines(keepends=True)
    node=next(x for x in ast.parse(raw).body if isinstance(x,ast.FunctionDef) and x.name==name)
    return "".join(lines[node.lineno-1:node.end_lineno]),raw

def capacity_controls(model,Memory,b):
    slots,pool=16,196608;start=model.BASE+144+552*slots
    def token(kind,slot):return 1<<32|kind<<24|slot
    def prepare(shape,strides,offset,physical):
        raw=bytearray(start+pool)
        def q(at,x):struct.pack_into("<Q",raw,at,x)
        def table(kind,slot,words):struct.pack_into("<8Q",raw,model.BASE+128+((kind-1)*slots+slot-1)*64,*words)
        raw[64:72]=b"HTSINT02";raw[model.BASE:model.BASE+8]=b"HTOSIN02"
        for at,x in ((model.BASE+8,2),(model.BASE+16,slots),(model.BASE+24,pool),(model.BASE+48,1),
                     (8,1),(4096,1<<63),(6144,token(6,1))):q(at,x)
        table(2,1,[1,1,0,model.PAGE_BYTES,model.PAGE_BYTES,1,1,0])
        table(6,1,[1,1,token(2,1),1,0,0,0,0]);table(7,1,[1,1,0,0,0,0,0,0])
        state=model.Model(bytes(raw),Memory)
        count=1
        for size in shape:count*=size
        capacity=(len(physical)+15)&~15;at=model.PAGE_BYTES if capacity else 0
        raw[start+at:start+at+len(physical)]=physical
        raw[start+at+len(physical):start+at+capacity]=b'\xa5'*(capacity-len(physical))
        words=[0]*84;words[:3]=[len(shape),count,(1<<63)+at+8*offset]
        words[4]=1;words[8]=1;words[12:16]=shape+[0]*(4-len(shape));words[16:20]=strides+[0]*(4-len(shape))
        words[24:31]=[token(1,1),1,0,token(2,2),token(3,1),8*offset,1]
        words[38]=1;words[40]=1;words[72]=4
        struct.pack_into("<84Q",raw,start+672,*words)
        table(1,1,[1,1,token(2,2),token(3,1),8*offset,max(0,len(physical)-8*offset),1,0])
        table(2,2,[1,1,at,len(physical),capacity,1,1,0]);table(3,1,[1,1,0,1,0,0,0,0]);q(8,2)
        logical=bytearray()
        for index in range(count):
            remainder,address=index,offset*8
            for axis in range(len(shape)-1,-1,-1):
                address+=(remainder%shape[axis])*strides[axis]*8;remainder//=shape[axis]
            logical.extend(physical[address:address+8])
        expected=dict(snapshot=dict(dtype="torch.float64",width=8,shape=shape,strides=strides,offset=offset,
            numel=count,storage_bytes=len(physical),physical_hex=physical.hex(),logical_hex=logical.hex(),
            version=0,is_view=False),identity=dict(tensor_impl=1,storage_impl=2,tensor_data_ptr=3,
            storage_data_ptr=4,version=0,requires_grad=True,is_leaf=True,is_view=False,grad_fn=None,
            device="cpu",layout="torch.strided",is_conj=False,is_neg=False,retains_grad=False))
        state.register(bytes(raw),"leaf",expected,token=token(1,1));state.bind_gradient("leaf",None)
        return raw,state,capacity
    class Observer:
        def __init__(self,raw):self.s=types.SimpleNamespace(owner=lambda:dict(bytes=raw));self.checks=0
        def check(self,label,actual,expected):self.checks+=1;b.need(actual==expected,label)
        def one(self,*command):
            b.need(command==(53,),"synthetic source control only audits complete state")
            return dict(value=1)
    physical=struct.pack("<5d",1,-2,3,-4,5)
    fixtures=[("scalar",[],[],0,physical[:8]),("holes",[2,2],[3,1],0,physical),
              ("offset",[2,2],[2,1],1,physical),
              ("singleton-stride0",[1,2],[0,1],0,physical[:16]),
              ("empty-backed",[0],[1],0,physical[:8]),("empty-zero-storage",[0],[1],0,b'')]
    storage_at=model.BASE+128+((2-1)*slots+2-1)*64
    valid=[];rejections=[]
    for name,shape,strides,offset,physical in fixtures:
        raw,state,capacity=prepare(shape,strides,offset,physical)
        state.observe(Observer(bytes(raw)),"complete synthetic "+name)
        valid.append(dict(name=name,logical_bytes=len(physical),capacity=capacity,padding_bytes=capacity-len(physical),
            nonzero_padding_preserved_as_uninterpreted_allocation_bytes=capacity>len(physical)))
        changes=[("wrong-capacity",storage_at+4*8,capacity+16),
                 ("wrong-logical-extent",storage_at+3*8,len(physical)+8),
                 ("wrong-storage-ownership",storage_at+6*8,0),
                 ("wrong-version",model.BASE+128+((3-1)*slots)*64+2*8,1)]
        if capacity:
            changes.append(("capacity-outside-pool",storage_at+2*8,pool-8))
        for kind,at,value in changes:
            changed=bytearray(raw);struct.pack_into("<Q",changed,at,value)
            try:state.observe(Observer(bytes(changed)),"corrupt "+name+"/"+kind)
            except (ValueError,AssertionError,RuntimeError) as exc:rejections.append(dict(case=name,kind=kind,error=str(exc)))
            else:raise ValueError("complete model accepted corrupt "+name+"/"+kind)
    b.need(len(valid)==6 and len(rejections)==29,"all six full states and every capacity corruption control")
    return dict(valid_complete_states=valid,rejected_corruptions=rejections,
        actual_native_executed=False,actual_Torch_executed=False,
        synthetic_values_not_used_as_any_numerical_reference=True)

def source_check():
    b=load(HERE/"binding.py","capacity_source_full_binding")
    old=load(ROOT/"tests/common2712_f64_seed_boundaries_v3/check.py","capacity_original_source_admission").source_check()
    derivation=json.loads((HERE/"source-derivation.json").read_bytes());inverses={}
    b.need(set(derivation["files"])=={"engine.py","reference_read.py","run.py"},"whole declared execution derivation")
    for name,record in derivation["files"].items():
        path=ROOT/record["original_path"];raw=path.read_bytes();value=raw.decode()
        b.need(b.bytes_identity(raw)==record["original"],"whole fixed original "+name)
        for edit in record["edits"]:
            b.need(value.count(edit["before"])==edit["occurrences"] and edit["after"] not in value,"complete forward "+name)
            value=value.replace(edit["before"],edit["after"])
        b.need(value.encode()==(HERE/name).read_bytes() and b.bytes_identity(value.encode())==record["effective"],"whole effective "+name)
        inverse=value
        for edit in reversed(record["edits"]):
            b.need(inverse.count(edit["after"])==edit["occurrences"],"complete inverse cardinality")
            inverse=inverse.replace(edit["after"],edit["before"])
        b.need(inverse.encode()==raw,"all original execution bytes restored")
        if name in ("engine.py","reference_read.py"):b.need(not record["edits"],"entire original numeric and reference bodies unchanged")
        inverses[name]=record
    for name,record in derivation["additional_complete_source_inverses"].items():
        raw=(ROOT/record["original_path"]).read_bytes();text=raw.decode()
        b.need(b.bytes_identity(raw)==record["original"],"whole additional original source: "+name)
        for edit in record["edits"]:
            b.need(text.count(edit["before"])==edit["occurrences"] and edit["after"] not in text,"exact additional forward source")
            text=text.replace(edit["before"],edit["after"])
        b.need(text.encode()==(HERE/name).read_bytes() and b.bytes_identity(text.encode())==record["effective"],"complete additional effective source")
        inverse=text
        for edit in reversed(record["edits"]):
            b.need(inverse.count(edit["after"])==edit["occurrences"],"exact additional inverse source")
            inverse=inverse.replace(edit["after"],edit["before"])
        b.need(inverse.encode()==raw,"every additional original source byte restores")
    model,proof=load(HERE/"model.py","capacity_correct_complete_owner_model").derive(b)
    driver,driverproof=load(HERE/"adapter.py","capacity_complete_transport_and_engine").load()
    inputs=b.Inputs();native=driver.transport.original(inputs)
    cases=load(ROOT/"tests/common2699_f64_factory_successor_v1/cases.py","capacity_original_fourcase_fixtures")
    original_check=ROOT/"tests/common2699_f64_factory_successor_v1/check.py"
    source,raw=function(original_check,"reader_controls")
    scope=dict(model=model,binding=b,cases=cases,struct=struct)
    exec(compile(source,str(original_check)+":whole-nine-original-controls","exec",dont_inherit=True,optimize=0),scope)
    prior_controls=scope["reader_controls"](native.Memory)
    extra_controls=capacity_controls(model,native.Memory,b)
    b.need(original_check.read_bytes()==raw,"whole original nine reader controls unchanged")
    admission=load(HERE/"admission.py","capacity_six_build_source_inverse").derive()[1]
    fixed=b.fixed_inputs()
    own=[HERE/n for n in b.OWN if n!="execution-lock.json"]
    for path in sorted(set(fixed+own)):
        body=inputs.bind(path)
        if path.suffix==".py":compile(body,str(path),"exec",dont_inherit=True,optimize=0)
    inputs.recheck()
    return dict(schema="heptatorch.common2763.f64-direct-boundaries.source-check.v1",
        status="PASS_COMPLETE_CAPACITY_MODEL_INVERSES_FIXED24_ALL10_AND38_CORRUPTIONS",
        original_boundary_source_check=old,whole_file_inverses=inverses,whole_original_owner_model_inverse=proof,
        seven_build_admission_source_inverse=admission,original_driver_inverse=driverproof,
        original_nine_reader_controls=prior_controls,additional_capacity_controls=extra_controls,
        original_cases=24,original_events=96,selected_direct_cases=10,
        direct_case_ids=old["direct_case_ids"],complete_source_before_after_equal=True,
        original_numeric_engine_and_reference_reader_unchanged=True,
        original_five_capacity_failures_preserved=True,original_singleton_native_failure_preserved=True,
        native_executed=False,Torch_executed=False,numerical_qualification=False)

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);p.add_argument("--output",type=Path)
    a=p.parse_args()
    if not(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):p.error("use Python -I -S -B")
    report=source_check();raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
    if a.output:
        if a.output.exists() or not a.output.parent.is_dir():raise ValueError("fresh output required")
        a.output.write_bytes(raw)
    print(json.dumps(dict(status=report["status"],cases=10,reader_corruptions=38)))
if __name__=="__main__":main()
