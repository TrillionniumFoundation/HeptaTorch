"""Exercise public Python rank-N transport against an actual HIA process."""
from pathlib import Path
import argparse,hashlib,json,math,struct,sys,traceback
ROOT=Path(__file__).resolve().parent

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--binary',required=True,type=Path)
    parser.add_argument('--sha256',required=True)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--bindings',type=Path,default=ROOT.parents[1]/'bindings/python')
    args=parser.parse_args();assert hashlib.sha256(args.binary.read_bytes()).hexdigest()==args.sha256
    sys.path.insert(0,str(args.bindings.resolve()))
    import heptatorch as ht
    assert Path(ht.__file__).resolve()==args.bindings.resolve()/'heptatorch/__init__.py'
    args.output.mkdir(parents=True,exist_ok=False);rows=[]
    def case(name,body):
        row=dict(name=name)
        try:
            with ht.TensorSession(args.binary,expected_sha256=args.sha256,trace_directory=args.output/name)as session:
                row['result']=body(session)
                assert session.audit()
            terminal_raw=(args.output/name/'transport.json').read_bytes()
            terminal=json.loads(terminal_raw)
            expected=dict(bytes=args.binary.stat().st_size,sha256=args.sha256)
            assert terminal['clean_eof'] and terminal['process_stopped'] and terminal['exit_code']==0 and not terminal['cleanup_errors']
            assert terminal['binary_before']==terminal['binary_after']==expected
            row['transport']=dict(bytes=len(terminal_raw),sha256=hashlib.sha256(terminal_raw).hexdigest())
            row['frames']=terminal['completed_frames']
            row['status']='PASS'
        except BaseException:row.update(status='FAIL',error=traceback.format_exc())
        rows.append(row);print(json.dumps(row,sort_keys=True),flush=True)
    def literal_case(dtype,rank,empty=False):
        def run(session):
            shape=(1,)*(rank-2)+(0,3)if empty else(1,)*(rank-2)+(2,3)
            values=[]if empty else([True,False,True,False,True,True]if dtype is ht.bool else[1,2,3,4,5,6])
            raw=struct.pack('<'+str(len(values))+dtype.format,*values)
            x=session.from_bytes(raw,shape,dtype=dtype);m=x.metadata()
            assert m.shape==shape and m.numel==len(values)and m.dtype is dtype and m.is_leaf and not m.requires_grad
            assert x.to_bytes()==raw and x.ndim==rank and x.storage_offset()==0
            x.release();return dict(rank=rank,dtype=dtype.name,numel=len(values),raw_sha256=hashlib.sha256(raw).hexdigest())
        return run
    for dtype in(ht.float32,ht.float64,ht.int64,ht.bool):
        for rank in(5,6,64):case('literal-'+dtype.name+'-'+str(rank),literal_case(dtype,rank))
        case('empty-'+dtype.name,literal_case(dtype,5,True))
    def tracked(dtype,operation):
        def run(session):
            shape=(1,1,1,2,3);raw=struct.pack('<6'+dtype.format,1,2,3,4,5,6)
            x=session.from_bytes(raw,shape,dtype=dtype,requires_grad=True)
            assert x.requires_grad and x.is_leaf
            y=getattr(x,operation)(-1);seed=session.ones(shape,dtype=dtype)
            expected=[1,3,6,4,9,15]if operation=='cumsum'else[1,2,6,4,20,120]
            assert y.to_bytes()==struct.pack('<6'+dtype.format,*expected)
            assert y.requires_grad and not y.is_leaf
            y.backward(seed);g=x.grad
            gradient=[3,2,1,3,2,1]if operation=='cumsum'else[9,4,2,36,28,20]
            assert g.to_bytes()==struct.pack('<6'+dtype.format,*gradient)
            for item in(g,y,seed,x):item.release()
            return dict(operation=operation,dtype=dtype.name,gradient=gradient)
        return run
    for dtype in(ht.float32,ht.float64):
        for operation in('cumsum','cumprod'):case('tracked-'+dtype.name+'-'+operation,tracked(dtype,operation))
    def aliases(session):
        base=session.tensor(list(range(12)),dtype=ht.float64)
        x=base.as_strided((1,1,1,2,3),(0,0,0,6,2),1)
        assert x.to_bytes()==struct.pack('<6d',1,3,5,7,9,11)
        y=x.transpose(-1,-2)
        assert y.shape==(1,1,1,3,2)and y.to_bytes()==struct.pack('<6d',1,7,3,9,5,11)
        base.release();assert x.to_bytes()==struct.pack('<6d',1,3,5,7,9,11)
        x.release();assert y.to_bytes()==struct.pack('<6d',1,7,3,9,5,11);y.release()
        return dict(strided_offset_and_transpose=True,aliases_outlive_base=True)
    case('strided-offset-transpose-lifetime',aliases)
    def nested(session):
        x=session.tensor([[[[[1,2,3]]]]],dtype=ht.float32,requires_grad=True)
        assert x.shape==(1,1,1,1,3)and x.tolist()==[[[[[1.0,2.0,3.0]]]]]
        x.release();return dict(nested_rank5=True)
    case('nested-rank5',nested)
    def wide(session):
        seed=session.tensor([1.25],dtype=ht.float64)
        x=seed.as_strided((4,2,2,128,256),(0,0,0,0,0),0)
        expected=struct.pack('<d',1.25)*524288
        assert x.to_bytes()==expected
        seed.release();assert x.to_bytes()==expected;x.release()
        return dict(bytes=len(expected),multiple_native_frames=True,zero_stride=True)
    case('large-f64-zero-stride',wide)
    def last_axis(session):
        base=session.full((2,262144),1.25,dtype=ht.float32)
        x=base.as_strided((2,1,1,1,262144),(262144,262144,262144,262144,1))
        expected=struct.pack('<f',1.25)*524288
        assert x.to_bytes()==expected;x.release();base.release()
        return dict(bytes=len(expected),last_axis_exceeds_one_response=True)
    case('large-f32-last-axis',last_axis)
    def exact_words(session):
        entries=[(ht.float64,'Q',[0x8000000000000000,1,0x3ff4000000000000,0x7ff8123456789abc]),
                 (ht.float32,'I',[0x80000000,1,0x3fa00000,0x7fc12345]),
                 (ht.int64,'q',[-(1<<63),(1<<53)+1,(1<<63)-1,0])]
        for dtype,fmt,words in entries:
            raw=struct.pack('<4'+fmt,*words);x=session.from_bytes(raw,(1,1,1,2,2),dtype=dtype)
            assert x.to_bytes()==raw;x.release()
        return dict(raw_words=12,includes_signed_zero_subnormal_NaN_and_full_int64=True)
    case('rank5-exact-words',exact_words)
    def caller_bounds(session):
        before=session.native._attempted
        controls=[lambda:session.from_bytes(b'',(1,)*65),lambda:session.zeros((1,1,1,1,262145)),
                  lambda:session.from_bytes(b'',(0,262144,262144,262144,262144)),
                  lambda:session.from_bytes(b'\0',(1,1,1,1,1),dtype=ht.float64),
                  lambda:session.ones((1,1,1,1,1),dtype=ht.int64,requires_grad=True)]
        for action in controls:
            try:action()
            except(ValueError,TypeError):pass
            else:raise AssertionError('invalid rank-N caller input accepted')
        assert session.native._attempted==before
        return dict(refused_before_wire=len(controls))
    case('rankn-caller-bounds',caller_bounds)
    report=dict(schema='heptatorch.python.rankn.actual.v1',status='PASS'if all(r['status']=='PASS'for r in rows)else'FAIL',native_sha256=args.sha256,cases=rows,total=len(rows),passed=sum(r['status']=='PASS'for r in rows),host_tensor_numeric_fallback=False,full_pytorch_rewrite_complete=False)
    (args.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps(dict(status=report['status'],passed=report['passed'],total=report['total']),sort_keys=True))
    return 0 if report['status']=='PASS'else 1
if __name__=='__main__':raise SystemExit(main())
