"""Check complete frozen source and the unchanged normal96 public command plan."""
import argparse,ast,hashlib,importlib.util,json,math,stat,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PLAN=dict(bytes=67335,sha256='ba65e44e9eb033af4f8e091b655119329ef17ffefcfeaac04c268087da27d6bd')
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary whole frozen source')
    raw=p.read_bytes();z=p.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable whole frozen source');return raw
def module(p,name):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def inverse(old,new,row):
    need(pin(old)==row['original'] and pin(new)==row['derived'] and row['whole_original_inverse'] is True,'complete source inverse identities')
    text=old.decode()
    for e in row['edits']:
        need(text.count(e['before'])==e['count'],'complete source forward edit count');text=text.replace(e['before'],e['after'])
    need(text.encode()==new,'complete source forward derivation')
    for e in reversed(row['edits']):
        need(text.count(e['after'])==e['count'],'complete source reverse edit count');text=text.replace(e['after'],e['before'])
    need(text.encode()==old,'every original source byte recovered')
def function(raw,name):
    text=raw.decode();items=[n for n in ast.walk(ast.parse(text)) if isinstance(n,ast.FunctionDef) and n.name==name]
    need(len(items)==1,'one complete function '+name);return ast.get_source_segment(text,items[0])
def verify(root,baseline_output):
    root=Path(root);need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source-only check')
    files={}
    for p in sorted(root.rglob('*')):
        need(not p.is_symlink(),'no indirect source entry')
        if p.is_dir():continue
        files[p.relative_to(root).as_posix()]=read(p)
    manifest=json.loads(files['source-manifest.json'])
    need(manifest['schema']=='heptatorch.weighted-nll-nan3595.public96-source-manifest.v1','explicit independent public scope')
    def locked(candidate):
        need(set(candidate)==set(manifest['files'])|{'source-manifest.json'},'entire current source population')
        for n,w in manifest['files'].items():need(pin(candidate[n])==w,'entire source '+n)
        for n,b in candidate.items():
            if n.endswith('.py'):ast.parse(b)
    locked(files)
    prior_manifest=json.loads(files['basis-public96-v1/source-manifest.json'])
    old_files={}
    for name,wanted in prior_manifest['files'].items():
        if 'basis-public96-v1/'+name in files:raw=files['basis-public96-v1/'+name]
        elif name.startswith('joint-source/'):raw=files['joint-source/basis-native3595/'+name[len('joint-source/'):]]
        else:raw=files[name]
        need(pin(raw)==wanted,'every complete original95 source member retained '+name);old_files[name]=raw
    need(len(old_files)+1==95,'all original independent public96 sources')
    old_native=json.loads(files['basis-public96-v1/native-source-manifest.json'])
    for name,wanted in old_native['files'].items():need(pin(old_files[name])==wanted,'entire original public native manifest')
    for name,row in json.loads(files['image-successor-inverses.json']).items():inverse(files['basis-public96-v1/'+name],files[name],row)
    inverse(files['basis-public96-v1/source_check.py'],files['source_check.py'],json.loads(files['source-check-successor-inverse.json']))
    plan=json.loads(files['cases.json']);cfg=json.loads(files['config.json'])
    need(pin(files['cases.json'])==PLAN and plan['expected_case_count']==len(plan['cases'])==96 and plan['expected_cycle_count']==192 and plan['expected_snapshot_count']==1602 and plan['expected_outputs_computed'] is False,'entire preexisting96 plan unchanged')
    need(len(plan['fixtures'])==16 and len(plan['original_tensor_fields'])==14,'entire original reference field and fixture population')
    for s in plan['cases']:
        need(s['lifecycle']=='normal' and not s['expect_forward_error'] and not s['expect_backward_error'] and s['cycles']==2 and s['entry']=='weighted_version2' and s['kernel'] in ('nll','ce') and s['reduction'] in (0,1,2),'original normal forward and two successful backward calls')
    need(cfg['cases']==96 and cfg['cycles']==192 and cfg['snapshots']==1602 and cfg['public_fields']==12 and cfg['original_fourteen_field_qualification'] is False and cfg['process_memory_access_permitted'] is False and cfg['new_reference_collection_permitted'] is False,'separate public qualification and unchanged fixed reference')
    bases={'public_wire.py':'basis-public48/native/public_wire.py','driver.py':'basis-normal96-driver.py','compare.py':'basis-normal96-compare.py','run_native.py':'basis-public48/native/run_native.py'}
    inverses=[]
    for name,basis in bases.items():
        row=json.loads(files[name+'.inverse.json']);inverse(files[basis],files[name],row);inverses.append(dict(file=name,edits=len(row['edits']),original=row['original'],derived=row['derived']))
    for name in ('command','gradients','drop','full_inputs','failure'):
        need(function(files['driver.py'],name)==function(files['basis-normal96-driver.py'],name),'unchanged complete public command helper '+name)
    for name in ('eq','group'):need(function(files['compare.py'],name)==function(files['basis-normal96-compare.py'],name),'unchanged complete exact comparison '+name)
    need(files['driver.py'].count(b'for name in sorted(watched):')==3 and b'for cycle in range(spec["cycles"])' in files['driver.py'] and b'op=57 if cycle==0 else 58' in files['driver.py'],'same normal operation ordering')
    for name in ('driver.py','public_wire.py','native.py','image_admission.py','public_image_prefix.py'):
        need(not any(t in files[name] for t in (b'/proc/',b'process_vm_',b'ptrace',b'ctypes',b'module("memory")',b'module("lifetime")',b'module("owner_client")')),'public-only executable source '+name)
    prefix=json.loads(files['public_image_prefix.derivation.json']);original=files['basis-public48/native/native.py']
    text=original.decode();need(pin(original)==prefix['original_file'] and text.count(prefix['start'])==text.count(prefix['end'])==1,'whole public48 admission basis')
    region=text[text.index(prefix['start']):text.index(prefix['end'])]
    need(pin(region.encode())==prefix['exact_region'] and (prefix['header']+region+prefix['footer']).encode()==files['basis-public96-v1/public_image_prefix.py'],'complete unchanged public48 image admission prefix')
    I=module(root/'image_admission.py','public96_source_current_image_identity')
    need(cfg['source']==I.SOURCE and cfg['native']==I.NATIVE and cfg['pair']==I.PAIR,'exact current source/native/pair identities')
    G=module(root/'joint-source/compose.py','public96_source_complete_composer_inputs')
    need(len(G.source_inputs())==17,'all current composer and checker inputs')
    V=module(root/'joint-source/verify_build.py','public96_source_original_build_inverses');V.main()
    prior=module(root/'basis-public48/source_check.py','public96_whole_previous_public48_source_gate')
    argv=sys.argv
    try:sys.argv=[str(root/'basis-public48/source_check.py'),'--output',str(baseline_output)];prior.main()
    finally:sys.argv=argv
    oldproof=json.loads(read(baseline_output));need(oldproof['status']=='PASS_FROZEN_SOURCE_AND_LITERAL_APPLICATION_MATRIX' and oldproof['complete_thirty_file_predecessor_inverse'] is True and oldproof['original_resource_limits_unchanged'] is True,'entire prior public source gate executed')
    W=module(root/'public_wire.py','public96_source_public_transport')
    D=module(root/'driver.py','public96_source_public_plan_driver')
    W=D.WIRE
    oldcreate=function(files['basis-normal96-observer.py'],'create');ns=dict(struct=struct,need=need)
    exec(compile(oldcreate,'<entire-original-public-constructor>','exec'),ns)
    class Capture:
        def __init__(self):self.frames=[];self.wire=W;self.next=1
        def issue(self,body,label):
            self.frames.append(body);value=self.next;self.next+=1
            return 0,[dict(opcode=97,value=value,payload=b'')]
        def one(self,command):
            self.frames.append(W.packet([command]));value=self.next;self.next+=1
            return dict(opcode=command[0],value=value,payload=b'')
    controls=[]
    descriptions=[(name+'/'+role,f[role]) for name,f in plan['fixtures'].items() for role in ('input','target','weight')]
    descriptions +=[(s['name']+'/seed',s['seed']) for s in plan['cases']]
    for name,description in descriptions:
        old,new=Capture(),Capture();a=ns['create'](old,description);b=D.NormalSession.create(new,description)
        need(a==b and old.frames==new.frames,'all original factory/view bytes and handle ordering '+name)
        controls.append(dict(name=name,frames=len(new.frames),all_original_command_bytes_equal=True))
    negatives=[]
    for name in ('driver.py','public_wire.py','compare.py','image_admission.py','public_image_prefix.py','config.json','cases.json','native.py','run_native.py','fixed_reference_admission.py','reference-lock.json','joint-source/compose.py'):
        damaged=dict(files);damaged[name]+=b'\n'
        try:locked(damaged)
        except ValueError:negatives.append(dict(name=name,status='REJECTED'))
        else:raise ValueError('corrupted source admitted')
    for name,raw in files.items():need(read(root/name)==raw,'entire source reread unchanged')
    return dict(schema='heptatorch.weighted-saved3595.public96-source-admission.v1',status='PASS_COMPLETE_PUBLIC96_SOURCE_AND_ORIGINAL_LITERAL_PLAN',
        source_inputs={n:pin(b) for n,b in files.items()},cases=96,cycles=192,snapshots=1602,public_fields=12,
        complete_source_inverses=inverses,complete_original_public48_source_gate=oldproof,all_original_factory_controls=controls,
        source_corruption_controls=negatives,normal_commands_and_plan_unchanged=True,whole_original_fixed_reference_preserved=True,
        numerical_tolerance_used=False,NaN_payloads_normalized=False,signed_zero_normalized=False,
        native_executed=False,Torch_executed=False,process_memory_accessed=False,numerical_qualification=False,
        original_fourteen_field_qualification=False,full_PyTorch_rewrite_complete=False)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    report=verify(HERE,Path(str(a.report)+'.public48.json'))
    with a.report.open('x') as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','cases','cycles','snapshots','public_fields')}),flush=True)
if __name__=='__main__':main()
