from pathlib import Path
import hashlib,json,sys,types,subprocess,time,os
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch")
P=R/'tools/current_runtime/rankn_view_root_r41_v1'
S=R/'build/static-native-v25-root64'
basis=R/'build/source-v25-error-grad-r2'
source=R/'build/source-v25-root64'
E=P/'evidence'
E.mkdir(exist_ok=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 return {'bytes':len(b),'sha256':sha(b)}
def js(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
ap=R/'tools/current_runtime/rankn_f64_complex_joint_r41_v1/apply.py'
raw=ap.read_bytes()
assert sha(raw)=='006bfdd497bd5b709479f683818c776d149c2b40481958fd2f47ff845b443283'
A=types.ModuleType('root64_fixed_io');A.__file__=str(ap);exec(compile(raw,str(ap),'exec'),A.__dict__)
watch={}
def read(p):
 b,st=A.read(p);watch[str(p)]=(b,st);return b
index=json.loads(read(S/'INPUTS.json'))
assert set(index['files'])==A.FILES
for name,pin in index['files'].items():
 b=read(S/name);assert len(b)==pin['bytes'] and sha(b)==pin['sha256'];write(P/name,b)
write(P/'INPUTS.json',read(S/'INPUTS.json'))
write(E/'source-generation.json',read(source/'generate-report.json'))
for path in [P/'generate.py',P/'PATCH.json',P/'patch/before/to_strided_view.hepta',P/'patch/after/to_strided_view.hepta']:
 read(path)
for root in [basis,source]:
 for rel in json.loads(read(root/'SOURCE_INPUTS.json'))['files']:read(root/rel)
for path in [R/'build/pinned-tools/stack-module-compiler',R/'build/pinned-tools/stack-linker-session']:read(path)
steps=[]
def run(label,args,timeout):
 start=time.monotonic()
 with (E/(label+'.stdout')).open('xb') as out,(E/(label+'.stderr')).open('xb') as err:
  p=subprocess.run(args,cwd=R,stdout=out,stderr=err,timeout=timeout,check=False)
 entry={'label':label,'argv':args,'exit_code':p.returncode,'elapsed_seconds':time.monotonic()-start,'stdout':{'bytes':(E/(label+'.stdout')).stat().st_size,'sha256':sha((E/(label+'.stdout')).read_bytes())},'stderr':{'bytes':(E/(label+'.stderr')).stat().st_size,'sha256':sha((E/(label+'.stderr')).read_bytes())}}
 steps.append(entry);write(E/(label+'-process.json'),js(entry));print(json.dumps(entry),flush=True)
 assert p.returncode==0,label
fw=R/'build/verify-v25-root64-forward'
rv=R/'build/verify-v25-root64-reverse'
run('apply-forward',[sys.executable,'-I','-S','-B',str(P/'apply.py'),'--basis',str(basis),'--output',str(fw)],120)
run('apply-reverse',[sys.executable,'-I','-S','-B',str(P/'apply.py'),'--basis',str(fw),'--output',str(rv),'--reverse'],120)
for original,copy in [(source,fw),(basis,rv)]:
 ix=json.loads((original/'SOURCE_INPUTS.json').read_bytes())['files'];assert len(ix)==46
 for rel in ix:assert (original/rel).read_bytes()==(copy/rel).read_bytes(),rel
write(E/'apply-forward.json',(fw/'apply-report.json').read_bytes())
write(E/'apply-reverse.json',(rv/'apply-report.json').read_bytes())
native=R/'build/native-v25-root64'
run('cold-build',[sys.executable,'-I','-S','-B',str(source/'tools/current_runtime/build.py'),'--manifest',str(source/'tools/current_runtime/source/manifest.json'),'--source-root',str(source/'tools/current_runtime/source'),'--compiler',str(R/'build/pinned-tools/stack-module-compiler'),'--linker',str(R/'build/pinned-tools/stack-linker-session'),'--output',str(native)],900)
for path,(b,st) in watch.items():assert A.read(Path(path))==(b,st),'original input changed '+path
result={'schema':'heptatorch.rankn-view-root-v1.static-cold-wrapper.r41.v1','status':'PASS','complete_forward_46_file_equality':True,'complete_reverse_46_file_equality':True,'all_accepted_inputs_bytes_and_nine_fields_unchanged':True,'inputs':{p:st for p,(_,st) in watch.items()},'steps':steps,'native_output':str(native),'runtime_qualified':False}
write(E/'static-cold-wrapper.json',js(result))
print(json.dumps({'status':'PASS','inputs':len(watch),'steps':len(steps),'native_output':str(native)},sort_keys=True),flush=True)
