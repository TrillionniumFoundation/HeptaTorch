#!/usr/bin/env python3
"""Check partition-group admission, construction rollback, preflight and lifetime."""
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
    rows=[]
    report={'schema':'heptatorch.partition-aggregate-protocol.v1','status':'RUNNING','observations':rows,
            'binary_sha256':hashlib.sha256(args.binary.read_bytes()).hexdigest(),
            'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}

    def snapshot(values):
        return [(repr(value.metadata()),value.to_bytes().hex()) for value in values]

    try:
        with h.TensorSession(args.binary,trace_directory=args.output/'session') as s:
            x=s.tensor([[1.,2.,3.,4.,5.,6.],[7.,8.,9.,10.,11.,12.]],requires_grad=True)
            x.grad=s.tensor([[.25]*6]*2)
            original_gradient=x.grad
            f64=s.tensor([1.,2.],dtype=h.float64,requires_grad=True)
            untracked=s.tensor([1.,2.]);scalar=s.tensor(1.,requires_grad=True)
            stale=s.tensor([0.]);stale_handle=stale._handle;stale.release()
            group_command=[60136,1,3,x._handle,1,0,0,0]
            negatives=[]
            for schema in (0,2):
                command=group_command.copy();command[1]=schema;negatives.append(('schema-'+str(schema),command,7))
            for action in (0,4):
                command=group_command.copy();command[2]=action;negatives.append(('action-'+str(action),command,7))
            for field in (5,6,7):
                command=group_command.copy();command[field]=1;negatives.append(('reserved-'+str(field),command,7))
            for label,handle,code in (('invalid',0,1),('stale',stale_handle,1),('dtype',f64._handle,7),
                                      ('untracked',untracked._handle,5),('scalar',scalar._handle,2)):
                command=group_command.copy();command[3]=handle;negatives.append((label,command,code))
            for dim in (2,-3):
                command=group_command.copy();command[4]=dim;negatives.append(('dimension-'+str(dim),command,2))

            def rejected(name,commands,status,values):
                before=snapshot(values)
                try:s.native.request(commands)
                except h.NativeError as error:assert error.status==status,(name,error.status,status)
                else:raise AssertionError('invalid frame accepted: '+name)
                assert snapshot(values)==before,name+' changed state'
                assert s.audit()
                rows.append({'case':name,'status':'PASS','native_error':status,'state_unchanged':True,'audit':True})

            for name,command,status in negatives:
                rejected(name,[command],status,(x,original_gradient))
            group=s._wrap(s.native.command(*group_command))
            parent_meta=x.metadata();meta=group.metadata()
            assert (meta.storage_id,meta.version_id)==(parent_meta.storage_id,parent_meta.version_id)
            assert meta.shape==parent_meta.shape and meta.strides==parent_meta.strides
            rows.append({'case':'whole-input-storage-version-alias','status':'PASS'})
            for name,command in (
                ('wrong-axis',[60136,1,2,group._handle,0,0,1]),
                ('select-group',[60136,1,1,group._handle,1,0]),
                ('initial-gap',[60136,1,2,group._handle,1,1,1]),
                ('negative-initial-gap',[60136,1,2,group._handle,1,-5,1])):
                rejected(name,[command],5,(x,original_gradient,group))
            head=group.narrow(1,0,2)
            for name,start in (('duplicate',0),('gap',3)):
                rejected(name,[[60136,1,2,group._handle,1,start,1]],5,(x,original_gradient,group,head))
            incomplete=head.sum();before=snapshot((x,original_gradient))
            try:incomplete.backward()
            except h.NativeError as error:assert error.status==5,error.status
            else:raise AssertionError('incomplete partition accepted by backward')
            assert snapshot((x,original_gradient))==before and s.audit()
            rows.append({'case':'incomplete-backward-preflight','status':'PASS','native_error':5,'state_unchanged':True})
            rate=struct.unpack('<I',struct.pack('<f',.125))[0]
            rejected('update-then-dirty-group',[(9,x._handle,rate),(60136,1,2,group._handle,1,3,1)],
                     6,(x,original_gradient,group,head))
            rejected('child-then-invalid-handle',[(60136,1,2,group._handle,1,2,2),(60136,1,3,0,0)],
                     1,(x,original_gradient,group,head))
            tail=group.narrow(1,-4,4)
            rows.append({'case':'cursor-rollback-and-negative-start-normalization','status':'PASS'})
            group.release();original_gradient.release();x.grad=None
            loss=head.sum()+tail.sum()
            for step in range(2):
                loss.backward(retain_graph=True)
                gradient=x.grad
                assert gradient.to_bytes()==struct.pack('<12f',*([float(step+1)]*12))
                assert gradient.metadata().version==step
            assert s.audit()
            rows.append({'case':'released-group-multi-output-backward','status':'PASS','versions':[0,1]})

            for side in ('left','right'):
                leaf=s.tensor([1.,2.,3.,4.],requires_grad=True)
                group=s._wrap(s.native.command(60136,1,3,leaf._handle,0))
                first,last=group.narrow(0,0,2),group.narrow(0,2,2)
                rogue=group*2 if side=='left' else s.tensor([2.,3.,4.,5.])+group
                bad_loss=rogue.sum();before=snapshot((leaf,group,first,last))
                try:bad_loss.backward()
                except h.NativeError as error:assert error.status==5,(side,error.status)
                else:raise AssertionError('non-narrow group child accepted')
                assert leaf.grad is None and snapshot((leaf,group,first,last))==before and s.audit()
                bad_loss.release();rogue.release()
                first.sum().backward()
                assert leaf.grad.to_bytes()==struct.pack('<4f',1.,1.,0.,0.)
                assert leaf.grad.metadata().version==0 and s.audit()
                rows.append({'case':'forbidden-'+side+'-child-and-recovery','status':'PASS','native_error':5})

            leaf=s.tensor([1.,2.,3.,4.,5.,6.],requires_grad=True)
            parent=leaf*2;parts=parent.chunk(2)
            raw=parts[1].to_bytes();parent.release();parts[0].release()
            assert parts[1].to_bytes()==raw
            parts[1].backward(s.tensor([1.,1.,1.]))
            assert leaf.grad.to_bytes()==struct.pack('<6f',0.,0.,0.,2.,2.,2.)
            assert leaf.grad.metadata().version==0 and s.audit()
            rows.append({'case':'released-computed-parent-and-unused-output','status':'PASS','owned_lifetime':True})

            leaf=s.tensor([1.,2.,3.,4.],requires_grad=True)
            parts=leaf.split(2);loss=(parts[0]*parts[0]).sum()
            alias=leaf.detach();alias.fill_(3.)
            try:loss.backward()
            except RuntimeError as error:
                # Tensor.backward now exposes the public RuntimeError class.
                # Verify the same actual native status from the complete trace.
                if isinstance(error,h.NativeError):
                    assert error.status==6,error.status
                else:
                    assert type(error) is RuntimeError
                    assert str(error)==str(h.NativeError(6))
                    events=[json.loads(line) for line in (args.output/'session/frames.jsonl').read_text().splitlines()[-2:]]
                    assert [event['status'] for event in events]==[6,0]
                    assert events[0]['frame']+1==events[1]['frame']==s.native._completed
                    # The public backward boundary queries its warning event
                    # after the refused native backward; verify both requests.
                    request=(args.output/'session/requests.frames.bin').read_bytes()
                    bodies=(h.encode_packet([(57,loss._handle)]),h.encode_packet([(60133,)]))
                    expected=b''.join(b'HTOWNR01'+struct.pack('<Q',len(body))+body for body in bodies)
                    assert request.endswith(expected)
                    for event,body in zip(events,bodies):
                        frame=b'HTOWNR01'+struct.pack('<Q',len(body))+body
                        assert event['request']=={'bytes':len(frame),'sha256':hashlib.sha256(frame).hexdigest()}
            else:raise AssertionError('modified saved partition was accepted')
            assert leaf.grad is None and s.audit()
            rows.append({'case':'saved-partition-version-check','status':'PASS','native_error':6})
        terminal=json.loads((args.output/'session/transport.json').read_text())
        assert terminal['exit_code']==0 and terminal['clean_eof']
        report.update(status='PASS',passed=len(rows),frames=terminal['completed_frames'],clean_eof=True)
    except Exception as error:
        report.update(status='FAIL',error=repr(error),passed=len(rows));raise
    finally:
        (args.output/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({key:report[key] for key in ('status','passed','frames','binary_sha256')},sort_keys=True))


if __name__=='__main__':
    main()
