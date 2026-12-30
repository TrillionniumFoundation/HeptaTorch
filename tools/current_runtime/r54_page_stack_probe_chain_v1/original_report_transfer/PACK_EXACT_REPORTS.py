"""Transfer completed original reports without executing or changing their tests."""
import base64, hashlib, json, os, resource, signal, stat, sys, time, zlib
from pathlib import Path
BASE=Path('/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1')
OUT=BASE/'r54-completed-probe-report-transfer-v1'
def need(ok,msg):
 if not ok:raise ValueError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=True)+'\n').encode('ascii')
def version(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(e):
 p=Path(e['path']);need(p.is_absolute()and p.is_relative_to(BASE)and '..'not in p.parts,'fixed input tree')
 for parent in p.parents:need(stat.S_ISDIR(os.lstat(parent).st_mode),'ordinary directory parents')
 need(type(e['bytes'])is int and 0<=e['bytes']<=8<<20,'bounded complete input')
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and a.st_size==e['bytes'],'regular single-link exact input')
  chunks=[];total=0
  while total<=e['bytes']:
   b=os.read(fd,min(1<<20,e['bytes']+1-total))
   if not b:break
   chunks.append(b);total+=len(b)
  b=b''.join(chunks);z=os.fstat(fd)
  need(version(a)==version(z)and pin(b)=={k:e[k]for k in('bytes','sha256')},'whole fixed version checksum and EOF')
  b.decode('ascii');return b,version(a)
 finally:os.close(fd)
def put(name,b):
 p=OUT/name;fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'wb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole created output');return dict(path=str(p),**pin(b))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated original assertions')
 resource.setrlimit(resource.RLIMIT_CPU,(15,16));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20));signal.alarm(30)
 start=time.monotonic_ns();cpu=time.process_time_ns();raw=sys.stdin.buffer.read(262145);need(len(raw)<=262144,'bounded request')
 q=json.loads(raw);need(set(q)=={'schema','files'}and q['schema']=='r54.completed-probe-reports.transfer.request.v1','exact request')
 rows=q['files'];need(0<len(rows)<=64 and len({e['path']for e in rows})==len(rows),'distinct complete file paths')
 need(len({(e['role'],e['name'])for e in rows})==len(rows)and sum(e['bytes']for e in rows)<=64<<20,'bounded distinct artifacts')
 files=[]
 for e in rows:
  need(set(e)=={'role','name','path','bytes','sha256'},'exact artifact declaration')
  b,v=read(e);z=zlib.compress(b,9);need(zlib.decompress(z)==b,'entire lossless roundtrip')
  files.append(dict(source=e,version_before=v,version_after=v,compression='zlib-single-stream',compressed=pin(z),data_base64=base64.b64encode(z).decode('ascii')))
 for f in files:
  b,v=read(f['source']);need(v==f['version_before']and zlib.decompress(base64.b64decode(f['data_base64'],validate=True))==b,'whole second immutable read')
 need(not OUT.exists(),'create-only output');OUT.mkdir(mode=0o700)
 request=put('REQUEST.json',raw);archive=put('ARCHIVE.json',enc(dict(schema='r54.completed-probe-reports.transfer.archive.v1',request=pin(raw),files=files)))
 report=dict(schema='r54.completed-probe-reports.transfer.actual.v1',status='PASS_LOSSLESS_REPORT_TRANSFER_ONLY',request=request,archive=archive,file_count=len(files),raw_bytes=sum(e['bytes']for e in rows),full_reads=2*len(files),all_versions_unchanged=True,all_packed_roundtrips_exact=True,native_executed=False,test_limits_changed=False,qualification=None,cpu_ns=time.process_time_ns()-cpu,elapsed_ns=time.monotonic_ns()-start,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=dict(cpu_seconds=15,alarm_seconds=30,memory_bytes=256<<20))
 rp=put('REPORT.json',enc(report));signal.alarm(0);print(json.dumps(dict(status=report['status'],archive=archive,report=rp,files=len(files),raw_bytes=report['raw_bytes']),sort_keys=True),flush=True)
if __name__=='__main__':main()
