"""Complete fixed source/image admission for original216 independent replay."""
import argparse,ast,hashlib,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
NATIVE=Path('/data/heptatorch-root-layout2970-unary216-v2/native216')
OBSERVER=Path('/data/heptatorch-root-layout2970-unary216-v2/native-source')
BUILD=Path('/data/heptatorch-root-layout2970-cold-v1/paired/native-first')
PINS={
 str(NATIVE/'report.json'):dict(bytes=69346175,sha256='e5a323dfbee0f415f964847c74d33c213004f3405e1883d53b7445a988cefc32'),
 str(BUILD/'runtime.hepta'):dict(bytes=9708168,sha256='f2f3aff34f2c672ead4c1addad55e99973ea55a7c62d7b8f2c8c562cc9136aa7'),
 str(BUILD/'heptatorch'):dict(bytes=11161600,sha256='ff89975c9904cbedcd7201688bc019019efedcd57380593cdb745083e29dafab'),
 str(BUILD/'build.json'):dict(bytes=88963,sha256='edff615bc4ad7969cf2d56014df65b7aade50f5554d11fe23349262cc85fdd1a'),
 str(BUILD.parent/'report.json'):dict(bytes=83977,sha256='ceb9dff16015c6b940079cad79d2cbe18dd1801d318f96c087ac7dc61b628a57')}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def simple(v):return {k:v[k] for k in ('bytes','sha256')}
def read(p):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1,'ordinary complete fixed input')
 b=p.read_bytes();t=p.lstat();need(all(getattr(s,k)==getattr(t,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')) and len(b)==s.st_size,'full input stable');return b
def nonmain(raw):return {n.name:ast.get_source_segment(raw,n) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef)) and n.name!='main'}
def inverse(old,new,proof):
 need(pin(old.encode())==proof['basis'] and pin(new.encode())==proof['derived'],'entire pure before and after pins');current=old
 for e in proof['edits']:
  need(current.count(e['before'])==e['count']==1,'unique whole source edit');current=current.replace(e['before'],e['after'])
 need(current==new,'all derived pure source bytes explained')
 for e in reversed(proof['edits']):
  need(current.count(e['after'])==1,'unique whole source inverse');current=current.replace(e['after'],e['before'])
 need(current==old and nonmain(old)==nonmain(new),'every prior byte and every non-main replay function retained')
def verify(expected):
 idxraw=read(HERE/'source-index.json');need(pin(idxraw)['sha256']==expected,'whole externally fixed source index');index=json.loads(idxraw);files=index['files']
 need({p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}==set(files)|{'source-index.json'} and all(not p.is_symlink() for p in HERE.rglob('*')),'entire all-and-only source population')
 bodies={}
 for name,w in files.items():
  p=HERE/name;b=read(p);need(pin(b)=={k:w[k] for k in ('bytes','sha256','blob')} and stat.S_IMODE(p.stat().st_mode)==w['mode']==0o644,'whole source and explicit mode')
  bodies[name]=b.decode()
  if name.endswith('.py'):compile(bodies[name],str(p),'exec',dont_inherit=True)
 cp=json.loads(bodies['complete-controller-scope-inverse.json'])
 for key,basis_name,new_name in (('gate','basis/gate54.py','gate.py'),('run','basis/run54.py','run.py')):
  proof=cp[key];old=bodies[basis_name];new=bodies[new_name]
  need(pin(old.encode())==proof['basis'] and pin(new.encode())==proof['derived'],'whole controller before and after identities')
  current=old
  for edit in proof['edits']:
   need(current.count(edit['before'])==edit['count'],'whole controller forward count');current=current.replace(edit['before'],edit['after'])
  need(current==new,'entire controller successor')
  for edit in reversed(proof['edits']):
   need(current.count(edit['after'])==edit['count'],'whole controller reverse count');current=current.replace(edit['after'],edit['before'])
  need(current==old,'entire original controller recovered')
 inverse(bodies['basis/pure216-image2846.py'],bodies['pure.py'],json.loads(bodies['pure-image-inverse.json']))
 np=json.loads(bodies['native-image-inverse.json']);original=bodies['basis/native48-image2846.py'];derived=bodies['native-source/native48.py'];current=original
 need(pin(original.encode())==np['original'] and pin(derived.encode())==np['derived'],'entire original native image proof')
 for e in np['edits']:
  need(current.count(e['before'])==e['count']==1,'three actual native source identity edits');current=current.replace(e['before'],e['after'])
 need(current==derived and len(np['edits'])==3 and nonmain(original)==nonmain(derived),'entire native source inverse preserves all numeric functions')
 expected_names=set(np['original_observer21'])
 need(len(expected_names)==21 and {p.name for p in OBSERVER.iterdir()}==expected_names,'actual native observer all-and-only twenty-one files')
 inputs={}
 for name,w in np['original_observer21'].items():
  old_body=original if name=='native48.py' else bodies['native-source/'+name]
  need(pin(old_body.encode())=={k:w[k] for k in ('bytes','sha256','blob')},'all complete original native helpers and prior driver')
  p=OBSERVER/name;b=read(p);s=p.stat()
  need(b==bodies['native-source/'+name].encode() and stat.S_IMODE(s.st_mode)==0o600,'every complete actual native source and actual0600')
  inputs[str(p)]=dict(**simple(pin(b)),mode=stat.S_IMODE(s.st_mode))
 for path,w in PINS.items():
  b=read(path);need(simple(pin(b))==w,'every complete exact2970 existing input');inputs[path]=dict(**w,mode=stat.S_IMODE(Path(path).stat().st_mode))
 observed=json.loads(read(NATIVE/'report.json'));build=json.loads(read(BUILD/'build.json'))
 need(observed['status']=='PASS_FINITE_F64_UNARY_INPUT_MATMUL_AD' and observed['cases']==len(observed['rows'])==216 and observed['failed']==[] and observed['frames']==31976 and observed['complete_Owner_endpoints']==63952,'all original216 actual cases')
 need(observed['sources']=={str(OBSERVER/name):simple(pin(bodies['native-source/'+name].encode())) for name in expected_names},'entire recorded source population')
 need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['functions']==2970 and build['units_planned']==56 and build['objects_reused'] is False and build['all_inputs_unchanged'] is True,'original cold admission')
 for path,w in inputs.items():need(simple(pin(read(path)))==simple(w) and stat.S_IMODE(Path(path).stat().st_mode)==w['mode'],'every entire input unchanged')
 for name,w in files.items():need(pin(read(HERE/name))=={k:w[k] for k in ('bytes','sha256','blob')},'every frozen source unchanged')
 return dict(status='PASS_EXACT2970_COMPLETE216_PURE_SOURCE_AND_INPUTS',source_index=pin(idxraw),files=len(files)+1,observer_files=21,whole_original_native_inverse=True,whole_original_pure_inverse=True,all_Replay_predicates_unchanged=True,inputs=inputs,native_executed=False,Torch_executed=False,pure_qualification=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'true isolated admission')
 audit=dict(process_attempts=0,torch_import_attempts=0)
 def observe(event,args):
  if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp','pty.spawn') or event.startswith(('os.exec','os.spawn')):
   audit['process_attempts']+=1;raise RuntimeError('admission cannot create process')
  if event=='import' and args and str(args[0]).split('.')[0]=='torch':
   audit['torch_import_attempts']+=1;raise RuntimeError('admission cannot import Torch')
 sys.addaudithook(observe)
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--source-index-sha256',required=True);a.add_argument('--output',type=Path,required=True);args=a.parse_args();r=verify(args.source_index_sha256);need(audit==dict(process_attempts=0,torch_import_attempts=0),'zero actual process and Torch audit');r['audit']=audit
 with args.output.open('x') as f:f.write(json.dumps(r,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:r[k] for k in ('status','source_index','files','observer_files','audit')}),flush=True)
if __name__=='__main__':main()
