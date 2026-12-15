#!/usr/bin/env python3
"""Real native IEEE backward; optional fixed-Torch differential never falls back."""
import argparse, hashlib, importlib.util, json, os, signal, struct, subprocess, sys, traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import scenarios as S
from scenarios import packed, geometry, add
WIRE=HERE.parents[1]/'tests/typed_view_vjp_common_v1/original/wire/protocol.py'
WIRE_SHA='7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9'
assert hashlib.sha256(WIRE.read_bytes()).hexdigest()==WIRE_SHA
spec=importlib.util.spec_from_file_location('ieee_regression_wire',WIRE)
wire=importlib.util.module_from_spec(spec);spec.loader.exec_module(wire)
def identity(path):
    raw=Path(path).read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(path,value):
    Path(path).write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')

def create(session,dtype,desc):
    data=packed(desc['words']);shape=S.wire_geometry(dtype,desc)
    row,=session.run([(147,1,1,wire.Payload(shape),len(shape),wire.Payload(data),len(data),0)])
    assert row['value'] and not row['payload']
    return row['value']

def test(binary,opcode,dtype,left,right,rank=5,strided=False,directory=None,legacy_index=None):
    session=wire.Session(binary,directory=directory);result=dict(opcode=opcode,dtype=dtype,count=len(left),rank=rank,strided_seed=strided)
    try:
        fixture=S.fixture(dict(opcode=opcode,dtype=dtype,left=left,right=right,rank=rank,strided=strided,legacy_index=legacy_index))
        base=create(session,dtype,fixture['base'])
        seed_a=create(session,dtype,fixture['seeds'][0]);seed_b=create(session,dtype,fixture['seeds'][1])
        row,=session.run([(202,1,1,base,0,0,0,0)]);assert row['value']==base
        vop,vaction=(211,1)if opcode==220 else(221,7)
        views=[];view=base
        for g in fixture['views']:
            geo=S.wire_geometry(dtype,g,len(fixture['base']['words']))
            row,=session.run([(vop,1,vaction,view,wire.Payload(geo),len(geo),0,0)])
            view=row['value'];views.append(view)
        ca,cb=S.scatter(fixture,0),S.scatter(fixture,1)
        expected=ca.copy();session.run([(opcode,1,1,view,seed_a,1,0,0)])
        row,=session.run([(opcode,1,2,base,0,0,0,0)]);grad=row['value'];result['gradients']=[]
        def read_gradient(version):
            query,data=session.run([(opcode,1,4,grad,0,0,0,0),(opcode,1,5,grad,0,0,0,0)])
            meta=struct.unpack('<'+'Q'*(len(query['payload'])//8),query['payload'])
            assert meta[8]==version,(result,'Version',version,meta[8])
            actual=data['payload']
            assert actual==packed(expected),(opcode,dtype,rank,legacy_index,version,next((i,hex(a),hex(b))for i,(a,b)in enumerate(zip(struct.unpack('<'+'H'*len(expected),actual),expected))if a!=b))
            result['gradients'].append(dict(version=version,raw_hex=actual.hex(),classes=S.classification(struct.unpack('<'+'H'*len(expected),actual),dtype)))
        read_gradient(1)
        for version,seed,words in[(2,seed_b,cb),(3,seed_a,ca)]:
            session.run([(opcode,1,1,view,seed,1,0,0)])
            expected=[add(a,b,dtype,i,len(expected))for i,(a,b)in enumerate(zip(expected,words))];read_gradient(version)
        rop,raction=(211,4)if opcode==220 else(221,10)
        for intermediate in views[:-1]:session.run([(rop,1,raction,intermediate,0,0,0,0)])
        session.run([(rop,1,raction,base,0,0,0,0)])
        session.run([(opcode,1,1,view,seed_b,1,0,0)])
        expected=[add(a,b,dtype,i,len(expected))for i,(a,b)in enumerate(zip(expected,cb))];read_gradient(4)
        session.run([(rop,1,raction,view,0,0,0,0)]);read_gradient(4)
        session.run([(147,1,5,seed_a,0,0,0,0),(147,1,5,seed_b,0,0,0,0),(opcode,1,6,grad,0,0,0,0)])
        session.finish();result['frames']=session.frames;return result
    except BaseException:
        try:session.finish()
        except BaseException:
            if session.poll() is None:
                os.kill(session.pid,signal.SIGTERM);os.waitpid(session.pid,0)
        raise

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--torch-python',type=Path)
    p.add_argument('--require-torch',action='store_true')
    args=p.parse_args()
    assert __debug__, 'assertions must be enabled'
    if args.require_torch and args.torch_python is None:
        p.error('--require-torch requires --torch-python')
    output=args.output.absolute();output.mkdir(parents=True,exist_ok=False)
    binary=args.binary.resolve(strict=True)
    specs=S.rows()
    report=dict(schema='heptatorch.typed-backward-ieee.regression.v1',status='RUNNING',
                binary=identity(binary),cases=[],actual_torch_executed=False,
                torch_differential_passed=False,complete_pytorch_contract=False)
    try:
        report['producers']={name:identity(HERE/name)for name in ('run.py','reference.py','scenarios.py')}
        report['wire']=identity(WIRE)
        reference=None
        if args.torch_python is not None:
            python=args.torch_python.expanduser().absolute()
            assert python.is_file(), 'actual Torch interpreter must exist'
            env=dict(os.environ,ATEN_CPU_CAPABILITY='avx2',OMP_NUM_THREADS='1',
                     MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
            command=[str(python),'-I','-B',str(HERE/'reference.py'),'--output',str(output/'reference.json')]
            result=subprocess.run(command,capture_output=True,env=env,timeout=600)
            (output/'reference.stdout').write_bytes(result.stdout)
            (output/'reference.stderr').write_bytes(result.stderr)
            report['reference_process']=dict(argv=command,exit_code=result.returncode)
            assert result.returncode==0, 'fixed Torch reference failed; no fallback is permitted'
            reference=json.loads((output/'reference.json').read_bytes())
            assert reference['actual_torch_executed'] and reference['torch_version']=='2.15.0+cpu'
            assert reference['status']=='PASS_ACTUAL_TORCH_IEEE_REFERENCE'
            assert [r['name']for r in reference['observations']]==[s['name']for s in specs]
            report.update(actual_torch_executed=True,torch_version=reference['torch_version'],
                          reference=identity(output/'reference.json'))
        for index,case in enumerate(specs):
            kwargs={key:value for key,value in case.items()if key!='name'}
            row=test(binary,**kwargs,directory=output/case['name'])
            row['name']=case['name']
            if reference is not None:
                assert row['gradients']==reference['observations'][index]['gradients'], (case['name'],'actual Torch/native raw16, classes and Versions differ')
                row['actual_torch_differential_passed']=True
            report['cases'].append(row)
            print(json.dumps(dict(name=case['name'],status='PASS_NATIVE_IEEE_CASE',frames=row['frames'])),flush=True)
        assert identity(binary)==report['binary'], 'native executable changed'
        assert {name:identity(HERE/name)for name in report['producers']}==report['producers'], 'test producers changed'
        report.update(status='PASS_TORCH_AND_NATIVE_IEEE_REGRESSION'if reference is not None else'PASS_NATIVE_IEEE_MATH_REGRESSION',
                      case_count=len(specs),backward_calls=4*len(specs),
                      torch_differential_passed=reference is not None,
                      all65536_patterns_each_opcode_dtype=True,legacy_refusal_migrations=S.MIGRATIONS)
    except BaseException as error:
        report.update(status='FAIL_IEEE_REGRESSION',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
        raise
    finally:
        dump(output/'report.json',report)
    print(json.dumps({key:report[key]for key in ('status','case_count','actual_torch_executed','torch_differential_passed','backward_calls')},sort_keys=True))

if __name__=='__main__':
    main()

