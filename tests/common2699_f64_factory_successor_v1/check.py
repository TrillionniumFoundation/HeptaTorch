#!/usr/bin/env python3
"""Source-only fixed packet and independent complete Owner reader corruption controls."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import traceback

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding
import cases
import legacy
import model
import reference_read
import transport

def reader_controls(Memory):
    slots,pool=16,196608
    start=model.BASE+144+552*slots
    raw=bytearray(start+pool)
    def q(offset,value): struct.pack_into("<Q",raw,offset,value)
    def token(kind,slot,generation=1): return generation<<32|kind<<24|slot
    def table(kind,slot,words):
        struct.pack_into("<8Q",raw,model.BASE+128+((kind-1)*slots+slot-1)*64,*words)
    def descriptor(index,words):struct.pack_into("<84Q",raw,start+index*672,*words)
    raw[64:72]=b"HTSINT02";raw[model.BASE:model.BASE+8]=b"HTOSIN02"
    for off,value in ((model.BASE+8,2),(model.BASE+16,slots),(model.BASE+24,pool),(model.BASE+48,1),
                      (8,1),(4096,1<<63),(6144,token(6,1))):q(off,value)
    table(2,1,[1,1,0,model.PAGE_BYTES,model.PAGE_BYTES,1,1,0])
    table(6,1,[1,1,token(2,1),1,0,0,0,0])
    table(7,1,[1,1,0,0,0,0,0,0])
    state=model.Model(bytes(raw),Memory)
    def observed(recipe,requires,index):
        return dict(snapshot=cases.snapshot(recipe),identity=dict(
            tensor_impl=index,storage_impl=100+index,tensor_data_ptr=200+index,storage_data_ptr=200+index,
            version=0,requires_grad=requires,is_leaf=True,is_view=False,grad_fn=None,
            device="cpu",layout="torch.strided",is_conj=False,is_neg=False,retains_grad=False))
    def install(index,public,requires,recipe,incoming=0):
        storage,version,cap=token(2,index+1),token(3,index),token(1,index)
        offset=model.PAGE_BYTES+(index-1)*16
        raw[start+offset:start+offset+16]=bytes.fromhex(recipe["physical_hex"])
        words=[0]*84
        words[:3]=[1,2,(1<<63)+offset];words[4]=int(requires);words[8]=index
        words[12]=2;words[16]=1
        words[24:31]=[cap,int(public),incoming,storage,version,0,1]
        words[38]=1;words[40]=index;words[50]=incoming;words[72]=4
        descriptor(index,words)
        table(1,index,[1,1,storage,version,0,16,index,0])
        table(2,index+1,[1,1,offset,16,16,1,1,0])
        table(3,index,[1,1,0,1,0,0,0,0])
        q(8,index+1)
        return words,cap
    sample=cases.cases()[0]
    leaf,cap=install(1,True,True,sample["input"])
    state.register(bytes(raw),"leaf",observed(sample["input"],True,1),token=cap)
    state.bind_gradient("leaf",None)
    class Session:
        def __init__(self,value):self.raw=value
        def owner(self):return {"bytes":self.raw}
    class Observer:
        def __init__(self,value):self.s=Session(value);self.checks=0
        def check(self,label,actual,expected):self.checks+=1;binding.need(actual==expected,label)
        def one(self,*command):
            binding.need(command==(53,),"source fixture only emulates final audit response")
            return {"value":1}
    state.observe(Observer(bytes(raw)),"synthetic complete public leaf")
    grad,gcap=install(2,False,False,sample["seeds"][0],1)
    leaf[45:50]=[1,0,0,2,2];descriptor(1,leaf)
    state.register(bytes(raw),"gradient",observed(sample["seeds"][0],False,2),index=2)
    state.bind_gradient("leaf","gradient")
    state.observe(Observer(bytes(raw)),"synthetic retained private gradient")
    pristine=bytes(raw);rejections=[]
    changes=[("graph-operation",start+672+5*8,1),
        ("wrong-private-incoming",start+2*672+26*8,2),
        ("wrong-binding-incarnation",start+672+49*8,3),
        ("hidden-retained-flag",model.BASE+128+((1-1)*slots+2-1)*64+56,1),
        ("unsupported-view-word",start+2*672+51*8,1),
        ("wrong-dtype",start+2*672+72*8,0),
        ("private-storage-extent",model.BASE+128+((2-1)*slots+3-1)*64+24,8),
        ("actual-version-mismatch",model.BASE+128+((3-1)*slots+2-1)*64+16,1)]
    for name,offset,value in changes:
        changed=bytearray(pristine);struct.pack_into("<Q",changed,offset,value)
        try:state.observe(Observer(bytes(changed)),"corrupt "+name)
        except (ValueError,AssertionError) as exc:rejections.append(dict(name=name,error=str(exc)))
        else:raise ValueError("complete independent reader accepted corruption: "+name)
    changed=bytearray(pristine)
    struct.pack_into("<8Q",changed,model.BASE+128+((4-1)*slots)*64,1,1,0,0,0,0,0,0)
    try:state.observe(Observer(bytes(changed)),"corrupt leaked Saved table")
    except (ValueError,AssertionError) as exc:rejections.append(dict(name="leaked-Saved",error=str(exc)))
    else:raise ValueError("complete independent reader accepted extra live Saved")
    binding.need(len(rejections)==9,"all nine fixed reader corruption controls rejected")
    return dict(valid_synthetic_states=2,rejected_corruptions=rejections,all84_words_and_all8_tables=True,
        actual_native_executed=False,actual_Torch_executed=False,
        synthetic_fixture_values_not_used_as_operator_or_gradient_expectations=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--runtime-source",type=Path,required=True)
    a=parser.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    inputs=binding.Inputs()
    try:
        raw_sources={str(path.relative_to(binding.ROOT)):binding.bytes_identity(inputs.bind(path))
                     for path in binding.source_paths()}
        for path in [HERE/name for name in binding.OWN if name.endswith(".py")]:
            compile(inputs.bind(path),str(path),"exec",dont_inherit=True)
        native=transport.original(inputs)
        wire=native.load_wire(binding.ROOT,inputs.bind)
        packets=legacy.source_check(wire)
        collector=binding.load(HERE/"reference.py","f64_factory_complete_reference_source_preflight")
        fixed=json.loads((HERE/"inputs-lock.json").read_bytes())
        population=cases.cases()
        binding.need(len(population)==fixed["cases"]==4 and fixed["calls"]==20
             and fixed["cases_sha256"]==cases.digest(population)
             and fixed["cases_source_sha256"]==binding.sha((HERE/"cases.py").read_bytes()),
             "whole fixed four-case population and original literal recipes")
        controls=reader_controls(native.Memory)
        source_contract=binding.model_source_contract(a.runtime_source)
        inputs.recheck()
        report=dict(schema="heptatorch.common2699.f64-factory-successor.source-check.v1",
            status="PASS_SOURCE_ONLY_COMPLETE_INVERSES_PACKETS_AND_OWNER_READER_CONTROLS",
            source_files=raw_sources,original_factory_predicates=packets,
            original_reference_collector_inverse=collector.DERIVATION,
            original_reference_reader_inverse=reference_read.DERIVATION,
            complete_reader_controls=controls,actual_complete_HIA_source_contract=source_contract,
            cases=4,events=20,backward_calls=12,
            original_status5_predicates_unchanged=True,native_executed=False,Torch_executed=False,
            numerical_qualification_granted=False,whole_historical_group_qualification_transferred=False)
        binding.save(a.output/"report.json",report)
        binding.save(a.output/"inputs.json",inputs.records)
        print(json.dumps({"status":report["status"],"cases":4,"reader_corruptions":9}),flush=True)
    except BaseException:
        binding.save(a.output/"failure.json",dict(status="FAIL_SOURCE_ONLY",traceback=traceback.format_exc(),
                                                 inputs=inputs.records))
        raise

if __name__=="__main__":main()
