#!/usr/bin/env python3
"""Freeze an exact successor480 binding; never execute native or recollect a reference."""
import argparse,ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
REFERENCE=Path('/run/heptatorch-contract-recovered-v1/original480-restored/originals/reference/scan-ad-report.json')
REFERENCE_PIN=dict(bytes=10241724,sha256='a24c69bc9b314a47cc655850cad27720e889ae708cbcba270a1df08ee731aef2')
CURRENT_SOURCE=dict(bytes=12853780,sha256='66b338e13b467b3e63d344766a882036166f8936adbb925a4eb8e60c926ff863')
PREDECESSOR=dict(bytes=15518,sha256='a14d943dc9f43336e889a047e53b1115921cc9603d703ddfc78f7f7603c6e6af')
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(p,wanted=None):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),'ordinary input')
    b=p.read_bytes();need(identity(a)==identity(p.lstat())and len(b)==a.st_size,'stable whole input')
    if wanted is not None:need(pin(b)=={k:wanted[k]for k in('bytes','sha256')},'full supplied actual pin '+str(p))
    return b
def save(p,b,mode=0o644):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b)
    p.chmod(mode);need(read(p)==b and stat.S_IMODE(p.stat().st_mode)==mode,'whole create-only output')
def module(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s)
    sys.modules[name]=m;exec(compile(read(path),str(path),'exec'),m.__dict__);return m
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--previous-controller',required=True,type=Path)
    p.add_argument('--actual-records',required=True,type=Path)
    p.add_argument('--output-root',required=True,type=Path)
    p.add_argument('--report',required=True,type=Path)
    a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'checked interpreter')
    os.umask(0o022);root=a.output_root.absolute();controller=root/'diagnostic-source'
    need(root.is_dir()and not root.is_symlink()and not controller.exists(),'fresh successor controller')
    need({q.name for q in root.iterdir()}=={'observer','pure','pending.json'},'only unchanged prepared observer/pure inputs')
    previous=a.previous_controller.resolve(strict=True)
    inherited=module(previous/'source_check.py','freeze_original480_controller_gate').check(previous)
    need(inherited['status']=='PASS_SOURCE_ONLY'and inherited['source_files']==7,'complete original controller source')
    old=read(previous/'run.py',PREDECESSOR).decode()
    request=json.loads(read(a.actual_records))
    keys={'schema','image','paired','source_proof','parent_source_proof','first_build','second_build','source','projected'}
    need(set(request)==keys and request['schema']=='scan3924.audit-tail.actual-records.v1','closed complete actual input contract')
    need(request['source']==CURRENT_SOURCE,'exact approved one-body successor')
    actual={}
    for name in('image','paired','source_proof','parent_source_proof','first_build','second_build'):
        row=request[name];need(set(row)=={'path','bytes','sha256'}and Path(row['path']).is_absolute(),'complete actual physical record')
        actual[name]=read(Path(row['path']),row)
    pair=json.loads(actual['paired']);proof=json.loads(actual['source_proof'])
    parent=json.loads(actual['parent_source_proof']);first=json.loads(actual['first_build']);second=json.loads(actual['second_build'])
    pins={name:pin(raw)for name,raw in actual.items()};pins.update(source=request['source'],projected=request['projected'])
    binding=dict(schema='scan3924.audit-tail.primary-binding.v1',scope='PRIMARY_NEW_HOST_DIAGNOSTIC',
        pins=pins,counts=dict(paired_inputs=len(pair['inputs']),source_inputs=len(proof['inputs']),external_calls=proof['external_calls']),
        root=str(root),reference=str(REFERENCE),reference_pin=REFERENCE_PIN,desktop9e83_status='UNKNOWN')
    read(REFERENCE,REFERENCE_PIN)
    for part,wanted in(('observer',dict(bytes=2952,sha256='b02d8ee22b969023dded5de27ceb188420db38a4833dca9097b8a0a6e335685e')),
                        ('pure',dict(bytes=951,sha256='7e2fa717fcb550c277a13c354484d1781a1fb6d33c131ddd31d2ceef2095a887'))):
        read(root/part/'source-lock.json',wanted)
        result=module(root/part/'source_check.py','freeze480_'+part).validate(root/part)
        need(result['status']=='PASS_SOURCE_ONLY','original complete observer/pure source')
    current=old;edits=[]
    def edit(before,after):
        nonlocal current
        need(current.count(before)==1,'one exact predecessor anchor')
        current=current.replace(before,after,1);edits.append(dict(before=before,after=after))
    edit("ROOT=Path('/run/heptatorch-scan3924-primary-diagnostic-v1')","ROOT=Path("+repr(str(root))+")")
    assignments={'IMAGE':'image','BUILD':'first_build','PROOF':'source_proof','PAIR':'paired',
                 'SECOND_BUILD':'second_build','SOURCE':'source','PROJECTED':'projected'}
    tree=ast.parse(old)
    for target,key in assignments.items():
        node=next(n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==target for t in n.targets))
        before=ast.get_source_segment(old,node)
        value=pins[key];after=target+"=dict(bytes="+str(value['bytes'])+",sha256="+repr(value['sha256'])+")"
        edit(before,after)
    edit("buildraw,proofraw,pairraw=admit_primary_diagnostic();binary=ROOT/'image/heptatorch'",
         "buildraw,proofraw,pairraw=module('scan480_audit_tail_admission',Path(__file__).resolve().parent/'audit_tail_admission.py').admit(sys.modules[__name__]);binary=ROOT/'image/heptatorch'")
    edit("schema='scan3924.primary-new-host-diagnostic.complete480.v1'","schema='scan3924.audit-tail.primary-new-host-diagnostic.complete480.v1'")
    edit("local_inputs_scope='complete original observer, controller, fixed reference, exact image, four complete historical reports'",
         "local_inputs_scope='complete unchanged observer and pure, complete predecessor controller inverse, fixed reference, exact successor image, five complete source/build reports'")
    need(len(edits)==11,'exact minimal successor edits')
    inverse=dict(schema='scan3924.audit-tail.primary-controller-inverse.v1',basis=pin(old.encode()),derived=pin(current.encode()),
                 edits=edits,original_observer_and_comparison_unchanged=True,original_deadline_seconds=1200,
                 scope='PRIMARY_NEW_HOST_DIAGNOSTIC',desktop9e83_status='UNKNOWN')
    files={'run.py':current.encode(),'audit_tail_admission.py':read(HERE/'admission-template.py'),
           'source_check.py':read(HERE/'checker-template.py'),'successor-inverse.json':encode(inverse),
           'process-supervisor.py':read(previous/'process-supervisor.py'),'supervise.py':read(previous/'supervise.py'),
           'binding.json':encode(binding)}
    for q in sorted(previous.iterdir()):
        need(q.is_file()and not q.is_symlink(),'ordinary closed inherited source')
        files['basis/'+q.name]=read(q)
    need(len(files)==14,'complete fourteen source members before lock')
    files['source-lock.json']=encode(dict(schema='scan3924.audit-tail.primary-controller-source.v1',
        files=[dict(path=name,**pin(raw))for name,raw in sorted(files.items())]))
    for name,raw in files.items():save(controller/name,raw)
    gate=module(controller/'source_check.py','new480_audit_tail_gate').check(controller)
    R=module(controller/'run.py','new480_audit_tail_run')
    A=module(controller/'audit_tail_admission.py','new480_audit_tail_admission')
    A.validate_reports(R,binding,pair,proof,parent,first,second)
    paths={'paired':'paired.json','source_proof':'complete-source.json','parent_source_proof':'complete-source-parent.json',
           'first_build':'native-first-build.json','second_build':'native-second-build.json'}
    for key,name in paths.items():save(root/'historical-cold'/name,actual[key])
    save(root/'image/heptatorch',actual['image'],0o500)
    for key in actual:read(Path(request[key]['path']),request[key])
    report=dict(schema='scan3924.audit-tail480.preparation.v1',status='PASS_COMPLETE_SOURCE_AND_EXACT_ACTUAL_REPORT_BINDING_ONLY',
        source_check=gate,binding=binding,whole_original_observer_unchanged=True,whole_original_pure_unchanged=True,
        native_executed=False,Torch_executed=False,reference_reexecuted=False,production_qualification_granted=False)
    save(a.report,encode(report));print(json.dumps(dict(status=report['status'],source_files=15,report=pin(encode(report)),
        image=pins['image'],desktop9e83_status='UNKNOWN'),sort_keys=True))
if __name__=='__main__':main()
