"""Execute one bounded source-only formal preparation command and retain all streams."""
import argparse,hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
ROOT=Path('/workspace/heptatorch-owner-word-copy-formal-v1')
PREPARED=Path('/tmp/heptatorch-owner-word-copy-formal-v1/formal-v11')
BASELINE=Path('/tmp/heptatorch-owner-bulk-formal-v3/baseline')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def limits():
 os.setsid();os.nice(19);resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3));signal.alarm(90)
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('stage',choices=('prepare','finalize','source'));q=a.parse_args()
 commands={
 'prepare':[str(ROOT/'PREPARE_FORMAL_QUERY_JOURNAL_WORD_COPY.py')],
 'finalize':[str(ROOT/'FINALIZE_FORMAL_QUERY_JOURNAL_WORD_COPY.py'),'--prepared',str(PREPARED),'--originals',str(ROOT/'original'),'--template',str(ROOT/'CHECK_FORMAL_WORD_COPY.template.py'),'--local-baseline',str(BASELINE)],
 'source':[str(PREPARED/'package/tests/current110_query_journal_word_copy/CHECK_FORMAL.py'),'--repo',str(PREPARED/'package'),'--output',str(ROOT/'ACTUAL_SOURCE_PREFLIGHT.json')]}
 out=ROOT/('actual-'+q.stage+'-process');out.mkdir(exist_ok=False)
 argv=[sys.executable,'-I','-S','-B',*commands[q.stage]];control=Path(argv[4]);before=control.read_bytes();timed_out=False
 wall=time.monotonic_ns();before_use=resource.getrusage(resource.RUSAGE_CHILDREN)
 with (out/'stdout.log').open('xb')as so,(out/'stderr.log').open('xb')as se,open('/dev/null','rb')as si:
  p=subprocess.Popen(argv,cwd=ROOT,stdin=si,stdout=so,stderr=se,preexec_fn=limits)
  try:p.wait(timeout=95)
  except subprocess.TimeoutExpired:timed_out=True;os.killpg(p.pid,signal.SIGKILL);p.wait()
 after_use=resource.getrusage(resource.RUSAGE_CHILDREN);elapsed=time.monotonic_ns()-wall
 stdout=(out/'stdout.log').read_bytes();stderr=(out/'stderr.log').read_bytes();assert control.read_bytes()==before
 report=dict(schema='heptatorch.word-copy-v11.source-only-local-execution.v1',stage=q.stage,argv=argv,cwd=str(ROOT),controller=pin(before),local_limits=dict(cpu_seconds=60,alarm_seconds=90,outer_seconds=95,address_space_bytes=2*1024**3,nice=19,aggregate_cgroup_limits_verified=False),elapsed_ns=elapsed,elapsed_seconds=elapsed/1e9,cpu_seconds=(after_use.ru_utime+after_use.ru_stime)-(before_use.ru_utime+before_use.ru_stime),maxrss_KiB=after_use.ru_maxrss,exit_code=p.returncode,timed_out=timed_out,stdout=pin(stdout),stderr=pin(stderr),native_executed=False,formal_CI_qualification=None)
 (out/'PROCESS.json').write_bytes(enc(report));print(json.dumps({k:report[k]for k in('stage','exit_code','timed_out','elapsed_seconds','cpu_seconds','maxrss_KiB')},sort_keys=True))
 if p.returncode or timed_out:raise SystemExit(p.returncode or 1)
 if q.stage=='finalize':
  source=json.loads((ROOT/'PREPARATION_INPUTS.json').read_bytes());rows=[]
  for r in source['exact_original23']:
   b=Path(r['source']).read_bytes();assert pin(b)=={k:r[k]for k in('bytes','sha256')};dest=PREPARED/'package'/r['path'];dest.parent.mkdir(parents=True,exist_ok=True)
   with dest.open('xb')as f:f.write(b)
   assert dest.read_bytes()==b;rows.append(dict(path=r['path'],**pin(b)))
  (ROOT/'EXACT_ORIGINAL23_RESTORATION.json').write_bytes(enc(dict(status='PASS_EXACT23',files=rows,original_bytes_unchanged=True)))
if __name__=='__main__':main()
