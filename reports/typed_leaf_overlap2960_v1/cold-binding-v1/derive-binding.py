#!/usr/bin/env python3
"""Derive the exact2960 reader only after the actual cold observation exists."""
from pathlib import Path
import argparse,ast,hashlib,json

def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--original',type=Path,required=True);p.add_argument('--cold-observation',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 original=a.original.read_bytes();assert pin(original)==dict(bytes=10936,sha256='c26b32ee27d3c4856b2e9ed967610157fe7d70277a9e3b73797ef965b10f0e54')
 observation=json.loads(a.cold_observation.read_bytes());assert observation['status']=='PASS_COMPLETE_TYPED_OVERLAP2960_COLD_ONLY'
 assert {k:observation['source'][k] for k in ('bytes','sha256')}==dict(bytes=9798409,sha256='2215f496575c2779cba9fd7831c769d68aa5daf392435ddf2d85fb217b6036f6')
 assert type(observation['units']) is int and type(observation['native_processes']) is int and observation['native_processes']==observation['units']+1
 native=observation['native'];assert type(native['bytes']) is int and native['bytes']>0 and len(native['sha256'])==64 and all(c in '0123456789abcdef' for c in native['sha256'])
 source=original.decode();edits=[]
 def replace(before,after,count=1):
  nonlocal source
  assert source.count(before)==count,(before,source.count(before),count)
  if before!=after:
   source=source.replace(before,after);edits.append(dict(before=before,after=after,count=count))
 replace('2954','2960',source.count('2954'))
 replace('2939','2954',source.count('2939'))
 replace('SOURCE="9ef8ba587d086047a2a94da125583b330bae302787539e87078e04d953fc257e"','SOURCE="2215f496575c2779cba9fd7831c769d68aa5daf392435ddf2d85fb217b6036f6"')
 replace('SOURCE_BYTES=9773569','SOURCE_BYTES=9798409')
 replace('NATIVE_BYTES=11182080','NATIVE_BYTES='+str(native['bytes']))
 replace('UNITS=56','UNITS='+str(observation['units']))
 replace('NATIVE_PROCESSES=57','NATIVE_PROCESSES='+str(observation['native_processes']))
 replace('NATIVE="4120fc46c8aa96fc169df094816772f863b03703f1cdf5cbf78c2431c7599531"','NATIVE="'+native['sha256']+'"')
 replace('PARENT="74764611917fe95fc1edb7b30a5724e7689686449aca4e52507b36e97b421f44"','PARENT="9ef8ba587d086047a2a94da125583b330bae302787539e87078e04d953fc257e"')
 replace('COMPOSER="2d753f8f849b93a8d1fd81809f0547492af15778b16f756a7230d6364e24ecaa"','COMPOSER="81d50900719972f08ec15f7b4a628ffc63a09bd90756a7a1292058609dd3adea"')
 replace('BUILDER="b4bc14d2c1c49cae489c8b5cb1257d385cbbb150a97fe9c064575939ffcbe8e6"','BUILDER="33c6dc19e9270139c34c15010c2b9718bd73b53dd8d2cbb0c034140b9c317369"')
 replace('KERNELS="a9b6baa005dbd9432a81b8efa51cb0c299b6cef6abcd789edfe19d79d6c69ad5"','KERNELS="1299449b6a545c0aee5be46bcf006001e7905387f9c81e0cb4e7fa50e57c0d7a"')
 replace('top["parent"]["bytes"]==9720581','top["parent"]["bytes"]==9773569')
 replace('f2ca4dfdae58c87e384a79589c6cf888231915ed275687b965938fa90e670b65','b4bc14d2c1c49cae489c8b5cb1257d385cbbb150a97fe9c064575939ffcbe8e6')
 replace('5c6726acf0d4be472c86ac06f08357dad34b26dfd6a6984908cf4a9b0e688b90','c26b32ee27d3c4856b2e9ed967610157fe7d70277a9e3b73797ef965b10f0e54')
 replace('PASS_COMPLETE_TYPED_VIEW_PUBLIC2954_BUILD_BINDING','PASS_COMPLETE_TYPED_LEAF_OVERLAP2954_BUILD_BINDING')
 replace('for n in (2934,2929,2925,2912,2904,2895)','for n in (2939,2937,2934,2929,2925,2912,2904,2895)')
 replace('"leafov1_old_"+n','"leafbounds2960_old_"+n')
 replace('independent_complete_2954_ancestor_byte_inverse=True,','independent_complete_2954_ancestor_byte_inverse=True,\n        independent_complete_2939_ancestor_byte_inverse=True,')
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
 report={'schema':'heptatorch.2960.binder-complete2954-inverse.v1','status':'PASS_COMPLETE_ORIGINAL_BINDER_INVERSE_SOURCE_ONLY','original':pin(original),'derived':pin(raw),'edits':edits,'complete_original_recovered':True,'only_changed_function':'bind','unchanged_functions':[x for x in before if before[x]==after[x]],'complete_original_artifact_reader_unchanged':True,'two_complete_parent_bind_calls_preserved':True,'native_pins_from_actual_cold':native,'actual_cold_observation':pin(a.cold_observation.read_bytes()),'native_or_Torch_executed':False}
 (a.output/'source-inverse.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='edits'},sort_keys=True))

if __name__=='__main__':main()
