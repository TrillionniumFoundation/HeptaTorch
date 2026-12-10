import hashlib,json,lzma,subprocess,sys,time
from pathlib import Path
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d')
R=B/'HeptaTorch'
payload=B/'runtime-publications/celu-lifecycle-reference-source-v2.json.xz'
raw=payload.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='7ecdf9876a8f4c18dc387b8c2d303f947ec5ea016b71e7fb0d37a46cdf1a0338'
value=json.loads(lzma.decompress(raw))
target=R/value['directory']
assert not target.exists()
target.mkdir()
for name,row in value['files'].items():
    relative=Path(name)
    assert not relative.is_absolute() and '..' not in relative.parts
    data=row['content'].encode()
    assert hashlib.sha256(data).hexdigest()==row['sha256']
    path=target/relative
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(data)
    if path.suffix=='.py':compile(data,str(path),'exec',dont_inherit=True,optimize=0)
assert {str(x.relative_to(target)) for x in target.rglob('*') if x.is_file()}==set(value['files'])
output=B/'celu-lifecycle-resources-v2'
output.mkdir(exist_ok=False)
log=output/'coordinator-logs';log.mkdir()
base=B/'native-activation-oracle-v1/python-base/bin/python3.12'
oracle=B/'native-activation-oracle-v1/oracle/bin/python'
contract='6e9f9ea71f501901ce221fe84e63f17e98f5fa0746df63607326b2d307cbf15d'
checker='a01e34fee72e7814e0c07eea15e35199627b3627305214888b515caef05d0f38'
commands=[
 ('binding-correction',[str(base),'-I','-S','-B',str(target/'binding_correction.py'),'--output',str(output/'binding-correction-v1')],300),
 ('source-controls',[str(base),'-I','-S','-B',str(target/'source_controls.py'),'--repository','--expected-contract-sha256',contract,'--output',str(output/'source-controls-v1')],300),
 ('reference-only',[str(oracle),'-I','-B',str(target/'reference_only.py'),'--oracle-lock',str(B/'native-activation-oracle-v1/strict-oracle.lock'),'--expected-checker-sha256',checker,'--expected-contract-sha256',contract,'--output',str(output/'reference-v1')],7200)]
processes=[]
for name,argv,timeout in commands:
    started=time.time()
    with (log/(name+'.stdout')).open('xb') as out,(log/(name+'.stderr')).open('xb') as err:
        result=subprocess.run(argv,cwd=R,stdout=out,stderr=err,timeout=timeout,check=False)
    record=dict(name=name,argv=argv,exit_code=result.returncode,elapsed_seconds=time.time()-started,
      stdout_sha256=hashlib.sha256((log/(name+'.stdout')).read_bytes()).hexdigest(),
      stderr_sha256=hashlib.sha256((log/(name+'.stderr')).read_bytes()).hexdigest(),
      native_execution_performed=False)
    (log/(name+'.process.json')).write_text(json.dumps(record,sort_keys=True,indent=2)+'\n')
    processes.append(record)
    print(json.dumps(record,sort_keys=True),flush=True)
    if result.returncode:
        (output/'failure.json').write_text(json.dumps(dict(status='FAIL_SOURCE_OR_REFERENCE_ONLY',processes=processes,native_execution_performed=False),sort_keys=True,indent=2)+'\n')
        sys.exit(result.returncode)
report=json.loads((output/'reference-v1/report.json').read_bytes())
assert report['status']=='PASS_REFERENCE_ONLY_86_LIFETIMES_AND_FOUR_RESOURCE_RECOVERIES'
(output/'chain.json').write_text(json.dumps(dict(status='PASS_SOURCE_AND_REFERENCE_ONLY',source_contract_sha256=contract,checker_sha256=checker,reference_report_sha256=hashlib.sha256((output/'reference-v1/report.json').read_bytes()).hexdigest(),processes=processes,native_execution_performed=False),sort_keys=True,indent=2)+'\n')
