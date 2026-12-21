"""Full-source, cold-product and offline wire checks for bounded complex fill."""
import argparse,ast,hashlib,json,os,stat,struct,subprocess,sys,time,types
from pathlib import Path
ATTRS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
SOURCE='a3c330d6d93b2ecf8086b0625701411b6c4aa1e8b119dc48216f4eb77dc43de5'
IMAGE='461d80c3eaa3eb0d217dd4576985b8fc2a0c665a8f60aa6ba0acd32c6ed0bd7c'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in ['originals','index','output']:p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--replay',action='store_true');a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic();seen={};children=[]
 def read(q,expected=None):
  q=q.resolve(strict=True);s=q.lstat();assert stat.S_ISREG(s.st_mode) and not q.is_symlink();ph={k:getattr(s,k) for k in ATTRS};b=q.read_bytes();assert {k:getattr(q.lstat(),k) for k in ATTRS}==ph
  if expected:assert pin(b)=={k:expected[k] for k in ('bytes','sha256')},str(q)
  row={**pin(b),'physical':ph};assert str(q) not in seen or seen[str(q)]==row;seen[str(q)]=row;return b
 def save(name,x):
  q=a.output/name;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open('xb') as f:assert f.write(enc(x))==len(enc(x));f.flush();os.fsync(f.fileno())
 def run(label,argv,expected_exit=0):
  q=a.output/label;q.mkdir();save(label+'/request.json',{'argv':argv,'timeout_seconds':120,'stdin_bytes':0});t=time.monotonic()
  with (q/'stdout.bin').open('xb') as so,(q/'stderr.bin').open('xb') as se:r=subprocess.run(argv,cwd='/tmp',stdin=subprocess.DEVNULL,stdout=so,stderr=se,timeout=120)
  terminal={'label':label,'exit_code':r.returncode,'expected_exit_code':expected_exit,'elapsed_seconds':time.monotonic()-t,'stdout':pin(read(q/'stdout.bin')),'stderr':pin(read(q/'stderr.bin')),'stdout_EOF':True,'stderr_EOF':True};save(label+'/terminal.json',terminal);children.append(terminal);assert r.returncode==expected_exit,terminal
 W=a.originals/'task';T=a.originals/'candidate-build';B=a.originals/'basis';BN=a.originals/'basis-native';CB=a.originals/'client-basis';C=T/'materialized-v1/candidate';S=C/'tools/current_runtime/source';N=T/'cold-v2/native'
 index=json.loads(read(a.index));mapping={r['original']:r for r in index['files']};assert len(mapping)==index['count']
 def original(path,expected):
  row=mapping[path];assert all(row[k]==expected[k] for k in ('bytes','sha256'))
  if 'physical' in expected:assert row['physical']==expected['physical'],path
  return read(a.originals/row['logical'],expected)
 for relative in ['cold-ledger-v2/inputs-before.json','candidate44-v1/inputs-before.json','baseline44-v1/inputs-before.json','boundaries-v1/inputs-before.json']:
  before=json.loads(read(W/relative));after=json.loads(read(W/relative.replace('before','after')));assert before==after
  for item in before if isinstance(before,list) else [{'path':k,**v} for k,v in before.items()]:original(item['path'],item)
 for item in json.loads(read(T/'materialized-v1/inputs-before.json')):original(item['path'],item)
 build=json.loads(read(N/'build.json'));assert build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==SOURCE and build['native_sha256']==IMAGE
 assert build['all_inputs_unchanged'] and not build['objects_reused'] and len(build['processes'])==32 and len(build['units'])==31
 for path,expected in build['inputs'].items():original(path,expected)
 bpath=C/'tools/current_runtime/build.py';braw=read(bpath);assert pin(braw)['sha256']=='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
 builder=types.ModuleType('original_builder');builder.__file__=str(bpath);exec(compile(braw,str(bpath),'exec'),builder.__dict__)
 manifest=json.loads(read(S/'manifest.json'));runtime,units,summary=builder.check_sources(manifest,S,lambda p,h=None:read(p,{'bytes':p.stat().st_size,'sha256':h}) if h else read(p));assert pin(runtime)['sha256']==SOURCE and build['limits']==builder.LIMITS
 iraw=read(C/'tools/stack_budget/inspect_stack.py');assert pin(iraw)['sha256']==builder.INSPECTOR
 inspector=types.ModuleType('original_inspector');exec(compile(iraw,'<original_inspector>','exec'),inspector.__dict__)
 objects=[];views=[]
 for (entry,source,parsed),record,process in zip(units,build['units'],build['processes'][:-1],strict=True):
  name=entry['name'];assert name==record['name']==process['name'] and record['source_sha256']==pin(source)['sha256'];obj=read(N/(name+'.o'))
  assert pin(obj)=={'bytes':record['object_bytes'],'sha256':record['object_sha256']}
  assert process['input_bytes']==len(source) and process['input_sha256']==pin(source)['sha256'] and process['stdout_bytes']==len(obj) and process['stdout_sha256']==pin(obj)['sha256']
  assert read(N/(name+'.stderr'))==b'' and process['exit_code']==0 and process['stderr_bytes']==0 and process['started'] and process['stdout_EOF'] and process['stderr_EOF']
  objects.append(obj);views.append(inspector.inspect(source,obj))
 stack=inspector.longest(views);assert {k:v for k,v in stack.items() if k!='per_function_path_bytes'}==build['stack']
 link=b'HIACGS01'+struct.pack('<3Q',31,4,0)+b'step'+b''.join(struct.pack('<Q',len(b))+b for b in objects)
 assert read(N/'link.request.bin')==link
 image=read(N/'heptatorch',{'bytes':build['native_bytes'],'sha256':IMAGE});lp=build['processes'][-1]
 assert lp['name']=='link' and lp['exit_code']==0 and lp['started'] and lp['stdout_EOF'] and lp['stderr_EOF'] and lp['stderr_bytes']==0
 assert {'bytes':lp['input_bytes'],'sha256':lp['input_sha256']}==pin(link) and {'bytes':lp['stdout_bytes'],'sha256':lp['stdout_sha256']}==pin(image) and read(N/'link.stderr')==b''
 assert stat.S_IMODE((N/'heptatorch').stat().st_mode)==0o500
 py=[sys.executable,'-I','-S','-B'];out=a.output/'rematerialized'
 run('source-rebuild',py+[str(W/'materialize_v1.py'),'--basis',str(B/'candidate'),'--toolchain',str(B/'toolchain'),'--generator',str(W/'generate_v1.py'),'--delta',str(W/'delta-v1'),'--output',str(out)])
 products=['runtime.hepta','manifest.json']+[u['path'] for u in manifest['units']]
 for relative in products:assert read(out/'candidate/tools/current_runtime/source'/relative)==read(S/relative),relative
 before=read(CB/'bindings/python/heptatorch/_tensor.py');after=read(W/'client-v1/bindings/python/heptatorch/_tensor.py');method=read(W/'client-v1/delta/method.py')
 assert pin(before)['sha256']=='8cefcdd0b264da70aa0dccbaaba041271fa2a4ec813342bb0e78fea584c5c3de' and pin(after)['sha256']=='ba96a5fd4e7b8b023f3e7ab59129e694a03f1d63a81798c369d6250f23ed07b8'
 assert after.count(method)==1 and after.replace(method,b'',1)==before
 tree=ast.parse(after);tc=next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=='Tensor');tc.body.remove(next(x for x in tc.body if isinstance(x,ast.FunctionDef) and x.name=='fill_'));assert ast.dump(tree,include_attributes=False)==ast.dump(ast.parse(before),include_attributes=False)
 for file in (CB/'bindings/python/heptatorch').glob('*.py'):
  if file.name!='_tensor.py':assert read(file)==read(W/'client-v1/bindings/python/heptatorch'/file.name)
 if a.replay:
  common=['--bindings',str(W/'client-v1/bindings/python/heptatorch'),'--plan',str(W/'reference-plan-v1.json')]
  for label,native,source,observed in [('baseline',BN,B/'candidate/tools/current_runtime/source',W/'baseline44-v1'),('candidate',N,S,W/'candidate44-v1')]:
   run(label+'-wire-replay',py+[str(W/'capture_native_fill_v1.py'),*common,'--image',str(native/'heptatorch'),'--source',str(source/'runtime.hepta'),'--build',str(native/'build.json'),'--replay',str(observed),'--output',str(a.output/(label+'-wire'))])
  run('boundaries-wire-replay',py+[str(W/'run_fill_controls_v1.py'),'--bindings',str(W/'client-v1/bindings/python/heptatorch'),'--image',str(N/'heptatorch'),'--source',str(S/'runtime.hepta'),'--build',str(N/'build.json'),'--matrix',str(W/'native-boundaries-v1.json'),'--replay',str(W/'boundaries-v1'),'--output',str(a.output/'boundaries-wire')])
  for label,observed,expect in [('baseline',W/'baseline44-v1',1),('candidate',W/'candidate44-v1',0)]:
   run(label+'-comparison-controller',py+[str(W/'compare_fill_v2.py'),'--torch',str(W/'torch44-recovered-v1/originals/actual-v1/report.json'),'--native',str(observed/'report.json'),'--plan',str(W/'reference-plan-v1.json'),'--output',str(a.output/(label+'-comparison'))],expect)
  for new,old in [('baseline-comparison',W/'baseline-comparison-v2'),('candidate-comparison',W/'candidate-comparison-v1')]:assert read(a.output/new/'case-comparisons.json')==read(old/'case-comparisons.json')
 for q,r in list(seen.items()):read(Path(q),r)
 report={'status':'PASS','source':pin(runtime),'image':pin(image),'source_products_rebuilt':33,'complete_objects_checked':31,'actual_tool_processes_checked':32,'native_products_checked':66,'stack_report_reproduced':True,'whole_binding_inverse':True,'all_read_inputs_unchanged':True,'all_wire_replayed':a.replay,'children':children,'native_execution':False,'torch_execution':False,'original_torch_environment_body_closure':False,'source33_qualified':False,'original35_qualified':False,'default_changed':False,'elapsed_seconds':time.monotonic()-started}
 save('report.json',report);save('read-inputs.json',seen);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
