"""Bind observed reference metadata to the unchanged pure validation launch.

This creates data for the actual validator; it grants no reference qualification
and does not read, execute, modify or presume the contents of either capture.
"""
import argparse,hashlib,json
from pathlib import Path

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(ok,message):
 if not ok:raise AssertionError(message)
def relation(before,after,label):
 return dict(schema='r54.page-stack.probe-reference-ready-data-inverse.v1',label=label,
  before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),
  steps=[dict(offset=0,before=pin(before),after=pin(after),removed=before.decode(),inserted=after.decode())])
def derive(prepared,observed_rows):
 prepared=Path(prepared)
 original={n:(prepared/n).read_bytes()for n in('BIND_PROBE_REFERENCES.py','RUN_BIND_PROBE_REFERENCES.py','REQUEST.unbound.json','RUNNER_REQUEST.unbound.json','LAUNCH.unbound.json')}
 namespace={'__name__':'data_binding_for_actual_reference_validator'}
 exec(compile(original['BIND_PROBE_REFERENCES.py'],'complete_frozen_probe_reference_factory','exec'),namespace)
 q=json.loads(original['REQUEST.unbound.json']);need(all(v is None for v in q['references'].values()),'original two results still unbound')
 need(type(observed_rows)is dict and set(observed_rows)==set(q['references']),'exactly both original reference roles')
 q['references']=observed_rows;namespace['check_request'](q)
 rq=json.loads(original['RUNNER_REQUEST.unbound.json']);need(rq['request']==json.loads(original['REQUEST.unbound.json']),'original complete unbound factory request')
 need(rq['factory']==dict(**pin(original['BIND_PROBE_REFERENCES.py']),whole_utf8=original['BIND_PROBE_REFERENCES.py'].decode()),'whole exact original factory bytes')
 rq['request']=q
 launch=json.loads(original['LAUNCH.unbound.json'])
 need(launch['stdin']==original['RUNNER_REQUEST.unbound.json'].decode()and launch['args']==['-I','-S','-B','-c',original['RUN_BIND_PROBE_REFERENCES.py'].decode()],'whole exact original runner and unbound stdin')
 launch['stdin']=enc(rq).decode()
 need({k:v for k,v in launch.items()if k!='stdin'}=={k:v for k,v in json.loads(original['LAUNCH.unbound.json']).items()if k!='stdin'},'complete original args/resources/key remain exact')
 need({k:v for k,v in q.items()if k!='references'}=={k:v for k,v in json.loads(original['REQUEST.unbound.json']).items()if k!='references'},'only two observed reference rows bound')
 files={'REQUEST.ready.json':enc(q),'RUNNER_REQUEST.ready.json':enc(rq),'LAUNCH.ready.json':enc(launch)}
 inverses={name:relation(original[name.replace('.ready.','.unbound.')],raw,'complete data-only binding, actual validator still must run')for name,raw in files.items()}
 files['COMPLETE_READY_WHOLE_INVERSES.json']=enc(inverses)
 files['BINDING_STATUS.json']=enc(dict(schema='r54.page-stack.probe-reference-ready-metadata.v1',
  status='READY_TO_EXECUTE_FULL_PURE_REFERENCE_VALIDATOR_ONLY',reference_rows=observed_rows,
  fixed_original_factory=pin(original['BIND_PROBE_REFERENCES.py']),fixed_original_runner=pin(original['RUN_BIND_PROBE_REFERENCES.py']),
  original30CPU_60alarm_65outer_2GiB=True,ready_files={n:pin(b)for n,b in files.items()},
  genuine_reference_content_read=False,actual_reference_verification=None,native_qualification=None))
 return files

if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--prepared',required=True,type=Path)
 ap.add_argument('--actual-reference-rows',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);a=ap.parse_args()
 rows=json.loads(a.actual_reference_rows.read_bytes());files=derive(a.prepared,rows)
 need(not a.output.exists(),'fresh local binding output only');a.output.mkdir()
 for name,raw in files.items():
  with(a.output/name).open('xb')as f:f.write(raw)
  need((a.output/name).read_bytes()==raw,'complete local readback')
 print(json.dumps(dict(output=str(a.output),files={n:pin(b)for n,b in files.items()},actual_verification=None),sort_keys=True))
