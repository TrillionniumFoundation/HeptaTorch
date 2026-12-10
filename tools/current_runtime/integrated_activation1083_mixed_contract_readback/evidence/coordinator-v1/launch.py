import base64,hashlib,json,pathlib,subprocess,sys,time
B=pathlib.Path('/home/qq/heptatorch-work/20261210-96be4b2d')
R=B/'HeptaTorch';D=R/'tools/current_runtime/integrated_activation1083_mixed_contract_readback'
raw=(B/'continuation-inputs/mixed1083-contract-reader-stage-v1.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='31415a6757ca1e975b5d2969ba9e05685a0e5ffed0661d84c8f9afc10eb8b5f0'
files={k:base64.b64decode(v,validate=True) for k,v in json.loads(raw).items()}
assert set(files)=={'prepare.py','read_record.py','source_controls.py','README.md'}
for name,data in files.items():
 if name.endswith('.py'):compile(data,str(D/name),'exec',dont_inherit=True,optimize=0)
D.mkdir(parents=True,exist_ok=False)
for name,data in files.items():
 with (D/name).open('xb') as f:f.write(data)
L=D/'evidence/coordinator-v1';L.mkdir(parents=True,exist_ok=False)
processes=[]
for label,argv in [
 ('source-admission',[sys.executable,'-I','-S','-B',str(D/'prepare.py'),'--output',str(D/'evidence/source-admission-v1')]),
 ('source-and-contract-controls',[sys.executable,'-I','-S','-B',str(D/'source_controls.py'),'--output',str(D/'evidence/source-controls-v1.json')])]:
 started=time.monotonic()
 with (L/(label+'.stdout')).open('xb') as out,(L/(label+'.stderr')).open('xb') as err:
  child=subprocess.run(argv,cwd=R,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=300,check=False)
 record=dict(name=label,argv=argv,exit_code=child.returncode,seconds=time.monotonic()-started,
  stdout_bytes=(L/(label+'.stdout')).stat().st_size,stderr_bytes=(L/(label+'.stderr')).stat().st_size,
  stdout_sha256=hashlib.sha256((L/(label+'.stdout')).read_bytes()).hexdigest(),
  stderr_sha256=hashlib.sha256((L/(label+'.stderr')).read_bytes()).hexdigest(),stdout_EOF=True,stderr_EOF=True)
 (L/(label+'.process.json')).write_text(json.dumps(record,sort_keys=True,indent=2)+'\n')
 processes.append(record);print(json.dumps(record,sort_keys=True),flush=True)
 if child.returncode:raise SystemExit(child.returncode)
contract=(D/'source-contract.json').read_bytes();reader=(D/'read_record.py').read_bytes()
result=dict(status='PASS_SUPPLEMENTAL_READER_SOURCE_AND_ACTUAL_CONTRACT_PREDICATES_ONLY',
 reader_sha256=hashlib.sha256(reader).hexdigest(),source_contract_sha256=hashlib.sha256(contract).hexdigest(),
 complete_original_producer_unchanged=True,native_executed=False,Torch_executed=False,
 numerical_qualification_transferred=False,processes=processes)
(L/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps(result,sort_keys=True),flush=True)
