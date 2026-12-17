"""Whole-file common2662 Generator131 port; preserve all old numerical and Owner programs."""
import ast,hashlib,json,re
from pathlib import Path
OLD=Path('/home/agent/heptatorch-nine-frozen343f-source-v1/repository/tests/triangle_write_views_original_generator131_v1')
OUT=Path('/home/agent/heptatorch-generator131-common2662-v1')
BASE=Path('/data/heptatorch-26f138-original9-generator131-unified2662-v1')
STAGE=BASE/'stage';REPO=STAGE/'repository'
PACKAGE='tests/original9_generator131_unified2662_v1'
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
MANIFEST='353216f1672e722d5fca9dcbd86d244425c48afbb120a8a1554fb003a7435aff'
CURRENT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
IMAGE_PATH=CURRENT/'source/tests/unified_sqrt_l9_original_groups_image_v1/image.py'
GUARD=Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_unified2662_common_v1/source_guard.py')
GUARD_LOCAL=Path('/home/agent/heptatorch-original9-common2662-v1/shared/source_guard.py')
def identity(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
class Edit:
 def __init__(self,p):self.original=p.read_bytes();self.text=self.original.decode();self.edits=[]
 def one(self,a,b,n=1,reason='explicit current2662 source dependency'):
  assert a!=b and self.text.count(a)==n and b not in self.text,(a[:90],self.text.count(a),n)
  self.text=self.text.replace(a,b);self.edits.append(dict(before=a,after=b,count=n,reason=reason))
 def all(self,a,b,reason):
  n=self.text.count(a);assert n>0;self.one(a,b,n,reason)
 def done(self):
  raw=self.text.encode();compile(raw,'current-generator.py','exec');t=self.text
  for e in reversed(self.edits):assert t.count(e['after'])==e['count'],e['reason'];t=t.replace(e['after'],e['before'])
  assert t.encode()==self.original
  def defs(b):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
  a,b=defs(self.original),defs(raw)
  return raw,dict(edits=self.edits,original=identity(self.original),derived=identity(raw),whole_original_inverse_exact=True,
   removed_definitions=sorted(set(a)-set(b)),added_definitions=sorted(set(b)-set(a)),changed_definitions=sorted(n for n in set(a)&set(b) if a[n]!=b[n]))
guard_block=("HERE = Path(__file__).resolve().parent\n"
 "import importlib.util as _guard_importlib\nimport hashlib as _guard_hashlib\n"
 "_guard_path=Path("+repr(str(GUARD))+")\n"
 "_guard_raw=_guard_path.read_bytes()\n"
 "if _guard_hashlib.sha256(_guard_raw).hexdigest()!="+repr(identity(GUARD_LOCAL.read_bytes())['sha256'])+":raise ValueError('complete unchanged source-inverse guard')\n"
 "_guard_spec=_guard_importlib.spec_from_file_location('generator2662_complete_source_guard',_guard_path)\n"
 "_guard=_guard_importlib.module_from_spec(_guard_spec);_guard_spec.loader.exec_module(_guard)\n"
 "_SOURCE_INVERSE=_guard.verify(HERE)\n")
def initial(name,guard=False):
 e=Edit(OLD/name)
 assert not any('2350' in m[0] for m in re.finditer(r'[0-9a-f]{64}',e.text))
 if '2350' in e.text:e.all('2350','2662','actual complete2662 source and report labels')
 for a,b in [('2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a',SOURCE),
             ('f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e',IMAGE),
             ('77ce49803878379177366c18c9b4d104f735520e820bdb31863afb912b8f529c',MANIFEST)]:
  if a in e.text:e.all(a,b,'actual whole current image identity')
 if 'triangle_write_views_original_generator131_v1' in e.text:e.all('triangle_write_views_original_generator131_v1','original9_generator131_unified2662_v1','explicit versioned whole original Generator source package')
 if guard:
  e.one('HERE = Path(__file__).resolve().parent\n',guard_block,reason='whole current and predecessor source inverse before loading any producer')
 return e
files={};derivations={}
def save(name,e):
 raw,proof=e.done();files[name]=(raw,420);proof['original_path']='predecessor2350/'+name;derivations[name]=proof
for p in OLD.iterdir():
 if p.is_file():files['predecessor2350/'+p.name]=(p.read_bytes(),p.stat().st_mode&511)
e=initial('owners.py');e.all('functions=2662','functions=2662','noop') if False else None;save('owners.py',e)
e=initial('offsets.py');save('offsets.py',e)
bridge=Path('/home/agent/heptatorch-generator131-common2662-admission-bridge-r3.py').read_bytes();compile(bridge,'admission_bridge.py','exec');files['admission_bridge.py']=(bridge,420)
e=initial('binding.py')
e.one('READER = "6158beeb9bc2aec4b2c72ba6ee0e293e772bd2b59540ff6eec141f7fba34ad5d"','READER = "259d01c2008623aa72ac64dfff14fd4efd2a1913e3fa8bd4b5e11dacce00df13"')
e.one('OWNERS = "88f69967a59faacf87e97d5b1430b3e698c3b14af7345e41c267d6c64d7744f4"','OWNERS = "'+identity(files['owners.py'][0])['sha256']+'"')
e.one('    report = profile.admit_build(build, inputs.bind, build_sha)\n',
 '    bridge=old.load(repository/PACKAGE/"admission_bridge.py","'+identity(bridge)['sha256']+'","generator2662_real_original_parent_bridge",inputs)\n'
 '    report = bridge.admit(image, profile, build, inputs.bind, build_sha, paths)\n',reason='unchanged full20 reader in real I/S pure or a fully retained real isolated source child')
e.one('dict(native_products=266, native_processes=86, coordinator_processes=4)','dict(native_products=320, native_processes=104, coordinator_processes=4)')
e.one('"provided_exact_2330"','"explicit_unified2662_complete20_intel_l9"')
e.one('summary["units_planned"] == 42','summary["units_planned"] == 51')
e.one('all42 complete partitions','all51 complete partitions')
e.one('units=42, source_sha256','units=51, source_sha256')
e.one('complete_report_files=len(complete["reports"])','complete_report_files=contract["complete_reports"]')
save('binding.py',e)
e=initial('source.py',guard=True)
e.one('BINDING = "5abbdace310251b87def7703fc7e3bf74765dab7728b96539d7bd11bcb66a835"','BINDING = "'+identity(files['binding.py'][0])['sha256']+'"')
for a,b in [('"receipt[\'units_planned\']==42"','"receipt[\'units_planned\']==51"'),
            ('"len(receipt[\'units\'])==42"','"len(receipt[\'units\'])==51"'),
            ('"struct.pack(\'<3Q\',42,4,0)"','"struct.pack(\'<3Q\',51,4,0)"'),
            ("'core_functions':2662,'units':42,'actual_cold_processes':43","'core_functions':2662,'units':51,'actual_cold_processes':52"),
            ('"current42"','"current51"'),
            ("len(self.objects)==42,'full42 actual objects","len(self.objects)==51,'full51 actual objects"),
            ('"len(objects) == 42"','"len(objects) == 51"'),
            ('and42 actual units','and51 actual units')]:
 e.all(a,b,'actual complete51-unit native source and object census')
save('source.py',e)
e=initial('coordinator.py',guard=True)
# The original custodian is preserved; its exact four-alias successor is explicit.
old_line='''        stage(label,command+[str(verifier),"--prefix",str(prefix),"--wheel",
'''
new_line='''        alias_path=Path("/data/heptatorch-26f138-private-v2-wheel-alias4-v1/wheel_alias4.py")
        need(sha(read(alias_path))=="871e3cb3471a23ed18a4d702abd14852d92e443b3cd8053bf8c989fe0243e047","whole exact four-wheel-alias custodian")
        stage(label,command+[str(alias_path),"--original-source",str(verifier),"--prefix",str(prefix),"--wheel",
'''
marker='\n]\n\ndef need(value, message):\n'
extra=',\n    '+repr(dict(before=old_line,after=new_line,count=1,reason='exact four actual wheel aliases with every original other installed file and ZIP predicate retained'))+'\n]\n\ndef need(value, message):\n'
# Existing last dictionary has no trailing comma, so append one counted list element.
e.one(marker,extra)
save('coordinator.py',e)
audit='''import sys
_EARLY_ATTEMPTS=[]
def _early_audit(event,args):
    if event.startswith(('subprocess.','os.exec','os.spawn','os.posix_spawn')) or event in ('os.system','os.fork','os.forkpty','pty.fork'):
        _EARLY_ATTEMPTS.append(event);raise RuntimeError('no process during entire original Generator pure replay')
    if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):
        _EARLY_ATTEMPTS.append('import:'+args[0]);raise RuntimeError('no Torch during entire original Generator pure replay')
sys.addaudithook(_early_audit)
import argparse
'''
for name in ['run.py','read.py','saved_domain.py']:
 e=initial(name,guard=True)
 if name!='run.py':e.one('import argparse\n',audit,reason='strict process/Torch audit before every pure-reader import')
 if name=='saved_domain.py':e.one('COORDINATOR = "14cd9feae305dba25ebc1f59cc44aed7eaa9aa4f7b41d99cec69de98e258f75b"','COORDINATOR = "'+identity(files['coordinator.py'][0])['sha256']+'"')
 save(name,e)
for name in ['worker.py','original_owner_scope.py']:
 raw=(OLD/name).read_bytes();files[name]=(raw,420);derivations[name]=dict(original_path='predecessor2350/'+name,edits=[],whole_original_inverse_exact=True)
GOLD=Path('/data/heptatorch-26f138-generator2350-v1')
context=dict(schema='heptatorch.write-views2662.generator131.paths.v1',current_reader=str(IMAGE_PATH),
 current_profile=str(STAGE/'current2662-profile.json'),qualifier_package=str(STAGE/'qualifier2662-v1'),
 pair_reader=str(GOLD/'abi16-source/tools/current_runtime/generator_abi_image16_v1/pair.py'),
 pair_producer=str(GOLD/'abi16-source/tools/current_runtime/generator_abi_image16_v1/build.py'),
 pair_first=str(GOLD/'abi16-cold-a-v1'),pair_second=str(GOLD/'abi16-cold-b-v2'),
 pair_upstream='/data/heptatorch-1b03-generator131-toolchain-v1/upstream',
 pair_stack='/data/heptatorch-1b03-generator131-toolchain-v1/fixed-stack/stack',
 pair_support='/data/heptatorch-1b03-generator131-toolchain-v1/fixed-stack/repo')
files['context.json']=(encoded(context),420)
files['README.md']=(b'# Original Generator131 on common2662\n\nThe original24 oracle,11 native,59 ABI and37 dispatch cases,37 sessions and every original numeric, Owner, transport and error predicate remain required. Complete original2019/800/740 qualifier source is regenerated, the exact old complete423-input image16 ABI tool pair is fully rebound, and the actual main application is exclusively common2662/51 units. Real private Torch parent admission uses a real I/S/B child and preserves its exact argv, streams, exit, complete full20 proof and every input; pure uses the unchanged zero-process full20 reader directly. Source-only preflight and numerical execution are separate. Original2350 results are not transferred. Full PyTorch remains HOLD.\n',420)
external={}
external[str(GUARD)]={**identity(GUARD_LOCAL.read_bytes()),'mode':420}
for p in Path('/home/agent/heptatorch-build-integration-r3/half-common-image-v1').iterdir():
 if p.is_file():external[str(IMAGE_PATH.parent/p.name)]={**identity(p.read_bytes()),'mode':384}
for p in Path('/home/agent/heptatorch-private-v2-wheel-alias4-v1').iterdir():
 if p.is_file():external['/data/heptatorch-26f138-private-v2-wheel-alias4-v1/'+p.name]={**identity(p.read_bytes()),'mode':420}
proof=dict(schema='heptatorch.original9.common2662.full-wrapper-inverse.v1',source_sha256=SOURCE,native_sha256=IMAGE,
 files={k:{**identity(v[0]),'mode':v[1]} for k,v in files.items()},derivations=derivations,external_inputs=external,
 original_case_groups=dict(oracle24=24,native11=11,entry59=59,dispatch=37),original_cases=131,
 actual_functions=2662,actual_units=51,original_worker_bytes_preserved=True,real_parent_child_flags_not_synthesized=True,
 numerical_qualification_claimed=False,native_executed=False,Torch_executed=False,full_project_status='HOLD')
files['source-inverse.json']=(encoded(proof),420)
OUT.mkdir()
for name,(raw,mode) in files.items():
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(mode)
print(json.dumps(dict(files=len(files),bytes=sum(len(x[0]) for x in files.values()),source_inverse=identity(encoded(proof)),
 current_sources={n:identity(files[n][0]) for n in ['source.py','binding.py','coordinator.py','owners.py','admission_bridge.py']}),sort_keys=True))

