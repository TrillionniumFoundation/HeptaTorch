#!/usr/bin/env python3
"""Execute the unchanged complete20 binding in the real isolated caller."""
import sys
ATTEMPTS=[]
def audit(event,args):
    if event.startswith(('subprocess.','os.exec','os.spawn','os.posix_spawn')) or event in ('os.system','os.fork','os.forkpty','pty.fork'):
        ATTEMPTS.append(event)
        raise RuntimeError('complete build reader cannot execute a process: '+event)
    if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):
        ATTEMPTS.append('import:'+args[0])
        raise RuntimeError('complete build reader cannot import Torch')
sys.addaudithook(audit)
import argparse,hashlib,importlib.util,json,os,tempfile
from pathlib import Path

ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
IMAGE=ROOT/'source/tests/unified_sqrt_l9_original_groups_image_v1/image.py'
IMAGE_SHA='259d01c2008623aa72ac64dfff14fd4efd2a1913e3fa8bd4b5e11dacce00df13'
BINDING=ROOT/'source/tests/unified_sqrt_l9_original35_successor_v3/binding.py'
BINDING_SHA='75b60dbabfe9f7c370d15d09e9860447950b691be6bf4c10a041177b3ea9bd78'
EXPECTED='c86c1ce1324a3ba4d39aade55c161b157aa3df47392c52a8fe7df6245fdfb93b'
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name,pin):
    raw=path.read_bytes()
    assert identity(raw)['sha256']==pin
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    assert path.read_bytes()==raw
    return module
def recheck(build_report):
    assert __debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1 and sys.flags.optimize==0
    paired=Path(build_report).resolve(strict=True)
    assert paired==ROOT/'paired-v1/report.json'
    image=load(IMAGE,'original9_actual_common2662_image',IMAGE_SHA)
    binding=load(BINDING,'original9_actual_complete20_binding',BINDING_SHA)
    image._whole_image_source_verifier.verify()
    inputs=binding.Inputs()
    inputs.bind(Path(__file__).resolve())
    for path in sorted(IMAGE.parent.iterdir()):inputs.bind(path)
    inputs.bind(BINDING,BINDING_SHA)
    qualified,bodies=binding.bind_build(ROOT/'paired-v1/native-first',EXPECTED,inputs)
    assert len(bodies)==2662 and qualified['source_sha256']==image.SOURCE and qualified['native_sha256']==image.IMAGE
    proof=dict(built=qualified,inputs=inputs.records)
    contract=image.validate(proof,paired,inputs.bind)
    assert contract['counts']==dict(native_products=320,native_processes=104,coordinator_processes=4)
    assert not inputs.recheck() and not ATTEMPTS and 'torch' not in sys.modules
    return proof
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--build-report',type=Path,required=True)
    p.add_argument('--source-sha256',required=True)
    p.add_argument('--native-sha256',required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    assert a.source_sha256=='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
    assert a.native_sha256=='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
    scratch=Path('/data/heptatorch-26f138-original9-unified2662-v1/scratch-complete20')
    scratch.mkdir(mode=0o700,parents=True,exist_ok=True)
    assert scratch.resolve(strict=True)==scratch and not scratch.is_symlink()
    tempfile.tempdir=str(scratch);os.environ['TMPDIR']=str(scratch)
    proof=recheck(a.build_report)
    raw=(json.dumps(proof,sort_keys=True,indent=2,allow_nan=False)+chr(10)).encode()
    with a.output.open('xb') as f:f.write(raw)
    assert a.output.read_bytes()==raw and not ATTEMPTS
    print(json.dumps(dict(status='PASS_COMPLETE20_ORIGINAL_BINDING_ZERO_PROCESS',report=identity(raw),
        inputs=len(proof['inputs']),process_launch_attempts=ATTEMPTS)),flush=True)
if __name__=='__main__':main()
