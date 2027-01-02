import base64,hashlib,json,os,resource,signal,stat,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
R=Path("/home/qq/HeptaTorch-work/root-d29aab03-native-r70-v1");out=R/'application-result-transfer-v1';out.mkdir(exist_ok=False);start=time.monotonic();cpu=time.process_time()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def physical(p):
 s=p.stat();return [str(s.st_dev),str(s.st_ino),str(s.st_mode),str(s.st_nlink),str(s.st_size),str(s.st_mtime_ns),str(s.st_ctime_ns)]
files=[];joins=[]
for label in ('backward12','f64cast56','seed12'):
 rows={}
 for role,rel in [('report','result/REPORT.json'),('terminal','process/TERMINAL.json')]:
  p=R/'regressions-v1'/label/rel;assert not any(x.is_symlink()for x in(p,*p.parents));v=physical(p);b=p.read_bytes();assert physical(p)==v and len(b)==int(v[4]) and stat.S_ISREG(p.stat().st_mode) and int(v[3])==1
  z=zlib.compressobj(9,zlib.DEFLATED,-15);packed=z.compress(b)+z.flush();d=zlib.decompressobj(-15);assert d.decompress(packed)==b and d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b''
  files.append(dict(label=label+'-'+role,original_path=str(p),physical_decimal_strings=v,original_content=pin(b),codec='raw-DEFLATE-base64',compressed=pin(packed),data_base64=base64.b64encode(packed).decode()));rows[role]=(b,json.loads(b))
 r=rows['report'][1];t=rows['terminal'][1];assert t['worker_report']==pin(rows['report'][0])and t['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and t['exit_code']==0 and t['stdout_EOF']and t['stderr_EOF']and t['cleanup_complete']and not t['remaining_owned_descendants']
 assert t['completed_cases']==t['passed_cases']==r['completed_cases']==r['passed_cases']and t['completed_stages']==r['completed_stages']
 joins.append(dict(label=label,cases=r['completed_cases'],stages=r['completed_stages'],status=r['status'],report=pin(rows['report'][0]),terminal=pin(rows['terminal'][0])))
for f in files:
 p=Path(f['original_path']);assert physical(p)==f['physical_decimal_strings']and pin(p.read_bytes())==f['original_content']
assert sum(x['cases']for x in joins)==80 and sum(x['stages']for x in joins)==264
raw=(json.dumps(dict(schema='heptatorch.root.application-original-reports-transfer.v1',files=files,joins=joins,original_raw_UTF8_preserved=True,all_inputs_unchanged=True,no_native_or_Torch_execution=True),sort_keys=True,indent=2,allow_nan=False)+'\n').encode();p=out/'COMPLETE_REPORTS_CAPSULE.json'
with p.open('xb')as f:assert f.write(raw)==len(raw)
assert p.read_bytes()==raw and time.monotonic()-start<15 and time.process_time()-cpu<10
print(json.dumps(dict(status='PASS_COMPLETE_SIX_ORIGINAL_REPORTS',capsule=dict(path=str(p),content=pin(raw)),joins=joins,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)),flush=True)
