#!/usr/bin/env python3
"""Derive exact2962 binding after the actual cold observation; preserve the entire2960 reader."""
from pathlib import Path
import argparse,ast,hashlib,json

def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--original',type=Path,required=True);p.add_argument('--cold-observation',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 original=a.original.read_bytes();assert pin(original)==dict(bytes=11016,sha256='b7598ce457ffa450d535dc336b14f3d764405e259156f74d3ae0fdc3a5b60b5e')
 observation=json.loads(a.cold_observation.read_bytes());assert observation['status']=='PASS_COMPLETE_TYPED_OVERLAP2962_COLD_ONLY'
 assert {k:observation['source'][k] for k in ('bytes','sha256')}==dict(bytes=9805106,sha256='6cf67cb616a79cfd4d9909ec81f1f623a451654a676c117e9b0da93364fcdb24')
 assert type(observation['units']) is int and type(observation['native_processes']) is int and observation['native_processes']==observation['units']+1
 native=observation['native'];assert type(native['bytes']) is int and native['bytes']>0 and len(native['sha256'])==64 and all(c in '0123456789abcdef' for c in native['sha256'])
 source=original.decode();edits=[]
 def replace(before,after,count=1):
  nonlocal source
  assert source.count(before)==count,(before,source.count(before),count)
  if before!=after:
   source=source.replace(before,after);edits.append(dict(before=before,after=after,count=count))
 replace('2960','2962',source.count('2960'))
 replace('2954','2960',source.count('2954'))
 replace('SOURCE="2215f496575c2779cba9fd7831c769d68aa5daf392435ddf2d85fb217b6036f6"','SOURCE="6cf67cb616a79cfd4d9909ec81f1f623a451654a676c117e9b0da93364fcdb24"')
 replace('SOURCE_BYTES=9798409','SOURCE_BYTES=9805106')
 replace('NATIVE_BYTES=11206656','NATIVE_BYTES='+str(native['bytes']))
 replace('UNITS=56','UNITS='+str(observation['units']))
 replace('NATIVE_PROCESSES=57','NATIVE_PROCESSES='+str(observation['native_processes']))
 replace('NATIVE="36935b01bd0f7553a86e73e31c610e7d5ea789062d6af9815d243469af87f0fa"','NATIVE="'+native['sha256']+'"')
 replace('PARENT="9ef8ba587d086047a2a94da125583b330bae302787539e87078e04d953fc257e"','PARENT="2215f496575c2779cba9fd7831c769d68aa5daf392435ddf2d85fb217b6036f6"')
 replace('COMPOSER="81d50900719972f08ec15f7b4a628ffc63a09bd90756a7a1292058609dd3adea"','COMPOSER="93de7e048f4ea7da3a430ef08c955dcb6a2fbfa953c2f7c260111406a883c885"')
 replace('BUILDER="33c6dc19e9270139c34c15010c2b9718bd73b53dd8d2cbb0c034140b9c317369"','BUILDER="1f08b7632c625bfdbb246e6c9219dce29036566fb79f7afc3890d8ea104d73d1"')
 replace('KERNELS="1299449b6a545c0aee5be46bcf006001e7905387f9c81e0cb4e7fa50e57c0d7a"','KERNELS="75a81cf3ef4d3569da982c902f36e711996e304d57c6a231231358aa172473a6"')
 replace('top["parent"]["bytes"]==9773569','top["parent"]["bytes"]==9798409')
 replace('b4bc14d2c1c49cae489c8b5cb1257d385cbbb150a97fe9c064575939ffcbe8e6','33c6dc19e9270139c34c15010c2b9718bd73b53dd8d2cbb0c034140b9c317369')
 replace('c26b32ee27d3c4856b2e9ed967610157fe7d70277a9e3b73797ef965b10f0e54','b7598ce457ffa450d535dc336b14f3d764405e259156f74d3ae0fdc3a5b60b5e')
 replace('for n in (2939,2937,2934,2929,2925,2912,2904,2895)','for n in (2954,2939,2937,2934,2929,2925,2912,2904,2895)')
 replace('"leafbounds2962_old_"+n','"leafempty2962_old_"+n')
 replace('independent_complete_2960_ancestor_byte_inverse=True,','independent_complete_2960_ancestor_byte_inverse=True,\n        independent_complete_2954_ancestor_byte_inverse=True,')
 inverse=source
 for e in reversed(edits):
  assert inverse.count(e['after'])==e['count'],('inverse',e['after'],inverse.count(e['after']),e['count']);inverse=inverse.replace(e['after'],e['before'])
 assert inverse.encode()==original
 old=ast.parse(original);new=ast.parse(source)
 def functions(tree):return {n.name:ast.dump(n,include_attributes=False) for n in tree.body if isinstance(n,ast.FunctionDef)}
 before,after=functions(old),functions(new);assert set(before)==set(after) and [name for name in before if before[name]!=after[name]]==['bind']
 assert 'READER_SHA="f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2"' in source
 assert source.count('parent_reader.bind(parent_root/"build.json",parent_root/"native/heptatorch")')==2
 a.output.mkdir(parents=True,exist_ok=False);raw=source.encode();(a.output/'binding.py').write_bytes(raw)
 report={'schema':'heptatorch.2962.binder-complete2960-inverse.v1','status':'PASS_COMPLETE_ORIGINAL_BINDER_INVERSE_SOURCE_ONLY','original':pin(original),'derived':pin(raw),'edits':edits,'complete_original_recovered':True,'only_changed_function':'bind','unchanged_functions':[x for x in before if before[x]==after[x]],'complete_original_artifact_reader_unchanged':True,'two_complete_parent_bind_calls_preserved':True,'native_pins_from_actual_cold':native,'actual_cold_observation':pin(a.cold_observation.read_bytes()),'native_or_Torch_executed':False}
 (a.output/'source-inverse.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='edits'},sort_keys=True))

if __name__=='__main__':main()
