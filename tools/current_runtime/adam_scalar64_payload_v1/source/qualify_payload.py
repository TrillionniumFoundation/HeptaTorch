#!/usr/bin/env python3
"""Compile, link and execute the frozen scalar64 option-payload corpus."""
import argparse,hashlib,json,resource,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
TOOL_PINS={
 'stack-module-compiler':(729088,'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'),
 'stack-linker-session':(450560,'63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68')}
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def js(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def unique(pairs):
    result={}
    for k,v in pairs:
        need(k not in result,'duplicate JSON key');result[k]=v
    return result
def read(path):
    a=path.stat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'regular single-link input required')
    raw=path.read_bytes();b=path.stat()
    need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns),'input changed during read')
    return raw
def limits():
    resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_STACK,(32768,32768))
    resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20));resource.setrlimit(resource.RLIMIT_CPU,(10,10))
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--toolchain',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path);args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'use Python -I -S -B')
    here=Path(__file__).resolve().parent;out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    report=dict(schema='heptatorch.adam-scalar64-payload.native.v1',status='CHECKING_INPUTS',processes=[],generations=[],cases=[],
      expected_values_derived_from_hia=False,torch_imported=False,optimizer_wire_integrated=False,
      persistent_optimizer_format_integrated=False,optimizer_power64_implemented=False,full_pytorch_rewrite_complete=False)
    bound={}
    def save():
        temporary=out/'report.json.tmp';temporary.write_bytes(js(report));temporary.replace(out/'report.json')
    def bind(path,expected=None):
        path=path.resolve(strict=True);raw=read(path)
        if expected is not None:need(pin(raw)==expected,'whole input identity: '+str(path))
        need(path not in bound or bound[path]==raw,'bound input changed');bound[path]=raw;return raw
    def module(name,raw,path):
        m=types.ModuleType(name);m.__file__=str(path)
        exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
    def run(tool,payload,directory,label,native=False):
        directory.mkdir(parents=True,exist_ok=True);(directory/(label+'.stdin')).write_bytes(payload)
        rec=dict(name=label,executable=str(tool),executable_sha256=sha(read(tool)),input=pin(payload),started=False,
          stdout_EOF=False,stderr_EOF=False,timeout_seconds=30 if native else 120,empty_PATH=True,
          output_directory=str(directory.relative_to(out)))
        if native:rec['limits']=dict(core=0,stack=32768,address_space=256<<20,CPU_seconds=10)
        report['processes'].append(rec);save();begin=time.monotonic();rec['started']=True
        try:
            child=subprocess.run([str(tool)],input=payload,capture_output=True,cwd=directory,env={'PATH':''},
              timeout=rec['timeout_seconds'],preexec_fn=limits if native else None)
            stdout,stderr=child.stdout,child.stderr;rec.update(exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True)
        except subprocess.TimeoutExpired as error:
            stdout,stderr=error.stdout or b'',error.stderr or b''
            (directory/(label+'.stdout')).write_bytes(stdout);(directory/(label+'.stderr')).write_bytes(stderr)
            rec.update(timed_out=True,stdout=pin(stdout),stderr=pin(stderr),elapsed_seconds=time.monotonic()-begin);save();raise
        (directory/(label+'.stdout')).write_bytes(stdout);(directory/(label+'.stderr')).write_bytes(stderr)
        rec.update(stdout=pin(stdout),stderr=pin(stderr),elapsed_seconds=time.monotonic()-begin);save()
        need(child.returncode==0 and not stderr,'native process failed: '+label);return stdout
    try:
        lock=json.loads(bind(here/'inputs.lock.json'),object_pairs_hook=unique)
        for name,expected in lock['files'].items():bind(here/name,expected)
        portable=module('exact_portable_gate',bind(here/'portable_input32.py'),here/'portable_input32.py')
        inspector=module('exact_stack_inspector',bind(here/'inspect_stack.py'),here/'inspect_stack.py')
        inputs=out/'inputs';inputs.mkdir();sources=[]
        for name in ('payload.hepta','payload_wire.hepta'):
            raw=bind(here/name);parsed=portable.parse_source(raw,unit=True);sources.append((name,raw,parsed))
            (inputs/name).write_bytes(raw)
        raw=bind(here/'workload.json');(inputs/'workload.json').write_bytes(raw)
        cases=json.loads(raw,object_pairs_hook=unique)['cases'];need(len(cases)==467,'all 467 frozen cases required')
        need(len({c['name'] for c in cases})==467,'unique case names')
        request=bytearray();expected=bytearray()
        for case in cases:
            body=bytes.fromhex(case['request_hex']);answer=bytes.fromhex(case['expected_hex'])
            need(len(answer)==96 and len(body)<=65536,'bounded complete case')
            request.extend(b'HTOWNR01'+struct.pack('<Q',len(body))+body)
            expected.extend(b'HTOWNS01'+struct.pack('<Q',96)+answer)
        (inputs/'native.request.bin').write_bytes(request);(inputs/'native.expected.bin').write_bytes(expected)
        td=out/'toolchain';td.mkdir();native_tools={}
        for name,(size,digest) in TOOL_PINS.items():
            raw=bind(args.toolchain/name,dict(bytes=size,sha256=digest));dest=td/name
            dest.write_bytes(raw);dest.chmod(0o500);bound[dest]=raw;native_tools[name]=dest
        images=[];all_objects=[]
        for generation in (1,2):
            directory=out/('generation-'+str(generation));directory.mkdir()
            views=[];objects=[];item=dict(generation=generation,units=[]);report['generations'].append(item)
            report['status']='COMPILING'
            for name,raw,parsed in sources:
                obj=run(native_tools['stack-module-compiler'],raw,directory,name+'.compile')
                need(len(obj)<=1<<20 and obj[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<2H',obj,16)==(1,62),'x86-64 object envelope')
                view=inspector.inspect(raw,obj);need(all(r['decoded_frame']<=33360 for r in view['records']),'original frame limit')
                views.append(view);objects.append(obj);(directory/(name+'.o')).write_bytes(obj)
                (directory/(name+'.inspection.json')).write_bytes(js(view))
                item['units'].append(dict(name=name,source=pin(raw),object=pin(obj),functions=parsed['functions'],blocks=parsed['blocks'],instructions=parsed['instructions'],imports=sorted(parsed['imports'])))
            budget=inspector.longest(views)
            need(budget['maximum_path_bytes']<=8384512 and budget['required_stack_bytes']<=8388608,'original stack budget')
            item['stack']=budget
            payload=b'HIACGS01'+struct.pack('<3Q',len(objects),4,0)+b'step'
            payload+=b''.join(struct.pack('<Q',len(obj))+obj for obj in objects)
            need(len(objects)<=64 and len(payload)<=32<<20,'original link envelope')
            report['status']='LINKING';image=run(native_tools['stack-linker-session'],payload,directory,'link')
            need(len(image)<=16<<20 and image[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<2H',image,16)==(2,62),'x86-64 executable envelope')
            executable=directory/'scalar64-payload';executable.write_bytes(image);executable.chmod(0o500)
            item['image']=pin(image);images.append(image);all_objects.append(objects);save()
        need(images[0]==images[1] and all_objects[0]==all_objects[1],'paired builds whole-byte equality')
        report['paired_native_build_bytes_equal']=True;report['status']='EXECUTING'
        observed=run(out/'generation-1'/'scalar64-payload',bytes(request),out/'execution','complete-workload',native=True)
        need(len(observed)==len(expected)==467*112,'467 complete response frames')
        for i,case in enumerate(cases):
            actual=observed[i*112:(i+1)*112];wanted=expected[i*112:(i+1)*112]
            report['cases'].append(dict(index=i,name=case['name'],expected_hex=wanted.hex(),actual_hex=actual.hex(),exact_bytes_equal=actual==wanted))
        report['differences']=sum(not r['exact_bytes_equal'] for r in report['cases']);save()
        need(report['differences']==0 and observed==expected,'native independent oracle mismatch')
        for path,raw in bound.items():need(read(path)==raw,'input/tool changed: '+str(path))
        for i,image in enumerate(images,1):need(read(out/('generation-'+str(i))/'scalar64-payload')==image,'native executable changed')
        report.update(status='PASS_NATIVE_ABI3_PAYLOAD_COMPONENT',complete_frozen_cases=467,accepted=283,rejected=184,
          response=pin(observed),all_inputs_unchanged=True,inputs={str(p):pin(r) for p,r in bound.items()},
          scope='Exact binary64 option validation and group word transport; persistent optimizer and update arithmetic remain separate.')
        save();print(json.dumps({k:report[k] for k in ('status','complete_frozen_cases','accepted','rejected','differences','paired_native_build_bytes_equal','response')}|{'native':pin(images[0])},sort_keys=True));return 0
    except Exception as error:
        report.update(status='FAIL_NATIVE_ABI3_PAYLOAD_COMPONENT',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc());save()
        print(json.dumps(dict(status=report['status'],error=str(error))),file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
