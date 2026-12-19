#!/usr/bin/env python3
"""Build the standalone numeric component with pinned native HIA tools."""
import argparse, hashlib, importlib.util, json, resource, struct, subprocess, sys, time
from pathlib import Path

def pin(raw): return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def module(path, name):
    spec=importlib.util.spec_from_file_location(name,path); result=importlib.util.module_from_spec(spec);sys.modules[name]=result;spec.loader.exec_module(result);return result

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('source','compiler','linker','builder','inspector','output'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();a.output.mkdir(exist_ok=False,parents=True)
    source=a.source.read_bytes();compiler=a.compiler.read_bytes();linker=a.linker.read_bytes()
    assert pin(compiler)['sha256']=='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'
    assert pin(linker)['sha256']=='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'
    builder_raw=a.builder.read_bytes();inspector_raw=a.inspector.read_bytes()
    assert pin(builder_raw)['sha256']=='46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71'
    assert pin(inspector_raw)['sha256']=='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
    B=module(a.builder,'pow192_original_builder');I=module(a.inspector,'pow192_original_inspector')
    parsed=B.parse_source(source,unit=True);assert not parsed['imports']
    inputs={str(path):pin(path.read_bytes()) for path in (a.source,a.compiler,a.linker,a.builder,a.inspector)}
    report=dict(schema='heptatorch.pow192.native-build.v1',status='BUILDING',source=pin(source),inputs=inputs,processes=[],original_limits=B.LIMITS,source_functions=parsed['functions'],source_instructions=parsed['instructions'],source_blocks=parsed['blocks'])
    def save(): (a.output/'build.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    def run(path,raw,name):
        (a.output/(name+'.stdin')).write_bytes(raw);started=time.monotonic()
        def limits():resource.setrlimit(resource.RLIMIT_STACK,(8388608,8388608))
        proc=subprocess.run([str(path)],input=raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,preexec_fn=limits)
        (a.output/(name+'.stdout')).write_bytes(proc.stdout);(a.output/(name+'.stderr')).write_bytes(proc.stderr)
        report['processes'].append(dict(name=name,returncode=proc.returncode,both_eof=True,stdin=pin(raw),stdout=pin(proc.stdout),stderr=pin(proc.stderr),wall_seconds=time.monotonic()-started));save()
        assert proc.returncode==0 and not proc.stderr,(name,proc.returncode,proc.stderr)
        return proc.stdout
    try:
        obj=run(a.compiler,source,'compiler');assert len(obj)<=1048576 and struct.unpack_from('<H',obj,16)[0]==1
        view=I.inspect(source,obj);budget=I.longest([view]);assert budget['maximum_path_bytes']<=8384512
        report['stack']={k:v for k,v in budget.items() if k!='per_function_path_bytes'}
        request=b'HIACGS01'+struct.pack('<3Q',1,4,0)+b'step'+struct.pack('<Q',len(obj))+obj
        assert len(request)<=8388608
        image=run(a.linker,request,'linker');assert len(image)<=8388608 and struct.unpack_from('<H',image,16)[0]==2
        native=a.output/'pow192';native.write_bytes(image);native.chmod(0o500)
        for path,identity in inputs.items():assert pin(Path(path).read_bytes())==identity
        report.update(status='PASS_NATIVE_BUILD_ONLY',object=pin(obj),native=pin(image),all_inputs_unchanged=True)
    except BaseException as error:
        report.update(status='FAIL',error_type=type(error).__name__,error=str(error));save();raise
    save();print(json.dumps({k:report[k] for k in ('status','source','object','native','stack')},sort_keys=True))

if __name__=='__main__':main()
