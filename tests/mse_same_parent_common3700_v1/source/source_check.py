#!/usr/bin/env python3
"""Execute both full original source gates and the complete new observer inverses."""
from pathlib import Path
import argparse,importlib.util,json,subprocess,sys
HERE=Path(__file__).resolve().parent
def module(p,name):
    sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
D=module(HERE/'derive.py','same_parent3700_complete_derivation')
need,pin,encoded=D.need,D.pin,D.encoded
def files_at(root):return {p.relative_to(root).as_posix():p.read_bytes() for p in sorted(root.rglob('*')) if p.is_file()}
def reindex(files,pure):
    files=dict(files);pure=dict(pure)
    for prefix,index_name in [('basis-current3700/','native-source-manifest.json'),('basis-supplement/','source-lock.json')]:
        key=prefix+index_name;doc=json.loads(files[key])
        for name in doc['files']:doc['files'][name]=pin(files[prefix+name])
        files[key]=encoded(doc)
    manifest=json.loads(files['native-source-manifest.json'])
    for name in manifest['files']:manifest['files'][name]=pin(files[name])
    files['native-source-manifest.json']=encoded(manifest)
    lock=json.loads(pure['source-lock.json'])
    for name in lock['files']:lock['files'][name]=pin(pure[name])
    pure['source-lock.json']=encoded(lock)
    return files,pure
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete source verification')
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--manifest-sha256',required=True);p.add_argument('--pure-source',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    files=files_at(HERE);pure=files_at(a.pure_source)
    need(pin(files['native-source-manifest.json'])['sha256']==a.manifest_sha256,'explicit complete native manifest')
    result=D.check(files,pure);rejected=[]
    controls=[
      ('second_tensor_instead_of_same_parent','native','native.py',b'target=x;',b"target=make(spec['target']);"),
      ('pending_candidate','native','native.py',b'CANDIDATE_READY=True',b'CANDIDATE_READY=False'),
      ('old_unit_census','native','native.py',b"pair['units']==32",b"pair['units']==31"),
      ('weakened_source_SSA','native','native.py',b"proof['highest_SSA_slot']<=2047",b"proof['highest_SSA_slot']<=4095"),
      ('resource_timeout_changed','native','run_native.py',b"'timeout_seconds':3600",b"'timeout_seconds':7200"),
      ('shared_recipe_changed','native','cases.json',b'"same_parent": true',b'"same_parent": false'),
      ('original_current_checker_changed','native','basis-current3700/source_check.py',b'len(files)==35',b'len(files)==34'),
      ('weakened_exact_zero','pure','compare.py',b'lv!=0 and rv!=0 and ',b''),
      ('missing_actual_handle_identity','pure','compare.py',b'native["input_handles"]["input"]==native["input_handles"]["target"]>0',b'True'),
      ('joint_source_binding_removed','native','native.py',b'actual_joint,parent_proof,joint_admission,basis_native=binding.admit',b'actual_joint,parent_proof,joint_admission,basis_native=removed.admit'),
    ]
    for label,where,path,before,after in controls:
        nf=dict(files);pf=dict(pure);selected=nf if where=='native' else pf
        need(before in selected[path],'control reaches actual full source '+label)
        selected[path]=selected[path].replace(before,after,1);nf,pf=reindex(nf,pf)
        try:D.check(nf,pf)
        except (ValueError,AssertionError,KeyError,SyntaxError):rejected.append(label)
        else:raise ValueError('accepted complete-source corruption '+label)
    need(len(rejected)==len(controls),'all original nine and new joint-source controls reject')
    a.output.mkdir(parents=True,exist_ok=False);processes=[]
    commands=[
      ('whole-original63',[sys.executable,'-I','-S','-B',str(HERE/'basis-supplement/check_source.py'),
        '--source-lock-sha256',D.SUPPLEMENT_LOCK['sha256'],'--output',str(a.output/'original63')],1200),
      ('whole-current3700',[sys.executable,'-I','-S','-B',str(HERE/'basis-current3700/source_check.py')],1200),
      ('native-help',[sys.executable,'-I','-S','-B',str(HERE/'run_native.py'),'--help'],60),
      ('pure-help',[sys.executable,'-I','-S','-B',str(a.pure_source/'compare.py'),'--help'],60),
    ]
    for label,argv,timeout in commands:
        done=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
        for channel,raw in [('stdout',done.stdout),('stderr',done.stderr)]:
            with (a.output/(label+'.'+channel)).open('xb') as f:f.write(raw)
        processes.append(dict(name=label,argv=argv,timeout_seconds=timeout,exit_code=done.returncode,stdout=pin(done.stdout),stderr=pin(done.stderr)))
        need(done.returncode==0 and not done.stderr,'whole original source/help '+label)
    for name,raw in files.items():need((HERE/name).read_bytes()==raw,'all native source bytes unchanged')
    for name,raw in pure.items():need((a.pure_source/name).read_bytes()==raw,'all pure source bytes unchanged')
    result.update(status='PASS_COMPLETE_COMMON3700_SAME_PARENT63_SOURCE_ONLY',
        native_manifest=pin(files['native-source-manifest.json']),negative_controls_rejected=rejected,
        processes=processes,all_inputs_unchanged=True,original_nine_generated_source_controls_preserved=True)
    with (a.output/'report.json').open('xb') as f:f.write(encoded(result))
    print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
