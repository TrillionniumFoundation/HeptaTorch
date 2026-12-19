"""Execute all unchanged public96 pure gates and the independent spatial192 source gates."""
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
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def inverse(old,new,row):
    need(pin(old)==row['original'] and pin(new)==row['derived'] and row['whole_original_inverse'] is True,'entire original pure identity')
    text=old.decode()
    for e in row['edits']:
        need(text.count(e['before'])==e['count'],'whole forward edit count');text=text.replace(e['before'],e['after'])
    need(text.encode()==new,'all current pure bytes')
    for e in reversed(row['edits']):
        need(text.count(e['after'])==e['count'],'whole reverse edit count');text=text.replace(e['after'],e['before'])
    need(text.encode()==old,'all original pure bytes recovered')
def verify(root,baseline_output):
    root=Path(root);need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete pure source gate')
    files={}
    for p in sorted(root.rglob('*')):
        need(not p.is_symlink(),'no indirect source')
        if p.is_dir():continue
        files[p.relative_to(root).as_posix()]=read(p)
    manifest=json.loads(files['source-manifest.json'])
    need(manifest['schema']=='heptatorch.class-index-spatial.public192-pure-source-manifest.v1','independent spatial pure scope')
    def locked(candidate):
        need(set(candidate)==set(manifest['files'])|{'source-manifest.json'},'entire pure source membership')
        for n,w in manifest['files'].items():need(pin(candidate[n])==w,'whole pure source '+n)
        for n,b in candidate.items():
            if n.endswith('.py'):ast.parse(b,filename=n)
    locked(files)
    old={n[len('basis-public96-pure/'):]:b for n,b in files.items() if n.startswith('basis-public96-pure/')}
    for n,b in files.items():
        if n.startswith('execution-source/basis-public96/'):old['execution-source/'+n[len('execution-source/basis-public96/'):]]=b
    oldmanifest=json.loads(old['source-manifest.json'])
    need(set(old)==set(oldmanifest['files'])|{'source-manifest.json'} and len(old)==156,'every complete unchanged original156 pure sources reconstructed')
    for n,w in oldmanifest['files'].items():need(pin(old[n])==w,'whole original pure byte identity '+n)
    original_root=Path(str(baseline_output)+'.original-pure156-source');original_root.mkdir(parents=True,exist_ok=False)
    for n,b in old.items():
        p=original_root/n;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
        p.chmod(0o644);need(read(p)==b,'complete create-only old source reconstruction')
    previous=module(original_root/'source_check.py','spatial192_unchanged_original_pure_source_gate')
    prior=previous.verify(original_root,Path(str(baseline_output)+'.original-public48.json'))
    need(prior['status']=='PASS_COMPLETE_PUBLIC96_PURE_SOURCE_ONLY' and prior['cases']==96 and prior['cycles']==192 and
         prior['snapshots']==1602 and prior['compared_fields']==19224 and not prior['original_fourteen_field_qualification'],
         'entire original156 pure gates actually reexecuted')
    for n,b in old.items():need(read(original_root/n)==b,'all original source reconstruction bytes unchanged')
    records=json.loads(files['pure-successor-inverses.json'])
    need(set(records)=={'native_admission.py','pure.py'},'both whole numerical population adaptations')
    for n,row in records.items():inverse(old[n],files[n],row)
    current_inverse=json.loads(files['common3692-pure-successor-inverses.json'])
    need(set(current_inverse)=={'native_admission.py','source_check.py','producer-file-dispatch.py'},'three whole current-image pure adaptations')
    for n,row in current_inverse.items():inverse(files['basis-common3675-pure/'+n],files[n],row)
    original_manifest=files['basis-common3675-pure/source-manifest.json']
    need(pin(original_manifest)==dict(bytes=74807,sha256='acd27b89bb2c83b244a253a3cbcf3170037b2b1581fe3c23b74e189bbbfb73e5'),'entire frozen original399 pure manifest')
    original_members=json.loads(original_manifest)['files']
    for n in ('producer-bootstrap.py','producer-bootstrap-inverse.json','producer-file-dispatch-inverse.json','producer-config-derivation.json','pure-successor-inverses.json'):
        need(pin(files['basis-common3675-pure/'+n])==original_members[n],'every whole original pure provenance member')
    inverse(old['producer-bootstrap.py'],files['producer-bootstrap.py'],json.loads(files['producer-bootstrap-inverse.json']))
    inverse(old['producer-file-dispatch.py'],files['producer-file-dispatch.py'],json.loads(files['producer-file-dispatch-inverse.json']))
    for n in ('audit_guard.py','traffic_replay.py','traffic-replay-derivation.json'):
        need(files[n]==old[n],'entire unchanged original replay/decoder/audit '+n)
    for n in ('traffic_replay.py','native_admission.py','pure.py'):
        need(not any(t in files[n] for t in (b'/proc/',b'process_vm_',b'ptrace',b'ctypes',b'subprocess.Popen(',b'os.system(',b'os.fork(')),'pure read-only ordinary traffic '+n)
    check=module(root/'execution-source/source_check.py','spatial192_complete_actual_producer_source')
    actual=check.verify(root/'execution-source',baseline_output)
    need(actual['status']=='PASS_COMPLETE_SPATIAL192_SOURCE_AND_ORIGINAL_PUBLIC_GATES' and actual['cases']==192 and
         actual['cycles']==384 and actual['snapshots']==2850 and actual['public_fields']==12 and
         not actual['original_fourteen_field_qualification'] and actual['whole_reference_cases_preserved'],
         'all current public source and literal fixture gates')
    negatives=[]
    for n in ('pure.py','native_admission.py','audit_guard.py','traffic_replay.py','producer-bootstrap.py','producer-file-dispatch.py',
              'producer-config-derivation.json','pure-successor-inverses.json','execution-source/cases.json','execution-source/compare.py',
              'execution-source/driver.py','execution-source/fixed_reference_admission.py','execution-source/image_admission.py','basis-public96-pure/source_check.py',
              'common3692-pure-successor-inverses.json','execution-source/common_source_admission.py','execution-source/current-source-proof.json'):
        damaged=dict(files);damaged[n]+=b'\n'
        try:locked(damaged)
        except ValueError:negatives.append(dict(file=n,status='REJECTED'))
        else:raise ValueError('pure source corruption admitted')
    for n,b in files.items():need(read(root/n)==b,'every full pure source unchanged')
    return dict(schema='heptatorch.class-index-spatial.public192-pure-source-admission.v1',status='PASS_COMPLETE_SPATIAL192_PURE_SOURCE_ONLY',
        inputs={n:pin(b) for n,b in files.items()},complete_original_public96_pure_source_gate=prior,
        original156_sources_reconstituted_byte_exact=True,complete_public_producer_source_gate=actual,source_corruption_controls=negatives,
        whole_original_public_decoder=prior['whole_original_public_decoder'],whole_original_pure_audit_guard=pin(files['audit_guard.py']),
        cases=192,cycles=384,snapshots=2850,compared_fields=34200,public_tensor_fields=12,
        native_executed=False,Torch_executed=False,process_memory_accessed=False,numerical_qualification_granted=False,
        original_fourteen_field_qualification=False,original_fixed_reference_unchanged=True,original96_numerical_qualification_transferred=False)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    r=verify(HERE,Path(str(a.report)+'.public48.json'))
    with a.report.open('x') as f:f.write(json.dumps(r,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:r[k] for k in ('status','cases','cycles','snapshots','compared_fields')}),flush=True)
if __name__=='__main__':main()
