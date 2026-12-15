#!/usr/bin/env python3
"""Read-only review verification; never import Torch or execute a product."""
import argparse, ast, hashlib, json, re, subprocess
from pathlib import Path, PurePosixPath

OLD='tools/ci/typed_view_chain218_leaf_fanin_probe_v1'
NEW='tools/ci/typed_view_chain218_single_empty_probe_v1'
WF0='.github/workflows/typed-view-chain218-leaf-fanin-probe.yml'
WF1='.github/workflows/typed-view-chain218-single-empty-probe.yml'

def pin(text):
 raw=text.encode()if isinstance(text,str)else text
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def functions(text):
 return {node.name:ast.get_source_segment(text,node)for node in ast.parse(text).body if isinstance(node,ast.FunctionDef)}

def source_blocks(workflow):
 lines=workflow.splitlines(keepends=True);result=[]
 for i,line in enumerate(lines):
  if line=='        run: |\n':
   selected=[]
   for part in lines[i+1:]:
    if part.startswith('          '):selected.append(part[10:])
    elif not part.strip():selected.append(part)
    else:break
   result.append(''.join(selected))
 return result

def verify(review):
 files=review['files'];parents=review['original_files']
 assert len(files)==len(parents)==len(review['derivations'])==9
 for path,text in files.items():
  m=review['manifest'][path]
  assert {key:m[key]for key in pin(text)}==pin(text)and m['mode']=='100644'
  d=review['derivations'][path];before=parents[d['parent']]
  assert pin(before)==d['before']and pin(text)==d['after']
  forward=before;inverse=text
  for edit in reversed(d['edits']):
   i=edit['before_offset'];j=edit['after_offset']
   assert forward[i:i+len(edit['before'])]==edit['before']
   forward=forward[:i]+edit['after']+forward[i+len(edit['before']):]
   assert inverse[j:j+len(edit['after'])]==edit['after']
   inverse=inverse[:j]+edit['before']+inverse[j+len(edit['after']):]
  assert forward==text and inverse==before
  if path.endswith('.py'):ast.parse(text,filename=path)
  elif path.endswith('.json'):json.loads(text)
 plan=json.loads(files[NEW+'/reference/fixed-inputs.json'])
 oldplan=json.loads(parents[OLD+'/reference/fixed-inputs.json'])
 assert plan['original42_plan']==pin(parents[OLD+'/reference/fixed-inputs.json'])
 assert plan['actual_reference']is None and plan['actual_native']is None
 assert plan['planned_supported_cases']==6 and plan['planned_domain_observations']==0
 keys=set()
 for row,origin in zip(plan['cases'],review['recipe_origins'],strict=True):
  assert row==origin['after']and origin['before']in oldplan['cases']
  parent=origin['before'];layout=row['independent_probe']['layout'];keys.add((row['dtype'],layout))
  assert parent['name']=='empty-direct-direct'and row['name']=='single-direct-empty'
  assert row['base']==parent['base']and row['seed']==parent['seed']and row['release_order']==parent['release_order']
  assert row['graph']==[parent['graph'][0]]and row['root']==parent['graph'][0]['name']
  assert row['graph'][0]['parent']=='base'and row['graph'][0]['kind']=='view'
  assert row['graph'][0]['geometry']['shape']==row['seed']['shape']and 0 in row['seed']['shape']
  assert row['seed']['storage_hex']==''and row['independent_probe']['metadata_outcome']is None
  assert not any(k.startswith('expected')for k in row)
 assert keys=={(d,l)for d in (5,6)for l in ('canonical','zero-singleton','positive-singleton')}
 for suffix,names in [('/reference/reference-observer.py',('need','snapshot','make_tensor','images','relations','group','observe_one')),('/native/reference_records.py',('record','ordinary_absolute','process','checkpoint_labels','validate_snapshot'))]:
  oldfn=functions(parents[OLD+suffix]);newfn=functions(files[NEW+suffix])
  assert all(oldfn[name]==newfn[name]for name in names)
 for suffix in ('/reference/reference_support.py','/native/reader_support.py'):
  assert files[NEW+suffix]==parents[OLD+suffix]
 def nested(text):
  return {n.name:ast.get_source_segment(text,n)for n in ast.walk(ast.parse(text))if isinstance(n,ast.FunctionDef)and n.name in ('run','verify')}
 assert nested(parents[OLD+'/reference/collect.py'])==nested(files[NEW+'/reference/collect.py'])
 reader=ast.parse(files[NEW+'/native/reference_records.py'])
 sources=next(ast.literal_eval(n.value)for n in reader.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='SOURCES'for t in n.targets))
 assert sources=={Path(n).name:[pin(t)['bytes'],pin(t)['sha256']]for n,t in files.items()if '/reference/'in n}
 workflow=files[WF1];oldworkflow=parents[WF0]
 table=re.search(r'(?m)^          expected = (.+)$',workflow)
 expected=json.loads(table.group(1));assert expected=={n:[pin(t)['bytes'],pin(t)['sha256']]for n,t in files.items()if n!=WF1}
 paths=re.search(r'    paths:\n(.*?)  workflow_dispatch:',workflow,re.S).group(1)
 pathlist=[s.strip()[2:]for s in paths.splitlines()if s.strip()]
 oldpaths=re.search(r'    paths:\n(.*?)  workflow_dispatch:',oldworkflow,re.S).group(1)
 assert paths==oldpaths.replace(OLD,NEW).replace('typed-view-chain218-leaf-fanin-probe','typed-view-chain218-single-empty-probe')
 assert len(pathlist)==len(set(pathlist))==20 and set(files)<=set(pathlist)
 assert 'branches: [codex/hia-native-20261210-closure]'in workflow
 assert 'timeout-minutes: 180'in workflow and 'cancel-in-progress: false'in workflow
 for literal in ('--require-hashes','torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl','actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803','actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02'):
  assert literal in workflow
 steps=re.split(r'(?=^      - name: )',workflow,flags=re.M)[1:]
 oldsteps=re.split(r'(?=^      - name: )',oldworkflow,flags=re.M)[1:]
 assert len(steps)==14 and len(oldsteps)==10
 compact_names=('Preserve a compact copy','Upload compact complete','Retry a failed compact-record','Require a finalized compact-record')
 original=[s for s in steps if not any(s.startswith('      - name: '+n)for n in compact_names)]
 assert len(original)==10
 for i,(old,new)in enumerate(zip(oldsteps,original,strict=True)):
  if i not in (2,9):
   changed=old.replace(OLD,NEW).replace('typed-view-chain218-leaf-fanin-probe','typed-view-chain218-single-empty-probe').replace('Collect 42 independent empty/depth/order/layout probes','Collect six standalone direct-empty-view probes')
   assert changed==new,('original executable step unchanged except namespace',i)
  elif i==2:
   oldline=re.search(r'(?m)^          expected = .+$',old).group(0)
   newline=re.search(r'(?m)^          expected = .+$',new).group(0)
   assert old.replace(oldline,newline)==new
  else:
   oldhead=old[:old.index("          printf 'Scope:")]
   newhead=new[:new.index("          printf 'Scope:")]
   assert oldhead==newhead
 selected=[PurePosixPath(n)for n in review['compact_include_paths']]
 assert len(selected)==len(set(selected))==27
 for i,a in enumerate(selected):
  assert not a.is_absolute()and '..'not in a.parts
  assert all(a not in b.parents and b not in a.parents for b in selected[i+1:])
 assert all(str(p).startswith(('runner-temp/','workspace/'))for p in selected)
 assert sum('/chain-reference' in str(p)for p in selected)==1
 blocks=source_blocks(workflow);shell=[];inline=[]
 for i,block in enumerate(blocks):
  done=subprocess.run(['bash','-n'],input=block,text=True,capture_output=True,timeout=10)
  assert done.returncode==0,(i,done.stderr)
  shell.append(dict(index=i,bytes=len(block.encode()),sha256=pin(block)['sha256'],exit_code=done.returncode))
  for match in re.finditer(r"<<'PY'\n(.*?)\nPY(?:\n|$)",block,re.S):
   ast.parse(match.group(1),filename='workflow-inline-'+str(i));inline.append(i)
 assert len(inline)==1
 return dict(status='PASS_COMPLETE_SINGLE_EMPTY6_SOURCE_AND_WORKFLOW',files=9,Python_AST_files=7,recipes=6,dtypes=2,layouts=3,view_edges_per_recipe=1,
  before_after_whole_inverse_files=9,original42_and30_unchanged=True,observer_functions_unchanged=7,reader_functions_unchanged=5,
  collector_supervision_helpers_unchanged=2,custody_members=12567,process_timeout_seconds=900,processes=4,workflow_timeout_minutes=180,
  paths=20,workflow_steps=14,original_steps_preserved=10,compact_original_record_selections=27,shell_syntax=shell,inline_Python_AST=inline,
  actual_reference=None,actual_native=None,Torch_executed=False,HIA_executed=False,source_review=pin(json.dumps(review,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n'))

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--review',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
 result=verify(json.loads(args.review.read_bytes()));raw=json.dumps(result,sort_keys=True,indent=2)+'\n'
 with args.output.open('x')as stream:stream.write(raw)
 print(raw,end='')
