from pathlib import Path
import hashlib,json,platform,stat,subprocess,sys,time,urllib.request
ROOT=Path('/private/tmp/HeptaTorch-mse-same-parent63-rank-source-v1')
URL='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/1eeb059dc3bedb68b8d345d4577a4e6a82ba376a/tests/mse_same_parent3619_rank_v1/evidence/Mac-source-inputs-v1/complete-source-bundle.json'
SIZE=2600071
SHA='ccb5e362876162d8b14b5886d06e27d9b61af3eba2a12f6149f5d6c9c1c5e682'
LOCK='b51b47b4684489981b7573e8c1150cbe78532dd56ac3e78bf9a89fb1380e69b3'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'complete result readback');return pin(b)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and platform.system()=='Darwin','Mac isolated source-only runtime')
need(not ROOT.exists(),'new independent output')
ROOT.mkdir();r=urllib.request.urlopen(URL,timeout=60);raw=r.read(SIZE+1);r.close()
need(pin(raw)==dict(bytes=SIZE,sha256=SHA),'whole immutable source bundle')
with (ROOT/'complete-source-bundle.json').open('xb') as f:f.write(raw)
need((ROOT/'complete-source-bundle.json').read_bytes()==raw,'whole source bundle readback')
bundle=json.loads(raw);rows=bundle['files'];need(len(rows)==142,'all142 complete sources')
repo=ROOT/'repository';repo.mkdir();seen=set()
for row in rows:
 rel=Path(row['path']);need(not rel.is_absolute() and '..' not in rel.parts and row['path'] not in seen,'unique relative source')
 seen.add(row['path']);b=row['content'].encode();need(row['encoding']=='utf-8' and pin(b)==dict(bytes=row['bytes'],sha256=row['sha256']) and row['mode']==0o644,'complete original source bytes and mode')
 p=repo/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(row['mode']);need(p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==row['mode'],'whole physical source')
for name in ('rank_chain.py','bind.py','verify.py'):compile((repo/name).read_bytes(),str(repo/name),'exec')
save(ROOT/'source-materialization.json',dict(files=[{k:row[k] for k in ('path','bytes','sha256','mode')} for row in rows],complete_bundle=pin(raw),source_lock=pin((repo/'source-lock.json').read_bytes()),python_version=sys.version,python_executable=sys.executable,source_only=True,native_executed=False,Torch_executed=False))
argv=[sys.executable,'-I','-S','-B',str(repo/'verify.py'),'--source-lock-sha256',LOCK,'--output',str(ROOT/'verification')]
start=time.monotonic();p=subprocess.run(argv,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200)
for name,b in [('verification.stdout',p.stdout),('verification.stderr',p.stderr)]:
 with (ROOT/name).open('xb') as f:f.write(b)
receipt=dict(argv=argv,exit_code=p.returncode,elapsed_seconds=time.monotonic()-start,timeout_seconds=1200,stdout=pin(p.stdout),stderr=pin(p.stderr))
save(ROOT/'process.json',receipt)
need(p.returncode==0 and p.stderr==b'','entire source verification and all original controls')
result=json.loads((ROOT/'verification/report.json').read_bytes())
need(result['status']=='PASS_UNBOUND_RANK_SAME_PARENT63_SOURCE_ONLY' and result['files']==142 and result['original_factory_files']==117 and result['root_rank_factory_files']==20 and not result['native_image_bound'] and not result['native_executed'] and not result['Torch_executed'],'complete source-only scope')
for row in rows:
 p=repo/row['path'];need(p.read_bytes()==row['content'].encode() and stat.S_IMODE(p.stat().st_mode)==row['mode'],'all source bytes and modes unchanged')
report=dict(status='PASS_COMPLETE_MSE_SAME_PARENT63_RANK_SOURCE_ONLY',complete_bundle=pin(raw),source_files=142,full_old117_and_rank20_retained=True,
 source_report=pin((ROOT/'verification/report.json').read_bytes()),process=receipt,all_inputs_unchanged=True,native_executed=False,Torch_executed=False,numerical_qualification=False)
save(ROOT/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
