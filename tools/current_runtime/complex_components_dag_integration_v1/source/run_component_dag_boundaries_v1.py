"""Finite rejection/lifetime checks, with exact replay of every public wire frame."""
import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path
import stat
import struct
import sys
import traceback

FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')

def pin(raw):
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def identity(path):
    path=Path(path);s=path.lstat();assert stat.S_ISREG(s.st_mode) and not path.is_symlink()
    raw=path.read_bytes();assert all(getattr(s,k)==getattr(path.lstat(),k) for k in FIELDS)
    return {**pin(raw),'physical':{k:getattr(s,k) for k in FIELDS}}

def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    raw=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    with path.open('xb')as f:assert f.write(raw)==len(raw);f.flush();os.fsync(f.fileno())

def snapshot(tensor):
    m=tensor.metadata()
    return {'dtype':m.dtype.name,'shape':list(m.shape),'strides':list(m.strides),
            'numel':m.numel,'storage_offset_bytes':m.storage_offset_bytes,'storage_bytes':m.storage_bytes,
            'version':m.version,'requires_grad':m.requires_grad,'is_leaf':m.is_leaf,
            'raw_hex':tensor.to_bytes().hex(),'storage_id':m.storage_id,'version_id':m.version_id,
            'incarnation':m.incarnation,'handle':tensor._handle}

def failure(error,ht):
    row={'type':type(error).__name__,'message':str(error)}
    if isinstance(error,ht.NativeError):row['native_status']=error.status
    return row

def one(spec,fixture,ht,image,image_pin,trace):
    row={'id':spec['id'],'spec':spec,'events':[],'audits':[],'cleanup_errors':[]}
    owned=[];active={}
    with ht.TensorSession(image,expected_sha256=image_pin['sha256'],trace_directory=trace)as session:
        def hold(name,t):
            active[name]=t;owned.append(t);return t
        def audit(label):
            ok=session.audit();row['audits'].append({'phase':label,'result':ok});assert ok
        def state():
            out={}
            for name,t in active.items():
                out[name]=snapshot(t)
                if t.dtype in (ht.float32,ht.float64):
                    assert t.grad is None,(name,'unexpected gradient before explicit backward')
                    out[name]['grad_is_none']=True
            return out
        try:
            root=hold('root',session.from_bytes(bytes.fromhex(fixture['complex_raw_le_hex']),fixture['shape'],dtype=ht.complex128))
            component=hold('component',getattr(root,spec['component']))
            x=hold('x',session.tensor(fixture['leaf_values'],dtype=ht.float64,requires_grad=True))
            y=hold('y',x*x);z=hold('z',y+x);z.retain_grad()
            seed=hold('seed',session.tensor(fixture['seed_values'],dtype=ht.float64))
            first_root=snapshot(root);first_component=snapshot(component)
            assert first_root['storage_id']==first_component['storage_id']
            assert first_root['version_id']==first_component['version_id']
            assert first_component['strides']==[2] and not first_component['requires_grad']
            assert first_component['dtype']=='float64'
            row['initial_root']=first_root;row['initial_component']=first_component
            if spec['release_complex_root_before_rejection']:
                root.release();del active['root'];row['events'].append('released_complex_root')
                assert snapshot(component)==first_component
            audit('before_rejection')
            before=state();row['before_rejection']=before
            tracked=z if spec['tracked_operand']=='dag' else x
            left,right=(component,tracked) if spec['component_side']=='left' else (tracked,component)
            try:
                if spec['operation']=='add':unexpected=left+right
                elif spec['operation']=='sub':unexpected=left-right
                elif spec['operation']=='mul':unexpected=left*right
                else:unexpected=left/right
            except ht.NativeError as error:
                row['rejection']=failure(error,ht)
                assert error.status==spec['expected_native_status'],(error.status,spec['expected_native_status'])
            else:
                owned.append(unexpected)
                raise AssertionError('unqualified component-as-AD-constant operation was accepted')
            after=state();row['after_rejection']=after;assert after==before
            audit('after_rejection')
            z.backward(seed)
            gx=x.grad;gz=z.grad
            assert gx is not None and gz is not None
            owned.extend((gx,gz))
            row['leaf_gradient']=snapshot(gx);row['retained_gradient']=snapshot(gz)
            row['expected_leaf_gradient_raw']=struct.pack('<2d',*fixture['expected_leaf_gradient']).hex()
            row['expected_retained_gradient_raw']=struct.pack('<2d',*fixture['expected_retained_gradient']).hex()
            assert row['leaf_gradient']['raw_hex']==row['expected_leaf_gradient_raw']
            assert row['retained_gradient']['raw_hex']==row['expected_retained_gradient_raw']
            assert snapshot(seed)=={k:v for k,v in before['seed'].items()if k!='grad_is_none'}
            assert snapshot(component)==first_component and component.grad is None
            if 'root' in active:assert snapshot(root)==first_root
            audit('existing_graph_backward_after_rejection')
            row['status']='PASS'
        except Exception as error:
            row.update(status='FAIL',exception=failure(error,ht),traceback=traceback.format_exc())
        finally:
            for t in reversed(owned):
                if not t._released:
                    try:t.release()
                    except Exception as error:row['cleanup_errors'].append(failure(error,ht))
            try:audit('all_public_handles_released')
            except Exception as error:row['cleanup_errors'].append(failure(error,ht))
            if row['cleanup_errors']:row['status']='FAIL'
    terminal=json.loads((trace/'transport.json').read_bytes())
    valid=(terminal['exit_code']==0 and terminal['clean_eof'] and terminal['process_stopped']
           and terminal['error'] is None and not terminal['cleanup_errors']
           and terminal['attempted_frames']==terminal['completed_frames']
           and terminal['binary_before']==terminal['binary_after']==image_pin
           and (trace/'stderr.bin').read_bytes()==b'' and (trace/'stdout-after-responses.bin').read_bytes()==b'')
    row['terminal']={'valid':valid,'exit_code':terminal['exit_code'],'clean_eof':terminal['clean_eof'],
                     'frames':terminal['completed_frames']}
    if not valid:row['status']='FAIL'
    return row

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for k in ('profile','fixture','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--fixture-sha256',required=True);p.add_argument('--replay',type=Path)
    a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    profile=json.loads(a.profile.read_bytes());fixture_raw=a.fixture.read_bytes()
    assert pin(fixture_raw)['sha256']==a.fixture_sha256
    fixture=json.loads(fixture_raw);assert fixture['population']==len(fixture['cases'])==16
    bindings=Path(profile['bindings']);modules=sorted(bindings.glob('*.py'))
    assert len(modules)==len(profile['modules'])==11
    for path in modules:assert pin(path.read_bytes())==profile['modules'][path.name]
    for key in ('image','runtime','build'):
        assert pin(Path(profile[key]['path']).read_bytes())=={k:profile[key][k] for k in ('bytes','sha256')}
    image=Path(profile['image']['path']);image_pin=pin(image.read_bytes())
    build=json.loads(Path(profile['build']['path']).read_bytes())
    assert build['native_sha256']==image_pin['sha256'] and build['source_sha256']==profile['runtime']['sha256']
    own=Path(__file__).resolve();replay_source=own.parent/'wire_replay_v1.py'
    paths=modules+[Path(profile[k]['path'])for k in ('image','runtime','build')]+[a.profile,a.fixture,own,replay_source]
    before={str(path.resolve()):identity(path)for path in paths}
    a.output.mkdir(parents=True,exist_ok=False);save(a.output/'inputs-before.json',before)
    sys.path.insert(0,str(bindings.parent));ht=importlib.import_module('heptatorch')
    tm=importlib.import_module('heptatorch._tensor');N=importlib.import_module('heptatorch._native')
    assert Path(ht.__file__).resolve().parent==bindings.resolve()
    sys.path.insert(0,str(own.parent));replayer=importlib.import_module('wire_replay_v1')
    assert Path(replayer.__file__).resolve()==replay_source
    replayer.N=N;replayer.pin=pin;replayer.identity=identity;replayer.REPLAY_INPUTS={}
    if a.replay:
        import subprocess
        def forbidden(*args,**kwargs):raise AssertionError('offline replay cannot launch a process')
        subprocess.Popen=forbidden;tm.NativeSession=replayer.Replay
    rows=[]
    for spec in fixture['cases']:
        folder=a.output/'cases'/spec['id'];folder.mkdir(parents=True,exist_ok=False)
        trace=(a.replay or a.output)/'cases'/spec['id']/'trace'
        row=one(spec,fixture,ht,image,image_pin,trace);save(folder/'observation.json',row);rows.append(row)
        if a.replay:
            old=a.replay/'cases'/spec['id']/'observation.json';replayer.REPLAY_INPUTS[str(old.resolve())]=identity(old)
            assert row==json.loads(old.read_bytes()),spec['id']
    after={str(path.resolve()):identity(path)for path in paths};save(a.output/'inputs-after.json',after);assert before==after
    for path,value in replayer.REPLAY_INPUTS.items():assert identity(Path(path))==value
    save(a.output/'replay-inputs.json',replayer.REPLAY_INPUTS)
    report={'status':'PASS'if all(r['status']=='PASS'for r in rows)else'FAIL',
            'passed':sum(r['status']=='PASS'for r in rows),'cases':16,'sessions':16,
            'frames':sum(r['terminal']['frames']for r in rows),'rows':rows,
            'all_inputs_unchanged':True,'image':image_pin,'runtime':profile['runtime'],
            'native_executed':not bool(a.replay),'complete_wire_replay':bool(a.replay),
            'Torch_executed':False,'component_as_AD_constant_supported':False,
            'source33_qualified':False,'original35_qualified':False,'default_changed':False}
    save(a.output/'report.json',report)
    print(json.dumps({k:v for k,v in report.items()if k!='rows'},sort_keys=True))
    return 0 if report['status']=='PASS'else 1

if __name__=='__main__':
    raise SystemExit(main())
