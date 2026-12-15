#!/usr/bin/env python3
"""Read all source bytes and existing native20 records. Never run Torch or native."""
import argparse,ast,hashlib,importlib.util,io,itertools,json,lzma,re,subprocess,sys,tarfile
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def fn(s,n):
 m=re.search(r'^def '+re.escape(n)+r'\(',s,re.M);need(m,n)
 e=re.search(r'^(?:def |class |if __name__)',s[m.end():],re.M)
 return s[m.start():m.end()+e.start()if e else len(s)].rstrip()+'\n'
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 r=a.root.resolve(strict=True);out=a.output.resolve();need(not out.exists(),'new independent checker output');out.mkdir(parents=True)
 g=r/'generated';wf=(g/'workflow.yml').read_text();old=(r/'parent/workflow.yml').read_text()
 expected=json.loads(re.search(r'^          expected = (.+)$',wf,re.M)[1])
 need(len(expected)==20,'all20 real source inputs')
 seen={};py=0
 prefix='tools/ci/typed_saved_adleaf228_reference_v1/'
 for name,(n,h)in expected.items():
  path=g/name[len(prefix):]if name.startswith(prefix)else r/'external'/name
  raw=path.read_bytes();need(len(raw)==n and sha(raw)==h,('full input',name))
  if path.suffix=='.py':ast.parse(raw,filename=name);py+=1
  elif path.suffix=='.json':json.loads(raw)
  seen[name]=pin(raw)
 need(py==14,'all14 Python AST inputs')
 obs=(g/'reference/reference-observer.py').read_text();oldobs=(r/'parent/reference/reference-observer.py').read_text()
 reader=(g/'reader/reference_records.py').read_text();oldreader=(r/'parent/reader/reference_records.py').read_text()
 for n in ('need','snapshot','make_tensor','images','relations','group'):need(fn(obs,n)==fn(oldobs,n),('unchanged observer helper',n))
 for n in ('record','ordinary_absolute','process','validate_snapshot'):need(fn(reader,n)==fn(oldreader,n),('unchanged reader helper',n))
 for n in ('reference/reference_support.py','reader/reader_support.py'):need((g/n).read_bytes()==(r/'parent'/n).read_bytes(),('whole unchanged support',n))
 need((g/'reference/fixed-inputs.json').read_bytes()==(r/'native/fixed-inputs.json').read_bytes(),'original native20 recipes unchanged')
 deriv=json.loads((r/'reference8-derivation.json').read_bytes());need(len(deriv['files'])==8,'eight complete before/after files')
 for name,current in deriv['files'].items():need(current==(g/name).read_text()and deriv['parents'][name]==(r/'parent'/name).read_text(),'full source inverse endpoint')
 wd=json.loads((r/'workflow-derivation.json').read_bytes())
 need(wd['parent']==old and wd['current']==wf and wd['whole_inverse']=={'before':wf,'after':old}
      and wd['whole_forward']=={'before':old,'after':wf},'entire workflow forward and inverse')
 for name in ('reference/reference.py','reference/collect.py','reader/reference_records.py','reader/summarize_reference.py'):ast.parse((g/name).read_bytes(),filename=name)
 # All unchanged coordinator nesting bodies are compared as actual complete AST source slices.
 col=(g/'reference/collect.py').read_text();parentcol=(r/'parent/reference/collect.py').read_text()
 def nested(s,n):
  tree=ast.parse(s);node=next(x for x in ast.walk(tree)if isinstance(x,ast.FunctionDef)and x.name==n)
  return ast.get_source_segment(s,node)
 for n in ('run','verify'):need(nested(col,n)==nested(parentcol,n),('whole original nested custody helper',n))
 need('process.execute(command, destination, 900, cwd=repository)'in col and 'fcntl.LOCK_EX'in col,'original four bounded processes and exclusive lock')
 need('holder_declared_clear_saved_tensors_on_access=Holder.clear_saved_tensors_on_access'in obs
      and 'product=Holder.apply(trigger,(values[source],))'in obs
      and 'ctx.save_for_backward(box[0])'in obs
      and 'values[source].backward(values[\'seed\'],retain_graph=False,create_graph=False)'in obs,
      'raw SavedVariable holder and real leaf backward, no synthetic gradient')
 # A structural reader invocation consumes actual recorded HIA cases but executes no HIA.
 sys.path.insert(0,str(g/'reader'))
 spec=importlib.util.spec_from_file_location('saved_adleaf228_records_sourcecheck',g/'reader/reference_records.py')
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 ospec=importlib.util.spec_from_file_location('saved_adleaf228_observer_sourcecheck',g/'reference/reference-observer.py')
 observer=importlib.util.module_from_spec(ospec);ospec.loader.exec_module(observer)
 plan=json.loads((g/'reference/fixed-inputs.json').read_bytes());need(observer.recipes()==plan['cases'],'real recipes entry reads entire20 frozen bytes')
 data=(r/'native20-original.tar.xz').read_bytes()
 need(len(data)==424468 and sha(data)=='3a5d0688c4908c7cbc832d78b7ccdd3de0d802ed665a6ca0ce9baf5a0c9dd35a','original completed native20 archive')
 decoded=lzma.decompress(data);native=[]
 with tarfile.open(fileobj=io.BytesIO(decoded),mode='r:')as tf:
  members=tf.getmembers();need(len(members)==823 and len({x.name for x in members})==823,'whole original823 native member namespace')
  for row in plan['cases']:
   n='native/'+row['case_id']+'/case.json';m=tf.getmember(n);need(m.isfile(),'actual regular case')
   raw=tf.extractfile(m).read();value=json.loads(raw);need(value['recipe']==row,'actual native recipe whole equality')
   states=module.lifecycle_states(row,plan['release_order'][row['case_id']])
   need(len(value['timeline'])==len(states),'native and reference common checkpoint count')
   for item,(label,names,saved)in zip(value['timeline'],states):
    need(item['label']==label and sorted(item['snapshots'])==names,('actual native/common reference interface',row['case_id'],label))
    pairs={a+'--'+b for a,b in itertools.combinations(names,2)}
    need(set(item['relations'])==pairs,'all directed actual native relationship keys')
   native.append(dict(case_id=row['case_id'],original_case=pin(raw),checkpoints=len(states),
    snapshots=sum(len(s['snapshots'])for s in value['timeline']),
    relations=sum(len(s['relations'])for s in value['timeline'])))
 need('torch'not in sys.modules,'no Torch import occurred')
 # Parse YAML with the host tool only; all run bodies get real bash syntax checks.
 import yaml
 parsed=yaml.load(wf,Loader=yaml.BaseLoader);before=yaml.load(old,Loader=yaml.BaseLoader)
 need(parsed['on']['push']['branches']==['codex/hia-native-20261210-closure'],'actual publication route')
 need(set(parsed['on']['push']['paths'])==set(expected)|{'.github/workflows/typed-saved-adleaf228-reference.yml'},'self plus exact20 inputs trigger')
 job=next(iter(parsed['jobs'].values()));oldjob=next(iter(before['jobs'].values()))
 need(job['timeout-minutes']==oldjob['timeout-minutes']=='180'and len(job['steps'])==len(oldjob['steps'])==14,'same14 steps and resource bound')
 need(job['defaults']==oldjob['defaults']and job['env']==oldjob['env']and parsed['permissions']==before['permissions'],'unchanged process capture/environment/permissions')
 bash=[]
 for i,step in enumerate(job['steps']):
  if 'uses'in step:need(step['uses']==oldjob['steps'][i]['uses'],'same fixed official action revision')
  if 'run'in step:
   text=step['run'];dest=out/('stage-'+str(i)+'.sh');dest.write_text(text)
   done=subprocess.run(['bash','-n',str(dest)],capture_output=True,check=False)
   need(done.returncode==0,('real bash syntax',i,done.stderr.decode()))
   bash.append(dict(step=i,source=pin(text.encode()),exit_code=done.returncode))
  if 'Preserve'in step['name']:
   need(step['shell']=='bash'and '--path'not in step['run']
        and '--root "runner-temp=$RUNNER_TEMP" --root "workspace=$GITHUB_WORKSPACE"'in step['run'],'fixed archive CLI and closed capture')
 stage=job['steps'][2]['run'];pybody=stage.split("<<'PY'\n",1)[1].rsplit('\nPY',1)[0];ast.parse(pybody)
 counts=dict(cases=len(native),checkpoints=sum(x['checkpoints']for x in native),
  snapshots=sum(x['snapshots']for x in native),relations=sum(x['relations']for x in native))
 counts['fields']=17*counts['snapshots']
 result=dict(schema='saved-adleaf228-reference20-source-check.v1',status='PASS_SOURCE_AND_EXISTING_NATIVE_INTERFACE_ONLY',
  full_inputs=seen,input_count=20,AST_modules=14,bash_steps=bash,native_common_interface=native,counts=counts,
  observer_helpers_unchanged=6,reader_helpers_unchanged=4,coordinator_nested_helpers_unchanged=2,
  complete_8_inverse_and_workflow_inverse=True,plan_whole_native20_unchanged=True,
  actual_reference=None,Torch_imported=False,HIA_executed=False,product_oracle_qualification=False)
 (out/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print(json.dumps(dict(status=result['status'],counts=counts,inputs=20,AST_modules=14,bash_steps=len(bash)),sort_keys=True))
if __name__=='__main__':main()

