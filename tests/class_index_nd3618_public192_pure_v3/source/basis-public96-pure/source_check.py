"""Admit the whole independent public replay and unchanged producer source."""
import argparse,ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary entire pure source')
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'whole stable pure source');return b
def module(p,name):
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def inverse(old,new,row):
    need(pin(old)==row['original'] and pin(new)==row['derived'] and row['whole_original_inverse'] is True,'entire pure admission source inverse')
    text=old.decode()
    for e in row['edits']:
        need(text.count(e['before'])==e['count'],'whole pure source forward edit count');text=text.replace(e['before'],e['after'])
    need(text.encode()==new,'entire derived pure source')
    for e in reversed(row['edits']):
        need(text.count(e['after'])==e['count'],'whole pure source reverse edit count');text=text.replace(e['after'],e['before'])
    need(text.encode()==old,'every original pure source byte recovered')
def verify(root,baseline_output):
    root=Path(root);need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete pure source gate')
    files={}
    for p in sorted(root.rglob('*')):
        need(not p.is_symlink(),'no indirect pure source entry')
        if p.is_dir():continue
        files[p.relative_to(root).as_posix()]=read(p)
    manifest=json.loads(files['source-manifest.json'])
    need(manifest['schema']=='heptatorch.weighted-nll-nan3595.public96-pure-source-manifest.v1','explicit independent pure public scope')
    def locked(candidate):
        need(set(candidate)==set(manifest['files'])|{'source-manifest.json'},'complete pure source population')
        for name,want in manifest['files'].items():need(pin(candidate[name])==want,'whole pure source '+name)
        for name,b in candidate.items():
            if name.endswith('.py'):ast.parse(b)
    locked(files)
    for name,basis,record in (('basis-native-admission-v2.py','basis-native-admission-v1.py','native-admission-inverse-v2.json'),
                               ('basis-source-check-v2.py','basis-source-check-v1.py','source-check-inverse-v2.json'),
                               ('native_admission.py','basis-native-admission-v2.py','native-admission-inverse-nan3595.json'),
                               ('source_check.py','basis-source-check-v2.py','source-check-inverse-nan3595.json')):
        inverse(files[basis],files[name],json.loads(files[record]))
    for name,basis,record in (('producer-bootstrap.py','producer-basis-bootstrap.py','producer-bootstrap-inverse.json'),
                               ('producer-file-dispatch.py','producer-basis-file-dispatch.py','producer-file-dispatch-inverse.json')):
        inverse(files[basis],files[name],json.loads(files[record]))
    need(pin(files['producer-bootstrap.py'])==dict(bytes=6559,sha256='23e925e74ed6e36ce91e2374f893ecd202b0103a38878e52b500dede8d28ff04') and
         pin(files['producer-file-dispatch.py'])==dict(bytes=1837,sha256='3ebf6917b7634607cb8984cc75dbcdfcb54642b34dad518d1f5f4006030ac368'),
         'entire staged original controller and original native file dispatcher')
    def previous(name):
        if name.startswith('execution-source/'):
            relative=name[len('execution-source/'):]
            prefix='execution-source/'
            if prefix+'basis-public96-v1/'+relative in files:return files[prefix+'basis-public96-v1/'+relative]
            if relative.startswith('joint-source/'):return files[prefix+'joint-source/basis-native3595/'+relative[len('joint-source/'):]]
            return files[name]
        return files[{'native_admission.py':'basis-native-admission-v2.py','source_check.py':'basis-source-check-v2.py',
                      'source-manifest.json':'basis-pure-source-manifest-v2.json'}.get(name,name)]
    whole_v2=files['basis-pure-source-manifest-v2.json']
    need(pin(whole_v2)==dict(bytes=18231,sha256='8c26c261cd70eca9bde1d3df2948cb00a1f8195327d4bc9ab47a55426a776b2b'),'entire previous108 pure source manifest')
    original_v2=json.loads(whole_v2)
    need(len(original_v2['files'])==107,'all complete previous108 pure sources')
    for name,want in original_v2['files'].items():need(pin(previous(name))==want,'every complete previous pure source '+name)
    original_manifest=files['basis-source-manifest-v1.json']
    need(pin(original_manifest)==dict(bytes=17484,sha256='8d57f046fb34c5bf2d11339456be1cfe696c99f392eb557206e5e74e181997cc'),'whole original103 source manifest')
    original=json.loads(original_manifest)
    need(len(original['files'])==102,'entire original103 source population')
    for name,want in original['files'].items():
        old_name={'native_admission.py':'basis-native-admission-v1.py','source_check.py':'basis-source-check-v1.py'}.get(name,name)
        need(pin(previous(old_name))==want,'every whole predecessor source recovered '+name)
    need(pin(files['audit_guard.py'])==dict(bytes=686,sha256='6e29a93a7dae1827809f7ac2a6b4c76b1dedd0ff27d80847256a2870df2ae849'),'entire original no-process no-Torch audit guard')
    derivation=json.loads(files['traffic-replay-derivation.json']);basis=files['execution-source/basis-public48/compare.py']
    need(pin(basis)==derivation['original_file'],'whole prior public comparison source')
    text=basis.decode();tree=ast.parse(text);nodes=[n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='decode_saved_frames']
    need(len(nodes)==1,'one complete original public decoder');decoder=ast.get_source_segment(text,nodes[0])
    need(pin(decoder.encode())==derivation['entire_function'] and derivation['whole_original_decoder_unchanged'] is True and
         (derivation['header']+decoder+derivation['footer']).encode()==files['traffic_replay.py'] and
         pin(files['traffic_replay.py'])==derivation['derived'],'whole unchanged decoder and complete replay derivation')
    for name in ('traffic_replay.py','native_admission.py','pure.py'):
        need(not any(t in files[name] for t in (b'/proc/',b'process_vm_',b'ptrace',b'ctypes',b'subprocess.Popen(',b'os.system(',b'os.fork(')),
             'pure source cannot inspect process memory or start a process')
    execution=module(root/'execution-source/source_check.py','public96_pure_frozen_producer_source')
    actual=execution.verify(root/'execution-source',baseline_output)
    need(actual['status']=='PASS_COMPLETE_PUBLIC96_SOURCE_AND_ORIGINAL_LITERAL_PLAN' and actual['cases']==96 and actual['cycles']==192 and actual['snapshots']==1602 and
         actual['public_fields']==12 and actual['whole_original_fixed_reference_preserved'] is True and
         actual['original_fourteen_field_qualification'] is False,'whole original public producer source gate and plan')
    controls=[]
    for name in ('traffic_replay.py','native_admission.py','pure.py','audit_guard.py','traffic-replay-derivation.json',
                 'execution-source/driver.py','execution-source/compare.py','execution-source/fixed_reference_admission.py',
                 'execution-source/cases.json','execution-source/image_admission.py',
                 'producer-bootstrap.py','producer-file-dispatch.py','producer-config-derivation.json'):
        damaged=dict(files);damaged[name]+=b'\n'
        try:locked(damaged)
        except ValueError:controls.append(dict(file=name,status='REJECTED'))
        else:raise ValueError('whole pure source corruption admitted')
    for name,b in files.items():need(read(root/name)==b,'every pure source byte unchanged after full source controls')
    return dict(schema='heptatorch.weighted-saved3595.public96-pure-source-admission.v2',status='PASS_COMPLETE_PUBLIC96_PURE_SOURCE_ONLY',
        inputs={n:pin(b) for n,b in files.items()},complete_public_producer_source_gate=actual,source_corruption_controls=controls,
        whole_original_public_decoder=derivation['entire_function'],whole_original_pure_audit_guard=pin(files['audit_guard.py']),
        cases=96,cycles=192,snapshots=1602,compared_fields=19224,public_tensor_fields=12,
        native_executed=False,Torch_executed=False,process_memory_accessed=False,numerical_qualification_granted=False,
        original_fourteen_field_qualification=False,original_fixed_reference_unchanged=True)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    result=verify(HERE,Path(str(a.report)+'.public48.json'))
    with a.report.open('x') as f:f.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','cases','cycles','snapshots','compared_fields')}),flush=True)
if __name__=='__main__':main()
