#!/usr/bin/env python3
"""Static source, complete helper, workflow and shell checks; no Torch/native launch."""
import argparse,ast,hashlib,json,subprocess,sys,types
from pathlib import Path
import yaml
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def bodies(raw):
 lines=raw.splitlines(keepends=True);tree=ast.parse(raw)
 return {n.name:''.join(lines[n.lineno-1:n.end_lineno])for n in ast.walk(tree)if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
 a=p.parse_args();root=a.root.resolve(strict=True);ctx=json.loads((root/'static-context.json').read_bytes())
 checked={};parsed=[]
 for name,wanted in ctx['files'].items():
  raw=(root/name).read_bytes();need(pin(raw)==wanted,('whole new source',name));checked[name]=wanted
  if name.endswith('.py'):ast.parse(raw,filename=name);parsed.append(name)
 for name,pair in ctx['inputs'].items():
  if name.endswith('.py')and name not in checked:
   raw=(root/'current-dependencies'/name).read_bytes()
   need((len(raw),hashlib.sha256(raw).hexdigest())==tuple(pair),('whole current dependency',name))
   ast.parse(raw,filename=name);parsed.append(name)
 need(len(checked)==9 and len(parsed)==14,'all9 new sources and14 Python modules without Torch')
 base=root/'tools/ci/typed_saved219_reference_v1'
 observer=(base/'reference/reference-observer.py').read_text();original=ctx['parents']['observer']
 five=('need','snapshot','make_tensor','images','relations')
 need(all(bodies(observer)[n]==bodies(original)[n]for n in five),'all five original observer helpers byteexact')
 collect=(base/'reference/collect.py').read_text()
 need(all(bodies(collect)[n]==bodies(ctx['parents']['collector'])[n]for n in ('run','verify')),
      'complete original900-second process and12567 verification helpers')
 reader=(base/'reader/reference_records.py').read_text()
 need(all(bodies(reader)[n]==bodies(ctx['parents']['reader'])[n]for n in ('record','ordinary_absolute','process')),
      'all original process/whole-byte path validators')
 module=types.ModuleType('saved219_static_recipe_reader');module.__file__=str(base/'reference/reference-observer.py')
 exec(compile(observer,module.__file__,'exec'),module.__dict__)
 recipes=module.recipes();plan=json.loads((base/'reference/fixed-inputs.json').read_bytes())
 need(recipes==plan['cases']and len(recipes)==36 and {r['dtype']for r in recipes}=={0,1,2,4,5,6},
      'actual pure recipe entry returns all36 frozen inputs')
 need('torch'not in sys.modules,'source checker did not import Torch')
 wf=(root/'.github/workflows/typed-saved219-reference.yml').read_text()
 data=yaml.load(wf,Loader=yaml.BaseLoader)
 need(data['on']['push']['branches']==['codex/hia-native-20261210-closure'],'actual publishing branch')
 need(data['on']['push']['paths']==['.github/workflows/typed-saved219-reference.yml']+sorted(ctx['inputs']),
      'self trigger plus all20 exact consumed sources')
 need(data['permissions']=={'contents':'read'}and data['concurrency']['cancel-in-progress']=='false',
      'read-only CI permission and no cancellation')
 jobs=data['jobs'];need(list(jobs)==['reference-only-typed-saved36'],'sole official-reference job')
 job=jobs['reference-only-typed-saved36']
 need(job['runs-on']=='ubuntu-24.04'and job['timeout-minutes']=='180'
      and job['defaults']['run']['shell']=='python3.12 -I -S -B tools/strict_private_reference_v1/capture.py {0}',
      'original host, budget and complete captured stage wrapper')
 need(job['env']=={'ATEN_CPU_CAPABILITY':'avx2','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'},
      'original four environment declarations')
 steps=job['steps'];need(len(steps)==14,'original flow plus compact archive/upload/receipt')
 shell=[];here=[]
 for step in steps:
  if 'uses'in step:
   need(step['uses']in ('actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803',
        'actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02'),'fixed actions')
   continue
  raw=step['run'];r=subprocess.run(['bash','-n'],input=raw.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  need(r.returncode==0,(step['name'],r.stderr.decode()));shell.append(step['name'])
  if "<<'PY'\n"in raw:
   code=raw.split("<<'PY'\n",1)[1].rsplit('\nPY',1)[0];tree=ast.parse(code)
   literals=[ast.literal_eval(n.value)for n in tree.body if isinstance(n,ast.Assign)
             and any(isinstance(t,ast.Name)and t.id=='expected'for t in n.targets)]
   need(literals==[ctx['inputs']],'full20 literal pin table');here.append(step['name'])
 need(len(shell)==9 and len(here)==1,'all run bodies parsed; original pin heredoc parsed')
 need(sum('--output "$RUNNER_TEMP/typed-saved219-reference-ci/saved-reference"'in s.get('run','')for s in steps)==1,
      'single independent official collector')
 need(not any('heptatorch 'in s.get('run','')or 'stack-module-compiler 'in s.get('run','')for s in steps),
      'no native/compiler workflow command')
 result=dict(schema='heptatorch.typed-saved219.reference-source-static.v1',status='PASS_SOURCE_ONLY',
   new_files=checked,all_exact_input_pins=ctx['inputs'],Python_AST_modules=parsed,
   unchanged_observer_helpers=list(five),unchanged_custody_helpers=['run','verify'],
   unchanged_reader_helpers=['record','ordinary_absolute','process'],original_recipes=36,
   recipe_entry_executed=True,YAML_parsed=True,Bash_syntax_checked=shell,pin_heredocs_AST=here,
   Torch_executed=False,HIA_executed=False,new_reference_actual=None,full_SavedVariable_qualification=False)
 need(not a.output.exists(),'new actual static report')
 a.output.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:result[k]for k in ('status','original_recipes','YAML_parsed','Torch_executed','HIA_executed')},sort_keys=True))
if __name__=='__main__':main()
