#!/usr/bin/env python3
"""Restore all published2732 local-source/cold originals and regenerate exact HIA."""
import argparse,base64,hashlib,importlib.util,io,json,lzma,os,stat,tarfile
from pathlib import Path

def need(value,rule):
    if not value:raise ValueError(rule)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    before=path.lstat();need(stat.S_ISREG(before.st_mode),'ordinary complete source')
    data=path.read_bytes();after=path.lstat()
    need((before.st_dev,before.st_ino,before.st_mode,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==
         (after.st_dev,after.st_ino,after.st_mode,after.st_size,after.st_mtime_ns,after.st_ctime_ns),'stable complete source read')
    return data
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
    a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--package',type=Path,required=True);a.add_argument('--output',type=Path,required=True);o=a.parse_args()
    o.output.mkdir(parents=True,exist_ok=False)
    raw_index=read(o.package/'archive-index.json');index=json.loads(raw_index)
    part_inputs={};encoded=[]
    for row in index['parts']:
        value=read(o.package/row['name']);need(pin(value)==row['identity'],'whole encoded archive part')
        part_inputs[row['name']]=pin(value);encoded.append(value)
    compressed=base64.b64decode(b''.join(encoded),validate=True)
    need(pin(compressed)==index['archive'],'complete decoded XZ identity')
    decoder=lzma.LZMADecompressor();tar=decoder.decompress(compressed)
    need(decoder.eof and not decoder.unused_data and pin(tar)==index['tar'],'complete XZ CRC/EOF and entire tar identity')
    records=index['files'];by_member={v['member']:v for v in records.values()}
    need(len(by_member)==len(records),'unique complete archive population')
    result={}
    with tarfile.open(fileobj=io.BytesIO(tar),mode='r:') as stream:
        members=stream.getmembers();need(len(members)==len(records) and {m.name for m in members}==set(by_member),'exact complete tar census')
        for member in members:
            expected=by_member[member.name]
            need(member.isfile() and member.name.startswith('originals/') and '..' not in Path(member.name).parts,'ordinary bounded archive member')
            value=stream.extractfile(member).read()
            need(pin(value)==expected['identity'] and member.mode==expected['mode'],'every complete member byte and permission mode')
            target=o.output/member.name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(value);target.chmod(member.mode)
            need(read(target)==value and stat.S_IMODE(target.stat().st_mode)==member.mode,'entire original restored byte and mode')
            result[expected['original_path']]=dict(path=str(target),**expected['identity'],mode=expected['mode'])
    def original(path):
        need(str(path) in result,'closed complete original path: '+str(path))
        return read(Path(result[str(path)]['path']))
    def document(path):return json.loads(original(path))
    root=index['candidate_root'];top=document(root+'/paired-v1/report.json')
    need(top['status']=='PASS_TYPED_CLONE_PAIRED_COLD_BUILD_ONLY' and top['functions']==2732
        and top['source']==index['source'] and top['native_sha256']==index['native']['sha256']
        and top['complete_products_identical'] and top['all_inputs_unchanged'] and top['complete_parent_inverse'], 'whole new local successful2732 paired cold report')
    for path,want in top['inputs'].items():need(pin(original(path))==want,'every current bound source/tool input')
    for item in top['child_reports'].values():need(pin(original(item['path']))=={k:item[k] for k in ('bytes','sha256')},'every whole current child report')
    products=0;native_processes=0;previous=None
    for label,build in top['builds'].items():
        need(build['units']==53 and len(build['artifacts'])==166,'all53 units and166 current products')
        current={name:pin(original(build['path']+'/'+name)) for name in build['artifacts']}
        need(current==build['artifacts'] and (previous is None or current==previous),'entire complete paired source/object/tool/link/ELF byte identities')
        previous=current;products+=len(current)
        report=document(build['path']+'/build.json')
        need(report['status']=='PASS_NATIVE_BUILD_ONLY' and not report['objects_reused'] and report['all_inputs_unchanged']
            and report['native_sha256']==index['native']['sha256'] and len(report['processes'])==54,'each original cold compiler/linker process population')
        for process in report['processes']:need(process['exit_code']==0,'every actual compiler/linker terminal exit0')
        native_processes+=len(report['processes'])
    need(len(top['processes'])==4,'all direct compose/partition/two-build coordinators')
    for process in top['processes']:
        need(process['exit_code']==0 and process['stdout_EOF'] and process['stderr_EOF'] and not process['timed_out'],'every current direct coordinator succeeded with complete EOF')
        directory=root+'/paired-v1/processes/'+process['stage']
        need(pin(original(directory+'/stdout.bin'))==process['stdout'] and pin(original(directory+'/stderr.bin'))==process['stderr'],'all full coordinator stream bytes')
    terminal=document(root+'/build-terminal.json')
    need(terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'],'whole local supervisory terminal')
    for stream in ('stdout','stderr'):need(pin(original(root+'/build.'+stream))==terminal[stream],'entire local supervisory streams')
    package=o.output/'regenerated-source';package.mkdir();tools=package/'tools';tools.mkdir()
    authored=root+'/source/tools/current_runtime/typed_clone_v4'
    for name in ('emit.py','compose.py','basis-hia-dsl.py','basis-source-checker.py','kernels.hepta','emission.json'):(tools/name).write_bytes(original(authored+'/'+name))
    parent=original(root+'/parent2696.hepta');(package/'parent2696.hepta').write_bytes(parent)
    emitter=load(tools/'emit.py','archive2732_full_emitter');kernels,emission=emitter.generate(parent)
    need(kernels.encode()==read(tools/'kernels.hepta') and emission==json.loads(read(tools/'emission.json')),'fresh complete original emitter agrees with every archived kernel byte')
    composer=load(tools/'compose.py','archive2732_full_composer');source,admission=composer.compose(package/'parent2696.hepta')
    need(pin(source)==index['source'] and source==original(root+'/paired-v1/composed/aggregate.hepta')
        and admission['complete_parent_inverse'] and admission['unchanged_parent_functions']==2681,'fresh full2696 inverse and every2732 source byte')
    (package/'aggregate.hepta').write_bytes(source)
    author=document(index['author_edits']);proof={}
    for name in ('emit','compose'):
        body=original(authored+'/'+name+'.py').decode()
        for edit in reversed(author[name]):
            need(body.count(edit['after'])==edit['count'],'complete2732 author inverse cardinality');body=body.replace(edit['after'],edit['before'])
        need(body.encode()==original(index['basis2724_root']+'/'+name+'.py'),'complete2724 authoring source recovered by reverse exact edits');proof[name]=pin(body.encode())
    mask=document(index['mask_spec']);old=original(index['observer_v1']);new=original(index['observer_v2'])
    need(old.count(mask['before'].encode())==mask['count']==1 and old.replace(mask['before'].encode(),mask['after'].encode())==new
        and new.count(mask['after'].encode())==1 and new.replace(mask['after'].encode(),mask['before'].encode())==old,'entire observer mask source forward and inverse without an HIA edit')
    for path,record in result.items():need(pin(read(Path(record['path'])))=={k:record[k] for k in ('bytes','sha256')},'all restored originals remain unchanged')
    need(read(o.package/'archive-index.json')==raw_index and all(pin(read(o.package/p))==v for p,v in part_inputs.items()),'whole transport package unchanged')
    report=dict(schema='heptatorch.typed-retain2732.complete-local-source-cold-restoration.v1',
        status='PASS_COMPLETE2732_LOCAL_SOURCE_COLD_AND_OBSERVER_INVERSE',source=index['source'],native=index['native'],
        originals=result,complete_original_files=len(result),complete_original_bytes=sum(v['bytes'] for v in result.values()),
        whole_parent_source_inverse=True,unchanged_original_functions=2681,changed_original_functions=15,
        native_products=products,native_compiler_linker_processes=native_processes,coordinators=4,
        complete_original_permission_modes=True,author_source_inverses=proof,mask_source_inverse=True,
        tensor_runtime_executed=False,torch_executed=False,runtime_qualified=False,
        original_desktop48_capture_retrieved=False,normal48_corrected_observer_executed=False,
        historical_runtime_qualifications_transferred=False)
    (o.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','source','native','complete_original_files','complete_original_bytes','native_products','native_compiler_linker_processes')},sort_keys=True))
if __name__=='__main__':main()
