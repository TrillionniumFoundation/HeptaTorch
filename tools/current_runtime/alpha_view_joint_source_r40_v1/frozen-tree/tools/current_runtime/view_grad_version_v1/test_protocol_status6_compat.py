#!/usr/bin/env python3
"""Check logical-view protocol validation, ownership, rollback and recovery."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys


def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--binary',type=Path,required=True)
    parser.add_argument('--bindings',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False)
    sys.path.insert(0,str(args.bindings.resolve()))
    import heptatorch as h
    from heptatorch._native import Payload
    rows=[]
    report={'schema':'heptatorch.view-family-protocol.v1','status':'RUNNING','observations':rows,
            'binary_sha256':hashlib.sha256(args.binary.read_bytes()).hexdigest(),
            'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    def snapshot(tensors):
        return [(repr(t.metadata()),t.to_bytes().hex()) for t in tensors]
    try:
        with h.TensorSession(args.binary,trace_directory=args.output/'session') as s:
            x=s.tensor([[1.,2.,3.,4.],[5.,6.,7.,8.]],requires_grad=True)
            x.grad=s.from_bytes(struct.pack('<f',1.)*8,(2,4))
            e=s.tensor([[1.,2.,3.]],requires_grad=True)
            f64=s.tensor([[1.,2.,3.]],dtype=h.float64)
            scalar=s.tensor(1.,requires_grad=True)
            stale=s.tensor([0.]);stale_handle=stale._handle;stale.release()
            selection=[60136,1,2,x._handle,1,1,2,0]
            expansion=[60137,1,1,e._handle,Payload(struct.pack('<2q',4,3)),2,0,0]
            negatives=[]
            for opcode,command in [('selection',selection),('expand',expansion)]:
                for schema in (0,2):
                    v=command.copy();v[1]=schema;negatives.append((opcode+'-schema-'+str(schema),v,7))
                for action in (0,3):
                    v=command.copy();v[2]=action;negatives.append((opcode+'-action-'+str(action),v,7))
                for name,handle,status in [('invalid',0,1),('stale',stale_handle,1),('dtype',f64._handle,7)]:
                    v=command.copy();v[3]=handle;negatives.append((opcode+'-'+name,v,status))
                v=command.copy();v[7]=1;negatives.append((opcode+'-reserved7',v,7))
            negatives += [
                ('select-unused-length',[60136,1,1,x._handle,1,0,1],7),
                ('select-index',[60136,1,1,x._handle,1,4],2),
                ('select-dimension',[60136,1,1,x._handle,2,0],2),
                ('select-scalar',[60136,1,1,scalar._handle,0,0],2),
                ('narrow-start',[60136,1,2,x._handle,1,5,0],2),
                ('narrow-length',[60136,1,2,x._handle,1,1,4],7),
                ('narrow-negative-length',[60136,1,2,x._handle,1,0,-1],7),
                ('expand-reserved6',[60137,1,1,e._handle,Payload(struct.pack('<2q',4,3)),2,1],7),
                ('expand-rank',[60137,1,1,e._handle,Payload(struct.pack('<5q',1,1,1,1,3)),5],7),
                ('expand-rank-too-small',[60137,1,1,e._handle,Payload(struct.pack('<q',3)),1],7),
                ('expand-extent',[60137,1,1,e._handle,Payload(struct.pack('<2q',4,4)),2],7),
                ('expand-negative-new-axis',[60137,1,1,e._handle,Payload(struct.pack('<3q',-1,1,3)),3],7),
                ('expand-negative-extent',[60137,1,1,e._handle,Payload(struct.pack('<2q',-2,3)),2],7),
                ('expand-truncated-payload',[60137,1,1,e._handle,Payload(struct.pack('<q',4)),2],100),
            ]
            for name,command,status in negatives:
                before=snapshot((x,e))
                try:s.native.request([command])
                except h.NativeError as error:assert error.status==status,(name,error.status,status)
                else:raise AssertionError('invalid command accepted: '+name)
                assert snapshot((x,e))==before,name+' changed state'
                assert s.audit()
                rows.append({'case':name,'status':'PASS','native_error':status,'state_unchanged':True,'recovered':True})
            rate=struct.unpack('<I',struct.pack('<f',.25))[0]
            for name,commands in [('mutate-then-invalid',[(9,x._handle,rate),(60136,1,2,0,1,0,1)]),
                                  ('allocate-then-invalid',[selection,(60137,1,1,0,Payload(struct.pack('<2q',4,3)),2)])]:
                before=snapshot((x,e))
                try:s.native.request(commands)
                except h.NativeError as error:assert error.status==1,(name,error.status)
                else:raise AssertionError('invalid atomic frame accepted')
                assert snapshot((x,e))==before
                assert s.audit();rows.append({'case':name,'status':'PASS','state_unchanged':True,'recovered':True})
            for operation in ('select','narrow','expand'):
                leaf=s.tensor([[1.,2.,3.]] if operation=='expand' else [[1.,2.,3.,4.],[5.,6.,7.,8.]],requires_grad=True)
                parent=leaf*2.
                if operation=='select':view=parent.select(1,1);expected=[0.,2.,0.,0.]*2
                elif operation=='narrow':view=parent.narrow(1,1,2);expected=[0.,2.,2.,0.]*2
                else:view=parent.expand(4,3);expected=[8.]*3
                before=view.to_bytes();parent.release();assert view.to_bytes()==before
                loss=view.sum();loss.backward()
                assert leaf.grad.to_bytes()==struct.pack('<'+str(len(expected))+'f',*expected)
                view.release();loss.release();assert s.audit()
                rows.append({'case':operation+'-released-computed-parent','status':'PASS','owned_lifetime':True})
            # Saved-value checks must observe mutations through the shared native version counter.
            leaf=s.tensor([[1.,2.,3.,4.],[5.,6.,7.,8.]],requires_grad=True)
            parent=leaf*2.;view=parent.narrow(1,1,2);loss=(view*view).sum()
            alias=parent.detach();alias.fill_(3.)
            try:loss.backward()
            except RuntimeError as error:assert type(error) is RuntimeError and str(error)=="HIA request rejected with status 6: stale Saved version or invalid lifetime operation",repr(error)
            else:raise AssertionError('modified saved view was accepted')
            assert s.audit();rows.append({'case':'saved-view-version-check','status':'PASS','native_error':6})
        terminal=json.loads((args.output/'session/transport.json').read_text())
        assert terminal['exit_code']==0 and terminal['clean_eof']
        report.update(status='PASS',passed=len(rows),frames=terminal['completed_frames'],clean_eof=True)
    except Exception as error:
        report.update(status='FAIL',error=repr(error),passed=len(rows));raise
    finally:
        (args.output/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({key:report[key] for key in ('status','passed','frames','binary_sha256')},sort_keys=True))


if __name__=='__main__':main()
