"""Run the entire frozen main on local files; no H or SOURCE execution."""
import contextlib
import copy
import hashlib
import io
import json
from pathlib import Path
import signal
import sys
import zlib

HERE=Path(__file__).parent
ROOT=Path('/tmp/heptatorch-unified-source27-install-actual-transport-v1/actual-main-fixtures')
CODE=(HERE/'TRANSPORT.py').read_bytes()
BASE=json.loads((HERE/'REQUEST.json').read_bytes())

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode()
def version(p):
 s=p.stat();return ':'.join(str(getattr(s,k))for k in('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns'))

def main():
 assert pin(CODE)=={'bytes':5895,'sha256':'a648c11018d50652766e7ac95ec79ca6cd7268ec1fbfa48bf9f51f74a9ea5333'}
 ROOT.mkdir(parents=True,exist_ok=False)
 src=ROOT/'originals';src.mkdir()
 contents=[Path('/workspace/scratch/d5c0a953b5f8/sgd-alias-recovery-v1/INPUT_CENSUS.original.json').read_bytes(),Path('/tmp/heptatorch-unified-source27-install-actual-transport-v1/HANDOFF.actual.json').read_bytes(),Path('/tmp/heptatorch-unified-source27-install-actual-transport-v1/SOURCE_EXECUTION_ARGS.actual.json').read_bytes()]
 assert pin(contents[0])=={'bytes':4470539,'sha256':'fd2c0290c34c412f0eb570bd06c63008863b681bbe3bd051bde45f8a12995f5b'}
 inputs=[]
 for i,(role,b)in enumerate(zip(('REPORT','HANDOFF','SOURCE'),contents)):
  p=src/str(i);p.write_bytes(b);p.chmod(0o400)
  inputs.append(dict(role=role,input=dict(path=str(p),**pin(b)),version=version(p)))
 baseline={r['input']['path']:dict(pin=pin(Path(r['input']['path']).read_bytes()),version=version(Path(r['input']['path'])))for r in inputs}
 cases=[]
 def invoke(q,success,contains=None):
  raw=encoded(q);ns={'__name__':'local_full_transport_main_only'}
  exec(compile(CODE,'<whole-frozen-transport>','exec'),ns);ns['PACKET_PIN']=pin(raw)
  prior=sys.stdin;sys.stdin=io.TextIOWrapper(io.BytesIO(raw),encoding='utf-8');buf=io.StringIO();error=None
  try:
   with contextlib.redirect_stdout(buf):ns['main']()
  except BaseException as e:error=dict(type=type(e).__name__,message=str(e))
  finally:sys.stdin=prior;signal.alarm(0)
  assert(error is None)==success,(success,error)
  if contains is not None:assert contains in error['message'],error
  assert{p:dict(pin=pin(Path(p).read_bytes()),version=version(Path(p)))for p in baseline}==baseline
  return dict(passed=True,error=error,stdout=buf.getvalue(),input_versions_unchanged=True,fixture_request=pin(raw))
 q=copy.deepcopy(BASE);q['originals']=inputs;q['output']=str(ROOT/'successful-copy');q['staging']=q['output']+'.staging'
 r=invoke(q,True);out=Path(q['output']);expected={'REPORT.original.json.zlib','HANDOFF.original.json','SOURCE_EXECUTION_ARGS.original.json','REQUEST.original.json','TRANSPORT_REPORT.json','HANDOFF.json'}
 assert{p.name for p in out.iterdir()}==expected
 assert zlib.decompress((out/'REPORT.original.json.zlib').read_bytes())==contents[0]
 assert(out/'HANDOFF.original.json').read_bytes()==contents[1]and(out/'SOURCE_EXECUTION_ARGS.original.json').read_bytes()==contents[2]
 assert(out/'HANDOFF.json').read_text()==r['stdout']
 actual=json.loads((out/'TRANSPORT_REPORT.json').read_bytes());assert len(actual['original_source_reads'])==6 and len(actual['staging_readback'])==4
 r.update(name='complete-original-main-six-files-and-full4470539-byte-compression-inverse',compressed=pin((out/'REPORT.original.json.zlib').read_bytes()),full_fixture_report=pin((out/'TRANSPORT_REPORT.json').read_bytes()),final_files={p.name:pin(p.read_bytes())for p in out.iterdir()})
 cases.append(r)
 cases.append(dict(name='existing-final-directory-refused',**invoke(q,False,'fresh separate create-only transfer directory')))
 for name,change,contains in[
  ('wrong-whole-source-hash',lambda a:a['originals'][0]['input'].__setitem__('sha256','0'*64),'stable whole original input'),
  ('changed-original-version',lambda a:a['originals'][0].__setitem__('version',a['originals'][0]['version'].rsplit(':',1)[0]+':0'),'exact original immutable-read version'),
  ('changed-original-recovery-source',lambda a:a.__setitem__('original_recovery_utf8',a['original_recovery_utf8']+'\n'),'whole original recovery source'),
  ('increased-resource-refused',lambda a:a['resource'].__setitem__('cpu_seconds',16),'original unchanged archival budget'),
 ]:
  a=copy.deepcopy(q);a['output']=str(ROOT/name);a['staging']=a['output']+'.staging';change(a);cases.append(dict(name=name,**invoke(a,False,contains)));assert not Path(a['output']).exists()and not Path(a['staging']).exists()
 a=copy.deepcopy(q);a['output']=str(ROOT/'occupied-staging');a['staging']=a['output']+'.staging';Path(a['staging']).mkdir();cases.append(dict(name='existing-staging-directory-refused',**invoke(a,False,'fresh separate create-only transfer directory')))
 result=dict(schema='r54.unified.source27-install-transport.local-check.v1',status='PASS_SEVEN_ACTUAL_LOCAL_MAIN_CASES_ONLY',production_controller=pin(CODE),production_request=pin((HERE/'REQUEST.json').read_bytes()),fixture_input_source_census=pin(contents[0]),fixture_request_pin_explicitly_rebound_only_for_local_files=True,all_production_main_and_original_helper_functions_unchanged=True,cases=cases,complete_production_report_bytes_locally_available=False,H_executed=False,SOURCE_executed=False,full_SOURCE_admission=None)
 raw=encoded(result);p=HERE/'LOCAL_CHECK.json'
 with p.open('xb')as f:f.write(raw)
 print(json.dumps(dict(path=str(p),**pin(raw),git_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),case_count=len(cases))))

if __name__=='__main__':main()
