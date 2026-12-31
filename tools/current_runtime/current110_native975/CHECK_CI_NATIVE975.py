#!/usr/bin/env python3
"""Actual local source/filesystem checks and labelled structural fixtures, never numerical qualification."""
import argparse,ast,copy,hashlib,json,os,sys,tempfile,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def load(name,file):
 raw=(ROOT/file).read_bytes();m=types.ModuleType(name);m.__file__=str(ROOT/file)
 exec(compile(raw,m.__file__,'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def functions(raw):
 s=raw.decode();return {n.name:ast.get_source_segment(s,n).encode() for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
RESULTS=[]
def check(name,kind,body):
 body();RESULTS.append(dict(name=name,category=kind,status='PASS'))
def equal(a,b):assert a==b,(a,b)
def reject(body,substring=None):
 try:body()
 except (ValueError,AssertionError,KeyError,FileNotFoundError,TypeError) as e:
  if substring is not None:assert substring in str(e),(substring,str(e))
  return
 raise AssertionError('expected real refusal')
def replay(raw):
 q=json.loads(raw);before=q['before']['whole_utf8'].encode();after=q['after']['whole_utf8'].encode()
 assert pin(before)=={k:q['before'][k] for k in ('bytes','sha256')};assert pin(after)=={k:q['after'][k] for k in ('bytes','sha256')}
 value=before
 for e in q['edits']:
  at=e['offset'];a=e['removed'].encode();b=e['inserted'].encode();assert pin(value)==e['before'] and value[at:at+len(a)]==a
  value=value[:at]+b+value[at+len(a):];assert pin(value)==e['after']
 assert value==after
 for e in reversed(q['edits']):
  at=e['offset'];a=e['removed'].encode();b=e['inserted'].encode();assert pin(value)==e['after'] and value[at:at+len(b)]==b
  value=value[:at]+a+value[at+len(b):];assert pin(value)==e['before']
 assert value==before;return q

def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert not a.output.exists()
 F=load('_factory','BIND_CI_NATIVE975.py');B=load('_authority','CI_NATIVE975_AUTHORITY.py');P=load('_provenance','CI_REFERENCE975_PROVENANCE.py');D=load('_driver','RUN_CI_NATIVE975.py');O=load('_original_driver','RUN_ORIGINAL_REFERENCE_COLLECTION_CI.py');C=load('_strict','adapters.py')
 aliases={'current_build.py':'native_current_build.py','NUMERIC_ACTUAL_ADMISSION.py':'native_admission.py','CURRENT_NATIVE_AUTHORITY.py':'native_authority.py','PRODUCER_BINDING.json':'producer_binding.json','ORIGINAL_INPUTS.json':'original_inputs.json','COMPLETE_ROUTE_RELATIONS.json':'complete_route.json'}
 original={n:(ROOT/aliases.get(n,n)).read_bytes() for n in F.CHECKPOINT_PINS}
 for n,w in F.CHECKPOINT_PINS.items():check('whole original '+n,'whole-source',lambda n=n,w=w:equal(pin(original[n]),w))
 def branches():
  output,relations=F.rewritten_sources(original);assert {n for n in output if output[n]!=original[n]}=={'current_build.py','runtime_support.py'}
  for n,q in relations.items():
   z=replay(enc(q));assert z['before']['whole_utf8'].encode()==original[n] and z['after']['whole_utf8'].encode()==output[n];compile(output[n],n,'exec')
 check('two complete branches and other ten unchanged checkpoint files','whole-inverse',branches)
 for n,before,after,count in [('DRIVER','RUN_ORIGINAL_REFERENCE_COLLECTION_CI.py','RUN_CI_NATIVE975.py',5),('PIPELINE','RUN_ORIGINAL975_REFERENCE_PIPELINE.py','RUN_CI_NATIVE975_PIPELINE.py',4)]:
  def inverse(n=n,before=before,after=after,count=count):
   q=replay((ROOT/('COMPLETE_NATIVE975_'+n+'_INVERSE.json')).read_bytes());assert len(q['edits'])==count
   assert q['before']['whole_utf8'].encode()==(ROOT/before).read_bytes() and q['after']['whole_utf8'].encode()==(ROOT/after).read_bytes()
  check(n+' cumulative full inverse','whole-inverse',inverse)
 before=functions((ROOT/'RUN_ORIGINAL_REFERENCE_COLLECTION_CI.py').read_bytes());after=functions((ROOT/'RUN_CI_NATIVE975.py').read_bytes());kept=[n for n in before if n not in ('main','observe_limits')]
 assert len(kept)==15
 check('all15 complete original child/readback helper bodies','whole-source',lambda:equal([n for n in kept if before[n]!=after[n]],[]))
 for name in ['CI_NATIVE975_AUTHORITY.py','CI_REFERENCE975_PROVENANCE.py','BIND_CI_NATIVE975.py','RUN_CI_NATIVE975.py','RUN_CI_NATIVE975_PIPELINE.py','CI_ADMISSION.py']:
  check('complete AST '+name,'syntax',lambda name=name:compile((ROOT/name).read_bytes(),name,'exec',dont_inherit=True,optimize=0))
 for m in (F,B,P,D):
  check(m.__name__+' full u64','JSON',lambda m=m:equal(m.parse(b'{"v":18446744073709551615}')['v'],2**64-1))
  check(m.__name__+' duplicate rejection','negative',lambda m=m:reject(lambda:m.parse(b'{"v":1,"v":2}'),'duplicate'))
  check(m.__name__+' NaN rejection','negative',lambda m=m:reject(lambda:m.parse(b'{"v":NaN}'),'nonfinite'))
 good=dict(repo=ROOT,head='a'*40,run_id='123',attempt='1',controls=ROOT,reference_report=ROOT/'REPORT.json',reference_bytes=1,reference_sha256='b'*64,native_report=ROOT/'N.json',machine_report=ROOT/'M.json')
 check('bound declarations shape only','explicit-fixture',lambda:F.declarations(types.SimpleNamespace(**good)))
 for key in good:
  bad={**good,key:None};check('missing '+key,'negative',lambda bad=bad:reject(lambda:F.declarations(types.SimpleNamespace(**bad)),'unbound'))
 for key,value in [('head','z'*40),('run_id','0'),('attempt','0'),('reference_bytes',0),('reference_sha256','c'*63)]:
  bad={**good,key:value};check('invalid '+key,'negative',lambda bad=bad:reject(lambda:F.declarations(types.SimpleNamespace(**bad))))
 check('unbound native authority','negative',lambda:reject(lambda:B.prepare(ROOT,ROOT,dict(schema=B.ENDPOINT_SCHEMA,candidate=None,source_index=None,build_report=None,native=None,supervised_report=None),C),'unbound'))
 check('unbound reference authority','negative',lambda:reject(lambda:P.verify(C,None,ROOT),'closed'))
 with tempfile.TemporaryDirectory(prefix='native975-local-') as temp:
  root=Path(temp);path=root/'input';raw=b'{"v":18446744073709551615}\n';path.write_bytes(raw);row=dict(path=str(path),**pin(raw));take,final,watched=B.watcher(C)
  check('complete input and final whole read','physical-read',lambda:(equal(take(row),raw),final()))
  check('changed full digest','negative',lambda:reject(lambda:take({**row,'sha256':'0'*64})))
  link=root/'symlink';link.symlink_to(path);check('symlink input','negative',lambda:reject(lambda:F.read(link)))
  hard=root/'hardlink';os.link(path,hard);check('multiple physical links','negative',lambda:reject(lambda:F.read(path),'one regular'));hard.unlink()
  prior=path.stat();path.write_bytes(raw);os.utime(path,ns=(prior.st_atime_ns,prior.st_mtime_ns));check('same bytes changed physical version','negative',lambda:reject(lambda:take(row),'version'))
  out=root/'unbound';check('actual derive unbound no output','negative',lambda:reject(lambda:F.materialize(types.SimpleNamespace(**{**good,'native_report':None}),out),'unbound'));assert not out.exists()
  X=load('_fixtures','CHECK_CI_NATIVE975_FIXTURES.py');X.run(B,C,P,O,D,root,ROOT,check,reject,equal,replay)
 result=dict(schema='heptatorch.logical-not.ci-native975.local-checks.v1',status='PASS_LOCAL_SOURCE_AND_BOUNDARY_CHECKS_ONLY',checks=RESULTS,checks_count=len(RESULTS),complete_original_aggregate=pin(original['native_compare.py']),kept_original_driver_helpers=kept,Python_version=sys.version,actual_cgroup_execution=False,actual_reference_collection=False,actual_native_execution=False,numerical_qualification=None,fixture_results_are_not_actual_evidence=True)
 a.output.write_bytes(enc(result));print(json.dumps(dict(report=pin(enc(result)),checks=len(RESULTS)),sort_keys=True))
if __name__=='__main__':main()
