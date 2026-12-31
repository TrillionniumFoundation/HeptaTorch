#!/usr/bin/env python3
"""Verify exact transported original members; do not rerun applications."""
import argparse,base64,hashlib,io,json,zipfile,zlib
from pathlib import Path,PurePosixPath
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def parse(b):
 def pairs(rows):
  d={}
  for k,v in rows:
   assert k not in d;d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def same(b,r):assert pin(b)=={k:r[k]for k in('bytes','sha256')}
def materialize(root,rows,expected):
 pieces=[];offset=0;names=set()
 for r in rows:
  n=PurePosixPath(r['name']);assert not n.is_absolute()and '..'not in n.parts and str(n)not in names;names.add(str(n))
  b=(root/n).read_bytes();same(b,r);assert b.endswith(b'\n')and b.count(b'\n')==1
  x=base64.b64decode(b[:-1],validate=True);assert base64.b64encode(x)+b'\n'==b;same(x,r['decoded']);assert r['offset']==offset;offset+=len(x);pieces.append(x)
 b=b''.join(pieces);same(b,expected);return b
def main():
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();root=a.bundle
 m=parse((root/'COMPLETE_ZIP_MANIFEST_TRANSPORT.json').read_bytes());b=materialize(root,m['parts'],m['compressed']);d=zlib.decompressobj();x=d.decompress(b,m['decoded']['bytes']+1)
 assert len(x)==m['decoded']['bytes']and d.eof and not d.unconsumed_tail and not d.unused_data and d.flush()==b'';same(x,m['decoded']);source=parse(x)
 assert source['member_count']==len(source['members'])==11283 and source['member_bytes']==sum(r['bytes']for r in source['members'])==508864074
 index={r['name']:r for r in source['members']};assert len(index)==11283 and source['all_members_fully_crc_and_sha256_read']
 f=parse((root/'SELECTED_ORIGINAL_MEMBERS_TRANSPORT.json').read_bytes());b=materialize(root,f['parts'],f['derived_zip']);assert len(f['members'])==f['member_count']==493 and sum(r['bytes']for r in f['members'])==9778440
 assert f['original_zip']==dict(bytes=72220107,sha256='1b27e4d18c83f7c7ae4b62759bf7b0d1d6397619575bad081ecdd61192658236')
 named=[]
 with zipfile.ZipFile(io.BytesIO(b))as z:
  assert z.namelist()==[r['name']for r in f['members']]
  for r in f['members']:assert index[r['name']]==r;same(z.read(r['name']),r)
  sgd=[r for r in source['members']if r['name'].startswith('capacity-sgd-lifecycle/')and'/candidate110/'not in r['name']];assert len(sgd)==424 and all(r['name']in z.namelist()for r in sgd)
  v=parse(z.read('capacity-sgd-lifecycle/result/REPORT.json'));assert v['status']=='FAIL_CURRENT110_SGD112_AND_LIFECYCLE52'and v['named_passed']==0 and v['lifecycle_passed']==52 and v['native_frame_pairs']==3102 and v['actual_native_processes']==52
  for role in('client14','canonical-client14'):
   e=z.read('capacity-sgd-lifecycle/result/named-'+role+'.stderr');assert b'AssertionError: whole fixed current CI custody bridge'in e
   r=next(r for r in v['groups']if r['kind']=='named'and r['role']==role);assert r['status']=='FAIL'and r['native_processes']==0 and r['total']==56;named.append(dict(role=role,error=pin(e),native_processes=0))
  for n,c,k in[('api112',112,'passed'),('copy112',112,'comparison_passed'),('fixed208',208,'comparison_passed')]:
   r=parse(z.read('capacity-'+n+'/result/REPORT.json'));assert r[k]==c and r['status'].startswith('PASS_')
 result=dict(schema='r56.capacity-applications.complete-failure-custody-check.v1',status='PASS_EXACT_ARCHIVE_CUSTODY',original_run_id=52896692923,original_job_id=163761457244,original_actual_run_status='failure',original_artifact_member_count=11283,original_artifact_decoded_bytes=508864074,transported_exact_members=493,transported_exact_bytes=9778440,complete_failed_SGD_members=424,named=named,lifecycle_passed=52,native_frame_pairs=3102,API112_passed=112,copy112_passed=112,fixed208_passed=208,new_native_executed=False,new_application_qualification=None)
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open('xb')as out:out.write((json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
 print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
