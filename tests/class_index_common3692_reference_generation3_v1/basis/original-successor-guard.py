import hashlib,json,os,stat,sys
from pathlib import Path
FENCE=Path('/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a28bf72821-774e-6d43/launch.json')
OLD=Path('/tmp/HeptaTorch-adam16-fixed215-complete-new-prefix-v1')
ROOT=Path('/tmp/HeptaTorch-adam16-fixed215-complete-new-prefix-v2')
ARGV=["/usr/bin/python3.12","-I","-S","-B","/data/heptatorch-fixed215-r33-gh-transport-v4/source/execute.py","--fixed-producer","/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2","--repository","/data/heptatorch-fixed215-r33-gh-transport-v4/repository","--transport-config","/data/heptatorch-fixed215-r33-gh-transport-v4/gh-stage-v5-bounded006/transport-config.json","--transport-sha256","cda8e4bba32638f880b23f62cecc6f6d597288f18631832db01c42851820d152","--source-manifest-sha256","b7348f93d1332ed10191bf9cd38f307843762a02777eecd31a7c420265f76cb6","--output","/tmp/HeptaTorch-adam16-fixed215-complete-new-prefix-v2/environment-v1"]
def need(ok,msg):
 if not ok:raise ValueError(msg)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary complete source or original fence')
 raw=path.read_bytes();b=path.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')),'full physical input stable');return raw
def save(path,value):
 with path.open('x') as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated new-prefix guard')
raw=read(FENCE);need(pin(raw)==dict(bytes=820,sha256='154d9ffc165b9614840ab62d8a3625288cd473fe80fafbd196aa1cae92ab285e'),'entire exact original future fence')
fence=json.loads(raw)
need(fence['backend']=='retired_unobserved' and fence['historical_execution_outcome']=='unknown' and fence['original_request_must_not_be_replayed'] is True and fence['current_process_quiescence_verified'] is False and fence['request_digest']=='df9cf9c4f28150946bfb3197aedd26c1f8fa364fa1ef4b77ecc077d78e6d6ef6','original uncertainty retained without replay or invented quiescence')
need(not OLD.exists() and not OLD.is_symlink(),'old output root remains absent at independent successor admission')
need(not ROOT.exists() and not ROOT.is_symlink(),'entirely fresh physical successor root')
need(pin(read(Path(ARGV[4])))==dict(bytes=6747,sha256='e7983b6fa24acf45764356d1221ff7b976d188e12403f02030b6670353ab0f16'),'whole unchanged original restoration coordinator')
config=Path(ARGV[ARGV.index('--transport-config')+1]);need(pin(read(config))==dict(bytes=638123,sha256='cda8e4bba32638f880b23f62cecc6f6d597288f18631832db01c42851820d152'),'whole original preserved cache transport')
ROOT.mkdir()
save(ROOT/'successor-guard.json',dict(schema='heptatorch.adam16.new-reference-prefix-fenced-successor.v1',original_job='1a28bf72821-774e-6d43',original_fence=pin(raw),old_output_absent=True,historical_execution_outcome='unknown',current_process_quiescence_verified=False,original_request_replayed=False,actual_execution_argv=ARGV,original_restoration_timeout_seconds=3600,original_source_manifest_sha256='b7348f93d1332ed10191bf9cd38f307843762a02777eecd31a7c420265f76cb6',original_custody_unchanged=True))
need(read(FENCE)==raw and not OLD.exists(),'fence and absent predecessor output immediately before independent new execution')
os.execv(ARGV[0],ARGV)
