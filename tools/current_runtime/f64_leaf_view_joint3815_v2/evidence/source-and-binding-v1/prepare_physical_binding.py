from pathlib import Path
import ast,hashlib,json,shutil,subprocess,sys
old=Path('/run/heptatorch-f64-leafview-joint3815-v1')
root=Path('/run/heptatorch-f64-leafview-joint3815-recovery-v2')
base=Path('/run/heptatorch-root-reset-recovery-v2/base')
basis_source=root/'fixed-inputs/source3786.hepta'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,b):
 assert not p.exists()
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(0o644)
def replace(s,before,after,edits):
 assert s.count(before)==1,(before,s.count(before))
 edits.append(dict(before=before,after=after));return s.replace(before,after,1)
def inverse(old,new,edits):
 s=old.decode()
 for e in edits:assert s.count(e['before'])==1;s=s.replace(e['before'],e['after'],1)
 assert s.encode()==new
 for e in reversed(edits):assert s.count(e['after'])==1;s=s.replace(e['after'],e['before'],1)
 assert s.encode()==old
def dump(p,obj):
 p.write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n');p.chmod(0o644)
for folder in ('native-package','public14-package'):
 shutil.copytree(old/folder,root/folder)
N=root/'native-package'
original=(N/'build.py').read_bytes();write(N/'basis-prereset-build.py',original)
s=original.decode();ed=[]
s=replace(s,"parser.add_argument('--basis-root',type=Path,required=True);","parser.add_argument('--basis-root',type=Path,required=True);parser.add_argument('--basis-source',type=Path,required=True);",ed)
s=replace(s,"B=A.basis_root/'restored-base/package';F=B/'capacity/frozen-builder/tools/current_runtime';I=A.basis_root/'restored-base/inputs';","B=A.basis_root/'package';F=B/'capacity/frozen-builder/tools/current_runtime';I=A.basis_root/'inputs';",ed)
s=replace(s,"locked=json.loads((R/'build-inputs-lock.json').read_bytes());before={}","locked=json.loads((R/'build-inputs-lock.json').read_bytes());before={}\ndef basis_path(name):\n if name=='source3786/aggregate.hepta':return A.basis_source\n assert name.startswith('restored-base/') and '..' not in Path(name).parts\n return A.basis_root/name[len('restored-base/'):]",ed)
s=replace(s," p=A.basis_root/name;assert p.is_file()"," p=basis_path(name);assert p.is_file()",ed)
s=replace(s,"assert (A.basis_root/'source3786/aggregate.hepta').read_bytes()==before[A.basis_root/'source3786/aggregate.hepta'][0]","assert A.basis_source.read_bytes()==before[A.basis_source][0]",ed)
new=s.encode();inverse(original,new,ed);(N/'build.py').write_bytes(new)
dump(N/'physical-binding-inverse.json',dict(basis=pin(original),derived=pin(new),edits=ed,scope='Only explicit fixed-input locations; original pins, modes, phases and resource predicates unchanged.'))
assert ast.dump(next(x for x in ast.parse(original).body if isinstance(x,ast.FunctionDef) and x.name=='run'))==ast.dump(next(x for x in ast.parse(new).body if isinstance(x,ast.FunctionDef) and x.name=='run'))
lock=json.loads((N/'build-inputs-lock.json').read_bytes());inputs={}
for name,want in lock['files'].items():
 p=basis_source if name=='source3786/aggregate.hepta' else base/name[len('restored-base/'):]
 assert p.is_file() and not p.is_symlink() and pin(p.read_bytes())=={k:want[k] for k in ('bytes','sha256')} and (p.stat().st_mode&511)==want['mode'],(name,str(p))
 inputs[name]=dict(actual=str(p),**want)
C=root/'public14-package';docs=[]
for name in ('image_admission.py','check_source.py','run_native.py'):
 original=(C/name).read_bytes();write(C/('basis-prereset-'+name),original);s=original.decode();ed=[]
 if name=='image_admission.py':
  s=replace(s,'def admit(root,basis_root,basis,read,parent_input):','def admit(root,basis_root,basis,read,parent_input,basis_source):',ed)
  s=replace(s,"here=Path(__file__).resolve().parent;closed(here,read);assert closed(basis,read)==24","here=Path(__file__).resolve().parent;closed(here,read);assert closed(basis,read)==24\n for item in json.loads(read(here/'physical-binding-inverse.json'))['files']:\n  inverse(read(here/item['basis']),read(here/item['path']),dict(basis=item['before'],derived=item['after'],edits=item['edits']))",ed)
  s=replace(s,"{'build.py','basis-build.py','basis-leafview-build.py','builder-inverse.json','joint-build-inverse.json','build-inputs-lock.json'}","{'build.py','basis-build.py','basis-leafview-build.py','basis-prereset-build.py','builder-inverse.json','joint-build-inverse.json','physical-binding-inverse.json','build-inputs-lock.json'}",ed)
  s=replace(s,"inverse(read(build_package/'basis-leafview-build.py'),read(build_package/'build.py'),json.loads(read(build_package/'joint-build-inverse.json')))","inverse(read(build_package/'basis-leafview-build.py'),read(build_package/'basis-prereset-build.py'),json.loads(read(build_package/'joint-build-inverse.json')))\n inverse(read(build_package/'basis-prereset-build.py'),read(build_package/'build.py'),json.loads(read(build_package/'physical-binding-inverse.json')))",ed)
  s=replace(s,"  p=basis_root/name;read(p,{k:want[k] for k in ('bytes','sha256')});assert stat.S_IMODE(p.stat().st_mode)==want['mode']","  assert name=='source3786/aggregate.hepta' or (name.startswith('restored-base/') and '..' not in Path(name).parts)\n  p=basis_source if name=='source3786/aggregate.hepta' else basis_root/name[len('restored-base/'):];read(p,{k:want[k] for k in ('bytes','sha256')});assert stat.S_IMODE(p.stat().st_mode)==want['mode']",ed)
  s=replace(s,"projector=load(basis_root/'restored-base/package/project.py'","projector=load(basis_root/'package/project.py'",ed)
 elif name=='check_source.py':
  s=replace(s,"('root','build-basis','basis','output','parent')","('root','build-basis','basis','output','parent','basis-source')",ed)
  s=replace(s,"read,a.parent.resolve())","read,a.parent.resolve(),a.basis_source.resolve())",ed)
  s=replace(s,"A.inverse(read(HERE/item['basis']),read(HERE/item['path']),dict(basis=item['before'],derived=item['after'],edits=item['edits']))","A.inverse(read(HERE/item['basis']),read(HERE/('basis-prereset-'+item['path'])),dict(basis=item['before'],derived=item['after'],edits=item['edits']))",ed)
  s=replace(s,"new=read(HERE/'run_native.py');","new=read(HERE/'basis-prereset-run_native.py');",ed)
  s=replace(s,"str(a.build_basis/'source3786/aggregate.hepta')","str(a.basis_source)",ed)
 else:
  s=replace(s,"('root','output','basis','build-basis','parent')","('root','output','basis','build-basis','parent','basis-source')",ed)
  s=replace(s,"basis,admit,a.parent.resolve())","basis,admit,a.parent.resolve(),a.basis_source.resolve())",ed)
 new=s.encode();inverse(original,new,ed);(C/name).write_bytes(new)
 docs.append(dict(path=name,basis='basis-prereset-'+name,before=pin(original),after=pin(new),edits=ed))
dump(C/'physical-binding-inverse.json',dict(files=docs,scope='Complete original public14 observations and expected values unchanged; only physical restored input paths rebound.'))
dump(C/'source-lock.json',dict(files=[dict(path=p.relative_to(C).as_posix(),**pin(p.read_bytes())) for p in sorted(C.rglob('*')) if p.is_file() and p.name!='source-lock.json']))
for folder in (N,C):
 for p in folder.rglob('*'):
  if p.is_file():
   p.chmod(0o644)
   if p.suffix=='.py':ast.parse(p.read_bytes());compile(p.read_bytes(),str(p),'exec')
# Recheck all complete builder and consumer inverse layers.
def verify(old,new,document):
 d=json.loads(document.read_bytes());assert pin(old.read_bytes())==d['basis'] and pin(new.read_bytes())==d['derived'];inverse(old.read_bytes(),new.read_bytes(),d['edits'])
verify(N/'basis-build.py',N/'basis-leafview-build.py',N/'builder-inverse.json')
verify(N/'basis-leafview-build.py',N/'basis-prereset-build.py',N/'joint-build-inverse.json')
verify(N/'basis-prereset-build.py',N/'build.py',N/'physical-binding-inverse.json')
for item in json.loads((C/'joint-consumer-inverse.json').read_bytes())['files']:
 ob=(C/item['basis']).read_bytes();nb=(C/('basis-prereset-'+item['path'])).read_bytes();assert pin(ob)==item['before'] and pin(nb)==item['after'];inverse(ob,nb,item['edits'])
helps=[]
for script in (N/'build.py',C/'check_source.py',C/'run_native.py'):
 p=subprocess.run([sys.executable,'-I','-S','-B',str(script),'--help'],capture_output=True,timeout=30);assert p.returncode==0 and not p.stderr
 helps.append(dict(path=str(script),exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr)))
out=root/'binding-preparation-v2';out.mkdir(exist_ok=False)
dump(out/'report.json',dict(status='PASS_EXPLICIT_PHYSICAL_BINDING_SOURCE_AND_FULL_INVERSES',builder=pin((N/'build.py').read_bytes()),source_composer=pin((root/'source-package/compose.py').read_bytes()),physical_inputs=inputs,native_sources=8,consumer_sources=len([p for p in C.rglob('*') if p.is_file()]),old_phase_ast_unchanged=True,full_builder_inverse_layers=3,full_consumer_inverse_layers=3,helps=helps,native_executed=False,Torch_executed=False))
print((out/'report.json').read_text())
