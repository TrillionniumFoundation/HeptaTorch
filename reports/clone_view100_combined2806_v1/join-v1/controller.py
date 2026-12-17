#!/usr/bin/env python3
"""Join the new combined2806 original100 raw records to the unchanged fixed-Torch100."""
import ast,hashlib,importlib.util,inspect,json,sys,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'join-source'
def need(v,m):
    if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(('blob '+str(len(raw))+'\0').encode()+raw).hexdigest())
def save(p,v):
    with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def changes(before,after,edits):
    current=before.decode()
    for e in edits:
        need(current.count(e['before'])==e['count'],'entire forward source edit count')
        current=current.replace(e['before'],e['after'])
    need(current.encode()==after,'complete forward source inverse')
    for e in reversed(edits):
        need(current.count(e['after'])==e['count'],'entire reverse source edit count')
        current=current.replace(e['after'],e['before'])
    need(current.encode()==before,'complete original source recovery')
def main():
    request=json.loads((ROOT/'request.json').read_bytes())
    need(pin(Path(__file__).read_bytes())==request['controller'],'complete caller-fixed combined controller')
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'real controller -I -S -B')
    manifest_raw=(SOURCE/'source-manifest.json').read_bytes()
    need(pin(manifest_raw)==request['source_manifest'],'whole explicit portable source manifest')
    manifest=json.loads(manifest_raw)
    need({p.relative_to(SOURCE).as_posix() for p in SOURCE.rglob('*') if p.is_file()}==set(manifest['files'])|{'source-manifest.json'},'all and only63 complete source files')
    for name,p in manifest['files'].items():
        raw=(SOURCE/name).read_bytes();need(pin(raw)==p,'every current producer byte')
        if name.endswith('.py'):ast.parse(raw,filename=str(SOURCE/name))
    v2_raw=(SOURCE/'basis-v2-source-manifest.json').read_bytes()
    need(hashlib.sha256(v2_raw).hexdigest()=='e6c5260e4d2b9d4278bebedf73e68518a4ea2fef8b60175a1c9d2d8d187213ea','entire preceding v2 source manifest')
    v2=json.loads(v2_raw)
    for name,p in v2['files'].items():
        mapped={'join.py':'basis-v2-join.py','README.md':'basis-v2-README.md'}.get(name,name)
        need(pin((SOURCE/mapped).read_bytes())==p,'entire original v2 producer recovered')
    initial=json.loads((SOURCE/'initial-state-source-inverse.json').read_bytes())
    for name,record in initial['changes'].items():
        before=(SOURCE/('basis-v1-'+name)).read_bytes()
        after=(SOURCE/('basis-v2-join.py' if name=='join.py' else name)).read_bytes()
        need(pin(before)==record['original'] and pin(after)==record['derived'],'entire v1/v2 initialization derivation')
        changes(before,after,record['edits'])
    inverse=json.loads((SOURCE/'portable-join-source-inverse.json').read_bytes())
    before=(SOURCE/'basis-v2-join.py').read_bytes();after=(SOURCE/'basis-portable-v3-join.py').read_bytes()
    need(pin(before)==inverse['basis'] and pin(after)==inverse['derived'],'entire portable join derivation pins')
    changes(before,after,inverse['edits'])
    prior_raw=(SOURCE/'basis-portable-v3-source-manifest.json').read_bytes()
    need(hashlib.sha256(prior_raw).hexdigest()=='0ea65ee0db77fd0fa22c1e1d421e080f63e82e7125b664185eec0e95fb9a8aac','whole preceding original60 source manifest')
    prior=json.loads(prior_raw)
    need(len(prior['files'])==59 and len(manifest['files'])==62,'complete original60 and explicit combined63 source populations')
    for name,p in prior['files'].items():
        mapped='basis-portable-v3-join.py' if name=='join.py' else name
        need(pin((SOURCE/mapped).read_bytes())==p,'every whole predecessor source preserved')
    combined=json.loads((SOURCE/'combined-identity-inverse.json').read_bytes())
    before=(SOURCE/'basis-portable-v3-join.py').read_bytes();after=(SOURCE/'join.py').read_bytes()
    need(pin(before)==combined['basis'] and pin(after)==combined['derived'],'whole combined build-identity successor')
    changes(before,after,combined['edits'])
    need(combined['all_reference_population_and_comparison_bytes_unchanged'] is True and combined['all_native_replay_and_initial_owner_bytes_unchanged'] is True,'original numerical and complete Owner comparison predicates unchanged')
    need(pin((SOURCE/'native_replay.py').read_bytes())==inverse['entire_native_replay_unchanged'] and
         pin((SOURCE/'initial_owner.py').read_bytes())==inverse['entire_initial_owner_unchanged'],
         'entire native wire/Owner/numerical and exact initialization predicates unchanged')
    ex=json.loads((SOURCE/'portable-reference-extraction-inverse.json').read_bytes())
    basis=(SOURCE/'basis-reference-read.py').read_bytes();portable=(SOURCE/'portable_reference.py').read_bytes()
    need(pin(basis)==ex['basis'] and pin(portable)==ex['derived'],'whole original and portable reference readers')
    text=basis.decode();start=text.index(ex['before_delimiter']);end=text.index(ex['after_delimiter'],start);block=text[start:end]
    need(pin(block.encode())==ex['original_numerical_block'] and portable.decode().count(block)==1 and
         '\ndef replay_numerical(actual_root,actual,cases,inputs,common):\n'+block in portable.decode(),
         'all14617 original numerical-validator bytes copied without a changed predicate')
    cfg_raw=(ROOT/'configuration.json').read_bytes();need(pin(cfg_raw)==request['configuration'],'entire caller-fixed image and copied evidence paths')
    save(ROOT/'source-preflight.json',dict(status='PASS_COMPLETE_V1_V2_PORTABLE_SOURCE_INVERSES',
        source_manifest=pin(manifest_raw),configuration=pin(cfg_raw),complete_source_files=63,
        original_numeric_block=pin(block.encode()),current_original_environment_rechecked=False,
        new_native_execution=False,new_Torch_execution=False))
    path=Path(request['supervisor_path']);raw=path.read_bytes()
    need(pin(raw)==request['supervisor'],'whole9586 actual pidfd supervisor')
    spec=importlib.util.spec_from_file_location('fixed100_portable_join_supervisor',path)
    process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
    cfg=json.loads(cfg_raw)
    command=[sys.executable,'-I','-S','-B',str(SOURCE/'join.py'),'--configuration',str(ROOT/'configuration.json'),
             '--configuration-sha256',request['configuration']['sha256'],'--source-manifest-sha256',request['source_manifest']['sha256'],
             '--output',str(ROOT/'actual-combined2806')]
    directory=ROOT/'process';directory.mkdir(exist_ok=False)
    inspect.signature(process.execute).bind(command,directory,3000,cwd=ROOT,mirror_stderr=True)
    save(ROOT/'request-intent.json',dict(argv=command,cwd=str(ROOT)))
    receipt=process.execute(command,directory,3000,cwd=ROOT,mirror_stderr=True)
    rp=ROOT/'actual-combined2806/report.json';result=json.loads(rp.read_bytes()) if rp.is_file() else None
    complete=(receipt['argv']==command and receipt['started'] and receipt['stdout_EOF'] and receipt['stderr_EOF'] and
              receipt['stderr_bytes']==0 and not receipt.get('forced_cleanup') and not receipt.get('timed_out') and
              not receipt.get('error') and not receipt.get('execution_error') and not receipt.get('cleanup_errors') and
              not receipt.get('terminated_process_groups') and not receipt.get('running_descendants_after_cleanup'))
    passed=bool(complete and receipt['exit_code']==0 and result and result['status']=='PASS_COMPLETE_ORIGINAL100_NATIVE_REAL_TORCH_JOIN')
    report=dict(status='PASS_WHOLE_COMBINED2806_ORIGINAL100_RECORDED_REFERENCE_JOIN' if passed else 'FAIL_WHOLE_COMBINED2806_ORIGINAL100_RECORDED_REFERENCE_JOIN',
        original_cases=100,original_actual_reference_pid=61700,native_sha256=cfg['native_sha256'],
        process=receipt,complete_terminal_and_streams=complete,actual_report=pin(rp.read_bytes()) if rp.is_file() else None,
        actual_status=None if result is None else result['status'],cases_passed=None if result is None else result.get('cases_passed'),
        new_native_execution=False,new_Torch_execution=False,original_environment_impersonated=False,
        original_physical_prefix_rechecked_here=False,full_PyTorch_qualified=False)
    save(ROOT/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
    return 0 if passed else 1
if __name__=='__main__':
    try:raise SystemExit(main())
    except Exception as e:
        save(ROOT/'failure.json',dict(status='FAIL_PORTABLE_JOIN_CONTROLLER',error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())))
        raise
