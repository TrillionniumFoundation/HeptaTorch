#!/usr/bin/env python3
"""Bind the unchanged strict public192 replay to complete new native evidence."""
from pathlib import Path
import argparse,ast,base64,gzip,hashlib,json,os,stat,sys
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":11877133,"sha256":"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"}
IMAGE_SHA='57d0ac5576d3826a56d928a10256dffa767d20473d5e534531c4663c04532ac5'
REFERENCE={'bytes':1114498,'sha256':'ca4cdf54838a44e8717e51ab585a886443f119dad526eb9ed3385256d60f7819'}
ORIGINAL={'bytes':14817,'sha256':'e58a107717398efe2ae63f98403c728e1f061f874433b063b26f61b84e69120d'}
PREVIOUS={'bytes':14827,'sha256':'5fcb2f615e8b3051f5049dc91ae2ab376e25003c4fb6e2b790c98fb3b0c1d45f'}
REF=Path('/tmp/HeptaTorch-mse-loss3608-public192-reference-H-v1')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete input')
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input');return b
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644);need(read(p)==b,'complete written readback')
def encoded(d):return (json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def inverse(original,derived,changes):
 f=original.decode();r=derived.decode()
 for e in changes:
  need(f.count(e['before'])==e['count'],'whole forward occurrence');f=f.replace(e['before'],e['after'])
 for e in reversed(changes):
  need(r.count(e['after'])==e['count'],'whole reverse occurrence');r=r.replace(e['after'],e['before'])
 need(f.encode()==derived and r.encode()==original,'all original bytes restored')
def literal(raw,name):
 for n in ast.parse(raw).body:
  if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id==name for x in n.targets):return ast.literal_eval(n.value)
 raise ValueError('missing original literal '+name)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('native-root','preparation','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--execute',action='store_true');a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated exact source derivation')
 need(all(x.is_absolute() for x in (a.native_root,a.preparation,a.output)),'explicit complete roots')
 inputs={}
 def admit(path,want=None):
  raw=read(path);actual=pin(raw)
  if want is not None:need(actual==want,'complete pinned input '+str(path))
  inputs[str(path.resolve())]=actual;return raw
 lock=json.loads(admit(HERE/'source-lock.json'))
 for name,want in lock['files'].items():admit(HERE/name,want)
 old=admit(HERE/'previous-compare.py',PREVIOUS);original=admit(HERE/'basis-compare.py',ORIGINAL)
 oldrule=json.loads(admit(HERE/'previous-inverse.json'))
 need(oldrule['original']==ORIGINAL and oldrule['derived']==PREVIOUS,'original whole comparer endpoints');inverse(original,old,oldrule['changes'])
 package=a.native_root/'package';nmraw=admit(package/'native-source-manifest.json');nm=json.loads(nmraw)
 need(nm['source']==SOURCE and nm['native']['sha256']==IMAGE_SHA and len(nm['files'])==31,'whole actual new image source manifest')
 for name,want in nm['files'].items():admit(package/name,want)
 cold=json.loads(admit(package/'actual-cold-admission.json'))
 need(cold['source']==SOURCE and cold['native']==nm['native'] and cold['units']==32 and cold['products']==103 and cold['both_full_images_read'] and cold['all_complete_cold_reports_read'],'whole actual cold admission')
 outer=json.loads(admit(a.native_root/'report.json'))
 need(outer['status']=='PASS_MSE_PUBLIC192_NATIVE_OBSERVATIONS_ONLY' and outer['all_inputs_unchanged'] and outer['cases']==192 and outer['cycles']==288 and outer['snapshots']==1680 and outer['frames']==6624,'complete new public native controller')
 for phase in ('source-check','process'):
  term=json.loads(admit(a.native_root/phase/'terminal.json'));need(term==outer['processes'][phase] and term['exit_code']==0 and term['stdout_EOF'] and term['stderr_EOF'],'complete source and observer terminal')
  for stream in ('stdout','stderr'):admit(a.native_root/phase/('runner.'+stream),dict(bytes=term[stream+'_bytes'],sha256=term[stream+'_sha256']))
 resource=json.loads(admit(a.native_root/'sampled/report.json',outer['actual_report']))
 raw=admit(a.native_root/'sampled/native/report.json',resource['native_report']);actual=json.loads(raw)
 need(actual['status']=='PASS_ALL_PUBLIC_NATIVE_OBSERVATIONS' and actual['source']==SOURCE and actual['native']==nm['native'] and actual['cases']==192 and actual['cycles']==288 and actual['snapshots']==1680 and actual['frames']==6624 and not actual['failed_cases'],'all actual original public192 observations')
 admit(REF/'actual/actual-provenance/mse-loss-report.json',REFERENCE)
 need(admit(package/'cases.json')==admit(REF/'package/cases.json'),'complete unchanged independent reference matrix')
 a.preparation.mkdir(parents=True,exist_ok=False);out=a.preparation/'package';out.mkdir();current=old.decode();changes=[]
 def change(before,after):
  nonlocal current
  count=current.count(before);need(count>0 and before!=after,'exact source substitution');current=current.replace(before,after);changes.append(dict(before=before,after=after,count=count))
 for name,value in (('SOURCE',SOURCE),('NATIVE',nm['native']),('NATIVE_MANIFEST',pin(nmraw))):
  before=next(x for x in current.splitlines() if x.startswith(name+'='));change(before,name+'='+repr(value))
 change('heptatorch.mse-loss3608.public192.complete-comparison.v1','heptatorch.mse-loss3692.public192.complete-comparison.v1')
 candidate=current.encode();ast.parse(candidate);inverse(old,candidate,changes)
 for name in ('FIELDS','BAD','REF_MANIFEST'):need(literal(old,name)==literal(candidate,name),'original full comparison constant '+name)
 def main_body(b):
  tree=ast.parse(b);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main');return ast.dump(node,include_attributes=False)
 need(main_body(candidate.replace(b'heptatorch.mse-loss3692.public192.complete-comparison.v1',b'heptatorch.mse-loss3608.public192.complete-comparison.v1'))==main_body(old),'entire original mathematical and wire replay implementation')
 combined={**oldrule,'derived':pin(candidate),'changes':oldrule['changes']+changes}
 inverse(original,candidate,combined['changes'])
 write(out/'compare.py',candidate);write(out/'basis-compare.py',original);write(out/'inverse.json',encoded(combined))
 write(a.preparation/'new-comparer-inverse.json',encoded(dict(original=PREVIOUS,derived=pin(candidate),changes=changes,whole_original_inverse=True,all_original_numeric_and_wire_replay_bodies_unchanged=True)))
 template=admit(HERE/'basis-controller-template.py');current=template.decode();controller_changes=[]
 def bind(before,after):
  nonlocal current
  count=current.count(before);need(count>0 and before!=after,'exact controller substitution');current=current.replace(before,after);controller_changes.append(dict(before=before,after=after,count=count))
 bind('ROOT=Path("/tmp/HeptaTorch-mse-loss3608-public192-pure-H-v1")','ROOT=Path('+repr(str(a.output))+')')
 bind('NATIVE=Path("/tmp/HeptaTorch-mse-loss3608-public192-native-H-v1")','NATIVE=Path('+repr(str(a.native_root))+')')
 bind('COMPARE={"bytes":14827,"sha256":"5fcb2f615e8b3051f5049dc91ae2ab376e25003c4fb6e2b790c98fb3b0c1d45f"}','COMPARE='+repr(pin(candidate)))
 bind('44238a241f28c5542afbc46fd2dd1ce471f1d1c83ecfd616bbce30d9e32a094d',pin(raw)['sha256'])
 inverse(template,current.encode(),controller_changes);ast.parse(current)
 write(a.preparation/'controller-template.py',current.encode())
 write(a.preparation/'controller-inverse.json',encoded(dict(original=pin(template),derived=pin(current.encode()),changes=controller_changes,whole_original_inverse=True,original_process_limits_and_terminal_predicates_unchanged=True)))
 payload={q.name:dict(pin=pin(read(q)),base64=base64.b64encode(read(q)).decode()) for q in sorted(out.iterdir())}
 packed=base64.b64encode(gzip.compress(json.dumps(payload,sort_keys=True,separators=(',',':')).encode(),mtime=0)).decode();need(current.count('__PAYLOAD__')==1,'one whole package binding')
 controller=current.replace('__PAYLOAD__',packed).encode();ast.parse(controller);write(a.preparation/'controller.py',controller)
 for path,want in inputs.items():need(pin(read(Path(path)))==want,'all admitted complete inputs unchanged')
 result=dict(status='PASS_COMPLETE_COMMON3692_MSE_PUBLIC192_PURE_PREPARATION_ONLY',source=SOURCE,native=nm['native'],native_manifest=pin(nmraw),native_report=pin(raw),reference=REFERENCE,comparer=pin(candidate),controller=pin(controller),new_comparer_bindings=len(changes),controller_bindings=len(controller_changes),whole_original_comparer_inverse=True,all_inputs_unchanged=True,inputs=inputs,HIA_native_executed=False,Torch_executed=False,numerical_qualification=False)
 write(a.preparation/'preparation.json',encoded(result));print(json.dumps({k:v for k,v in result.items() if k!='inputs'},sort_keys=True),flush=True)
 if a.execute:os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(a.preparation/'controller.py')])
if __name__=='__main__':main()
