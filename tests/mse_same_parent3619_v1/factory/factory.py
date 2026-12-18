#!/usr/bin/env python3
"""Bind the frozen same-parent supplement through the whole original3619 factory."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,stat,subprocess,sys
HERE=Path(__file__).resolve().parent
SOURCE={'bytes':11677336,'sha256':'6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34'}
IMAGE_SHA='0170a74788ff9857267fe8a0c5aff5b63ed07cb540218089f9936c0621d2ca65'
SUPPLEMENT_LOCK={'bytes':16924,'sha256':'1ed4e0a0328bbd91088e6112a294fdfd0e71ad7f9ac6947ae368cd8a48472f1f'}
FACTORY_PIN={'bytes':17284,'sha256':'8748734e31a5deb673fd9cfcb4266127060ca5d357b5bda24e47c0d365abac5a'}
CHECKER_PIN={'bytes':4347,'sha256':'ad7636d5bae7420073c740d21e6a51da247917448a513bd5e1296d16b64b131e'}
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete input')
    raw=p.read_bytes();b=p.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input')
    return raw
def write(p,raw):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)
    p.chmod(0o644);need(read(p)==raw,'whole created file readback')
def save(p,value):write(p,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
def files_at(root):
    result={}
    for p in sorted(root.rglob('*')):
        if p.is_dir():continue
        result[str(p.relative_to(root))]=read(p)
    return result
def module(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def literal(raw,name):
    for n in ast.parse(raw).body:
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets):return ast.literal_eval(n.value)
    raise ValueError('missing full literal '+name)
def assignment(raw,name):
    text=raw.decode();lines=text.splitlines(keepends=True)
    for n in ast.parse(raw).body:
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets):
            need(n.lineno==n.end_lineno,'single complete binding line');return lines[n.lineno-1].rstrip('\n')
    raise ValueError('missing binding '+name)
def block(raw):
    text=raw.decode();a='    resource_raw=admit(';z='    cases_raw=admit(a.cases)'
    need(text.count(a)==text.count(z)==1,'complete admission block boundaries')
    return text[text.index(a):text.index(z)]
def derive(raw,changes,label):
    text=raw.decode();edits=[]
    for before,after in changes:
        need(before!=after and text.count(before)==1,'unique whole edit '+label)
        text=text.replace(before,after);edits.append(dict(before=before,after=after,count=1))
    reverse=text
    for e in reversed(edits):
        need(reverse.count(e['after'])==1,'unique whole inverse '+label);reverse=reverse.replace(e['after'],e['before'])
    need(reverse.encode()==raw,'complete original file inverse '+label)
    result=text.encode();ast.parse(result,filename=label)
    return result,dict(original=pin(raw),derived=pin(result),changes=edits,whole_original_inverse=True)
def expected_native(original,current):
    need(literal(current,'SOURCE')==SOURCE and literal(current,'NATIVE')['sha256']==IMAGE_SHA,'actual current source and image')
    return derive(original,[(assignment(original,'SOURCE'),assignment(current,'SOURCE')),
        (assignment(original,'NATIVE'),assignment(current,'NATIVE')),
        (block(original),block(current)),('CANDIDATE_READY=False','CANDIDATE_READY=True'),
        ('heptatorch.mse-loss3608.same-parent63.native-observation.v1','heptatorch.mse-loss3619.same-parent63.native-observation.v1')],'native.py')
def expected_run(original):
    return derive(original,[('CANDIDATE_READY=False','CANDIDATE_READY=True'),
        ('heptatorch.mse-loss3608.same-parent63.native-resource.v1','heptatorch.mse-loss3619.same-parent63.native-resource.v1')],'run_native.py')
def expected_compare(original,current,manifest):
    return derive(original,[(assignment(original,'SOURCE'),assignment(current,'SOURCE')),
        (assignment(original,'NATIVE'),assignment(current,'NATIVE')),
        (assignment(original,'NATIVE_MANIFEST'),'NATIVE_MANIFEST='+repr(pin(manifest))),
        ('CANDIDATE_READY=False','CANDIDATE_READY=True')],'compare.py')
def child(label,argv,directory,timeout):
    directory.mkdir(parents=True,exist_ok=False)
    p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
    write(directory/'stdout.bin',p.stdout);write(directory/'stderr.bin',p.stderr)
    result=dict(label=label,argv=argv,timeout_seconds=timeout,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr))
    save(directory/'process.json',result);need(p.returncode==0 and p.stderr==b'','complete source child '+label);return result
def prepare(build,out,lock_sha):
    own=files_at(HERE);need(pin(own['source-lock.json'])['sha256']==lock_sha,'entire producer source lock')
    check=module(HERE/'check_source.py','same_parent3619_factory_check');check.check(own)
    need(pin(own['basis-current-factory/factory.py'])==FACTORY_PIN and pin(own['basis-current-factory/source_check.py'])==CHECKER_PIN,'whole original current factory and checker')
    out.mkdir(parents=True,exist_ok=False)
    F=module(HERE/'basis-current-factory/factory.py','whole_original_mse3619_factory')
    current_root=F.prepare(HERE/'basis-supplement/basis/native',build,out/'whole-current3619',own['basis-current-factory/source_check.py'])
    current_process=child('whole-current3619-source',[sys.executable,'-I','-S','-B',str(current_root/'source_check.py')],out/'whole-current-source-check',1200)
    current=files_at(current_root);need(len(current)==31,'whole original current31 observer')
    old={p.removeprefix('basis-supplement/'):b for p,b in own.items() if p.startswith('basis-supplement/')}
    target=out/'source/native';pure=out/'source/pure';target.mkdir(parents=True);pure.mkdir()
    for name,raw in own.items():write(target/'basis-binding'/name,raw)
    for name,raw in current.items():write(target/'basis-current3619'/name,raw)
    for name in ('cases.json','public_wire.py','basis-resource.py'):write(target/name,old['native/'+name])
    native,ni=expected_native(old['native/native.py'],current['native.py']);write(target/'native.py',native)
    run,ri=expected_run(old['native/run_native.py']);write(target/'run_native.py',run)
    write(target/'source_check.py',own['check_generated.py'])
    save(target/'candidate-inverses.json',dict(schema='heptatorch.mse-same-parent3619.native-inverses.v1',native=ni,run_native=ri,
        entire_admission_block_from_current=True,whole_original_supplement_lock=SUPPLEMENT_LOCK,
        current_manifest=pin(current['native-source-manifest.json']),actual_cold_admission=pin(current['actual-cold-admission.json']),
        original63_observe_and_public_wire_unchanged=True,original_resources_unchanged=True))
    files=files_at(target)
    manifest=dict(schema='heptatorch.mse-same-parent3619.native-source.v1',files={p:pin(b) for p,b in files.items()},
        source=SOURCE,native=literal(current['native.py'],'NATIVE'),candidate_ready=True,cases=63,cycles=126,snapshots=756,frames=2646,
        complete_original3619_factory_executed=True,whole_original_supplement_lock=SUPPLEMENT_LOCK,
        original_fixed_reference_index=pin(old['reference/source-index.json']),numerical_qualification=False)
    save(target/'native-source-manifest.json',manifest);manifest_raw=read(target/'native-source-manifest.json')
    compare,ci=expected_compare(old['pure/compare.py'],current['native.py'],manifest_raw)
    write(pure/'compare.py',compare);write(pure/'basis-compare.py',old['pure/compare.py']);save(pure/'comparator-inverse.json',ci)
    save(pure/'source-lock.json',dict(files={p:pin(b) for p,b in files_at(pure).items()},native_manifest=pin(manifest_raw),
        original_numerical_policy_and_actual_same_parent_assertions_unchanged=True,numerical_qualification=False))
    process=child('complete-supplement-current-source',[sys.executable,'-I','-S','-B',str(target/'source_check.py'),
        '--manifest-sha256',pin(manifest_raw)['sha256'],'--pure-source',str(pure),'--output',str(out/'source-admission')],out/'source-check-process',1200)
    for name,raw in own.items():need(read(HERE/name)==raw,'all complete producer inputs unchanged')
    for path,want in json.loads(current['actual-cold-admission.json'])['inputs'].items():need(pin(read(Path(path)))==want,'all complete physical cold inputs unchanged')
    result=dict(status='PASS_COMPLETE_MSE_SAME_PARENT3619_PREPARATION_ONLY',source=SOURCE,native=manifest['native'],
        native_manifest=pin(manifest_raw),native_source_files=len(files_at(target)),pure_source_files=len(files_at(pure)),
        current_factory=FACTORY_PIN,current_source_process=current_process,supplement_source_process=process,
        cases=63,cycles=126,snapshots=756,frames=2646,fields=9072,all_inputs_unchanged=True,
        native_executed=False,Torch_executed=False,numerical_qualification=False)
    save(out/'report.json',result);return result
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete source preparation')
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--build-output',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--source-lock-sha256',required=True)
    a=p.parse_args();need(a.build_output.is_absolute() and a.output.is_absolute(),'actual absolute roots')
    print(json.dumps(prepare(a.build_output,a.output,a.source_lock_sha256),sort_keys=True),flush=True)
if __name__=='__main__':main()
