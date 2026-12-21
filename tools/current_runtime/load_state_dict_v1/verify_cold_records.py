"""Read complete original cold products with the unchanged builder and inspector.

This program never invokes a compiler, linker, Torch, or a native Tensor image.
It checks recorded execution receipts against every corresponding input/output
byte, and redoes the original source and machine-code stack inspections.
"""
import argparse
import collections
import gzip
import hashlib
import json
import stat
import struct
import time
import types
from pathlib import Path

BUILDER = '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
INSPECTOR = '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
COMPILER = 'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'
LINKER = '63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'
LIMITS = {'source_bytes':1048576,'object_bytes':1048576,'functions':256,
          'blocks':2560,'blocks_per_function':256,'instructions':8192,
          'parameters':16,'results':3,'objects':64,'link_bytes':33554432,
          'image_bytes':16777216,'stack_path_bytes':8384512,
          'stack_bytes':8388608,'stack_reserve_bytes':4096}
FIELDS = ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')

def pin(raw):
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--candidate',required=True,type=Path)
    parser.add_argument('--cold',required=True,type=Path)
    parser.add_argument('--control',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    a=parser.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    start=time.monotonic();inputs={}
    def physical(path):
        value=path.lstat();assert stat.S_ISREG(value.st_mode)
        return {key:getattr(value,key) for key in FIELDS}
    def read(path,expected=None):
        path=path.resolve(strict=True);before=physical(path);raw=path.read_bytes()
        assert before==physical(path)
        if expected is not None:assert pin(raw)['sha256']==expected
        row={**pin(raw),'mode':stat.S_IMODE(before['st_mode']),'physical':before}
        assert str(path) not in inputs or inputs[str(path)]==row
        inputs[str(path)]=row
        return raw
    builder_path=a.candidate/'tools/current_runtime/build.py'
    bb=read(builder_path,BUILDER)
    B=types.ModuleType('unchanged_record_builder');B.__file__=str(builder_path.resolve())
    exec(compile(bb,str(builder_path),'exec'),B.__dict__)
    assert B.LIMITS==LIMITS
    inspector_path=a.candidate/'tools/stack_budget/inspect_stack.py'
    ib=read(inspector_path,INSPECTOR)
    I=types.ModuleType('unchanged_record_inspector');I.__file__=str(inspector_path.resolve())
    exec(compile(ib,str(inspector_path),'exec'),I.__dict__)
    source=a.candidate/'tools/current_runtime/source'
    mb=read(source/'manifest.json');manifest=json.loads(mb,object_pairs_hook=B.unique_object)
    runtime,units,summary=B.check_sources(manifest,source,read)
    assert len(units)==31
    build_raw=read(a.cold/'build.json');build=json.loads(build_raw)
    assert build['status']=='PASS_NATIVE_BUILD_ONLY'
    assert build['limits']==LIMITS and build['link_exit']==0
    assert build['all_inputs_unchanged'] is True and build['objects_reused'] is False
    for key in ('runtime_qualified','full_pytorch_rewrite_complete','result_executable_executed',
                'historical_runtime_executed','torch_executed'):
        assert build[key] is False
    assert build['compiler_sha256']==COMPILER and build['linker_sha256']==LINKER
    assert build['stack_inspector_sha256']==INSPECTOR
    assert all(build[key]==value for key,value in summary.items())
    assert build['manifest_sha256']==pin(mb)['sha256'] and build['profile']==manifest['name']
    assert read(a.cold/'manifest.json')==mb and read(a.cold/'runtime.hepta')==runtime
    compiler=read(a.cold/'toolchain/stack-module-compiler',COMPILER)
    linker=read(a.cold/'toolchain/stack-linker-session',LINKER)
    before=json.loads(read(a.control/'inputs-before.json'))
    after=json.loads(read(a.control/'inputs-after.json'))
    assert before==after and len(before)==37
    assert {key:{k:row[k] for k in ('bytes','sha256')} for key,row in before.items()}==build['inputs']
    actual_input_raw=[bb,ib,mb,runtime]+[raw for _,raw,_ in units]+[compiler,linker]
    assert collections.Counter((len(raw),pin(raw)['sha256']) for raw in actual_input_raw)==collections.Counter(
        (row['bytes'],row['sha256']) for row in build['inputs'].values())
    request=json.loads(read(a.control/'request.json'));terminal=json.loads(read(a.control/'terminal.json'))
    if (a.control/'started.json').is_file():read(a.control/'started.json')
    assert terminal['exit_code']==0 and not terminal.get('timed_out',False)
    assert terminal['stdout_eof'] is True and terminal['stderr_eof'] is True
    stdout=read(a.control/'stdout.bin');stderr=read(a.control/'stderr.bin');assert not stderr
    for label,raw in [('stdout',stdout),('stderr',stderr)]:
        p=pin(raw)
        if label in terminal:assert terminal[label]==p
        else:
            assert terminal[label+'_bytes']==p['bytes']
            if label+'_sha256' in terminal:assert terminal[label+'_sha256']==p['sha256']
    if 'inputs_unchanged' in terminal:assert terminal['inputs_unchanged'] is True
    if 'memory_limit_bytes' in request:assert request['memory_limit_bytes']==1073741824
    assert request['timeout_seconds']==180
    assert len(build['processes'])==32 and len(build['units'])==31
    def process_record(record,name,payload,result,error):
        assert record['name']==name and record['started'] is True
        assert record['exit_code']==0 and not record.get('timed_out',False)
        assert record['stdout_EOF'] is True and record['stderr_EOF'] is True
        assert error==b''
        for prefix,raw in [('input',payload),('stdout',result),('stderr',error)]:
            p=pin(raw);assert record[prefix+'_bytes']==p['bytes'] and record[prefix+'_sha256']==p['sha256']
        assert result[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<H',result,18)[0]==62
        assert record['elapsed_seconds']>=0
    objects=[];views=[];external_calls=0
    products=[]
    for index,(entry,raw,parsed) in enumerate(units):
        name=entry['name'];assert read(a.cold/(name+'.hepta'))==raw
        obj=read(a.cold/(name+'.o'));err=read(a.cold/(name+'.stderr'))
        assert len(obj)<=LIMITS['object_bytes'] and struct.unpack_from('<H',obj,16)[0]==1
        if 'expected_object_sha256' in entry:assert pin(obj)['sha256']==entry['expected_object_sha256']
        process_record(build['processes'][index],name,raw,obj,err)
        expected={'name':name,'source_sha256':pin(raw)['sha256'],'object_sha256':pin(obj)['sha256'],
                  'object_bytes':len(obj),'functions':parsed['functions'],'blocks':parsed['blocks'],
                  'instructions':parsed['instructions'],'compiler_exit':0,'compiler_stderr_bytes':0}
        assert build['units'][index]==expected
        views.append(I.inspect(raw,obj));objects.append(obj)
        external_calls+=sum(target.decode() not in parsed['definitions'] for body in parsed['definitions'].values() for target in B.CALL.findall(body))
        products.extend([{'name':name+'.o',**pin(obj)},{'name':name+'.stderr',**pin(err)}])
    assert external_calls<=32768
    stack=I.longest(views)
    assert {key:value for key,value in stack.items() if key!='per_function_path_bytes'}==build['stack']
    assert stack['maximum_path_bytes']<=LIMITS['stack_path_bytes']
    assert stack['required_stack_bytes']<=LIMITS['stack_bytes']
    link_request=b'HIACGS01'+struct.pack('<3Q',len(objects),4,0)+b'step'
    link_request+=b''.join(struct.pack('<Q',len(obj))+obj for obj in objects)
    assert len(link_request)<=LIMITS['link_bytes'] and read(a.cold/'link.request.bin')==link_request
    image=read(a.cold/'heptatorch');link_error=read(a.cold/'link.stderr')
    process_record(build['processes'][-1],'link',link_request,image,link_error)
    assert len(image)<=LIMITS['image_bytes'] and struct.unpack_from('<H',image,16)[0]==2
    assert build['native_bytes']==len(image) and build['native_sha256']==pin(image)['sha256']
    if 'expected_native_sha256' in manifest:assert pin(image)['sha256']==manifest['expected_native_sha256']
    products.extend([{'name':'link.request.bin',**pin(link_request)},{'name':'link.stderr',**pin(link_error)},
                     {'name':'heptatorch',**pin(image)},{'name':'build.json',**pin(build_raw)}])
    assert len(products)==66
    complete={'inspections':views,'stack':stack}
    (a.output/'complete-inspections.json.gz').write_bytes(gzip.compress(enc(complete),mtime=0))
    for path,row in list(inputs.items()):
        assert physical(Path(path))==row['physical'] and pin(Path(path).read_bytes())=={k:row[k] for k in ('bytes','sha256')}
        assert physical(Path(path))==row['physical']
    report={'status':'PASS_COMPLETE_COLD_RECORDS_AND_ORIGINAL_INSPECTION','source':pin(runtime),'manifest':pin(mb),
            'image':pin(image),'build':pin(build_raw),'original_14_limits':LIMITS,'units':31,'recorded_tools':32,
            'complete_products':products,'product_count':66,'external_calls':external_calls,'stack':build['stack'],
            'original_cold_37_input_identities_equal':True,'current_inputs_unchanged':True,
            'native_executed':False,'compiler_executed':False,'linker_executed':False,'torch_executed':False,
            'runtime_qualified':False,'elapsed_seconds':time.monotonic()-start}
    (a.output/'inputs.json').write_bytes(enc(inputs));(a.output/'report.json').write_bytes(enc(report))
    print(json.dumps({key:report[key] for key in ('status','source','image','recorded_tools','product_count','external_calls','elapsed_seconds')},sort_keys=True))

if __name__=='__main__':main()
