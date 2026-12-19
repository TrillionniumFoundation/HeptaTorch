import hashlib,json,os,stat,sys,types
from pathlib import Path
R=Path('/var/tmp/HeptaTorch-current35-complete-oracle-execution-H-v2');P=R/'package'
def need(v,m):
 if not v:raise ValueError(m)
raw=sys.stdin.buffer.read();bundle=json.loads(raw);lock=bundle['source-lock.json'].encode()
need(len(lock)==3013 and hashlib.sha256(lock).hexdigest()=='69b568e0fd8c04ec8a5e7f15bd14c4f01735605d450945fd22c8a04d1597e6b3','whole exact frozen source')
spec=json.loads(lock);need(set(bundle)==set(spec['files'])|{'source-lock.json'},'complete source population')
R.mkdir(parents=True,exist_ok=False);P.mkdir();(R/'received-source.json').write_bytes(raw);(R/'received-source.json').chmod(0o644)
for rel,text in bundle.items():
 q=Path(rel);need(not q.is_absolute()and '..'not in q.parts,'safe exact source path');b=text.encode()
 if rel!='source-lock.json':need(dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),mode=420)==spec['files'][rel],'whole file identity')
 p=P/q;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as stream:stream.write(b)
 p.chmod(0o644);need(p.read_bytes()==b and p.stat().st_nlink==1,'complete independent source')
path=P/'source_check.py';m=types.ModuleType('current35_execution_source_check');m.__file__=str(path);exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
proof=m.check(P,'69b568e0fd8c04ec8a5e7f15bd14c4f01735605d450945fd22c8a04d1597e6b3');(R/'actual-source-check.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');(R/'actual-source-check.json').chmod(0o644)
argv=[sys.executable,'-I','-S','-B',str(P/'run_current35.py')]+["--prepared","/var/tmp/HeptaTorch-current35-complete-oracle-assembly-v1","--source-gate","/tmp/HeptaTorch-original35-ai395-f64-grad-factory-integration-source-v1/actual-v1/original33/report.json","--expected-source-gate-sha256","76fa560287cbb47466654c8f1502f5782f9ac400112906c7b92df2a3bcada92b","--f64-execution-report","/tmp/HeptaTorch-original35-retain800-ai395-original-F64-execution-v2/actual-v1/report.json","--expected-f64-execution-sha256","9399a55b3c0d84f665cdbd2375320b30674fd03c6f3a7547ba51802646c12af6","--tool-build","/tmp/HeptaTorch-original35-ai395-exact-tool-chain-v1/actual-v1/entropy-build","--expected-tool-build-sha256","0903f08bd4b0aafd10db2bc0b0bc48d85d3a4491001f9c2418e7e07cfa200341","--stack-build","/tmp/HeptaTorch-original35-ai395-exact-tool-chain-v1/actual-v1/stack-build","--torch-python","/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle/bin/python3.12","--oracle-lock","/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/strict-oracle.lock","--assembly-report","/var/tmp/HeptaTorch-current35-complete-oracle-source-H-v1/actual-v1/integrated/report.json","--expected-assembly-report-sha256","ff6c31d261311fd0e7042d8da24fc12a8a570874aa0828c1fec7cb97da7cbfcf","--assembly-source-gate","/var/tmp/HeptaTorch-current35-complete-oracle-source-H-v1/actual-v1/original33/report.json","--expected-assembly-source-gate-sha256","d0b90d3ad8058e805215b0d7b83fc81e29c099e4c9050300aeb1382deeaf8c34","--output","/var/tmp/HeptaTorch-current35-complete-oracle-execution-H-v2/actual-v1"]
(R/'actual-argv.json').write_text(json.dumps(argv,indent=2)+'\n');(R/'actual-argv.json').chmod(0o644)
os.execv(sys.executable,argv)
