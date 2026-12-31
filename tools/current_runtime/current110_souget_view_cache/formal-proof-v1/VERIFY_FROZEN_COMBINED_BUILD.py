"""Read the complete transported build and independently inspect all64 objects.

This executes no compiler, linker, numerical process, or network operation.
It does not confer the original fresh65, machine64 CI, or3043 qualification.
"""
from pathlib import Path,PurePosixPath
import argparse,base64,gzip,hashlib,io,json,os,resource,signal,struct,tarfile,time,types,zlib
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def alarm(s,f):raise TimeoutError('whole-byte reader90second wall limit')
def main():
    q=argparse.ArgumentParser(allow_abbrev=False);q.add_argument('--repo',type=Path,required=True);q.add_argument('--stage-directory',type=Path,required=True);q.add_argument('--output',type=Path,required=True);a=q.parse_args()
    need(not a.output.exists(),'create-only complete reader output');start=time.monotonic()
    resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(90)
    stage=a.stage_directory;envelope=json.loads((stage/'COMPLETE_STAGE.envelope.json').read_bytes());need(envelope['label']=='build','only complete combined build')
    chunks=[];reads=[];at=0
    for i,row in enumerate(envelope['parts']):
        path=PurePosixPath(row['name']);need(path.parts[:2]==('build','parts')and len(path.parts)==3 and '..'not in path.parts,'exact part path')
        b=(stage/Path(*path.parts[1:])).read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256')},'whole transport part');doc=json.loads(b)
        piece=base64.b64decode(doc['data_base64'],validate=True);need(base64.b64encode(piece).decode()==doc['data_base64']and doc['index']==i and doc['offset']==at and pin(piece)==doc['raw'],'ordered lossless raw part')
        need(len(piece)==min(480000,envelope['compressed']['bytes']-at),'exact part extent');at+=len(piece);chunks.append(piece);reads.append({'path':str(path),**pin(b)})
    compressed=b''.join(chunks);need(pin(compressed)==envelope['compressed'],'whole captured gzip')
    decoder=zlib.decompressobj(31);decoded=decoder.decompress(compressed,134217729);decoded+=decoder.flush()
    need(len(decoded)<=134217728 and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and pin(decoded)==envelope['decoded_tar'],'single whole bounded gzip CRC and EOF')
    original_manifest=(stage/'MANIFEST.json').read_bytes();need(pin(original_manifest)==envelope['complete_manifest'],'whole fixed manifest');manifest=json.loads(original_manifest)
    actual={}
    with tarfile.open(fileobj=io.BytesIO(decoded),mode='r:')as t:
        members=t.getmembers();need(all(x.isfile()and not x.sparse for x in members)and len({x.name for x in members})==len(members),'ordinary closed tar members')
        wanted={'MANIFEST.json'}|{x['member']for x in manifest['files']};need({x.name for x in members}==wanted,'no absent or additional members');need(t.extractfile('MANIFEST.json').read()==original_manifest,'entire embedded manifest')
        for row in manifest['files']:
            b=t.extractfile(row['member']).read();need(pin(b)=={k:row[k]for k in('bytes','sha256')}and row['logical']not in actual,'every complete actual build file');actual[row['logical']]=b
    need(len(actual)==manifest['files_count']==envelope['logical_files'],'complete logical build population')
    report=json.loads(actual['REPORT.json']);need(report['status']=='PASS_DIAGNOSTIC_BUILD_ONLY'and report['reused_original_objects']==62 and report['fresh65_qualification']is None and report['original3043_qualification']is None,'observed build status only')
    pp=a.repo/'runtime/current110_souget_view_cache';profile=json.loads((pp/'PROFILE.json').read_bytes());source={}
    for n,p in profile['files'].items():
        b=(pp/n).read_bytes();need(pin(b)==p,'whole source110 member '+n);source[n]=b
    need(len(source)==110 and sum(map(len,source.values()))==33001299,'complete source population and byte total')
    limits=report['all14_original_limits'];need(limits==profile['original14_limits']and len(limits)==14 and limits['image_bytes']==16777216,'all original14 limits')
    sroot='source82/tools/current_runtime/source/';m=json.loads(source[sroot+'manifest.json']);need(len(m['units'])==64,'all source64 units')
    units={x['name']:source[sroot+x['path']]for x in m['units']}
    inspector_pin=profile['stack_inspector'];ir=(pp/inspector_pin['path']).read_bytes();need(pin(ir)=={k:inspector_pin[k]for k in('bytes','sha256')},'entire original stack inspector')
    inspector=types.ModuleType('whole_combined_stack_inspector');exec(compile(ir,'<original-inspector>','exec'),inspector.__dict__)
    request=actual['linker.input'];need(request[:8]==b'HIACGS01'and struct.unpack_from('<3Q',request,8)==(64,4,0)and request[32:36]==b'step','exact original64 link envelope');offset=36;objects={};views=[];rows=[]
    need([x['name']for x in m['units']]==[x['name']for x in report['complete64_objects']],'entire ordered64 manifest')
    for row in report['complete64_objects']:
        name=row['name'];need(offset+8<=len(request),'complete object length');size=struct.unpack_from('<Q',request,offset)[0];offset+=8;obj=request[offset:offset+size];offset+=size
        need(len(obj)==size and pin(obj)==row['object']and pin(units[name])==row['source']and size<=limits['object_bytes'],'whole64 source and object '+name);need(name not in objects,'unique complete object');objects[name]=obj
        need(row['fresh_compilation']==(name in('scan3920v1_00','scan3920v1_25')),'exact two compiler outputs');views.append(inspector.inspect(units[name],obj));rows.append({'name':name,'source':pin(units[name]),'object':pin(obj),'fresh_compilation':row['fresh_compilation']})
    need(offset==len(request)and len(objects)==64 and len(request)<=limits['link_bytes'],'complete64 link EOF and original cap')
    stack=inspector.longest(views);need(stack==report['complete64_stack']and stack['maximum_path_bytes']<=limits['stack_path_bytes'],'independent complete64 stack equality')
    processes=report['processes'];need([p['name']for p in processes]==['compiler_scan3920v1_00','compiler_scan3920v1_25','linker'],'exact three native processes')
    for p in processes:
        name=p['name'];need(p['exit_code']==0 and p['stdout_EOF']and p['stderr_EOF'],'complete original process outcomes')
        for field in('input','stdout','stderr'):need(pin(actual[name+'.'+field])==p[field],'whole original native stream')
        need(not actual[name+'.stderr'],'empty actual stderr')
        if name.startswith('compiler_'):
            unit=name[len('compiler_'):];need(actual[name+'.input']==units[unit]and actual[name+'.stdout']==objects[unit],'exact changed provider compiler streams')
    image=actual['heptatorch'];need(image==actual['linker.stdout']and pin(image)=={k:report['native'][k]for k in('bytes','sha256')}and len(image)==16773120 and len(image)<=limits['image_bytes'],'entire actual combined image and original16MiB cap')
    need(image[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<H',image,16)[0]==2,'actual executable ELF type')
    for name,size,sha in [('compiler',729088,'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'),('linker',450560,'9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322')]:need(pin(actual[name])==dict(bytes=size,sha256=sha),'full original native tool')
    need(all((pp/n).read_bytes()==b for n,b in source.items()),'all110 final whole reads')
    result=dict(schema='heptatorch.souget-view-cache.whole-transport-independent-reader.v1',status='PASS_COMPLETE_BUILD_BYTES_AND_STACK_ONLY',elapsed_seconds=time.monotonic()-start,complete_source_files=110,complete_source_bytes=33001299,complete_build_files=len(actual),captured_gzip=pin(compressed),decoded_tar=pin(decoded),transport_parts=reads,complete64_objects=rows,complete64_stack=stack,original14_limits=limits,actual_three_processes=processes,native=pin(image),image_headroom_bytes=limits['image_bytes']-len(image),native_processes_executed_by_reader=False,fresh65_qualification=None,machine64_CI_qualification=None,original3043_qualification=None)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('xb')as f:f.write(enc(result))
    need(a.output.read_bytes()==enc(result),'whole reader report');signal.alarm(0);print(json.dumps({'status':result['status'],'report':pin(enc(result)),'elapsed_seconds':result['elapsed_seconds']},sort_keys=True))
if __name__=='__main__':main()
