#!/usr/bin/env python3
"""Restore and admit a fixed3478 SOURCE_ONLY closure; never execute native code."""
import argparse,hashlib,importlib.util,io,json,lzma,sys,tarfile,traceback
from pathlib import Path

def need(value,message):
    if not value:raise AssertionError(message)

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def bootstrap(package,expected):
    need(package.resolve(strict=True)==package,'canonical producer directory')
    raw=(package/'inputs.json').read_bytes()
    need(type(expected)is str and len(expected)==64 and hashlib.sha256(raw).hexdigest()==expected,'whole caller-pinned input lock')
    lock=json.loads(raw)
    need(lock['schema']=='heptatorch.portable3478.source-input-lock.v1'and lock['profile']=='SOURCE_ONLY','explicit source-only profile')
    need(set(lock['producer_inputs'])=={'materialize.py','common.py','admission.py'},'entire producer closure')
    for name,want in lock['producer_inputs'].items():
        path=package/name
        need(path.resolve(strict=True)==path and not path.is_symlink()and path.stat().st_nlink==1,'canonical producer')
        need(pin(path.read_bytes())=={k:want[k]for k in('bytes','sha256')},'whole fixed producer '+name)
    spec=importlib.util.spec_from_file_location('portable3478_whole_custody',package/'common.py')
    C=importlib.util.module_from_spec(spec);sys.modules[spec.name]=C;spec.loader.exec_module(C)
    C.need(C.same(C.parse_json(raw),lock),'strict JSON lock')
    producers={name:C.read(package/name,want,0o644)[1]for name,want in lock['producer_inputs'].items()}
    producers['inputs.json']=C.read(package/'inputs.json',pin(raw),0o644)[1]
    producers['capsule-manifest.json']=C.read(package/'capsule-manifest.json',lock['manifest'],0o644)[1]
    return lock,C,producers

def restore(package,output,lock,C):
    parts=lock['ordered_parts'];C.need(type(parts)is list and parts,'ordered capsule parts')
    packed=bytearray();physical={};offset=0
    for index,row in enumerate(parts):
        C.need(type(row['index'])is int and row['index']==index and type(row['offset'])is int and row['offset']==offset,'complete contiguous part order')
        C.relative(row['path']);raw,actual=C.read(package/row['path'],row,0o644)
        C.need(C.git(raw)==row['git_blob'],'whole immutable Git part identity')
        physical[row['path']]=actual;packed.extend(raw);offset+=len(raw)
    C.need(C.same(C.pin(packed),lock['archive']),'entire fixed compressed capsule')
    expected=lock['uncompressed_tar'];C.need(type(expected['bytes'])is int and expected['bytes']>0,'fixed bounded TAR extent')
    decoder=lzma.LZMADecompressor();full=decoder.decompress(packed,max_length=expected['bytes']+1)
    C.need(decoder.eof and not decoder.unused_data and C.same(C.pin(full),expected),'XZ CRC, exact EOF and whole TAR bytes')
    source=output/'source';source.mkdir(exist_ok=False);last=0;restored={}
    with tarfile.open(fileobj=io.BytesIO(full),mode='r:')as archive:
        members=archive.getmembers();names=[m.name for m in members]
        C.need(len(names)==len(set(names))and names.count('capsule-manifest.json')==1,'complete unique member population')
        mr=archive.extractfile('capsule-manifest.json').read();C.need(C.same(C.pin(mr),lock['manifest']),'whole capsule manifest pin')
        outside,_=C.read(package/'capsule-manifest.json',lock['manifest'],0o644);C.need(outside==mr,'entire embedded/external manifest equality')
        manifest=C.parse_json(mr)
        C.need(manifest['schema']=='heptatorch.portable3478.complete-source-capsule.v1'and manifest['profile']=='SOURCE_ONLY','source capsule scope')
        C.need(type(lock['file_count'])is int and len(manifest['files'])==lock['file_count']and set(names)==set(manifest['files'])|{'capsule-manifest.json'},'exact whole file population')
        C.need(C.same(manifest['original33_inputs'],lock['original33_inputs'])and C.same(manifest['source_roles'],lock['source_roles']),'full original role equality')
        for member in members:
            C.relative(member.name);C.need(member.isfile()and not member.linkname and not member.pax_headers,'canonical regular source members only')
            body=archive.extractfile(member).read();C.need(len(body)==member.size,'whole member extent');last=max(last,member.offset_data+(member.size+511)//512*512)
            if member.name=='capsule-manifest.json':continue
            want=manifest['files'][member.name]
            C.need(type(want['mode'])is int and type(want['bytes'])is int and C.same({**C.pin(body),'mode':member.mode},{k:want[k]for k in('bytes','sha256','mode')})and C.git(body)==want['git_blob'],'whole source bytes, mode and Git identity')
            restored[member.name]=C.save(source/member.name,body,member.mode)
        tail=full[last:];C.need(len(tail)>=1024 and len(tail)%512==0 and not any(tail),'whole canonical TAR EOF padding')
    C.need(sum(x['bytes']for x in restored.values())==lock['raw_bytes']==manifest['bytes'],'entire source byte census')
    C.need(C.same(C.census(source,manifest['files']),restored),'complete new physical population readback')
    C.save(output/'source-manifest.json',mr)
    result={'schema':'heptatorch.portable3478.restoration.v1','profile':'SOURCE_ONLY','status':'PASS_COMPLETE_NEW_SOURCE_PHYSICAL_RESTORATION_ONLY','capsule':C.pin(packed),'full_tar':C.pin(full),'manifest':C.pin(mr),'fixed_part_inputs':physical,'new_actual_files':restored,'historical_physical_identifiers_transferred':False,'retained_tools_recompiled':False,'compiler_or_native_or_Torch_executed':False}
    C.save(output/'restoration.json',C.json_bytes(result))
    return source,manifest,result

def materialize(package,output,expected_lock_sha256):
    package=Path(package);output=Path(output);lock,C,producers=bootstrap(package,expected_lock_sha256)
    C.need(output.is_absolute()and not output.exists()and not output.is_symlink(),'new independent output root')
    C.need(output.parent.resolve(strict=True)==output.parent,'canonical existing parent')
    output.mkdir(exist_ok=False);attempts=C.source_only_audit()
    try:
        source,manifest,restoration=restore(package,output,lock,C)
        reader=C.module(package/'admission.py','portable3478_independent_source_admission')
        result=reader.admit(source,lock,manifest,output,C)
        result['restoration_report']=C.read(output/'restoration.json')[1];result['producer_inputs']=producers
        C.need(not attempts,'no native, compiler, Torch or network execution attempted');result['forbidden_execution_attempts']=attempts
        for name,row in producers.items():C.need(C.same(C.read(package/name,row,row['mode'])[1],row),'whole producer identity unchanged')
        for name,row in restoration['fixed_part_inputs'].items():C.need(C.same(C.read(package/name,row,row['mode'])[1],row),'whole capsule parts unchanged')
        C.save(output/'report.json',C.json_bytes(result));return result
    except BaseException:
        C.save(output/'failure.json',C.json_bytes({'schema':'heptatorch.portable3478.failure.v1','profile':'SOURCE_ONLY','status':'FAIL_SOURCE_MATERIALIZATION_OR_ADMISSION','traceback':traceback.format_exc(),'forbidden_execution_attempts':attempts,'native_or_runtime_qualification':None}))
        raise

def main():
    p=argparse.ArgumentParser(allow_abbrev=False,description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--expected-lock-sha256',required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'Python -I -S -B and active assertions')
    result=materialize(Path(__file__).resolve().parent,a.output,a.expected_lock_sha256)
    print(json.dumps({k:result[k]for k in('profile','status','source','functions','complete_source_input_count','materialized_units','compiler_executed','native_application_executed','Torch_executed','qualification_transferred')},sort_keys=True),flush=True)

if __name__=='__main__':main()
