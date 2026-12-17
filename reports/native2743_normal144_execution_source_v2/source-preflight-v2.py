import ast,hashlib,importlib.util,json,os,subprocess,sys,types
from pathlib import Path
R=Path('/data/heptatorch-native2743-normal144-v2-source-check-v2')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
  blob=hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest())
def save(p,v):
 with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2)+'\n')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
 'real -I -S -B source-only producer')
need(sys.version_info[:2]==(3,12),'actual CPython3.12 source checker')
raw=sys.stdin.buffer.read();document=json.loads(raw)
need(document['schema']=='heptatorch.native2743.normal144-source-stage.v2','whole source stage schema')
R.mkdir(parents=True,exist_ok=False);(R/'input.json').write_bytes(raw)
repo=R/'repository';repo.mkdir();written={}
for row in document['files']:
 relative=Path(row['path'])
 need(not relative.is_absolute() and '..' not in relative.parts and str(relative)==row['path'],'contained exact source path')
 body=row['content'].encode();need(pin(body)==row['pin'],'full original source before physical staging')
 path=repo/relative;path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb') as f:f.write(body)
 path.chmod(0o644)
 need(path.read_bytes()==body,'whole new physical source equal to immutable Git source')
 written[row['path']]=pin(body)
own=repo/'tests/typed_clone_view2743_native_v2'
manifest_raw=(own/'source-manifest.json').read_bytes()
need(pin(manifest_raw)['sha256']==document['source_manifest_sha256'],'whole externally pinned source manifest')
manifest=json.loads(manifest_raw)
need({p.name for p in own.iterdir()}==set(manifest['files'])|{'source-manifest.json'},'all-and-only47 complete source files')
for name,wanted in manifest['files'].items():need(pin((own/name).read_bytes())==wanted,'complete source manifest and GitSHA')
compiled=[]
for p in own.glob('*.py'):
 body=p.read_bytes();ast.parse(body);compile(body,str(p),'exec',dont_inherit=True,optimize=0);compiled.append(p.name)
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
verify=module(own/'verify-source.py','native2743_source_checker')
checked=verify.check(own)
old_manifest=(own/'basis-original-source-manifest.json').read_bytes()
need(pin(old_manifest)['sha256']=='5b6375fc63047bb5e15dcd877d84970ef43ccefcd0da09121d16364dbc94cbc2','whole original14 manifest')
for manifest_name,mapping_key in (('basis-original-source-manifest.json','original_v1_source_names'),('basis-preflight25-source-manifest.json','original_preflight25_source_names')):
 mapping=manifest[mapping_key]
 for name,wanted in json.loads((own/manifest_name).read_bytes())['files'].items():
  path=own/mapping.get(name,name)
  need(pin(path.read_bytes())==wanted,'all complete old source files recovered byte-identically')
pairs=[
 ('basis-bootstrap-normal4-v3.py','basis-bootstrap-normal4-v4-data.py','bootstrap-desktop-path-inverse.json'),
 ('basis-normal4-restore-original.py','basis-normal4-restore-data-v2.py','normal4-restore-data-inverse-v2.json'),
 ('basis-run-native-v1.py','basis-run-native-v2.py','native-driver-execution-scope-inverse.json'),
 ('basis-run-native-v2.py','run-native.py','native-driver-source-checker-pin-inverse.json'),
 ('basis-verify-source-v1.py','verify-source.py','verify-source-inverse-v3.json'),
 ('basis-bootstrap-normal4-v4-data.py','bootstrap-pure-template.py','bootstrap-pure-inverse.json')]
for a,b,p in pairs:
 original=(own/a).read_bytes();derived=(own/b).read_bytes();proof=json.loads((own/p).read_bytes())
 need(pin(original)==proof['original'] and pin(derived)==proof['derived'],'whole inverse endpoint pins')
 text=original.decode()
 for edit in proof['edits']:
  need(text.count(edit['before'])==edit['count'] and edit['after'] not in text,'whole forward cardinality')
  text=text.replace(edit['before'],edit['after'])
 need(text.encode()==derived,'entire derived bytes')
 for edit in reversed(proof['edits']):
  need(text.count(edit['after'])==edit['count'],'whole reverse cardinality')
  text=text.replace(edit['after'],edit['before'])
 need(text.encode()==original,'entire original recovered')
prepare=module(own/'prepare.py','normal144_prepare_source_only')
driver=module(own/'run-native.py','normal144_driver_source_only')
common=module(repo/'fixed-common.py','normal144_common_source_only')
basis,_=driver.check_bootstrap_inverse(common)
parsed=ast.parse((own/'run-native.py').read_bytes())
assignments=[node for node in ast.walk(parsed) if isinstance(node,ast.Assign)
 and isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Attribute)
 and isinstance(node.value.func.value,ast.Name) and node.value.func.value.id=='prepare' and node.value.func.attr=='derive']
need(len(assignments)==1,'one actual complete native bootstrap generation expression')
expression=compile(ast.Expression(assignments[0].value),str(own/'run-native.py'),'eval')
derived={}
for family,plan in driver.FAMILIES.items():
 output=R/('declared-source-substitution-'+family)
 native_root=output/(family+'-current2743-v1')
 scope=dict(prepare=prepare,bootstrap_basis=basis,OLD_ROOT=driver.OLD_ROOT,
  output=output,native_root=native_root,restored=R/'declared-complete-basis',
  index=repo/'reports/native_typed_clone2732_normal4_cloud_complete_v1/archive-index.json',
  binary=R/'declared-new2743/paired/native-first/heptatorch',
  plan=plan,args=types.SimpleNamespace(family=family))
 generated,proof=eval(expression,scope)
 ast.parse(generated);compile(generated,'<unexecuted-declared-native-bootstrap>','exec')
 need(str(plan['count']) in generated.decode(),'declared exact family count')
 derived[family]=dict(source=pin(generated),proof=proof,bootstrap_executed=False,
  physical_native_inputs_used=False,source_substitution_only=True)
complete=module(own/'run.py','normal144_complete_driver_source_only')
complete_parsed=ast.parse((own/'run.py').read_bytes())
pure_assignments={node.targets[0].elts[0].id:node.value for node in ast.walk(complete_parsed)
 if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Tuple)
 and isinstance(node.targets[0].elts[0],ast.Name) and isinstance(node.value,ast.Call)
 and isinstance(node.value.func,ast.Attribute) and isinstance(node.value.func.value,ast.Name)
 and node.value.func.value.id=='prepare' and node.value.func.attr=='derive'}
need(set(pure_assignments)=={'controller','bootstrap'},'both actual complete pure generation expressions')
declared_restored=R/'declared-whole-basis';declared_restored.mkdir()
declared_paired=R/'declared-new2743/paired';declared_paired.mkdir(parents=True)
pure_derived={}
for family,plan in complete.FAMILIES.items():
 pure_template,pure_proof=complete.inverse(common,'basis-complete-pure-controller.py',plan['template'],plan['inverse'])
 pure_bootstrap,bootstrap_proof=complete.inverse(common,'basis-bootstrap-normal4-v4-data.py',
  'bootstrap-pure-template.py','bootstrap-pure-inverse.json')
 native_root=R/'declared-new-family/native-phase'/(family+'-current2743-v1')
 pure_root=R/'declared-new-family/pure-phase'
 scope=dict(prepare=prepare,pure_template=pure_template,pure_bootstrap=pure_bootstrap,
  native_root=native_root,pure_root=pure_root,repository=repo,
  args=types.SimpleNamespace(basis_restored=declared_restored,paired=declared_paired))
 results={}
 for kind,expression_node in pure_assignments.items():
  source,proof=eval(compile(ast.Expression(expression_node),str(own/'run.py'),'eval'),scope)
  ast.parse(source);compile(source,'<unexecuted-complete-pure-'+kind+'>','exec')
  results[kind]=dict(source=pin(source),proof=proof)
 pure_derived[family]=dict(actual_generation_expressions=results,
  native_executed=False,Torch_executed=False,complete_raw_replay_executed=False)
need(len(checked['pairs'])==7 and all(isinstance(row,dict) for row in checked['pairs']),
 'all seven full native and pure inverse reports remain separate from runtime adaptation pairs')
checks=R/'checks';checks.mkdir();terminals=[]
def command(label,argv,stdin=None):
 p=subprocess.run(argv,input=stdin,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,check=False)
 (checks/(label+'.stdout')).write_bytes(p.stdout);(checks/(label+'.stderr')).write_bytes(p.stderr)
 row=dict(label=label,argv=argv,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,
  stdout=pin(p.stdout),stderr=pin(p.stderr))
 save(checks/(label+'.terminal.json'),row);terminals.append(row)
 need(p.returncode==0 and not p.stderr,'actual source CLI or bash-n terminal succeeded')
workflow_path=repo/document['workflow_path']
workflow=json.loads(workflow_path.read_bytes());shells=0
for job in workflow['jobs'].values():
 for step in job['steps']:
  if 'run' in step:
   command('bash-%02d'%shells,['bash','-n'],step['run'].encode());shells+=1
for name in ('run.py','run-native.py','prepare.py','capture-inputs.py'):
 command(name[:-3]+'-help',[sys.executable,'-I','-S','-B',str(own/name),'--help'])
for name,wanted in written.items():need(pin((repo/name).read_bytes())==wanted,'all complete staged originals unchanged')
need('torch' not in sys.modules,'source-only checks never imported Torch')
result=dict(status='PASS_COMPLETE_NORMAL144_CORRECTED_TRANSPORT_AND_NATIVE_PURE_SOURCE_REAL_CLIS',
 actual_python=sys.version,actual_argv=sys.orig_argv,physical_root=str(R),input=pin(raw),
 staged_files=written,all47_sources_exact=True,original14_sources_recovered=True,original_preflight25_sources_recovered=True,
 original_native_source_checker=checked,additional_complete_inverses=pairs,
 actual_source_bootstrap_generation_expressions=derived,actual_pure_generation_expressions=pure_derived,
 python_sources_compiled=compiled,
 actual_bash_syntax_checks=shells,actual_help_children=4,actual_python_and_bash_terminals=terminals,
 native_executed=False,Torch_executed=False,native_numeric_or_raw_pure_qualification=False,
 whole_source_inputs_unchanged=True)
save(R/'report.json',result)
print(json.dumps(dict(status=result['status'],staged_files=len(written),original_sources=14,
 python_sources=len(compiled),bootstrap_families=list(derived),pure_families=list(pure_derived),bash_n=shells,help_children=4,
 native_executed=False,Torch_executed=False,report=pin((R/'report.json').read_bytes())),sort_keys=True),flush=True)
