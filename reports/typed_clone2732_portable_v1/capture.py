"""Package exact2732 independent-CI original inputs for a portable native cold build."""
import ast,hashlib,io,json,lzma,os,stat,struct,tarfile
from pathlib import Path

def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
def whole(path):
    before=path.lstat();need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),'ordinary original')
    raw=path.read_bytes();after=path.lstat()
    key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(key(before)==key(after) and len(raw)==before.st_size,'stable complete original')
    return raw,stat.S_IMODE(before.st_mode)
def replace(source,old,new,count=1):
    need(source.count(old)==count,'exact source derivation occurrence: '+old)
    return source.replace(old,new)

class WholeSourceBodies(dict):
    def __getitem__(self,name):
        return whole(dict.__getitem__(self,name))[0]

class HashedTarWriter:
    def __init__(self,stream):
        self.stream=stream;self.sha=hashlib.sha256();self.bytes=0
    def write(self,raw):
        self.sha.update(raw);self.bytes+=len(raw)
        return self.stream.write(raw)
    def flush(self):
        return self.stream.flush()

def main(inputs):
    candidate=Path(inputs['candidate'])
    root=Path(inputs['output'])
    root.mkdir(parents=True,exist_ok=False)
    package=root/'package';package.mkdir()
    inspection=inputs['inspection'];bodies=WholeSourceBodies();members={};originals={}
    original_names={row['path']:name for name,row in inputs['recovered_inputs'].items()}
    def add(name,path,expected=None):
        need(name not in members and not name.startswith('/') and '..' not in Path(name).parts,'unique relative member')
        raw,mode=whole(path);identity=pin(raw)
        if expected is not None:
            need(identity=={key:expected[key] for key in ('bytes','sha256')},'exact complete pinned original: '+name)
            if 'mode' in expected:need(mode==expected['mode'],'original recorded mode: '+name)
        need(str(path) in original_names,'every input comes from the completely verified independent CI artifact')
        bodies[name]=path;members[name]=dict(**identity,mode=mode,original_path=original_names[str(path)])
        originals[str(path)]=dict(**identity,mode=mode)
        return raw
    for name,identity in sorted(inspection['source_inventory'].items()):
        add('source/'+name,candidate/'source'/name,identity)
    supervisor=candidate/'source/tests/current_runtime_process.py'
    data,mode=whole(supervisor)
    need(dict(**pin(data),mode=mode)==dict(bytes=9586,
         sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523',mode=420)
         and bodies['source/tests/current_runtime_process.py']==data,
         'complete original process supervisor already present exactly once')
    source_pin=dict(bytes=9043306,sha256='42f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea')
    native_pin=dict(bytes=10448896,sha256='db4350607cae8c26f327fd92186af41de16ede6717f213f7c343e0ff26c743df')
    add('runtime/aggregate.hepta',candidate/'paired-v1/composed/aggregate.hepta',source_pin)
    first=candidate/'paired-v1/native-first';second=candidate/'paired-v1/native-second';products={}
    first_names={p.relative_to(first).as_posix() for p in first.rglob('*') if p.is_file()}
    second_names={p.relative_to(second).as_posix() for p in second.rglob('*') if p.is_file()}
    need(first_names==second_names and len(first_names)==167,'both complete original cold product populations')
    for name in sorted(first_names):
        data=add('native/'+name,first/name)
        if name=='build.json':continue
        other,mode=whole(second/name)
        need(other==data and mode==members['native/'+name]['mode'],'every original paired cold product byte and mode')
        originals[str(second/name)]=dict(**pin(other),mode=mode)
        products[name]=pin(data)
    need(len(products)==166 and products['heptatorch']==native_pin and products['runtime.hepta']==source_pin,'all 166 actual products')
    for name in ('paired-v1/report.json','paired-v1/source/partition.json','paired-v1/native-first/build.json','paired-v1/native-second/build.json'):
        expected=inspection.get(name,{}).get('identity')
        add('evidence/'+name,candidate/name,expected)
    for folder in ('paired-v1/composed','paired-v1/processes'):
        for path in sorted((candidate/folder).rglob('*')):
            if path.is_file() and path.name!='aggregate.hepta':
                add('evidence/'+path.relative_to(candidate).as_posix(),path)
    first_build=json.loads(bodies['native/build.json'])
    second_build=json.loads(bodies['evidence/paired-v1/native-second/build.json'])
    for build in (first_build,second_build):
        need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['all_inputs_unchanged']
             and build['functions']==2732 and build['units_planned']==53
             and build['source_sha256']==source_pin['sha256'] and build['native_sha256']==native_pin['sha256'],
             'exact actual paired build identities')
        need(len(build['processes'])==54 and all(p['started'] and p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF'] and p['stderr_bytes']==0 and not p.get('timed_out') for p in build['processes']),'all108 actual native process terminals')
    paired=json.loads(bodies['evidence/paired-v1/report.json'])
    need(paired['status']=='PASS_TYPED_CLONE_PAIRED_COLD_BUILD_ONLY' and paired['complete_products_identical']
         and paired['all_inputs_unchanged'] and not paired['runtime_qualified']
         and not paired['parent_runtime_qualification_transferred'],'complete paired qualification remains build only')
    compiler=products['toolchain/stack-module-compiler'];linker=products['toolchain/stack-linker-session']
    need(compiler==dict(bytes=729088,sha256='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f')
         and linker==dict(bytes=450560,sha256='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'),'exact original native toolchain')
    elf=bodies['native/heptatorch'];header=struct.unpack_from('<16sHHIQQQIHHHHHH',elf)
    need(header[0][:6]==b'\x7fELF\x02\x01' and header[1]==2 and header[2]==62 and header[9]==56,'whole static Linux x86_64 ELF')
    ph=[list(struct.unpack_from('<IIQQQQQQ',elf,header[5]+i*header[9])) for i in range(header[10])]
    need(not any(p[0] in (2,3) for p in ph),'no dynamic loader dependencies')
    need(len(members)==244 and sum(v['bytes'] for v in members.values())==67085975,
         'whole frozen2732 build capsule input population')
    with lzma.open(package/'payload.tar.xz','wb',preset=6) as compressed:
        writer=HashedTarWriter(compressed)
        with tarfile.open(fileobj=writer,mode='w|',format=tarfile.USTAR_FORMAT) as tar:
            for name in sorted(members):
                raw=bodies[name]
                need(pin(raw)=={k:members[name][k] for k in ('bytes','sha256')},'stable complete archive source')
                item=tarfile.TarInfo(name);item.size=len(raw);item.mode=members[name]['mode']
                item.uid=item.gid=item.mtime=0;item.uname=item.gname=''
                tar.addfile(item,io.BytesIO(raw))
        tar_pin=dict(bytes=writer.bytes,sha256=writer.sha.hexdigest())
    packed=(package/'payload.tar.xz').read_bytes()
    need(tar_pin==dict(bytes=67266560,sha256='e2ec5ca17d9d169cb0a25435238dd941d20f4e46193280dc501b9272ee93f767'),
         'whole current tar equals the previously captured complete2732 capsule')
    decoded=lzma.LZMADecompressor();observed=decoded.decompress(packed)
    need(decoded.eof and not decoded.unused_data and pin(observed)==tar_pin,'complete archive EOF and bytes')
    del observed
    manifest=dict(schema='heptatorch.typed-clone2732.portable-native-capsule.v1',
        status='COMPLETE_ACTUAL_TYPED_CLONE2732_BUILD_CAPSULE',source=source_pin,native=native_pin,
        functions=2732,units=53,compiler=compiler,linker=linker,members=members,native_products=products,
        archive=dict(path='payload.tar.xz',xz=pin(packed),tar=tar_pin),
        ELF=dict(class_bits=64,endian='little',machine='x86_64',type='ET_EXEC',PT_DYNAMIC=False,PT_INTERP=False,program_headers=ph),
        complete_original_paired_build=pin(bodies['evidence/paired-v1/report.json']),
        both_original_cold_product_inventories_identical=True,original_native_processes=108,
        historical_source_lineage_replay='Whole2696/2721/2722/2724/2732 source, paired cold builds, original failures and normal lifecycle records remain preserved separately. This capsule rebuilds only frozen2732 from its included project files.',
        source_profile='Explicit Intel L9 sqrt and shared VML math profile inherited from common2662; no automatic CPU dispatch.',
        independent_CI_qualified=False,runtime_qualified=False,prior_numeric_qualifications_transferred=False,
        default_image_promoted=False,coverage_registry_promoted=False,full_pytorch_rewrite_complete=False)
    manifest_raw=encoded(manifest);(package/'capsule-manifest.json').write_bytes(manifest_raw)
    original_manifest='1c39848abb15871d90f6e7d3421dbf6a725a91004dabed264b6c751badd9fe2e'
    changes={};scripts={}
    for name,field in [('restore.py','basis_restore'),('rebuild.py','basis_rebuild')]:
        text=inputs[field];edits=[]
        def change(old,new,count=1):
            nonlocal text
            text=replace(text,old,new,count);edits.append(dict(before=old,after=new,count=count))
        change(original_manifest,pin(manifest_raw)['sha256'])
        change('MANIFEST_BYTES = 97503','MANIFEST_BYTES = '+str(len(manifest_raw)))
        change('clone2696','typed-clone2732',text.count('clone2696'))
        if name=='rebuild.py':
            change("'clone-view-release2696-v1'","'typed-clone2732-v1'")
            change("'hiacrelease'","'hiatclone'")
            change("partition['functions']==2696 and partition['units_planned']==53",
                   "partition['functions']==2732 and partition['units_planned']==53")
            change('functions=2696,units=53','functions=2732,units=53')
        inverse=text
        for row in reversed(edits):inverse=replace(inverse,row['after'],row['before'],row['count'])
        need(inverse==inputs[field],'complete unmodified2696 predecessor source reconstructed')
        ast.parse(text);(package/name).write_text(text);scripts[name]=text
        (package/('basis-'+name)).write_text(inputs[field])
        changes[name]=dict(original=pin(inputs[field].encode()),current=pin(text.encode()),edits=edits,complete_predecessor_inverse=True)
    workflow=inputs['basis_workflow'];workflow_edits=[]
    for old,new,count in [
        ('clone2696','typed-clone2732',workflow.count('clone2696')),
        ('clone_view_release2696_v1','typed_clone2732_v1',workflow.count('clone_view_release2696_v1')),
        ('97503',str(len(manifest_raw)),1),(original_manifest,pin(manifest_raw)['sha256'],1),
        ('all 234 original capsule files','all '+str(len(members))+' original capsule files',1)]:
        workflow=replace(workflow,old,new,count);workflow_edits.append(dict(before=old,after=new,count=count))
    inverse=workflow
    for row in reversed(workflow_edits):inverse=replace(inverse,row['after'],row['before'],row['count'])
    need(inverse==inputs['basis_workflow'],'whole original successful2696 workflow recovered')
    changes['workflow']=dict(original=pin(inputs['basis_workflow'].encode()),current=pin(workflow.encode()),edits=workflow_edits,complete_predecessor_inverse=True)
    (package/'hia-typed-clone2732-portable.yml').write_text(workflow)
    (package/'portable-source-derivation.json').write_bytes(encoded(changes))
    (package/'basis-hia-clone2696-portable.yml').write_text(inputs['basis_workflow'])
    for path,identity in originals.items():
        raw,mode=whole(Path(path));need(dict(**pin(raw),mode=mode)==identity,'every complete original unchanged after packaging')
    report=dict(status='PASS_COMPLETE2732_PORTABLE_INPUT_CAPSULE',members=len(members),native_products=166,
        all_originals_unchanged=True,all_source_derivations_invertible=True,manifest=pin(manifest_raw),archive=pin(packed),
        source=source_pin,native=native_pin,originals=originals,functions=2732,units=53,
        fresh_cold_build_executed=False,independent_CI_qualified=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
    (root/'capture-report.json').write_bytes(encoded(report))
    print(json.dumps({k:report[k] for k in ('status','members','native_products','manifest','archive','functions','units')}),flush=True)

def current_inputs():
    import argparse
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--candidate',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--input-map',type=Path,required=True)
    parser.add_argument('--basis',type=Path,required=True)
    args=parser.parse_args()
    candidate=args.candidate.resolve(strict=True)
    recovered=json.loads(args.input_map.read_bytes())
    for original,row in recovered.items():
        raw,mode=whole(Path(row['path']))
        need(dict(**pin(raw),mode=mode)=={k:row[k] for k in ('bytes','sha256','mode')},'complete independent CI input before packaging')
    inventory={}
    for path in sorted((candidate/'source').rglob('*')):
        need(not path.is_symlink(),'ordinary source path')
        if path.is_file():
            raw,mode=whole(path);inventory[path.relative_to(candidate/'source').as_posix()]=dict(**pin(raw),mode=mode)
    inspection=dict(source_inventory=inventory)
    for name in ('paired-v1/report.json','paired-v1/source/partition.json','paired-v1/native-first/build.json','paired-v1/native-second/build.json'):
        raw,mode=whole(candidate/name);inspection[name]=dict(identity=dict(**pin(raw),mode=mode))
    templates={}
    for field,name,size,digest in [
        ('basis_restore','restore.py',4314,'0d868bf4e3658e2e4b2b68ad745ccca6ee262dfaa7e39d94ff3274db8a8d1eee'),
        ('basis_rebuild','rebuild.py',8097,'52dd2cb90043ebae47f17b5cab6c294fa47d434fe2ae98d843f367583f7b061f'),
        ('basis_workflow','hia-clone2696-portable.yml',4169,'0354c03fefbaa4587321c3a2d4c9df1c086a4b3503e3b2bcab0df4a661e9bfbd')]:
        raw,mode=whole(args.basis/name);need(pin(raw)==dict(bytes=size,sha256=digest),'whole original2696 portable script')
        templates[field]=raw.decode()
    return dict(inspection=inspection,candidate=str(candidate),output=str(args.output.absolute()),recovered_inputs=recovered,**templates)

if __name__=='__main__':
    main(current_inputs())
