#!/usr/bin/env python3
"""Bind one new predeclared cohort to original input bytes and a fresh output identity."""
import argparse,hashlib,json,os
from pathlib import Path
D=Path(__file__).resolve().parent;B=Path('/workspace/library-files/heptatorch-execution-cp175');N=B/'root-integrated-runtime-v5';T=Path('/tmp/heptatorch-precision-f32-sum-boundary-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def row(p,w=None):
 p=Path(p);v=pin(p.read_bytes())
 if w:assert all(v[k]==x for k,x in w.items()),str(p)
 return dict(path=str(p),content=v)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--kind',choices=['reference','candidate-native'],required=True);ap.add_argument('--cohort',choices=['short','layout','long'],required=True);a=ap.parse_args();plan=json.loads((D/'PLAN36.json').read_bytes());key=('reference-'if a.kind=='reference'else'native-')+a.cohort+'-v1';request=D/(key+'.REQUEST.json');output=T/key/'result';persist=D/key/'REPORT.json';assert not request.exists()and not output.exists()and not persist.exists();count=len(plan['cohorts'][a.cohort])
 controls=[row(D/name)for name in ('SUM_COMMON.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','PROC_EXIT_NATIVE_HELPERS.v2.py','RUN_SUM_BOUNDARY_ONCE.py','PLAN36.json')];worker=row(D/'CHECK_SUM_BOUNDARY.py');q=dict(schema='heptatorch.D5.sum-boundary.once-request.v1',kind=a.kind,cohort_name=a.cohort,cohort=dict(cases=count,stages=3*count),limits=plan['limits'],worker=worker,control_inputs=controls,plan=row(D/'PLAN36.json'),output=str(output),persistent_report=str(persist),worker_report_path=str(output/'REPORT.json'),expected_worker_status='PASS_COMPLETE_FIXED_TORCH_SUM_COHORT'if a.kind=='reference'else'PASS_COMPLETE_NATIVE_SUM_COHORT',ordinary_public_API_only=True,no_old_identity_replayed=True)
 if a.kind=='reference':
  site=Path('/tmp/heptatorch-fixed-torch215-constant-local-v2/site');mr=row(site.parent/'LOCALIZED_SITE_MANIFEST.json',dict(bytes=5811588,sha256='96f797a10f414d8078121dcf9fb6ddb31a54fe5633f1f2bb1d62a4e8cd47cf26'));q.update(site=str(site),site_manifest=mr);controls.append(mr)
 else:
  rpath=D/('reference-'+a.cohort+'-v1')/'REPORT.json';ref=row(rpath);j=json.loads(rpath.read_bytes());assert j['status']=='PASS_COMPLETE_FIXED_TORCH_SUM_COHORT'and j['completed_cases']==j['passed_cases']==count and j['completed_stages']==3*count
  q.update(reference=ref,client=str(N/'multistep-client16-v2/client'),client_manifest=row(N/'multistep-client16-v2/MANIFEST.json',dict(bytes=3088,sha256='68d76949fc233796ce469681e3a5e05a69d043325872f9a1cba11d8329838ced')),image_binding=row(N/'native-binding-v1/NATIVE_IMAGE_BINDING.json',dict(bytes=255912,sha256='7f6af99bbfca6fa74e7d9f21e48eb28eb31163c904400b279bbfd81fed078311')),machine=row(N/'machine-v2/controls/result/REPORT.json',dict(bytes=141843,sha256='5f70bc7bf8915173aafc1fbe101a97fe1e22ec78c1a1a1d330e4ee09edd26dfa')))
  controls.extend(q[k]for k in('reference','client_manifest','image_binding','machine'))
 assert os.statvfs('/tmp').f_bavail*os.statvfs('/tmp').f_frsize>=64*1024*1024
 raw=(json.dumps(q,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with request.open('xb')as f:f.write(raw)
 assert request.read_bytes()==raw;print(json.dumps(dict(status='PASS_COMPLETE_NEW_REQUEST_PREPARED',path=str(request),**pin(raw),cohort=q['cohort'],kind=a.kind)))
if __name__=='__main__':main()
