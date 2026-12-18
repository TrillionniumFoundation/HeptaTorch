import ast,hashlib,importlib.util,json,subprocess,sys,time,types
from pathlib import Path

BASE=Path(__file__).resolve().parent
ROOT=BASE/'repository'
HERE=ROOT/'tools/current_runtime/training_fma3395_int64_full35_v1'
DOMAIN=ROOT/'tools/current_runtime/training_fma3395_original_domains_v1'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name):
    raw=path.read_bytes();m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
    assert path.read_bytes()==raw
    return m
def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    started=time.monotonic();out=BASE/'local-source-preflight-v1';out.mkdir()
    lock=json.loads((HERE/'source-inputs.json').read_bytes());inputs={}
    for name,want in lock['files'].items():
        p=ROOT/name;raw=p.read_bytes();assert pin(raw)==want,(name,pin(raw),want)
        if name.endswith('.py'):compile(raw,str(p),'exec',dont_inherit=True,optimize=0)
        inputs[name]=raw
    checker=load(HERE/'check_source.py','_local_complete_I64_source_checker')
    inverses={}
    for new,old,proof in [('profile.py','basis-profile-fma.py','profile-inverse.json'),
      ('builder_bridge.py','basis-builder-bridge-fma.py','builder-bridge-inverse.json'),
      ('prepare_execution.py','basis-prepare-viewinfo.py','prepare-execution-inverse.json'),
      ('read_actual_fe.py','basis-read_actual_fe.py','fe-reader-inverse.json')]:
        inverses[new]=checker.inverse((HERE/old).read_bytes(),(HERE/new).read_bytes(),json.loads((HERE/proof).read_bytes()))
    domains=load(DOMAIN/'domains.py','_local_complete_I64_domains')
    sources=domains.Sources();dispatch=domains._whole_dispatch_inverses(sources);sources.finish()
    assert len(dispatch['whole_file_inverses'])==9
    owner=load(DOMAIN/'owner_hook.py','_local_complete_I64_owner')
    basis=json.loads((BASE/'basis.json').read_bytes());extra=json.loads((BASE/'basis-extra.json').read_bytes())
    owners={}
    for name,text in list(extra.items())+list(basis['originals'].items()):
        if not name.endswith('owner_view05.py'):continue
        raw=text.encode();edits=owner.return_edits(raw);current=text
        for _,left,right,count in edits:
            assert current.count(left)==count;current=current.replace(left,right,count)
        compile(current,name,'exec',dont_inherit=True,optimize=0)
        inverse=current
        for _,left,right,count in reversed(edits):
            assert inverse.count(right)==count;inverse=inverse.replace(right,left,count)
        assert inverse.encode()==raw and len(edits)==2
        owners[name]=dict(original=pin(raw),current=pin(current.encode()),whole_original_inverse=True,successful_returns=2)
    assert len(owners)==2,owners.keys()
    processes=[]
    for name in ['profile.py','prepare_execution.py','read_actual_fe.py']:
        argv=[sys.executable,'-I','-S','-B',str(HERE/name),'--help']
        run=subprocess.run(argv,capture_output=True,cwd=ROOT,timeout=30)
        (out/(name+'.stdout')).write_bytes(run.stdout);(out/(name+'.stderr')).write_bytes(run.stderr)
        row=dict(argv=argv,exit_code=run.returncode,stdout=pin(run.stdout),stderr=pin(run.stderr))
        processes.append(row);assert run.returncode==0 and not run.stderr,row
    assert all((ROOT/name).read_bytes()==raw for name,raw in inputs.items())
    report=dict(status='PASS_LOCAL_COMPLETE_ADAPTER_INVERSES_AND_THREE_CLI_ONLY',
      source_inputs={name:pin(raw) for name,raw in inputs.items()},
      entire_derived_consumer_inverses=inverses,complete_dispatch_source_inverses=dispatch,
      both_original_Owner_verifier_inverses=owners,original_206_preparer_retained=True,
      original_FMA_check_pending_on_actual_H_repository=True,
      full_shared_cold_reader_not_executed_by_this_check=True,processes=processes,
      native_executed=False,Torch_executed=False,original33_qualified=False,original35_qualified=False,
      all_complete_source_inputs_unchanged=True,elapsed_seconds=time.monotonic()-started)
    (out/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps(dict(status=report['status'],sources=len(inputs),whole_dispatch_inverses=9,
       whole_consumer_inverses=len(inverses),original_Owner_verifiers=2,CLI=3,report=pin((out/'report.json').read_bytes()))))
if __name__=='__main__':main()
