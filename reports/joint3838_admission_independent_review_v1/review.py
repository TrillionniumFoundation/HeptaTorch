#!/usr/bin/env python3
"""Independently recheck the frozen38 source only; never call J.admit."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,sys
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 expected={'admission.py':dict(bytes=38901,sha256='04e6c71493040519cbfde42085378b39e4c64f3e03918c4d758463907f52f9df'),'source_evidence.py':dict(bytes=29362,sha256='25589b187ae58f962f1cab1ba78066a11aa03a583ef6d72915fa8928680586c4')}
 for n,w in expected.items():assert pin((a.package/n).read_bytes())==w
 attempts=[]
 def audit(event,args):
  if event in('subprocess.Popen','os.system','os.exec','os.posix_spawn','os.fork','ctypes.dlopen','socket.connect')or(event=='import'and args and isinstance(args[0],str)and(args[0]=='torch'or args[0].startswith('torch.'))):attempts.append(event);raise RuntimeError('independent source review denies process/native/Torch/network')
 sys.addaudithook(audit)
 path=a.package/'source_check.py';s=importlib.util.spec_from_file_location('independent_joint3838_source_check',path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);r=m.validate();assert not attempts
 result=dict(schema='heptatorch.joint3838.admission-independent-source-review.v1',status='PASS_COMPLETE_FROZEN_SOURCE_AND_WHOLE_INVERSES_ONLY',reviewed=expected,source_check=r,actual_J_admit_called=False,native_executed=False,Torch_executed=False,process_attempts=attempts,numerical_qualification_granted=False,notes=['The complete portable3837 admission is called on actual current parent paths before current source evidence. Its complete raw report must equal the recomputation with the explicit original CLI audit field.','The original204 status checker is pinned before import and its complete204 closure and seven controls are reexecuted.','Both component and parent source inverses, both projection policy/lock inverses, all800 physical members and all31 regenerated units remain required.','J physical tuple is dev,ino,size,mode,nlink,mtime,ctime. The nested E source ledger intentionally uses dev,ino,mode,nlink,size,mtime,ctime to match the original source producer. Consumers must use J.inputs for the J callback tuple.','All native/object/stack/linker/product reader code is retained except the exact31560 to31568 source count. All14 limits and actual1200 direct supervision remain required.','No full current J or runtime was executed by this review.'])
 raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();(a.output/'report.json').write_bytes(raw);print(json.dumps(dict(status=result['status'],report=pin(raw),source_files=r['source_files'],J_edits=r['whole_admission_edits'],E_edits=r['whole_source_evidence_edits'],controls=len(r['negative_controls']),actual_J_admit_called=False,native_executed=False),sort_keys=True))
if __name__=='__main__':main()
