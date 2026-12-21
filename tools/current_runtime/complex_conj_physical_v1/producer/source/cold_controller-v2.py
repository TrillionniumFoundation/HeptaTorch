"""One fresh original 31-unit cold build, physical input and complete product readback."""
import hashlib,json,stat,struct,subprocess,sys,time,traceback
from pathlib import Path

W=Path(__file__).resolve().parents[1]
M=W/'materialized-v2';C=M/'candidate';S=C/'tools/current_runtime/source'
O=W/'cold-v2';N=O/'native'
SOURCE='cd465e1cf3eae5680eb112a898e30770c3140a56d5edffb10f52f6698cb95764'
MANIFEST='77e25ea58c69e24ed3ea6ddad2e875d3c66a7051e21852bbfee0116065274a01'

def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
    with p.open('xb') as f:f.write(b)
def pin(p):
    p=Path(p).resolve(strict=True);s=p.stat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
    b=p.read_bytes();a=p.stat();ks=('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')
    assert all(getattr(s,k)==getattr(a,k) for k in ks)
    return dict(path=str(p),bytes=len(b),sha256=sha(b),physical={k:getattr(s,k) for k in ks})

def main():
    O.mkdir(parents=True,exist_ok=False)
    manifest=json.loads((S/'manifest.json').read_text())
    assert pin(S/'runtime.hepta')['sha256']==SOURCE and pin(S/'manifest.json')['sha256']==MANIFEST
    paths=[C/'tools/current_runtime/build.py',C/'tools/stack_budget/inspect_stack.py',S/'manifest.json',S/'runtime.hepta']
    paths += [S/e['path'] for e in manifest['units']]
    paths += [M/'toolchain/stack-module-compiler',M/'toolchain/stack-linker-session']
    assert len(paths)==37
    before=[pin(p) for p in paths]
    put(O/'inputs-before.json',enc(before));put(O/'controller-input.json',enc(pin(__file__)))
    argv=['/usr/bin/python3','-I','-S','-B',str(C/'tools/current_runtime/build.py'),
          '--manifest',str(S/'manifest.json'),'--source-root',str(S),
          '--compiler',str(M/'toolchain/stack-module-compiler'),
          '--linker',str(M/'toolchain/stack-linker-session'),'--output',str(N)]
    put(O/'request.json',enc(dict(argv=argv,cwd=str(W),timeout_seconds=1200,
         tool_timeouts_unchanged=True,limits_unchanged=True,objects_reused=False)))
    start=time.monotonic()
    try:
        p=subprocess.run(argv,cwd=W,capture_output=True,timeout=1200)
        stdout,stderr=p.stdout,p.stderr
        terminal=dict(exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,timed_out=False,
                      elapsed_seconds=time.monotonic()-start)
    except subprocess.TimeoutExpired as e:
        stdout,stderr=e.stdout or b'',e.stderr or b''
        terminal=dict(exit_code=None,stdout_EOF=False,stderr_EOF=False,timed_out=True,
                      elapsed_seconds=time.monotonic()-start)
    put(O/'stdout.bin',stdout);put(O/'stderr.bin',stderr)
    terminal.update(stdout=dict(bytes=len(stdout),sha256=sha(stdout)),stderr=dict(bytes=len(stderr),sha256=sha(stderr)))
    put(O/'terminal.json',enc(terminal))
    after=[pin(p) for p in paths];put(O/'inputs-after.json',enc(after));assert before==after
    assert terminal['exit_code']==0 and not stderr and terminal['stdout_EOF'] and terminal['stderr_EOF'],terminal
    build=json.loads((N/'build.json').read_text())
    assert build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==SOURCE and build['manifest_sha256']==MANIFEST
    assert build['objects_reused'] is False and build['all_inputs_unchanged']
    assert len(build['units'])==31 and len(build['processes'])==32 and build['units_planned']==31
    assert all(p['started'] and p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF'] and p['stderr_bytes']==0 for p in build['processes'])
    products=[];objects=[]
    for entry,unit in zip(manifest['units'],build['units']):
        assert entry['name']==unit['name']
        src=N/(entry['name']+'.hepta');obj=N/(entry['name']+'.o')
        assert src.read_bytes()==(S/entry['path']).read_bytes()
        assert pin(obj)['sha256']==unit['object_sha256']
        objects.append(obj.read_bytes());products.extend([pin(src),pin(obj)])
    link=b'HIACGS01'+struct.pack('<3Q',31,4,0)+b'step'+b''.join(struct.pack('<Q',len(b))+b for b in objects)
    assert (N/'link.request.bin').read_bytes()==link
    for name,expected in [('runtime.hepta',SOURCE),('manifest.json',MANIFEST),('heptatorch',build['native_sha256'])]:
        assert pin(N/name)['sha256']==expected
    products += [pin(N/n) for n in ('runtime.hepta','manifest.json','link.request.bin','heptatorch')]
    assert len(products)==66
    put(O/'products-readback.json',enc(dict(schema='heptatorch.complex-conj-physical.cold-readback.v1',status='PASS',
        products=products,complete_products=66,original_tools=32,original_units=31,full_link_request_reconstructed=True,
        inputs_stable=True,limits=build['limits'],stack=build['stack'],native_executed=False,
        source33_qualified=False,original35_qualified=False,default_changed=False)))
    profile=dict(schema='heptatorch.complex-conj-physical.image-profile.v1',
        image={k:v for k,v in pin(N/'heptatorch').items() if k!='physical'},
        source={k:v for k,v in pin(S/'runtime.hepta').items() if k!='physical'},
        manifest={k:v for k,v in pin(S/'manifest.json').items() if k!='physical'},
        build={k:v for k,v in pin(N/'build.json').items() if k!='physical'},
        new_conjugation_hia_implemented=True,source33_qualified=False,original35_qualified=False,default_changed=False)
    put(W/'profiles/candidate-v2.json',enc(profile))
    print(json.dumps(dict(status='PASS_COLD_AND_COMPLETE_PRODUCTS',source=SOURCE,image=profile['image'],
          build=profile['build'],units=31,processes=32,products=66,elapsed_seconds=terminal['elapsed_seconds'])))

if __name__=='__main__':
    try:main()
    except BaseException as e:
        if O.is_dir() and not (O/'controller-failure.json').exists():
            put(O/'controller-failure.json',enc(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())))
        raise
