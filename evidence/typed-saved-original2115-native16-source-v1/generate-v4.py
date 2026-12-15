#!/usr/bin/env python3
"""Generate same-run2115/raw SavedOriginal16 integration, without product execution."""
from pathlib import Path
import argparse,ast,hashlib,json,re
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def jt(v):return json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n'
def content(v):return v if isinstance(v,str)else v['text']
def span(text,name):
 nodes=[n for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name]
 need(len(nodes)==1,('one whole declaration',name));n=nodes[0]
 return ''.join(text.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--inputs',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 root=a.inputs;bundle=json.loads((root/'frozen-inputs.json').read_bytes())
 parent=bundle['parent_integration'];oldbase='tools/ci/typed_saved2090_native_v1/';base='tools/ci/typed_saved_original2115_native_v1/'
 formalbase='tools/ci/typed_saved_original2115_cold_v1/';refbase='tools/ci/typed_saved_original220_reference_v1/'
 workflow='.github/workflows/typed-saved-original2115-native16.yml'
 files={};proofs=[]
 def change(path,before,changes):
  after=before;edits=[]
  for old,new in changes:
   need(old!=new and after.count(old)==1,(path,'exact once forward',old[:120],after.count(old)))
   after=after.replace(old,new,1);edits.append(dict(before=old,after=new,count=1))
  back=after
  for edit in reversed(edits):
   need(back.count(edit['after'])==1,(path,'exact once inverse',edit['after'][:100],back.count(edit['after'])))
   back=back.replace(edit['after'],edit['before'],1)
  need(back==before,(path,'entire inverse'))
  proofs.append(dict(path=path,before=before,after=after,before_pin=pin(before),after_pin=pin(after),edits=edits,entire_inverse=True))
  return after
 def replace_all(path,before,pairs):
  changes=[];after=before
  for old,new in pairs:
   need(old!=new and old in after,(path,'global exact text present',old))
   n=after.count(old);after=after.replace(old,new);changes.append(dict(before=old,after=new,count=n))
  back=after
  for e in reversed(changes):
   need(back.count(e['after'])==e['count'],(path,'global inverse count',e['after'],back.count(e['after']),e['count']))
   back=back.replace(e['after'],e['before'])
  need(back==before,(path,'entire global inverse'))
  proofs.append(dict(path=path,before=before,after=after,before_pin=pin(before),after_pin=pin(after),edits=changes,entire_inverse=True))
  return after
 formal={k:content(v)for k,v in bundle['formal'].items()};pair=formal[formalbase+'pair.py']
 old_start=pair[pair.index('def main():'):pair.index('    need(__debug__',pair.index('def main():'))]
 new_start="""def inspect(repository, formal_source, first, second, pair_path):
    args = types.SimpleNamespace(repository=Path(repository), formal_source=Path(formal_source),
                                 first=Path(first), second=Path(second), output=Path(pair_path))
"""
 old_repository="""    need(repository.resolve(strict=True) == repository and repository == HERE.parents[2],
         'complete canonical source checkout')
"""
 new_repository="""    original_pair = repository / 'tools/ci/typed_saved_original2115_cold_v1/pair.py'
    need(repository.resolve(strict=True) == repository
         and original_pair.resolve(strict=True) == original_pair
         and original_pair.parent.parents[2] == repository,
         'complete canonical original source checkout')
    original_pair_raw, _ = read(original_pair, """+repr(pin(pair))+""")
"""
 old_output="""    need(not output.exists() and not output.is_symlink()
         and output.parent.resolve(strict=True) == output.parent
         and not output.is_relative_to(repository)
         and all(not output.is_relative_to(p) for p in roots), 'fresh independent pair output')
"""
 new_output="""    need(output.resolve(strict=True) == output and not output.is_symlink()
         and output.parent.resolve(strict=True) == output.parent
         and not output.is_relative_to(repository)
         and all(not output.is_relative_to(p) for p in roots), 'existing independent original pair output')
    recorded_pair_raw, recorded_pair_identity = read(output)
    recorded_pair = json.loads(recorded_pair_raw)
"""
 tail=pair[pair.index('        dump_new(output, result)'):]
 new_tail="""        need(result == recorded_pair, 'whole original formal SOURCE/dual-cold pair reproduced')
        need(read(output) == (recorded_pair_raw, recorded_pair_identity)
             and read(original_pair)[0] == original_pair_raw,
             'original complete pair and original pair source remain physically unchanged')
        return result
    except BaseException:
        raise
"""
 rebind=change(base+'formal_rebind.py',pair,[
  (pair.splitlines()[1],'"""Rebind the entire actual2115 SOURCE and two39-object cold runs; no new output or process."""'),
  (old_start,new_start),(old_repository,new_repository),(old_output,new_output),
  ('        observe(Path(__file__).resolve())','        observe(original_pair)'),(tail,new_tail)])
 files[base+'formal_rebind.py']=rebind
 admission=replace_all(base+'admission-names',parent[oldbase+'admission.py'],[
  ('Saved2090','SavedOriginal2115'),('saved2090','saved_original2115'),('original36','original16')])
 old_source=next(x for x in admission.splitlines()if x.startswith('SOURCE='))
 old_rebind=next(x for x in admission.splitlines()if x.startswith('REBIND='))
 source=dict(bytes=6683011,sha256='fabe5e55243be8fd30dcfef233a068846f746eb5ea772724beac8339ccc2daaa',git_blob_sha1='1b1425b9d1512c89a5aed028962bda32c88ab90f')
 admission=change(base+'admission.py',admission,[
  (old_source,'SOURCE='+repr(source)),(old_rebind,'REBIND='+repr(pin(rebind))),
  ("result['functions']==2090","result['functions']==2115"),("result['units_per_build']==38","result['units_per_build']==39"),
  ("result['compile_link_processes']==78","result['compile_link_processes']==80"),
  ("result['equal_complete_artifacts']==120","result['equal_complete_artifacts']==123"),
  ('formal_functions=2090,units=38,','formal_functions=2115,units=39,'),
  ('dual_compile_link_processes=78,complete_artifacts=120,original_cases=36,','dual_compile_link_processes=80,complete_artifacts=123,original_cases=16,')])
 files[base+'admission.py']=admission
 comparison=(root/'compare_saved_original16.template.py').read_text();need("ELF_SHA=None\n"in comparison,'unbound comparison template')
 originals=dict(schema='heptatorch.saved_original2115.original16.complete-parents.v1',
  native_files=bundle['native_files'],pure_replay=bundle['pure_replay'],reader_support=bundle['reader_support'],comparison=comparison,
  source_lineage=dict(native_master='5c17064dc6ccc6965be511b8ff6520bfd3c9436c',pure_V2='c868d7b57ee46a1d8ead7175f2d0d610d17f1dff',
    raw_official_master='e591cfb3ae82d3e80965334e13e8cc918f30ddd5',raw_official_commit='03dcee513d4df3c6f1cbce1e39927470ed59c38c'),
  native_case_body_unchanged=True,all336_controls_unchanged=True,original_18487_plan_unchanged=True)
 files[base+'original-record-sources.json']=jt(originals)
 cfg=dict(schema='heptatorch.saved_original2115.original16.static-derivation-config.v1',
  admission=pin(admission),rebind=pin(rebind),original_records=pin(files[base+'original-record-sources.json']),
  original_native_core=pin(originals['native_files']['native/original_core.py']),
  original_plan=pin(originals['native_files']['fixed-inputs.json']),reader_support=pin(originals['reader_support']),
  reference_reader=pin(content(bundle['raw_reference'][refbase+'reader/reference_records.py'])),
  original16_unchanged=True,all336_controls_unchanged=True,original_formal_source_root=formalbase.rstrip('/'),
  original_reference_root=refbase.rstrip('/'),source=source,detached219_qualification_transferred=False)
 files[base+'derivation-config.json']=jt(cfg)
 derive=replace_all(base+'derive-names',parent[oldbase+'derive.py'],[('original36','original16'),('saved2090','saved_original2115')])
 transform=(root/'transform.template.py').read_text()
 derive=change(base+'derive.py',derive,[
  (next(x for x in derive.splitlines()if x.startswith('CONFIG=')),'CONFIG='+repr(pin(files[base+'derivation-config.json']))),
  (span(derive,'transform'),transform),
  ('  original_cases=36,predicted_numerical_result=None,','  original_cases=16,predicted_numerical_result=None,'),
  ('full36_numerical_result=None','full16_numerical_result=None')])
 files[base+'derive.py']=derive
 files[base+'verify_sources.py']=replace_all(base+'verify_sources.py',parent[oldbase+'verify_sources.py'],[
  ('saved2090','saved_original2115'),('native36','native16')])
 integrated=(root/'integrated.template.py').read_text().replace('DERIVE=None','DERIVE='+repr(pin(derive)),1)
 files[base+'integrated.py']=integrated
 proofs.append(dict(path=base+'comparison-template',before=bundle['compare_parent'],after=comparison,
  before_pin=pin(bundle['compare_parent']),after_pin=pin(comparison),
  exact_entire_before_and_after=True,new_original16_schema_not_claimed_unchanged_original36=True))
 proofs.append(dict(path=base+'integrated.py',before=parent[oldbase+'integrated.py'],after=integrated,
  before_pin=pin(parent[oldbase+'integrated.py']),after_pin=pin(integrated),exact_entire_before_and_after=True))
 files[base+'whole-inverse.json']=jt(dict(schema='heptatorch.saved_original2115.original16.source-derivations.v1',
  formal_pair_whole_inverse=proofs[0],module_derivations=proofs,
  original_native18={k:pin(v)for k,v in originals['native_files'].items()},original_pure_V2=pin(originals['pure_replay']),
  original_raw_reference9={k:pin(content(v))for k,v in bundle['raw_reference'].items()},
  original_native_main_and_core_predicates_unchanged=True,
  actual_binding_generation_order=['formal SOURCE','first39 cold','second39 cold','entire123 pair',
    'actual execution-binding','qualify constants/admission','native source manifest','pure manifest/ELF constants','comparison reader/ELF constants'],
  workflow_and_source_lock_bound_externally_to_avoid_self_hash_cycle=True))
 files[base+'README.md']=(root/'README.template.md').read_text()
 expected=json.loads((root/'formal-input-pins.json').read_bytes())
 for name,value in formal.items():expected[name]=pin(value)
 for name,value in bundle['raw_reference'].items():expected[name]=pin(content(value))
 for name,value in bundle['existing_dependencies'].items():
  want=pin(content(value));need(name not in expected or expected[name]==want,'shared source identity unchanged');expected[name]=want
 for name,value in files.items():expected[name]=pin(value)
 expected=dict(sorted(expected.items()))
 lock=dict(schema='heptatorch.saved_original2115.native16.source-lock.v1',files=expected,files_count=len(expected),
  source=source,functions=2115,units=39,dual_compile_link_processes=80,full_artifacts=123,original_cases=16,
  original_plan=cfg['original_plan'],original_native18=originals['source_lineage']['native_master'],
  original_raw_official_master=originals['source_lineage']['raw_official_master'],
  original_formal_source_master='ac0e994ae07eea9157c95f13b3d47fcfbc9af5ed',
  frozen_source_baseline='03dcee513d4df3c6f1cbce1e39927470ed59c38c',
  actual_SOURCE=None,actual_first_cold=None,actual_second_cold=None,actual_pair=None,actual_ELF=None,
  actual_native16=None,actual_pure16=None,actual_reference16=None,actual_comparison=None,
  self_identity_bound_externally_in_workflow=True)
 files[base+'source-lock.json']=jt(lock)
 old_workflow=parent['.github/workflows/typed-saved2090-native36.yml'];text=old_workflow
 substitutions=[
  ('typed-saved2090-native36','typed-saved-original2115-native16'),
  ('typed_saved2090_native_v1','typed_saved_original2115_native_v1'),
  ('typed_saved2090_cold_v1','typed_saved_original2115_cold_v1'),
  ('typed_saved219_reference_v1','typed_saved_original220_reference_v1'),
  ('typed-saved2090-source-cold','typed-saved-original2115-source-cold'),
  ('typed-saved219-reference','typed-saved-original220-reference'),
  ('tools/current_runtime/typed_saved219_v1/aggregate.hepta','tools/current_runtime/typed_saved_original220_v1/aggregate.hepta'),
  ('aa030e1fb2bdc341884dc773b2fa417aa162390ad5729e0607bf8244da5f81df',source['sha256']),
  ('--source-bytes 6586178','--source-bytes 6683011'),
  ('4f12d1ac0c477d0841b49f5fef4091b0eef4cb9f102ae9bcb8328caabb926c85',pin(files[base+'source-lock.json'])['sha256']),
  ('compare_saved36.py','compare_saved_original16.py'),('native36','native16'),('pure36','pure16'),('compare36','compare16'),
  ('comparison36','comparison16'),('original36','original16'),
  ('Saved2090','SavedOriginal2115'),('complete2090','complete2115'),('own2090','own2115'),
  ('complete38-unit','complete39-unit'),('First38','First39'),('Second38','Second39'),
  ('fresh38-object','fresh39-object'),('all120','all123'),('complete120','complete123'),
  ('Collect36','Collect16'),('unchanged36','unchanged16'),('all36','all16'),
  ('Unpack explicitly detaches the public Tensor.','Public unpack returns the raw saved original Tensor.'),
  ('No backward, extra19-control denominator or general SavedVariable/autograd compatibility claim.',
   'No backward or general SavedVariable/autograd compatibility claim. The336 native controls and bothSaved-only phases remain intact; Python identity/weak liveness are original observations.')]
 applied=[]
 for old,new in substitutions:
  need(old in text,('workflow replacement exists',old));applied.append(dict(before=old,after=new,count=text.count(old)));text=text.replace(old,new)
 positions=[m.start()for m in re.finditer(r'^      - name: ',text,re.M)]
 header=text[:positions[0]];steps=[text[p:positions[i+1]if i+1<len(positions)else len(text)]for i,p in enumerate(positions)]
 def find(prefix):
  matches=[i for i,s in enumerate(steps)if s.startswith('      - name: '+prefix)]
  need(len(matches)==1,('one step',prefix));return matches[0]
 def set_if(index,condition):
  s=steps[index]
  if re.search(r'^        if:.*$',s,re.M):s=re.sub(r'^        if:.*$',"        if: "+condition,s,count=1,flags=re.M)
  else:
   lines=s.splitlines(keepends=True);at=2 if len(lines)>1 and lines[1].startswith('        id:')else 1
   lines.insert(at,'        if: '+condition+'\n');s=''.join(lines)
  steps[index]=s
 pair_index=find('Rebind formal');steps[pair_index]=steps[pair_index].replace('        run: |','        id: pair\n        run: |',1)
 install_index=find('Install fixed');steps[install_index]=steps[install_index].replace('        run: |','        id: private_install\n        run: |',1)
 set_if(install_index,"$"+"{{ !cancelled() && steps.pair.outcome == 'success' }}")
 collect_index=find('Collect16');set_if(collect_index,"$"+"{{ !cancelled() && steps.private_install.outcome == 'success' }}")
 derive_index=find('Bind only');set_if(derive_index,"$"+"{{ !cancelled() && steps.pair.outcome == 'success' }}")
 native_index=find('Run all16');set_if(native_index,"$"+"{{ !cancelled() && steps.derivation.outcome == 'success' }}")
 pure_index=find('Replay every');set_if(pure_index,"$"+"{{ !cancelled() && steps.native16.outcome == 'success' }}")
 compare_index=find('Compare all');set_if(compare_index,"$"+"{{ !cancelled() && steps.pure16.outcome == 'success' && steps.original_reference.outcome == 'success' }}")
 post_index=find('Recheck the entire');steps[post_index]=steps[post_index].replace('        run: |','        id: custody_after\n        run: |',1)
 set_if(post_index,"$"+"{{ !cancelled() && steps.private_install.outcome == 'success' && steps.derivation.outcome == 'success' }}")
 final_index=find('Require the complete');set_if(final_index,"$"+"{{ !cancelled() && steps.compare16.outcome == 'success' && steps.custody_after.outcome == 'success' }}")
 order=list(range(len(steps)))
 for i in (derive_index,native_index,pure_index):order.remove(i)
 at=order.index(install_index);order[at:at]=[derive_index,native_index,pure_index]
 population=sorted(set(expected)|{base+'source-lock.json',workflow})
 start=header.index('    paths:\n');end=header.index('\npermissions:',start)
 header=header[:start]+'    paths:\n'+''.join('      - '+n+'\n'for n in population)+header[end:]
 for i in (find('Preserve all original'),find('Preserve compact complete')):
  lines=steps[i].splitlines(keepends=True)
  first=next(j for j,l in enumerate(lines)if '            --path "$GITHUB_WORKSPACE/'in l)
  need(all('--path "$GITHUB_WORKSPACE/'in l for l in lines[first:]),'entire archive source path tail')
  paths=['            --path "$GITHUB_WORKSPACE/'+n+'"'+(' \\\n'if k+1<len(population)else'\n')for k,n in enumerate(population)]
  before_archive=''.join(lines[:first]+paths)
  requested=re.findall(r'--path "\$(RUNNER_TEMP|GITHUB_WORKSPACE)/([^"]+)"',before_archive)
  projected=before_archive.replace('          python3.12 -I -S -B tools/archive_evidence.py \\\n',
   '          python3.12 -I -S -B tools/archive_evidence.py \\\n'
   '            --root "runner-temp=$RUNNER_TEMP" --root "workspace=$GITHUB_WORKSPACE" \\\n',1)
  projected=re.sub(r'--path "\$RUNNER_TEMP/([^"]+)"',r'--include "runner-temp/\1"',projected)
  projected=re.sub(r'--path "\$GITHUB_WORKSPACE/([^"]+)"',r'--include "workspace/\1"',projected)
  selected=re.findall(r'--include "(runner-temp|workspace)/([^"]+)"',projected)
  need(selected==[('runner-temp'if label=='RUNNER_TEMP'else'workspace',name)for label,name in requested],
       'all original selection paths in order, only actual archive CLI adapted')
  need('--path'not in projected,'no unsupported archive option')
  need('        shell:'not in projected,'archive shell override is explicit and unique')
  projected=projected.replace('        if: always()\n','        if: always()\n        shell: bash\n',1)
  steps[i]=projected
 new_workflow=header+''.join(steps[i]for i in order)
 need(new_workflow.count('cancel-in-progress: false')==1,'no execution retry/cancellation change')
 files[workflow]=new_workflow
 out=a.output;need(not out.exists(),'fresh generated source namespace');out.mkdir(parents=True)
 for name,body in sorted(files.items()):
  p=out/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(body)
 allproof=dict(schema='heptatorch.saved_original2115.native16.complete-source-derivation.v1',module_proofs=proofs,
  workflow=dict(before=old_workflow,after=new_workflow,before_pin=pin(old_workflow),after_pin=pin(new_workflow),
    complete_global_substitutions=applied,step_bodies_before_permutation=steps,step_permutation=order,exact_paths=population,
    input_source_lock=pin(files[base+'source-lock.json']),entire_before_and_after=True),
  outputs={k:pin(v)for k,v in files.items()},unknown_actuals={k:v for k,v in lock.items()if k.startswith('actual_')},
  product_executed=False,Torch_executed=False)
 (out.parent/(out.name+'-derivation.json')).write_text(jt(allproof))
 print(jt(dict(files=len(files),pins=allproof['outputs'],source_lock_inputs=len(expected),paths=len(population),
               workflow_steps=len(steps),derived_source_count=25,actual_ELF=None)),end='')
if __name__=='__main__':main()

