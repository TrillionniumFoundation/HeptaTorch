#!/usr/bin/env python3
"""Read exact frozen Python/YAML; check syntax without executing reviewed entry points."""
import ast,hashlib,json,platform,subprocess,sys,time
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(x,m):
 if not x:raise AssertionError(m)
def main():
 start=time.monotonic();root=Path(__file__).resolve().parent
 self_raw=Path(__file__).read_bytes();need(hashlib.sha256(self_raw).hexdigest()==sys.argv[1],'exact pre-frozen checker')
 expected={
 'RUN_ONCE.py':(24176,'966e840c14abb23fde7d44308f1a764b4705024d351736d352ca4ef94d372b47'),
 'TEST_PROCESS_AND_RESOURCES.py':(6757,'184b278124bdab392cc7e5530bd1eae284ab7c4bc5b17ebc0c98ff8bf0dc838e'),
 'WORKFLOW.yml':(4466,'4fb8e813a8cb96647bff44b64d1b8796465d93df893baf2643816604c46c7669')}
 rows=[];raws={}
 for name,(size,digest)in expected.items():
  raw=(root/name).read_bytes();need(pin(raw)==dict(bytes=size,sha256=digest),'complete source '+name);raws[name]=raw
  row=dict(name=name,**pin(raw))
  if name.endswith('.py'):
   tree=ast.parse(raw,filename=name);row['AST_nodes']=sum(1 for _ in ast.walk(tree));compile(tree,name,'exec');row['AST_and_compile']='PASS'
  rows.append(row)
 lines=raws['WORKFLOW.yml'].decode().splitlines();scripts=[]
 for i,line in enumerate(lines):
  if line=='        run: |':
   body=[]
   for following in lines[i+1:]:
    if following and not following.startswith('          '):break
    body.append(following[10:]if following else '')
   raw=('\n'.join(body)+'\n').encode();p=subprocess.run(['/bin/bash','-n'],input=raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10)
   need(p.returncode==0 and not p.stdout and not p.stderr,'complete actual Bash syntax')
   scripts.append(dict(index=len(scripts),source=pin(raw),returncode=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr)))
 need(len(scripts)==4,'all four workflow shell phases')
 parser="import json,sys,yaml; d=yaml.safe_load(sys.stdin.read()); assert d['on']['push']['branches']==['main']; assert len(d['on']['push']['paths'])==2; assert set(d['on'])=={'push'}; assert d['permissions']=={'contents':'read','actions':'read'}; print(json.dumps({'status':'PASS_COMPLETE_YAML_STRUCTURE','yaml_version':yaml.__version__,'steps':len(d['jobs']['validate']['steps'])},sort_keys=True))"
 y=subprocess.run([sys.executable,'-I','-c',parser],input=raws['WORKFLOW.yml'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10)
 yaml_result=dict(returncode=y.returncode,stdout_utf8=y.stdout.decode(),stderr_utf8=y.stderr.decode(),passed=y.returncode==0)
 if y.returncode:need(b"No module named 'yaml'"in y.stderr,'YAML structure or parse failure')
 report=dict(schema='heptatorch.owner-fusion.actual-final-source-syntax.v1',status='PASS_EXACT_PYTHON_AND_BASH_AND_YAML'if y.returncode==0 else'PASS_EXACT_PYTHON_AND_BASH_YAML_MODULE_UNAVAILABLE',checker=pin(self_raw),platform=platform.system(),Python=sys.version,source_inputs=rows,bash_phases=scripts,YAML=yaml_result,elapsed_seconds=time.monotonic()-start,reviewed_modules_imported=False,real_pipe_tests_executed=False,synthetic_resource_tests_executed=False,real_cgroup_admission=False,HIA_model_executed=False,native_executed=False)
 raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();path=root/'ACTUAL_FINAL_SOURCE_SYNTAX.json'
 with path.open('xb')as f:f.write(raw)
 need(path.read_bytes()==raw,'whole report write/read')
 sys.stdout.buffer.write(raw);sys.stdout.buffer.flush()
if __name__=='__main__':main()
