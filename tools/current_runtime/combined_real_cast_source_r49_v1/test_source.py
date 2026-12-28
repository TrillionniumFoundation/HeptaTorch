#!/usr/bin/env python3
"""Exercise strict parent relocation and reversible controller boundaries."""
import copy,json,sys,types
from pathlib import Path
P=Path(__file__).resolve().parent
S=types.ModuleType('_combined_source_control_tests');S.__file__=str(P/'SOURCE.py');exec(compile((P/'SOURCE.py').read_bytes(),S.__file__,'exec'),S.__dict__)
def rejects(name,fn):
 try:fn()
 except (ValueError,KeyError,TypeError):return name
 raise AssertionError('accepted negative control '+name)
def main():
 S.need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'python3 -I -S -B')
 fixed=S.parse((P/'PARENT_SOURCE_INDEX.json').read_bytes());first=next(iter(fixed['source82']));adapter=S.parse((P/'ADAPTER.json').read_bytes());original=(S.ORIGINAL/'SOURCE.py').read_bytes()
 S.need(len(S.project(fixed,fixed))==111,'complete original projection')
 moved=copy.deepcopy(fixed)
 for group,directory,count in S.GROUPS:
  for name in moved[group]:moved[group][name]['path']='/fresh-explicit-root/'+directory+'/'+name
 moved['parent_index']['path']='/fresh-explicit-root/ancestor.json';S.need(len(S.project(moved,fixed))==111,'whole relocation projection')
 code=S.adapt(original,adapter);compile(code,'exact-derived-controller','exec')
 bad=[]
 def mutate(name,fn):
  trial=copy.deepcopy(fixed);fn(trial);bad.append(rejects(name,lambda:S.project(trial,fixed)))
 mutate('changed_member_hash',lambda x:x['source82'][first].update(sha256='0'*64))
 mutate('changed_function_count',lambda x:x.update(functions=4456))
 mutate('relaxed_image_limit',lambda x:x['limits'].update(image_bytes=x['limits']['image_bytes']+4096))
 mutate('missing_member',lambda x:x['source82'].pop(first))
 mutate('extra_index_field',lambda x:x.update(unrecorded_admission=True))
 mutate('relative_member_locator',lambda x:x['source82'][first].update(path='relative/source.hepta'))
 mutate('changed_ancestor_hash',lambda x:x['parent_index'].update(sha256='0'*64))
 bad.append(rejects('duplicate_json_key',lambda:S.parse(b'{"x":1,"x":2}')))
 bad.append(rejects('modified_source_controller',lambda:S.adapt(original+b'\n',adapter)))
 corrupt=copy.deepcopy(adapter);corrupt['edits'][0]['count']+=1
 bad.append(rejects('modified_adapter_count',lambda:S.adapt(original,corrupt)))
 S.need(len(bad)==10,'all ten negative controls');print(json.dumps(dict(status='PASS_COMBINED_REAL_CAST_PORTABLE_BOUNDARIES',positive_controls=3,negative_controls=bad,parent_index=S.pin((P/'PARENT_SOURCE_INDEX.json').read_bytes()),original_controller=S.pin(original),derived_controller=S.pin(code)),sort_keys=True))
if __name__=='__main__':main()
