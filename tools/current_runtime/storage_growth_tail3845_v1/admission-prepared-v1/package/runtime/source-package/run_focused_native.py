#!/usr/bin/env python3
"""Execute independent before/after allocation components on full byte fixtures.

This is an allocation-component result, not a whole-runtime resource certificate.
"""
import argparse, copy, importlib.util, json, struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
def module(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
F=module(HERE/'focused_check.py','growth_focused')
def raw(b):
    result=bytearray(b.size)
    for i,v in b.data.items():result[i]=v
    return bytes(result)
def main():
    p=argparse.ArgumentParser();p.add_argument('--parent',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True);p.add_argument('--transport',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    original=a.parent.read_bytes();candidate=a.candidate.read_bytes();new,old,current=F.D.derive(original);assert new==candidate
    old={n:b.decode() for n,b in old.items()};current={n:b.decode() for n,b in current.items()}
    assert F.D.pin(a.transport.read_bytes())==json.loads((HERE/'focused-inputs.json').read_text())['transport']
    W=module(a.transport,'growth_original_owner_transport');a.output.mkdir(exist_ok=False)
    cases=[]
    for pool in (16,64,256,131072,262144):
        layouts=[[],[(0,pool)]]
        if pool>=64:layouts+=[[(16,pool-16)],[(0,16),(32,pool-32)],[(0,16),(32,16)]]
        for i,extents in enumerate(layouts):
            for request in sorted({0,1,15,16,17,pool//2,pool-1,pool,pool+1,(1<<30)+1}):
                cases.append(('pool%d-shape%d-request%d'%(pool,i,request),F.state(pool,extents),0,request))
    # Exact observed first-page descriptor-growth scenario.
    cases.append(('actual-first-descriptor-growth',F.state(131072,[(1088,129984)],64),2,172032))
    rows=[];all_process=[]
    for side,bodies in [('before',old),('after',current)]:
        session=W.OwnerSession(a.build/side/'native',directory=a.output/side)
        for label,fixture,kind,request in cases:
            fixture=copy.deepcopy(fixture)
            source=raw(fixture);vm=F.VM(bodies);answer=vm.run('storage_capacity',[fixture,kind,request])
            expected=struct.pack('<4Q',answer,fixture.word(0),fixture.word(48),fixture.word(56))+raw(fixture)
            packet=struct.pack('<4Q',3544434406609145683,kind,request,len(source))+source
            response=session.exchange(packet)
            assert response==expected,(side,label,F.D.pin(response),F.D.pin(expected))
            row=dict(side=side,name=label,input=F.D.pin(packet),expected=F.D.pin(expected),response=F.D.pin(response),
                complete_state_bytes=len(source),four_result_words=list(struct.unpack_from('<4Q',response)),whole_bytes_equal=True)
            if side=='after':
                ref=F.oracle(fixture.word(139264+24),[(fixture.word(139264+128+512*(64 if label=='actual-first-descriptor-growth'else 4)+16*i),fixture.word(139264+128+512*(64 if label=='actual-first-descriptor-growth'else 4)+16*i+8))for i in range(fixture.word(139264+32))],request)
                # The actual descriptor fixture asks for a Storage slot, so its
                # unchanged slot hint is 64; the independent capacity word is the same.
                assert row['four_result_words'][:2]==list(ref[:2]) and row['four_result_words'][3]==ref[3],(side,label,row['four_result_words'],ref)
            rows.append(row)
        session.finish();all_process.append(dict(side=side,frames=session.frames,exit_code=session.exit_code,binary=F.D.pin((a.build/side/'native').read_bytes())))
    report=dict(status='PASS_NATIVE_ALLOCATION_COMPONENT_COMPLETE_BYTES',cases=len(cases),frames=len(rows),processes=all_process,rows=rows,
      source=F.D.pin(candidate),parent=F.D.PARENT,whole_state_reply_bytes_checked=True,
      independent_integer_capacity_expectations_checked=True,whole_runtime_executed=False,original24MiB_resource_control_qualified=False,Torch_executed=False)
    F.D.save(a.output/'report.json',F.D.encode(report));print(json.dumps({k:v for k,v in report.items() if k!='rows'},sort_keys=True))
if __name__=='__main__':main()
