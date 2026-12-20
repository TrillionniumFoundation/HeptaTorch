#!/usr/bin/env python3
"""Freeze one exact current-desktop480 controller; do not execute any native."""
import argparse,ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=12853780,sha256='66b338e13b467b3e63d344766a882036166f8936adbb925a4eb8e60c926ff863')
REFERENCE='/tmp/HeptaTorch-floating-scan-ad480-fixed-reference-H-v1/actual-provenance/scan-ad-report.json'
REFERENCE_PIN=dict(bytes=10241724,sha256='a24c69bc9b314a47cc655850cad27720e889ae708cbcba270a1df08ee731aef2')
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(p,wanted=None):
    p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),'ordinary complete source')
    b=p.read_bytes();need(ident(s)==ident(p.lstat())and len(b)==s.st_size,'stable complete read')
    if wanted is not None:need(pin(b)=={k:wanted[k]for k in('bytes','sha256')},'complete pinned input '+str(p))
    return b
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b)
    p.chmod(0o644);need(read(p)==b,'whole create-only materialization')
def module(p,name):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s)
    sys.modules[name]=m;exec(compile(read(p),str(p),'exec'),m.__dict__);return m
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--basis-controller',required=True,type=Path)
    p.add_argument('--actual-records',required=True,type=Path)
    p.add_argument('--current-pair-root',required=True,type=Path)
    p.add_argument('--desktop-output-root',required=True,type=Path)
    p.add_argument('--package-output',required=True,type=Path)
    p.add_argument('--report',required=True,type=Path)
    a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'checked isolated source interpreter')
    os.umask(0o022);out=a.package_output.absolute()
    need(not out.exists()and not out.is_symlink(),'fresh current controller package')
    need(a.current_pair_root.is_absolute()and a.desktop_output_root.is_absolute(),'explicit current desktop roots')
    basis=a.basis_controller.resolve(strict=True)
    inherited=module(basis/'source_check.py','old_desktop480_source_gate').check(basis)
    need(inherited['status']=='PASS'and inherited['whole_forward_inverse_edits']==13,'whole original controller source gate')
    original=read(basis/'run.py',dict(bytes=9588,sha256='c3ee5c3d6b383b9e93adcd4513948ee396788149f3427b1c23611f3af8e7073e')).decode()
    request=json.loads(read(a.actual_records))
    need(set(request)=={'schema','image','paired','source_proof','parent_source_proof','first_build','second_build','source','projected'}
         and request['schema']=='scan3924.audit-tail.desktop-actual-records.v1','closed actual current report contract')
    need(request['source']==SOURCE and set(request['image'])=={'bytes','sha256'},'exact current source and actual image pin')
    reports={}
    for name in('paired','source_proof','parent_source_proof','first_build','second_build'):
        row=request[name];need(set(row)=={'path','bytes','sha256'},'whole current report locator')
        reports[name]=read(Path(row['path']),row)
    parsed={name:json.loads(raw)for name,raw in reports.items()}
    pins={name:pin(raw)for name,raw in reports.items()}
    pins.update(image=request['image'],source=SOURCE,projected=request['projected'])
    binding=dict(schema='scan3924.audit-tail.desktop-binding.v1',scope='DESKTOP_CURRENT_PAIRED_IMAGE',
        pins=pins,counts=dict(paired_inputs=len(parsed['paired']['inputs']),
        source_inputs=len(parsed['source_proof']['inputs']),external_calls=parsed['source_proof']['external_calls']),
        root=str(a.desktop_output_root),current_pair_root=str(a.current_pair_root),reference=REFERENCE,
        reference_pin=REFERENCE_PIN,desktop9e83_status='UNKNOWN')
    current=original;edits=[]
    def edit(before,after):
        nonlocal current
        need(current.count(before)==1,'one complete current controller anchor')
        current=current.replace(before,after,1);edits.append(dict(before=before,after=after))
    edit("ROOT=Path('/tmp/HeptaTorch-scan3924-native-H-v2')","ROOT=Path("+repr(str(a.desktop_output_root))+")")
    edit("PACKAGE=Path('/tmp/HeptaTorch-scan480-native-observer-source-H-v2/package')","PACKAGE=ROOT/'observer'")
    edit("OUTPUT=Path('/tmp/HeptaTorch-scan3924-public480-native-H-v1')","OUTPUT=ROOT/'native-actual-v1'")
    tree=ast.parse(original)
    for target,key in {'IMAGE':'image','BUILD':'first_build','PROOF':'source_proof','PAIR':'paired',
                       'SECOND_BUILD':'second_build','SOURCE':'source','PROJECTED':'projected'}.items():
        node=next(n for n in tree.body if isinstance(n,ast.Assign)
                  and any(isinstance(t,ast.Name)and t.id==target for t in n.targets))
        before=ast.get_source_segment(original,node);value=pins[key]
        edit(before,target+'=dict(bytes='+str(value['bytes'])+',sha256='+repr(value['sha256'])+')')
    edit('def recorded_input(path,want):','CURRENT_PAIR_ROOT=Path('+repr(str(a.current_pair_root))+')\ndef recorded_input(path,want):')
    edit("buildraw,proofraw,pairraw=admit_paired();binary=ROOT/'paired-native-v3/native-first/heptatorch'",
         "buildraw,proofraw,pairraw=module('scan480_audit_tail_current_admission',Path(__file__).resolve().parent/'admission.py').admit(globals());binary=CURRENT_PAIR_ROOT/'native-first/heptatorch'")
    edit("read(ROOT/'paired-native-v3/native-second/build.json',SECOND_BUILD)",
         "read(CURRENT_PAIR_ROOT/'native-second/build.json',SECOND_BUILD)")
    edit("schema='scan3924.complete480.paired31.v1'",
         "schema='scan3924.audit-tail.complete480.paired31.v1',host_scope='DESKTOP_CURRENT_PAIRED_IMAGE',historical_desktop9e83_status='UNKNOWN',historical_desktop9e83_restarted=False,current_complete_physical_admission_performed=True")
    need(len(edits)==14,'exact fourteen complete controller edits')
    inverse=dict(schema='scan3924.audit-tail.desktop-controller-inverse.v1',basis=pin(original.encode()),
        derived=pin(current.encode()),edits=edits,original480_observation_unchanged=True,
        original14_limits_unchanged=True,original_deadline_seconds=1200)
    files={'run.py':current.encode(),'admission.py':read(HERE/'admission-template.py'),
           'source_check.py':read(HERE/'checker-template.py'),'controller-inverse.json':encode(inverse),
           'binding.json':encode(binding),'basis-primary-admission.py':read(HERE/'basis-primary-admission.py'),
           'admission-inverse.json':read(HERE/'admission-inverse.json'),'basis-request.json':read(HERE/'basis-request.json')}
    for q in sorted(basis.iterdir()):
        need(q.is_file()and not q.is_symlink(),'ordinary whole predecessor source')
        files['basis/'+q.name]=read(q)
    need(len(files)==13,'complete thirteen files plus lock')
    files['source-lock.json']=encode(dict(schema='scan3924.audit-tail.desktop-controller-lock.v1',
        files=[dict(path=n,**pin(b),mode=420)for n,b in sorted(files.items())]))
    for n,b in files.items():save(out/n,b)
    gate=module(out/'source_check.py','current480_complete_source_gate').check(out)
    R=module(out/'run.py','current480_pinned_controller')
    A=module(out/'admission.py','current480_full_admission')
    A.validate_reports(R,binding,parsed['paired'],parsed['source_proof'],parsed['parent_source_proof'],
                       parsed['first_build'],parsed['second_build'])
    for name in reports:read(Path(request[name]['path']),request[name])
    report=dict(schema='scan3924.audit-tail.desktop480.preparation.v1',
        status='PASS_COMPLETE_SOURCE_AND_ACTUAL_REPORT_SCHEMA_ONLY',scope='DESKTOP_CURRENT_PAIRED_IMAGE',
        source_gate=gate,binding=binding,full_physical_admission_executed=False,
        native_executed=False,Torch_executed=False,reference_reexecuted=False,numerical_qualification_granted=False)
    save(a.report,encode(report));print(json.dumps(dict(status=report['status'],source_files=14,
        report=pin(encode(report)),image=request['image'],old9e83_status='UNKNOWN'),sort_keys=True))
if __name__=='__main__':main()
