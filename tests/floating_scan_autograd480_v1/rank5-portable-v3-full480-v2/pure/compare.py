#!/usr/bin/env python3
"""Exact original14 comparison across every frozen scan480 snapshot."""
import hashlib,json
FIELDS=('dtype','element_size','shape','strides','numel','storage_bytes','storage_offset','version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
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
def compare(reference,native):
 refs=reference['rows'];rows=native['observations']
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
 semantic=[]
 for i,(r,n) in enumerate(zip(refs,rows)):
  for field in ('backward','successful_backward','saved_error_count','snapshot_count','snapshots','warnings'):
   if type(r[field])is not type(n[field]) or r[field]!=n[field]: semantic.append(dict(index=i,field=field,reference=r[field],native=n[field]))
 return dict(schema='scan480.strict-comparison.v1',status='PASS'if not differences and not missing and not failures and not semantic else'FAIL',cases=480,expected_snapshots=expected,compared_snapshots=compared,expected_fields=expected*14,compared_fields=compared*14,difference_fields=len(differences),field_counts=field_counts,missing_snapshots=len(missing),observation_failures=len(failures),differences=differences,missing=missing,failures=failures,semantic_mismatches=semantic)
