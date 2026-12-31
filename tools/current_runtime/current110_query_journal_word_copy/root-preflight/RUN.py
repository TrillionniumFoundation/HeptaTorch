import hashlib,json,os,resource,signal,subprocess,time
from pathlib import Path
R=Path(__file__).parent
P=Path('/tmp/heptatorch-owner-word-copy-formal-v1/formal-v11/package')
E=json.loads((R/'EXPECTED.json').read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(n,q):
 with (R/n).open('xb')as f:f.write((json.dumps(q,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
def verify():
 for r in E['files']:
  p=P/r['path'];assert p.is_file()and not p.is_symlink()
  assert pin(p.read_bytes())=={k:r[k]for k in('bytes','sha256')},r['path']
verify()
def limits():
 os.setsid();os.nice(19);resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
cmd=['python3','-I','-S','-B',str(P/'tests/current110_query_journal_word_copy/CHECK_FORMAL.py'),'--repo',str(P),'--output',str(R/'REPORT.json')]
t=time.monotonic();c=resource.getrusage(resource.RUSAGE_CHILDREN)
with (R/'stdout.log').open('xb')as out,(R/'stderr.log').open('xb')as err:
 p=subprocess.Popen(cmd,stdout=out,stderr=err,preexec_fn=limits,cwd='/tmp');timed_out=False
 try:code=p.wait(timeout=90)
 except subprocess.TimeoutExpired:timed_out=True;os.killpg(p.pid,signal.SIGKILL);code=p.wait()
u=resource.getrusage(resource.RUSAGE_CHILDREN)
record=dict(schema='heptatorch.root.v11-formal-actual-source-preflight.v1',argv=cmd,elapsed_seconds=time.monotonic()-t,cpu_seconds=u.ru_utime+u.ru_stime-c.ru_utime-c.ru_stime,maxrss_KiB=u.ru_maxrss,exit_code=code,timed_out=timed_out,limits=dict(cpu_seconds=60,wall_seconds=90,address_space_bytes=2147483648,nice=19,aggregate_cgroup_claimed=False),native_executed=False,stdout=pin((R/'stdout.log').read_bytes()),stderr=pin((R/'stderr.log').read_bytes()))
save('PROCESS.json',record)
assert code==0 and not timed_out and not(R/'stderr.log').read_bytes()
assert pin((R/'REPORT.json').read_bytes())==E['report'],'whole original report byte equality'
verify()
save('REVIEW.json',dict(schema='heptatorch.root.v11-formal-preflight-review.v1',status='PASS_WHOLE_ORIGINAL_REPORT_BYTE_EQUAL',inputs=E,all_twenty_installed_inputs_unchanged=True,full_original_report_byte_equal=True,report=E['report'],process=pin((R/'PROCESS.json').read_bytes()),native_qualification=None,full_SOURCE=None,original32=None))
print(json.dumps(dict(status='PASS_WHOLE_ORIGINAL_REPORT_BYTE_EQUAL',elapsed_seconds=record['elapsed_seconds'],report=E['report']),sort_keys=True))
