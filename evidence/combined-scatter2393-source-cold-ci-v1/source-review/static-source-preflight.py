import ast,hashlib,json,os,subprocess,sys
from pathlib import Path
import yaml
R=Path('/tmp/heptatorch_combined_scatter2393_source_cold_ci_v1')
repo=R/'repository'
P='tools/ci/combined_scatter2393_source_cold_v1'
W='.github/workflows/combined-scatter2393-source-cold.yml'
out=R/'static-preflight-v1'
out.mkdir()
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
lock=json.loads((repo/P/'source-lock.json').read_bytes())
inputs={}
asts=[]
for name,expected in lock['inputs'].items():
 path=repo/name
 raw=path.read_bytes()
 assert pin(raw)==expected,name
 inputs[name]=pin(raw)
 if name.endswith('.py'):
  ast.parse(raw,filename=name);asts.append(name)
 elif name.endswith('.json'):json.loads(raw)
assert len(inputs)==43 and len(lock['materialized_inputs'])==33
w=(repo/W).read_text()
d=yaml.safe_load(w)
assert set(d['on'])=={'workflow_dispatch','push'}
assert d['on']['push']['branches']==['codex/hia-native-20261210-closure']
assert len(d['on']['push']['paths'])==43
assert d['permissions']=={'contents':'read'} and d['concurrency']['cancel-in-progress'] is False
assert list(d['jobs'])==['independent-cold']
j=d['jobs']['independent-cold']
assert 'env' not in j and j['runs-on']=='ubuntu-24.04'
steps=j['steps']
assert len(steps)==9 and len({s['id'] for s in steps})==9
assert steps[0]['id']=='paths' and 'GITHUB_ENV' in steps[0]['run']
assert 'runner.temp' not in w and '--source-only' not in w
assert hashlib.sha256((repo/P/'source-lock.json').read_bytes()).hexdigest() in steps[2]['run']
assert '--node "$(command -v node)"' in steps[2]['run']
assert j['defaults']['run']['shell']=='bash --noprofile --norc -euo pipefail {0}'
assert {s['uses'] for s in steps if 'uses' in s}=={'actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803','actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02'}
shells=[]
embedded=[]
for s in steps:
 if 'run' not in s:continue
 content=s['run']
 p=subprocess.run(['/bin/bash','--noprofile','--norc','-n'],input=content,text=True,capture_output=True)
 result=dict(id=s['id'],argv=p.args,source=content,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr)
 shells.append(result)
 assert p.returncode==0 and not p.stderr,result
 lines=content.splitlines()
 for i,line in enumerate(lines):
  if "<<'PY'" in line:
   end=next(n for n in range(i+1,len(lines)) if lines[n]=='PY')
   source='\n'.join(lines[i+1:end])+'\n'
   ast.parse(source,filename=W+':'+s['id']);embedded.append(dict(id=s['id'],source=source,pin=pin(source.encode())))
controller_inverse=json.loads((R/'controller-whole-inverse.json').read_bytes())
workflow_inverse=json.loads((R/'workflow-whole-inverse.json').read_bytes())
assert controller_inverse['whole_inverse'] and workflow_inverse['whole_inverse']
assert workflow_inverse['after']==w
report=dict(schema='heptatorch.combined-scatter2393.ci-source-preflight.v1',
 status='PASS_STATIC_CI_SOURCE',python=sys.version,inputs=inputs,locked_inputs=43,
 materialized_static_inputs=33,python_AST=len(asts),python_sources=asts,
 workflow_steps=len(steps),narrow_push_paths=43,shells=shells,embedded_python=embedded,
 workflow=pin(w.encode()),CI_lock=pin((repo/P/'source-lock.json').read_bytes()),
 controller_whole_inverse=True,workflow_whole_inverse=True,
 compiler_executed=False,cold_executed=False,native_executed=False,Torch_executed=False)
raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
with (out/'report.json').open('xb') as f:f.write(raw)
print(json.dumps(dict(status=report['status'],report=pin(raw),AST=len(asts),YAML_steps=len(steps),bash_n=len(shells),embedded_AST=len(embedded)),sort_keys=True))
