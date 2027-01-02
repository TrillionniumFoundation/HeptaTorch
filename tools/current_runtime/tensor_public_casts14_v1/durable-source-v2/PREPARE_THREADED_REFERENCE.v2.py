#!/usr/bin/env python3
"""Preserve the cast contract while joining four complete read-only site audits."""
import ast, hashlib, json
from pathlib import Path

ROOT = Path('/workspace/library-files/heptatorch-execution-cp175/root-tensor-casts-v2')
def pin(b):
    return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(v):
    return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b

old_path=ROOT/'controls-v1/CAST_WORKER.v1.py'
old=old_path.read_bytes()
assert pin(old)['sha256']=='3f43b73f785662f08534d8d7b1e6678141ab273f48021aa3868df668c896a66a'
text=old.decode();start=text.index('def site_audit(');end=text.index('\ndef snapshot(',start)
before=text[start:end]
after='''def site_audit(C,site,manifest,raw):
 from concurrent.futures import ThreadPoolExecutor
 C.need({str(p.relative_to(site))for p in site.rglob('*')if p.is_file()}==set(manifest),'complete installed site population')
 def audit_one(item):
  name,w=item
  p=site/name;s=p.stat();C.need(not p.is_symlink()and s.st_size==w['bytes']and C.physical(p)==w['physical_decimal_strings'],'exact new localized site physical identity')
  with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
  C.need(d==w['sha256']and p.stat()==s,'whole stable installed bytes')
  return True
 completed=0
 with ThreadPoolExecutor(max_workers=4,thread_name_prefix='fixed_site_read')as pool:
  for ok in pool.map(audit_one,manifest.items()):
   C.need(ok is True,'complete joined site file audit');completed+=1
 C.need(completed==len(manifest),'every installed file future joined')
 return dict(files=len(manifest),bytes=sum(x['bytes']for x in manifest.values()),manifest=C.pin(raw),whole_population=True)
'''
new=(text[:start]+after+text[end:]).encode()
assert new.decode().replace(after,before,1).encode()==old
def other_tree(b):
    t=ast.parse(b);t.body=[n for n in t.body if not(isinstance(n,ast.FunctionDef)and n.name=='site_audit')]
    return ast.dump(t,include_attributes=False)
assert other_tree(old)==other_tree(new)
worker=ROOT/'controls-v2/CAST_WORKER.v2.py'
relation=ROOT/'controls-v2/COMPLETE_SITE_AUDIT_INVERSE.json'
put(worker,new)
put(relation,enc({'schema':'heptatorch.tensor-casts14.complete-site-audit-inverse.v2','old':{'path':str(old_path),'content':pin(old),'utf8':text},'new':{'path':str(worker),'content':pin(new),'utf8':new.decode()},'changed_function':'site_audit','old_function_utf8':before,'new_function_utf8':after,'whole_inverse_equal':True,'all_other_AST_equal':True,'full_15400_population_unchanged':True,'all_complete_file_SHA256_and_physical_before_after_checks_unchanged':True,'max_read_only_workers':4,'every_future_joined_before_return':True,'original_90_CPU_120_worker_150_outer_2GiB_limits_unchanged':True,'numeric_snapshot_wire_and_comparison_functions_byte_identical':True,'native_or_Torch_execution':False}))
old_request=(ROOT/'REQUEST.reference-v1.json').read_bytes();q=json.loads(old_request)
assert q['kind']=='reference' and q['cohort']=={'cases':56,'stages':168}
q['worker']={'path':str(worker),'content':{k:v for k,v in pin(new).items()if k!='git_blob_sha'}}
q['output']=str(ROOT/'reference-v2/result');q['persistent_report']=str(ROOT/'reference-v2/REPORT.json');q['worker_report_path']=str(ROOT/'reference-v2/result/REPORT.json')
q['control_inputs'].append({'path':str(relation),'content':{k:v for k,v in pin(relation.read_bytes()).items()if k!='git_blob_sha'}})
request=ROOT/'REQUEST.reference-v2.json';put(request,enc(q))
put(ROOT/'controls-v2/COMPLETE_REQUEST_INVERSE.json',enc({'schema':'heptatorch.tensor-casts14.complete-reference-request-inverse.v2','old':{'content':pin(old_request),'utf8':old_request.decode()},'new':{'content':pin(request.read_bytes()),'utf8':request.read_text()},'old_request_dispatched':False,'numerical_plan_site_manifest_resource_caps_and_comparison_unchanged':True}))
print(json.dumps({'status':'PASS_COMPLETE_IO_ONLY_CONTROL_PREPARATION','files':[{'path':str(p),'content':pin(p.read_bytes())}for p in(worker,relation,request,ROOT/'controls-v2/COMPLETE_REQUEST_INVERSE.json')],'Torch_executed':False,'native_executed':False}))
