import ast, hashlib, json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
SOURCE = BASE / 'source-install-v1/MATERIALIZE_UNIFIED_SOURCE27.v1.py'
PACKET = BASE / 'source-install-v1/REQUEST.ready.json'
raw = SOURCE.read_bytes()
packet = PACKET.read_bytes()
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x): return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
assert pin(raw)==dict(bytes=141465,sha256='2c68eb5e8cfd872b38853b1f874991c64d4f910b9eaedb23cb71dfc3b67bfef6')
assert pin(packet)==dict(bytes=864916,sha256='4b69618c14b1109eeda63e9e012d8f7b01916f53662c1af4d8454cf92f317425')
text=raw.decode();lines=text.splitlines(keepends=True);nodes=ast.parse(text).body
names=['need','pin','unique','parse','ordinary','fsync_dir','ident','encoded','row','relative','write']
functions=[];checks=[]
for name in names:
 n=next(n for n in nodes if isinstance(n,ast.FunctionDef) and n.name==name)
 b=''.join(lines[n.lineno-1:n.end_lineno]).encode();functions.append(b.decode());checks.append(dict(name=name,**pin(b)))
q=json.loads(packet)['request']
header='"""Read all exact fixed inputs and closed inventories; write only a fresh diagnostic audit."""\nimport hashlib,json,os,resource,signal,stat,sys\nfrom pathlib import Path,PurePosixPath\n'
body=r'''
PACKET_PIN={'bytes':864916,'sha256':'4b69618c14b1109eeda63e9e012d8f7b01916f53662c1af4d8454cf92f317425'}
VERSION_KEYS=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns')
FAILED_JOB='1a2c8238eab-49c7-25c4a'
def version(s):return {k:getattr(s,k)for k in VERSION_KEYS}
def input_observation(r):
 result=dict(input=r)
 try:
  row(r);p=ordinary(r['path']);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
  try:
   a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'regular single-link entire input')
   h=hashlib.sha256();size=0
   while True:
    block=os.read(fd,1048576)
    if not block:break
    size+=len(block);h.update(block)
   z=os.fstat(fd);c=p.lstat();observed=dict(bytes=size,sha256=h.hexdigest())
   result.update(before=version(a),after=version(z),path_after=version(c),observed=observed)
   stable=version(a)==version(z)==version(c)
   result['status']='EXACT'if stable and observed==ident(r)else'CHANGED_DURING_READ'if not stable else'WRONG_WHOLE_BYTES'
  finally:os.close(fd)
 except BaseException as error:
  result.update(status='MISSING'if isinstance(error,FileNotFoundError)else'REJECTED',error=dict(type=type(error).__name__,message=str(error),filename=getattr(error,'filename',None)))
 return result
def directory_observation(root,names):
 result=dict(path=root,expected_members=sorted(names))
 try:
  p=ordinary(root);need(p.is_dir(),'existing ordinary source directory');found=[];rejected=[]
  for i,x in enumerate(p.rglob('*')):
   need(i<30000,'bounded complete diagnostic inventory')
   if x.is_symlink():rejected.append(dict(path=x.relative_to(p).as_posix(),reason='symlink'));continue
   s=x.lstat()
   if stat.S_ISREG(s.st_mode):
    found.append(x.relative_to(p).as_posix())
    if s.st_nlink!=1:rejected.append(dict(path=x.relative_to(p).as_posix(),reason='hardlink'))
   elif not stat.S_ISDIR(s.st_mode):rejected.append(dict(path=x.relative_to(p).as_posix(),reason='special'))
  found.sort();expected=sorted(names)
  result.update(status='EXACT'if found==expected and not rejected else'MEMBERSHIP_MISMATCH',actual_members=found,missing=sorted(set(expected)-set(found)),extra=sorted(set(found)-set(expected)),rejected=rejected)
 except BaseException as error:result.update(status='MISSING'if isinstance(error,FileNotFoundError)else'REJECTED',error=dict(type=type(error).__name__,message=str(error),filename=getattr(error,'filename',None)))
 return result
def output_absence(q):return {k:dict(path=q[k],exists=os.path.lexists(q[k]))for k in('stage','staging','audit','actual_output','proposal_output')}
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'isolated unoptimized diagnostic')
 raw=sys.stdin.buffer.read(1048577);need(pin(raw)==PACKET_PIN,'entire unchanged failed installer request')
 q=parse(raw)['request'];rows=q['fixed_inputs'];need(len(rows)==1833 and sum(r['bytes']for r in rows)==503882159 and [r['path']for r in rows]==sorted({r['path']for r in rows}),'complete original1833 physical closure')
 need(len(q['closed_directories'])==26,'complete26 original and current scopes')
 audit=ordinary(q['parent']+'/r54-unified-source1833-input-census-v1');need(not os.path.lexists(audit),'fresh diagnostic audit only')
 before_output=output_absence(q);before_dirs=[directory_observation(p,n)for p,n in sorted(q['closed_directories'].items())]
 first=[input_observation(r)for r in rows];second=[input_observation(r)for r in rows]
 after_dirs=[directory_observation(p,n)for p,n in sorted(q['closed_directories'].items())];after_output=output_absence(q)
 counts={};bad=[];unstable=[]
 for a,b in zip(first,second):
  counts[a['status']]=counts.get(a['status'],0)+1
  if a['status']!='EXACT' or b['status']!='EXACT':bad.append(dict(input=a['input'],first_status=a['status'],second_status=b['status']))
  if a!=b:unstable.append(a['input'])
 complete=not bad and not unstable and before_dirs==after_dirs and all(x['status']=='EXACT'for x in before_dirs)
 report=dict(schema='r54.unified.complete1833-input-census.v1',status='COMPLETE_DIAGNOSTIC_ALL_INPUTS_EXACT'if complete else'COMPLETE_DIAGNOSTIC_MISSING_OR_NONEXACT_INPUTS',failed_installer_job=FAILED_JOB,request=pin(raw),fixed_input_count=1833,fixed_input_bytes=503882159,closed_directory_count=26,first_pass=first,second_pass=second,first_pass_counts=counts,nonexact_inputs=bad,changed_between_passes=unstable,directories_before=before_dirs,directories_after=after_dirs,outputs_before=before_output,outputs_after=after_output,all_requested_outputs_absent=not any(x['exists']for x in after_output.values()),all_required_inputs_exact=complete,resource=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456,nice=19),input_bytes_modified=False,source_controls_modified=False,SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)
 audit.mkdir(mode=0o700);fsync_dir(audit.parent);write(audit,'REQUEST.original.json',raw);rr=encoded(report);write(audit,'REPORT.json',rr)
 summary=dict(status=report['status'],report=dict(path=str(audit/'REPORT.json'),**pin(rr)),fixed_inputs=1833,nonexact=len(bad),unstable=len(unstable),first_pass_counts=counts,all_requested_outputs_absent=report['all_requested_outputs_absent'],full_SOURCE_admission=None)
 write(audit,'HANDOFF.json',encoded(summary));fsync_dir(audit);signal.alarm(0);print(json.dumps(summary,sort_keys=True),flush=True)
if __name__=='__main__':main()
'''
controller=(header+'\n\n'.join(functions)+'\n'+body).encode();compile(controller,'SOURCE1833_CENSUS.py','exec')
launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B','-c',controller.decode()],cwd=q['parent'],env={'LC_ALL':'C','PATH':'/usr/bin:/bin'},stdin=packet.decode(),timeout_seconds=35,memory_max_bytes=268435456,nice=19,cpu_quota_percent=None,idempotency_key='r54-unified-source1833-input-census-v1-after-failed25c4a')
proof=dict(schema='r54.unified.complete1833-census-control-preparation.v1',source_installer=pin(raw),request=pin(packet),controller=pin(controller),original_complete_helpers=checks,helper_count=len(checks),source_input_population=1833,source_input_bytes=503882159,closed_directory_population=26,complete_two_pass_reads=3666,only_new_write_root=q['parent']+'/r54-unified-source1833-input-census-v1',original_failed_source_stage_unchanged=True,H_executed=False,full_SOURCE_admission=None)
for name,b in [('SOURCE1833_CENSUS.py',controller),('LAUNCH.json',enc(launch)),('PREPARATION.json',enc(proof))]:
 p=OUT/name
 with p.open('xb')as f:f.write(b)
 print(json.dumps(dict(name=name,**pin(b)),sort_keys=True))
