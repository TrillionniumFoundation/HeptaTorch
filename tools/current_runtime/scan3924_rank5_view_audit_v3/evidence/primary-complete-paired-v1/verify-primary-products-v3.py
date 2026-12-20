"""Independently reread all 66 paired products and complete original build receipts."""
from pathlib import Path
import hashlib,json,stat
ROOT=Path('/tmp/HeptaTorch-scan3924-rank5-view-audit-H-v3/paired-native-v3-resume-v1')
OUT=Path(__file__).resolve().parent/'primary-products-v3.json'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1;b=p.read_bytes();assert s==p.lstat();return b,stat.S_IMODE(s.st_mode)
def main():
 raw,_=read(ROOT/'paired.json');assert pin(raw)==dict(bytes=102872,sha256='52658ef7af58fd45e873d05952402012f246a9a0012f79c318deab50c0bfae27');report=json.loads(raw)
 assert report['status']=='PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY' and report['tool_processes']==64 and report['products_count']==66
 expected=report['native'];assert expected==dict(bytes=13639680,sha256='e9aeb0563896bf01912041ef66cd18b2a9f02267496be52549178e5faf294603')
 products=[]
 for row in report['products']:
  a,am=read(ROOT/'native-first'/row['path']);b,bm=read(ROOT/'native-second'/row['path']);assert a==b and am==bm==row['mode'] and pin(a)=={k:row[k]for k in('bytes','sha256')};products.append(row)
 assert len(products)==66 and len({r['path']for r in products})==66
 receipts=[]
 for row in report['build_reports']:
  b,_=read(ROOT/row['path']);assert pin(b)=={k:row[k]for k in('bytes','sha256')};d=json.loads(b)
  assert d['status']=='PASS_NATIVE_BUILD_ONLY' and d['limits']==report['original_limits'] and not d['objects_reused'] and d['all_inputs_unchanged']
  assert len(d['units'])==d['units_planned']==31 and len(d['processes'])==32 and all(x['started'] and x['exit_code']==0 and x['stdout_EOF'] and x['stderr_EOF'] for x in d['processes'])
  assert d['native_sha256']==expected['sha256'] and d['native_bytes']==expected['bytes'];receipts.append(row)
 result=dict(schema='heptatorch.scan3924.rank5-v3.independent-primary-products.v1',status='PASS_ALL66_WHOLE_PAIRED_PRODUCTS_AND_ORIGINAL64_TOOL_RECEIPTS',source=report['source'],projected=report['projected_source'],native=expected,paired=pin(raw),products=products,build_reports=receipts,original_limits=report['original_limits'],whole_products_read=66,tool_processes=64,numerical_qualification=False,full_pytorch_rewrite_complete=False)
 with OUT.open('x')as f:f.write(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print(json.dumps({k:result[k]for k in('status','native','whole_products_read','tool_processes')},sort_keys=True))
if __name__=='__main__':main()
