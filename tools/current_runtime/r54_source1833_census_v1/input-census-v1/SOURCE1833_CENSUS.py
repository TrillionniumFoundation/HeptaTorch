"""Read all exact fixed inputs and closed inventories; write only a fresh diagnostic audit."""
import hashlib,json,os,resource,signal,stat,sys
from pathlib import Path,PurePosixPath
def need(x,m):
 if not x:raise ValueError(m)


def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())


def unique(rows):
 d={}
 for k,v in rows:
  need(k not in d,"unique JSON key");d[k]=v
 return d


def parse(b):return json.loads(b,object_pairs_hook=unique)


def ordinary(p):
 p=Path(p);need(p.is_absolute() and ".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path");return p


def fsync_dir(p):
 fd=os.open(str(p),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)


def ident(r):return {k:r[k]for k in("bytes","sha256")}


def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()


def row(r):
 need(type(r)is dict and set(r)=={"path","bytes","sha256"}and type(r["bytes"])is int and r["bytes"]>=0
      and type(r["sha256"])is str and len(r["sha256"])==64 and all(c in "0123456789abcdef"for c in r["sha256"]),"exact whole row")
 p=PurePosixPath(r["path"]);need(p.is_absolute()and str(p)==r["path"]and ".."not in p.parts,"normalized absolute input")
 return r


def relative(n):
 p=PurePosixPath(n);need(type(n)is str and not p.is_absolute()and str(p)==n and ".."not in p.parts and n not in(".",""),"normalized relative member")
 return n


def write(staging,name,b):
 p=staging/relative(name);ordinary(p);p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
 need(p.read_bytes()==b and p.lstat().st_nlink==1,"entire newly written member")
 fsync_dir(p.parent)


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
