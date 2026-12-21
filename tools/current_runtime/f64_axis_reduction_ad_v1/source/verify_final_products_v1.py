"""Read the full v10r1 source/inverses and 66 cold products; run no native code.

An explicitly relocated --root is a new physical identity. Original cold
before/after identities remain preserved and are not inferred from the copy.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
import sys
import types

ORIGINAL = Path('/HeptaTorch-numeric-axis-reduction-resume-v2')
RUNTIME = {'bytes':12448180,'sha256':'a94340b667d4c09cc58097b53f2dbf9fce6f0ef213e5d017b09cb5405dd52692'}
MANIFEST = {'bytes':6463,'sha256':'510fb1b59d361bca6dad9de36a827dc39eace7d00cb491cbd1ba9d5b1e71d143'}
IMAGE = {'bytes':14364672,'sha256':'8e758c6168cea39c77b3234a12a6c8f5a9810f0e06ec74cb1aab61e92d80827a'}
BUILD = {'bytes':49486,'sha256':'764f705166f308ec51e0dbf86cb2b0c2cd9639f336fd5c17c874cdd4b38ca1fd'}

def pin(raw):
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def encoded(value):
    return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()

def physical(path):
    s=path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink==1
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]

def deny_execution(event,args):
    if event in ('subprocess.Popen','os.system','os.exec','os.posix_spawn'):
        raise RuntimeError('source/product reader cannot run a native process')
    if event=='import' and (args[0]=='torch' or args[0].startswith('torch.')):
        raise RuntimeError('source/product reader cannot import Torch')

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    sys.addaudithook(deny_execution)
    root=a.root.resolve();a.output.mkdir(parents=True,exist_ok=False)
    ledger={}
    def read(path,expected=None):
        path=Path(path);before=physical(path);raw=path.read_bytes();assert physical(path)==before
        row={**pin(raw),'physical':before}
        assert str(path) not in ledger or ledger[str(path)]==row
        ledger[str(path)]=row
        if expected is not None:assert pin(raw)==expected
        return raw
    def oldpath(path):
        return root/Path(path).relative_to(ORIGINAL)
    mat=root/'materialized-v10r1';cold=root/'cold-v10r1';native=cold/'native'
    source=mat/'candidate/tools/current_runtime/source'
    basis=root/'capacity22-candidate/tools/current_runtime/source'
    builder_path=mat/'candidate/tools/current_runtime/build.py'
    builder=read(builder_path)
    assert pin(builder)=={'bytes':18797,'sha256':'7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'}
    B=types.ModuleType('original_complete_builder');B.__file__=str(builder_path)
    exec(compile(builder,str(builder_path),'exec'),B.__dict__)
    build_raw=read(native/'build.json',BUILD);build=json.loads(build_raw)
    summary=json.loads(read(mat/'report.json'))
    assert build['status']=='PASS_NATIVE_BUILD_ONLY' and not build['objects_reused']
    assert build['all_inputs_unchanged'] and not build['runtime_qualified'] and not build['torch_executed']
    assert summary['status']=='PASS_SOURCE_AND_WHOLE_INVERSE' and summary['all_inputs_unchanged']
    assert build['limits']==summary['limits']==B.LIMITS and len(B.LIMITS)==14
    assert build['functions']==build['complete_core_bodies_matched']==summary['functions']==3838
    assert summary['moves']==[] and len(summary['modified'])==26 and len(summary['added'])==9
    assert summary['whole_runtime_inverse'] and summary['whole_unit_inverse'] and summary['whole_manifest_inverse']
    pre=json.loads(read(cold/'inputs-before.json'));post=json.loads(read(cold/'inputs-after.json'))
    assert pre['input_count']==len(pre['inputs'])==len(build['inputs'])==37
    assert post['all_unchanged'] and pre['inputs']==post['inputs']
    for row in pre['inputs']:
        path=oldpath(row['path']);raw=read(path,{k:row[k] for k in ('bytes','sha256')})
        if root==ORIGINAL:assert physical(path)==row['physical']
        assert build['inputs'][row['path']]==pin(raw)
    terminal=json.loads(read(cold/'terminal.json'))
    assert terminal['exit_code']==0 and terminal['process_stopped'] and terminal['stdout_EOF'] and terminal['stderr_EOF']
    assert not terminal['timed_out'] and terminal['all_37_inputs_unchanged']
    for stream in ('stdout','stderr'):
        raw=read(cold/(stream+'.bin'))
        assert pin(raw)=={k:terminal[stream][k] for k in ('bytes','sha256')}
        if stream=='stderr':assert not raw
    def bind(path,expected=None):
        raw=read(path)
        if expected is not None:assert pin(raw)['sha256']==expected
        return raw
    mraw=read(source/'manifest.json',MANIFEST);m=json.loads(mraw,object_pairs_hook=B.unique_object)
    runtime,units,checked=B.check_sources(m,source,bind)
    assert pin(runtime)==RUNTIME==summary['runtime'] and pin(mraw)==summary['manifest']
    assert checked==summary['complete_source_summary']
    for key,value in checked.items():assert build[key]==value
    assert runtime==read(native/'runtime.hepta') and mraw==read(native/'manifest.json')
    omraw=read(basis/'manifest.json');om=json.loads(omraw,object_pairs_hook=B.unique_object)
    old_runtime,old_units,old_checked=B.check_sources(om,basis,bind)
    assert pin(old_runtime)['sha256']==summary['basis']=='6120f4f22f1cf22a50db53d165390e4193597d3645408caf6bfcdf6dc7672066'
    assert pin(omraw)=={'bytes':6419,'sha256':'897a07f5d0e4e5ce80ce5e311f3f3658cb992a8b0e464464b406d746b5b6a24d'}
    assert old_checked['functions']==3829
    definitions=B.parse_source(runtime)['definitions'];old_definitions=B.parse_source(old_runtime)['definitions']
    inverse=runtime;delta=mat/'delta'
    for name in reversed(summary['added']):
        body=read(delta/'added'/(name+'.hepta'))
        assert definitions.pop(name)==body and inverse.count(body)==1
        inverse=inverse.replace(body,b'',1)
    for name in reversed(summary['modified']):
        body=read(delta/'after'/(name+'.hepta'));old=read(delta/'before'/(name+'.hepta'))
        assert definitions[name]==body and inverse.count(body)==1 and old_definitions[name]==old
        inverse=inverse.replace(body,old,1);definitions[name]=old
    assert inverse==old_runtime and definitions==old_definitions
    inverses={r['unit']:r for r in json.loads(read(delta/'whole-unit-inverse.json'))}
    assert len(inverses)==7
    inspector_raw=read(mat/'candidate/tools/stack_budget/inspect_stack.py')
    assert pin(inspector_raw)=={'bytes':4962,'sha256':'71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'}
    I=types.ModuleType('original_stack_inspector')
    exec(compile(inspector_raw,'<original-stack-inspector>','exec'),I.__dict__)
    assert len(units)==len(old_units)==len(build['units'])==31 and len(build['processes'])==32
    stats={r['unit']:r for r in summary['units']};views=[];objects=[];calls=0
    products={'build.json':pin(build_raw),'manifest.json':pin(mraw),'runtime.hepta':pin(runtime)}
    changed=[];records=[]
    for (entry,raw,parsed),(oe,old,op),record,process in zip(units,old_units,build['units'],build['processes']):
        name=entry['name'];assert name==oe['name']==record['name']==process['name']
        assert raw==read(native/(name+'.hepta'))
        assert pin(raw)['sha256']==entry['sha256']==record['source_sha256']==process['input_sha256']
        assert len(raw)==process['input_bytes']
        if raw!=old:
            changed.append(name);rev=inverses[name]
            assert pin(raw)['sha256']==rev['after_sha256'] and pin(old)['sha256']==rev['before_sha256']
            rebuilt=bytes.fromhex(rev['old_prefix_hex'])+b''.join(definitions[n] for n in rev['old_order'])
            assert rebuilt==old
        else:assert name not in inverses
        obj=read(native/(name+'.o'))
        assert pin(obj)['sha256']==record['object_sha256']==process['stdout_sha256']
        assert len(obj)==record['object_bytes']==process['stdout_bytes']
        if 'expected_object_sha256' in entry:assert pin(obj)['sha256']==entry['expected_object_sha256']
        assert obj[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<HH',obj,16)==(1,62)
        err=read(native/(name+'.stderr'))
        assert not err and pin(err)['sha256']==process['stderr_sha256'] and process['stderr_bytes']==0
        assert process['started'] and process['exit_code']==record['compiler_exit']==0
        assert process['stdout_EOF'] and process['stderr_EOF'] and record['compiler_stderr_bytes']==0
        assert len(raw)<=B.LIMITS['source_bytes'] and len(obj)<=B.LIMITS['object_bytes']
        for key in ('functions','blocks','instructions'):assert record[key]==parsed[key]
        view=I.inspect(raw,obj);assert view['function_count']==stats[name]['signatures']<=B.LIMITS['functions']
        views.append(view)
        offset=struct.unpack_from('<Q',obj,40)[0];count=struct.unpack_from('<H',obj,60)[0]
        sections=[struct.unpack_from('<IIQQQQIIQQ',obj,offset+64*i) for i in range(count)]
        reloc=[s for s in sections if s[1]==4]
        assert len(reloc)==1 and reloc[0][9]==24 and reloc[0][5]%24==0
        external=reloc[0][5]//24;assert external==stats[name]['external_calls']
        calls+=external;objects.append(obj)
        products[name+'.hepta']=pin(raw);products[name+'.o']=pin(obj)
        records.append({'unit':name,'source':pin(raw),'object':pin(obj),'external_calls':external,
                        'signatures':view['function_count'],'instructions':parsed['instructions']})
    assert set(changed)==set(inverses) and len(changed)==7
    assert calls==summary['external_calls']==32717<=32768
    stack=I.longest(views)
    assert {k:stack[k] for k in build['stack']}==build['stack']
    assert stack['maximum_path_bytes']<=B.LIMITS['stack_path_bytes'] and stack['required_stack_bytes']<=B.LIMITS['stack_bytes']
    link=b'HIACGS01'+struct.pack('<3Q',31,4,0)+b'step'+b''.join(struct.pack('<Q',len(x))+x for x in objects)
    assert link==read(native/'link.request.bin') and len(link)<=B.LIMITS['link_bytes']
    process=build['processes'][-1]
    assert process['name']=='link' and pin(link)=={'bytes':process['input_bytes'],'sha256':process['input_sha256']}
    image=read(native/'heptatorch',IMAGE)
    assert pin(image)=={'bytes':process['stdout_bytes'],'sha256':process['stdout_sha256']}
    assert build['native_bytes']==len(image) and build['native_sha256']==pin(image)['sha256']
    assert len(image)<=B.LIMITS['image_bytes'] and stat.S_IMODE((native/'heptatorch').stat().st_mode)==0o500
    assert image[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<HH',image,16)==(2,62)
    err=read(native/'link.stderr')
    assert not err and process['stderr_bytes']==0 and process['stderr_sha256']==pin(err)['sha256']
    assert process['started'] and process['exit_code']==0 and process['stdout_EOF'] and process['stderr_EOF']
    products['heptatorch']=pin(image);assert len(products)==66
    for name,expected in [('stack-module-compiler',B.COMPILER),('stack-linker-session',B.LINKER)]:
        raw=read(native/'toolchain'/name)
        assert pin(raw)['sha256']==expected and raw==read(mat/'toolchain'/name)
    reverse_manifest=copy.deepcopy(m);reverse_manifest['name']=om['name'];reverse_manifest['runtime']=om['runtime']
    for i,entry in enumerate(reverse_manifest['units']):
        if entry['name'] in changed:reverse_manifest['units'][i]=om['units'][i]
    assert encoded(reverse_manifest)==omraw
    for path,row in ledger.items():
        assert physical(Path(path))==row['physical'] and pin(Path(path).read_bytes())=={k:row[k] for k in ('bytes','sha256')}
    report={'status':'PASS_COMPLETE_SOURCE_PRODUCTS_AND_ORIGINAL_LIMITS','products':products,
            'product_count':66,'tool_count':32,'prelaunch_inputs':37,'functions':3838,
            'modified_functions':summary['modified'],'added_functions':summary['added'],
            'unchanged_function_bodies':3829-26,'whole_runtime_manifest_and_all31_units_inverse':True,
            'changed_units':changed,'external_calls':calls,'units':records,'limits':B.LIMITS,'stack':build['stack'],
            'original_prelaunch_and_postlaunch_physical_equal':True,
            'original_physical_currently_matched':root==ORIGINAL,'read_root':str(root),
            'current_read_identities_unchanged':True,'inputs':ledger,
            'compiler_executed':False,'native_executed':False,'Torch_executed':False,
            'source33_qualified':False,'original35_qualified':False,'default_promoted':False}
    with (a.output/'report.json').open('xb') as f:f.write(encoded(report));f.flush();os.fsync(f.fileno())
    print(json.dumps({k:report[k] for k in ('status','product_count','tool_count','prelaunch_inputs','functions','external_calls')}))

if __name__=='__main__':
    main()
