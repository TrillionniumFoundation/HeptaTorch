#!/usr/bin/env python3
"""Source-only real-record seam controls; these do not grant native qualification."""
from pathlib import Path
import hashlib,importlib.util,json,re,sys
HERE=Path(__file__).resolve().parent
PACKAGE=HERE.parent
ROOT=PACKAGE.parents[2]
BASE=ROOT.parent
def sha(x):return hashlib.sha256(x).hexdigest()
def load(path,name,pin):
 raw=path.read_bytes();assert sha(raw)==pin
 spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),mod.__dict__)
 return mod
def main():
 assert sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
 m=load(PACKAGE/'resource_gate.py','resource_preflight_gate','20ecc67c4a1fe51b648e2645aad6908ee98a9f78c9d73df7d52fb14fe9335969')
 c=load(ROOT/'tools/current_runtime/integrated_activation1052_mixed/cases.py','resource_preflight_original_cases',m.FROZEN_CASES)
 reader=load(PACKAGE/'read_record.py','resource_preflight_reader','5ce0da0c8e41044508877576847e925fd34c0594894cf4566369fc7e38e189a2')
 log=BASE/'logsigmoid1029/supervised-v3/live-backward-resource/qualification'
 files={name:(log/name).read_bytes() for name in m.OS_FILES}
 pid=int(re.findall(rb'^Pid:\s+(\d+)\s*$',files['status-before.txt'],re.M)[0])
 observation=m.os_record(files,pid)
 controls=[]
 def refused(name,fn):
  try:fn()
  except (AssertionError,RuntimeError,UnicodeError,ValueError):controls.append(dict(name=name,refused=True))
  else:raise AssertionError('did not refuse '+name)
 refused('foreign-native-PID',lambda:m.os_record(files,pid+1))
 for name in m.OS_FILES:
  changed=dict(files);changed.pop(name)
  refused('missing-'+name,lambda changed=changed:m.os_record(changed,pid))
 changed=dict(files);changed['limits-after.txt']+=b'x'
 refused('incomplete-original-limit-restoration',lambda:m.os_record(changed,pid))
 changed=dict(files);changed['status-before.txt']=re.sub(rb'^VmSize:\s+\d+\s+kB',b'VmSize: 1 kB',changed['status-before.txt'],flags=re.M)
 refused('wrong-real-VM-headroom',lambda:m.os_record(changed,pid))
 changed=dict(files);changed['limits-restricted.txt']=changed['limits-before.txt']
 refused('restriction-not-applied',lambda:m.os_record(changed,pid))
 for event,args in (('resource.prlimit',(1,9)),('resource.setrlimit',(9,(-1,-1))),
                    ('subprocess.Popen',('anything',)),('os.system',('anything',)),
                    ('import',('torch',)),('import',('torch.nn',)),('open',('/proc/1/status','r',0))):
  refused('pure-reader-'+event+'-'+str(args[0]),lambda event=event,args=args:reader.pure_audit(event,args))
 rows=m.cases(c)
 assert len(rows)==2 and [row['original_graph_case'] for row in rows]==[702,18]
 assert [row['graph']['name'] for row in rows]==list(m.GRAPH_NAMES)
 for row in rows:
  assert row['graph']==c.cases()[row['original_graph_case']]['graph']
  assert row['geometry']['shape']==[256,1,256]
  assert len(bytes.fromhex(row['geometry']['root_hex']))==len(bytes.fromhex(row['geometry']['seed_root_hex']))==262144
  assert row['backward_rounds']==2 and row['hold_first_gradient_aliases']
 for path in PACKAGE.glob('*.py'):
  compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0)
 assert 'torch' not in sys.modules
 result=dict(schema='heptatorch.mixed-resource.source-preflight.v1',status='PASS_SOURCE_AND_RECORDED_OS_SEAMS_ONLY',
  additional_cases=2,case_bytes=len(m.data(rows)),cases_sha256=sha(m.data(rows)),negative_controls=controls,
  original_OS_files={name:dict(bytes=len(raw),sha256=sha(raw)) for name,raw in files.items()},
  real_record_pid=pid,real_record_vm_bytes=observation['native_vm_bytes'],
  native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 out=HERE/'preflight-explicit-v2.json'
 with out.open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
 print(json.dumps(dict(status=result['status'],negative_controls=len(controls),cases_sha256=result['cases_sha256'],
  report_sha256=sha(out.read_bytes()),report_bytes=out.stat().st_size),sort_keys=True),flush=True)
if __name__=='__main__':main()
