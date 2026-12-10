#!/usr/bin/env python3
"""Pure controls for complete source derivation, real-OOM predicates and immutable references."""
import argparse
import copy
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def load(name):
    path=HERE/(name+'.py');spec=importlib.util.spec_from_file_location('celu_supplement_native_control_'+name,path)
    module=importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    return module


def main(args):
    assert sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.dont_write_bytecode
    assert not sys.flags.optimize and 'torch' not in sys.modules
    common,core,framework,controls,extra,reader,reference=[load(name) for name in
        ('common','framework_controls','native_framework_controls','controls','resources','read_record','frozen_reference')]
    assert common.sha((HERE/'input-contract.json').read_bytes())==args.expected_contract_sha256
    contract=common.input_contract()
    _,core_inverse=core.verify(HERE,ROOT)
    _,native_inverse=framework.verify(HERE,ROOT)
    record=json.loads((HERE/'native-framework-derivation.json').read_bytes())
    refusals=[]
    def reject(label,operation):
        try:operation()
        except (AssertionError,ValueError,KeyError,TypeError,RuntimeError):
            refusals.append(dict(name=label,rejected=True))
        else:raise AssertionError('native framework predicate mutation accepted: '+label)
    for name,row in record['files'].items():
        actual=(HERE/name).read_bytes();original=(HERE/row['template']).read_bytes()
        reject(name+':derived-byte',lambda a=actual,r=row,o=original:core.reverse(a+b'\n',r,o))
        reject(name+':original-byte',lambda a=actual,r=row,o=original:core.reverse(a,r,o+b'\n'))
        changed=copy.deepcopy(row);changed['changes'][0]['old_hex']+='00'
        reject(name+':inverse-byte',lambda a=actual,r=changed,o=original:core.reverse(a,r,o))

    class Wire:
        @staticmethod
        def parse(value):return value
        @staticmethod
        def packet(value):
            assert value==[(29,1,2)]
            return b'only-synthetic-source-control-packet'

    class Native:
        def __init__(self,rows,corrupt=False):self.rows=list(rows);self.frames=0;self.corrupt=corrupt;self.failed=False
        def owner(self):return dict(bytes=b'complete-owner-B' if self.corrupt and self.failed else b'complete-owner-A',length=16,live=1,pointer=1234)
        def exchange(self,packet):
            self.frames+=1
            value=self.rows.pop(0)
            self.failed=bool(value[0])
            return value
    state=dict(ctx=dict(wire=Wire),project=common,strict=common)
    success=(0,[dict(opcode=3,value=123)])
    refused=(3,[])
    held,refusal=controls.resource_pressure(state,Native([success,refused]),b'pressure')
    assert held==[123] and refusal==dict(attempt=2,frame=2,status=3)
    for name,rows,corrupt in (
        ('no-successful-allocation',[refused],False),('wrong-status',[success,(1,[])],False),
        ('error-returned-record',[success,(3,[dict(opcode=3,value=1)])],False),
        ('whole-Owner-changed',[success,refused],True),('never-reaches-OOM',[success]*128,False),
        ('successful-wrong-opcode',[(0,[dict(opcode=13,value=1)]),refused],False)):
        reject('forward-pressure:'+name,lambda r=rows,c=corrupt:controls.resource_pressure(state,Native(r,c),b'pressure'))
    controls.resource_pressure(state,Native([success,refused]),b'pressure',2)
    reject('forward-pressure:wrong-recorded-attempt',lambda:controls.resource_pressure(state,Native([success,refused]),b'pressure',3))
    result=extra.backward_resource_refuse(state,Native([refused]),1,2)
    assert result==dict(status=3,frame=1,request_sha256=common.sha(b'only-synthetic-source-control-packet'))
    for name,row,corrupt in (('success-instead-of-OOM',success,False),('wrong-status',(7,[]),False),
                            ('returned-record',(3,[1]),False),('whole-Owner-changed',refused,True)):
        reject('backward-pressure:'+name,lambda r=row,c=corrupt:extra.backward_resource_refuse(state,Native([r],c),1,2))

    before=b'Max address space unlimited unlimited bytes\n'
    restricted=b'Max address space 1089536 unlimited bytes\n'
    status=b'Pid:\t12345\nVmSize:\t1000 kB\n'
    saved={'resource-limits-before.txt':before,'resource-limits-after.txt':before,
           'resource-limits-restricted.txt':restricted,'resource-status-before.txt':status}
    class Files:
        def __init__(self,rows):self.rows=rows
        def read(self,path):return self.rows[Path(path).name]
    reader.verify_resource_limits(Files(saved),Path('/recorded'), 'resource',dict(native_limit_bytes=1089536),12345)
    for name,key,value in (
        ('PID','resource-status-before.txt',status.replace(b'12345',b'12346')),
        ('VmSize','resource-status-before.txt',status.replace(b'1000',b'1001')),
        ('units','resource-status-before.txt',status.replace(b'kB',b'MB')),
        ('limit','resource-limits-restricted.txt',restricted.replace(b'1089536',b'1089537')),
        ('hard-limit','resource-limits-restricted.txt',restricted.replace(b'unlimited',b'99999999')),
        ('restore-bytes','resource-limits-after.txt',before+b'changed\n'),
        ('duplicate-limit-row','resource-limits-before.txt',before+before)):
        changed=dict(saved);changed[key]=value
        reject('recorded-OS:'+name,lambda r=changed:reader.verify_resource_limits(Files(r),Path('/recorded'),'resource',dict(native_limit_bytes=1089536),12345))
    reject('recorded-OS:reported-budget',lambda:reader.verify_resource_limits(Files(saved),Path('/recorded'),'resource',dict(native_limit_bytes=1089537),12345))

    read_files={}
    def bind(path,expected=None):
        path=Path(path).resolve(strict=True);raw=path.read_bytes();digest=common.sha(raw)
        assert expected is None or digest==expected
        row=dict(bytes=len(raw),sha256=digest)
        assert str(path) not in read_files or read_files[str(path)]==row
        read_files[str(path)]=row
        return raw
    observed=reference.read(bind,args.reference_directory,controls,contract)
    assert len(observed['lifecycle-reference.json'])==86 and len(observed['resource-references.json'])==2
    for key in contract['local_inputs']:assert common.sha((HERE/key).read_bytes())==contract['local_inputs'][key]
    assert 'torch' not in sys.modules
    args.output.mkdir(parents=True,exist_ok=False)
    common.dump(args.output/'read-files.json',read_files)
    result=dict(status='PASS_NATIVE_OBSERVER_SOURCE_AND_FROZEN_REFERENCE_ONLY',source_contract_sha256=args.expected_contract_sha256,
        complete_core_inverse=core_inverse,complete_native_framework_inverse=native_inverse,
        refusals=refusals,refusal_count=len(refusals),lifecycle_cases=86,resource_reference_cases=4,
        actual_complete_frozen_reference_readback=True,original_OS_budget_predicate_byte_identical=True,
        synthetic_pressure_source_controls_only=True,real_OOM_executed=False,native_execution_performed=False,Torch_executed=False,
        read_files_sha256=common.sha((args.output/'read-files.json').read_bytes()))
    common.dump(args.output/'report.json',result)
    print(json.dumps({k:result[k] for k in ('status','refusal_count','lifecycle_cases','resource_reference_cases')},sort_keys=True),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--expected-contract-sha256',required=True)
    parser.add_argument('--reference-directory',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    main(parser.parse_args())
