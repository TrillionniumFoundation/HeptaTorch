from pathlib import Path
import gzip,hashlib,json,os,platform,stat,subprocess,sys,time,urllib.request
ROOT=Path('/tmp/HeptaTorch-mse-same-parent63-rank-preparation-H-v2')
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
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and platform.system()=='Linux','Linux isolated source and actual cold binding runtime')
need(not ROOT.exists(),'new independent output')
old_roots=[Path('/tmp/HeptaTorch-mse63-rank-source-bind-Git-stage-H-v1'),Path('/tmp/HeptaTorch-mse-same-parent63-rank-preparation-H-v1')]
markers=[b'1a28ba7038e-774e-6954',*[str(p).encode() for p in old_roots]]
matches=[];same_uid_checked=0
for proc in Path('/proc').iterdir():
 if not proc.name.isdigit() or int(proc.name)==os.getpid():continue
 try:
  if proc.stat().st_uid!=os.getuid():continue
  with (proc/'cmdline').open('rb') as f:cmd=f.read(2097153)
  need(len(cmd)<=2097152,'complete bounded same-account argv')
  same_uid_checked+=1
  if any(marker in cmd for marker in markers):matches.append(dict(pid=int(proc.name),argv=cmd.split(b'\0')[:-1]))
 except (FileNotFoundError,ProcessLookupError):continue
absent=all(not p.exists() and not p.is_symlink() for p in old_roots)
need(absent and not matches,'no current original owned workload or original output roots')
ROOT.mkdir()
save(ROOT/'original6954-current-absence.json',dict(status='PASS_CURRENT_OWNED_WORKLOAD_ABSENCE_ONLY',
 original_job='1a28ba7038e-774e-6954',original_request_digest='f67505b691739a84ecd157f6f0ce3ec5554ad66cce614a3c44c5e427f334b62f',
 official_fence_sha256='c137e3a977fb5f4b76627281883ba8d57f8004a3104a7d65e6ea4981cfbae4ea',
 future_original_launch_fenced=True,historical_execution_outcome='unknown',business_effects_reverted=False,
 original_output_roots=[str(p) for p in old_roots],all_original_output_roots_absent=True,
 same_account_processes_checked=same_uid_checked,original_matching_processes=[],checked_at_unix_ns=time.time_ns()))
packed=Path('/tmp/HeptaTorch-mse63-rank-source-v2-complete-bundle.json.gz').read_bytes()
need(pin(packed)==dict(bytes=356160,sha256='8ade94961002d0cbffffd660cf737b5008671b3095a9eec2e27b65c54d280615'),'complete prepared source gzip')
raw=gzip.decompress(packed)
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
bind_argv=[sys.executable,'-I','-S','-B',str(repo/'bind.py'),'--source-lock-sha256',LOCK,
 '--build-output','/tmp/HeptaTorch-mse-loss3619-rank-native-H-v1/native-sampled-v1',
 '--cold-job-id','1a28b9c1979-774e-6912','--output',str(ROOT/'binding')]
bind_start=time.monotonic();bp=subprocess.run(bind_argv,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200)
for name,b in [('binding.stdout',bp.stdout),('binding.stderr',bp.stderr)]:
 with (ROOT/name).open('xb') as f:f.write(b)
bind_receipt=dict(argv=bind_argv,exit_code=bp.returncode,elapsed_seconds=time.monotonic()-bind_start,timeout_seconds=1200,stdout=pin(bp.stdout),stderr=pin(bp.stderr))
save(ROOT/'binding-process.json',bind_receipt)
need(bp.returncode==0 and bp.stderr==b'','complete physical root and same-parent factory binding')
bound=json.loads((ROOT/'binding/report.json').read_bytes())
need(bound['status']=='PASS_COMPLETE_RANK_SAME_PARENT63_SOURCE_AND_COLD_BINDING_ONLY' and not bound['native_executed'] and not bound['Torch_executed'],'complete actual binding scope')
current=json.loads((ROOT/'binding/generated63/report.json').read_bytes())
need(current['source']=={'bytes':11677464,'sha256':'5b59a4533856cb19be23f712406b87d8c45028aec45e3ae0cf0962bd15ca36ae'} and
 current['native']=={'bytes':13201408,'sha256':'a2141e495b2f597e30d77a7fb70045fae51114ffa8a92926d7622ef7973b2796'} and
 current['cases']==63 and current['cycles']==126 and current['snapshots']==756 and current['frames']==2646 and current['fields']==9072 and
 not current['native_executed'] and not current['Torch_executed'] and not current['numerical_qualification'],'actual fixed rank image and complete original63 scope')
for row in rows:
 p=repo/row['path'];need(p.read_bytes()==row['content'].encode() and stat.S_IMODE(p.stat().st_mode)==row['mode'],'all source bytes and modes unchanged')
report=dict(status='PASS_COMPLETE_MSE_SAME_PARENT63_RANK_SOURCE_AND_COLD_BINDING_ONLY',complete_bundle=pin(raw),source_files=142,full_old117_and_rank20_retained=True,
 source_report=pin((ROOT/'verification/report.json').read_bytes()),process=receipt,binding_process=bind_receipt,binding_report=pin((ROOT/'binding/report.json').read_bytes()),
 generated63_report=pin((ROOT/'binding/generated63/report.json').read_bytes()),source=current['source'],native=current['native'],cases=63,cycles=126,snapshots=756,frames=2646,fields=9072,
 all_inputs_unchanged=True,native_executed=False,Torch_executed=False,numerical_qualification=False)
save(ROOT/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
