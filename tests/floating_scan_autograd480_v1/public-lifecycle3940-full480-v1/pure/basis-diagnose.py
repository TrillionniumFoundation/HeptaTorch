#!/usr/bin/env python3
"""Read-only exact14 diagnostic; preserves failed cases and missing snapshots."""
import hashlib,json,sys,stat
from pathlib import Path
FIELDS=('dtype','element_size','shape','strides','numel','storage_bytes','storage_offset','version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex')
ROOT=Path('/tmp/HeptaTorch-scan3920-public480-diagnostic-H-v2')
REFERENCE=Path('/tmp/HeptaTorch-floating-scan-ad480-fixed-reference-H-v1/actual-provenance/scan-ad-report.json')
OUTPUT=Path('/tmp/HeptaTorch-scan3920-public480-pure-diagnostic-H-v2')
audit={'process_attempts':0,'Torch_import_attempts':0}
def hook(event,args):
 if event in ('subprocess.Popen','os.system','os.fork','os.posix_spawn'):
  audit['process_attempts']+=1;raise RuntimeError('pure process denied')
 if event=='import' and str(args[0]).split('.')[0]=='torch':
  audit['Torch_import_attempts']+=1;raise RuntimeError('pure Torch denied')
sys.addaudithook(hook)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,want=None):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'regular input')
 b=p.read_bytes();t=p.lstat();need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns),'stable whole input')
 if want:need(pin(b)==want,'complete input pin '+str(p))
 return b
def tensors(value,path=()):
 if isinstance(value,dict):
  if set(value)==set(FIELDS):yield path,value
  else:
   for k,v in value.items():yield from tensors(v,path+(k,))
 elif isinstance(value,list):
  for k,v in enumerate(value):yield from tensors(v,path+(k,))
def at(value,path):
 for k in path:value=value[k]
 return value
def main():
 OUTPUT.mkdir(parents=True,exist_ok=False)
 rr=read(REFERENCE,dict(bytes=10241724,sha256='a24c69bc9b314a47cc655850cad27720e889ae708cbcba270a1df08ee731aef2'))
 outer=json.loads(read(ROOT/'report.json'));nr=read(ROOT/'native/report.json',outer['native_report'])
 reference=json.loads(rr);native=json.loads(nr);refs=reference['rows'];rows=native['observations']
 need(len(refs)==len(rows)==480,'complete original480')
 differences=[];missing=[];failures=[];compared=0;expected=0;field_counts={}
 for i,(r,n)in enumerate(zip(refs,rows)):
  need(r['index']==n['index']==i and r['case']==n['case']and r['name']==n['name'],'complete identical case/order')
  need(r['status']=='PASS_COMPLETE_REFERENCE_OBSERVATION'and r['error']is None and not r['warnings'],'fixed reference real full observation')
  if n['status']!='PASS_COMPLETE_NATIVE_OBSERVATION':failures.append(dict(index=i,name=n['name'],error=n['error'],cleanup=[x for x in n['cleanup']if x['status']!='RELEASED'],cleanup_audit_error=n.get('cleanup_audit_error')))
  for path,want in tensors(r):
   expected+=1
   try:got=at(n,path)
   except(KeyError,IndexError,TypeError):
    missing.append(dict(index=i,name=r['name'],path=list(path)));continue
   if not isinstance(got,dict)or set(got)!=set(FIELDS):
    missing.append(dict(index=i,name=r['name'],path=list(path),reason='not full14 snapshot'));continue
   compared+=1
   for f in FIELDS:
    if type(want[f])is type(got[f])and want[f]==got[f]:continue
    d=dict(index=i,name=r['name'],path=list(path)+[f],reference=want[f],native=got[f])
    if f in('logical_hex','storage_hex'):
     a=bytes.fromhex(want[f]);b=bytes.fromhex(got[f]);w=want['element_size']
     d['word_differences']=[dict(word=j//w,reference=a[j:j+w].hex(),native=b[j:j+w].hex())for j in range(0,max(len(a),len(b)),w)if a[j:j+w]!=b[j:j+w]]
    differences.append(d);field_counts[f]=field_counts.get(f,0)+1
 need(expected==5976,'all5976 expected snapshots traversed')
 result=dict(schema='scan480.exact14.readonly-diagnostic.v1',status='PASS_DIAGNOSTIC_FIELDS'if not differences and not missing and not failures else'FAIL_DIAGNOSTIC_FIELDS',cases=480,reference=pin(rr),native=pin(nr),expected_snapshots=expected,compared_snapshots=compared,expected_fields=expected*14,compared_fields=compared*14,difference_fields=len(differences),field_counts=field_counts,missing_snapshots=len(missing),observation_failures=len(failures),differences=differences,missing=missing,failures=failures,audit=audit,raw_frame_replay_performed=False,diagnostic_only=True,public31_gate_passed=False,production_qualified=False)
 raw=encode(result);(OUTPUT/'report.json').write_bytes(raw)
 summary={k:result[k]for k in('status','cases','expected_snapshots','compared_snapshots','difference_fields','field_counts','missing_snapshots','observation_failures')}
 summary['full_report']=pin(raw);summary['first_differences']=differences[:8]
 (OUTPUT/'summary.json').write_bytes(encode(summary));print(json.dumps({k:v for k,v in summary.items()if k!='first_differences'},sort_keys=True))
 return 0
if __name__=='__main__':raise SystemExit(main())
