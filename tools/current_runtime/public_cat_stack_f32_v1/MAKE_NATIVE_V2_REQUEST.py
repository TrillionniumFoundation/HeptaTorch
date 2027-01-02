#!/usr/bin/env python3
"""Bind the actual complete new machine result to the unchanged32/94 cohort."""
import argparse,copy,hashlib,json
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def bind(p):return dict(path=str(p),content=pin(p.read_bytes()))
def main():
 a=argparse.ArgumentParser(allow_abbrev=False)
 for n in('root','machine-report','machine-terminal'):a.add_argument('--'+n,type=Path,required=True)
 x=a.parse_args();D=x.root;old_raw=(D/'NATIVE_REQUEST.json').read_bytes();assert pin(old_raw)['sha256']=='3ecc732855779473989b9057e5d3e957c7ccac3b02e72758a98eabf836990756';old=json.loads(old_raw);q=copy.deepcopy(old);controls=D/'native-prepared-v2'
 bp=D/'native-bind-v2/NATIVE_IMAGE_BINDING.json';b=json.loads(bp.read_bytes());assert b['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and b['runtime']['content']['sha256']=='78728fdda0ec07f1a6766659d9003f0a6be5d2673ab883e3060feaa9d18cf12b'and b['image']['content']['sha256']=='efe6fb316f30b4132641abee6b60876f7b40f5ecc07b77b8271aea398ad33299'
 m=json.loads(x.machine_report.read_bytes());t=json.loads(x.machine_terminal.read_bytes());assert m['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and m['units_decoded']==64
 for k in ['all64_call_matrices_recomputed','all64_machine_frames_decoded','all14_limits_unchanged','all65_products_fully_read','all_inputs_unchanged']:assert m[k]is True,k
 assert all(m['native'][k]==b['image']['content'][k]for k in('bytes','sha256'))and m['native']['path']==b['image']['path']
 assert t['exit_code']==0 and t['stdout_EOF']is True and t['stderr_EOF']is True and not t['timed_out']
 q['client']=str(D/'gradfn-patch-v2/client');q['client_manifest']=bind(D/'gradfn-patch-v2/CLIENT14_MANIFEST.v3.json');q['image_binding']=bind(bp);q['image']={k:b['image'][k]for k in('path','content')}
 q['worker']=bind(controls/'CHECK_NATIVE_JOIN.v2.py');q['output']=str(D/'actual-native32-v2/result');q['worker_report_path']=q['output']+'/REPORT.json'
 q['control_inputs']=[bind(controls/n)for n in ['CHECK_NATIVE_JOIN.v2.py','JOIN_COMMON.py','RUN_JOIN_ONCE.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','PROC_EXIT_NATIVE_HELPERS.v2.py']]+[bind(x.machine_report),bind(x.machine_terminal)]
 q['actual_new_machine_precondition']={'report':bind(x.machine_report),'terminal':bind(x.machine_terminal),'status':m['status'],'application_qualification_inherited':False}
 keep=set(old)-{'client','client_manifest','image_binding','image','worker','output','worker_report_path','control_inputs'};assert all(q[k]==old[k]for k in keep)
 cm=json.loads(Path(q['client_manifest']['path']).read_bytes());assert len(cm)==14
 for n,w in cm.items():assert pin((Path(q['client'])/'heptatorch'/n).read_bytes())==w
 for role in ['plan','reference']:
  row=q[role];assert pin(Path(row['path']).read_bytes())==row['content']
 out=enc(q)
 with(D/'NATIVE_REQUEST.v2.json').open('xb')as f:f.write(out)
 relation=enc(dict(schema='heptatorch.cat-stack.native32.request-v1-v2.full-inverse.v1',before_raw=old_raw.decode(),after_raw=out.decode(),unchanged_keys=sorted(keep),actual_machine_precondition=q['actual_new_machine_precondition'],cases_and_reference_unchanged=True,old_native_not_rerun=True,native_executed=False))
 with(D/'NATIVE_REQUEST_V1_V2_RELATION.json').open('xb')as f:f.write(relation)
 print(json.dumps(dict(request=pin(out),relation=pin(relation),original_limits=q['limits'],cohort=q['cohort']),sort_keys=True))
if __name__=='__main__':main()
