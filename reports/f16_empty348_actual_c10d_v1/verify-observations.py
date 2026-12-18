#!/usr/bin/env python3
"""Read every original Half observation and check words with integer-only rules."""
import gzip,hashlib,itertools,json,math
from pathlib import Path

HERE=Path(__file__).resolve().parent
PATTERNS={
 'positive_signaling':[0x7c01], 'negative_signaling':[0xfc01],
 'positive_quiet':[0x7e00], 'positive_quiet_payload':[0x7e01], 'negative_quiet':[0xffff],
 'mixed':[0x7e01,0xfe02,0x7c01,0xfc02,0x7c00,0xfc00,0,0x8000,1,0x8001,0x03ff,0x83ff,0x3c00,0xbc00,0x3555,0xb555]}

def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(shape):
 result=[];count=1
 for n in reversed(shape):result.insert(0,count);count*=max(n,1)
 return result
def half_plus_positive_zero(word):
 if (word&0x7c00)==0x7c00 and word&0x03ff:return word|0x0200
 if word==0x8000:return 0
 return word
def physical(words,shape,strides):
 result=[None]*len(words)
 for coordinates,word in zip(itertools.product(*(range(n)for n in shape)),words):
  address=sum(i*s for i,s in zip(coordinates,strides))
  assert 0<=address<len(result) and result[address] is None
  result[address]=word
 assert all(x is not None for x in result)
 return result

def main():
 compressed=(HERE/'report.json.gz').read_bytes();raw=gzip.decompress(compressed)
 assert len(compressed)==77635 and sha(compressed)=='42ca46a890c8c72d6144117db5115b31dae5d80e81eb0999ec4d3942b5dc7ee8'
 assert len(raw)==6561321 and sha(raw)=='c23663e17d15e0e2574e184c1ab132412f8d657f345956dc6bba7fe70cab5972'
 report=json.loads(raw)
 assert report['status']=='PASS_FIXED_TORCH_F16_EMPTY348_OBSERVATIONS_ONLY'
 assert report['cases_count']==len(report['cases'])==348 and report['casts']==[]
 assert report['native_HIA_executed'] is False and report['full_pytorch_rewrite_complete'] is False
 reference=report['reference']
 assert reference['version']=='2.15.0+cpu' and reference['git_version']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
 assert reference['python']==[3,12,3] and reference['threads']==reference['interop_threads']==1 and reference['cpu_capability']=='AVX2'
 assert reference['wheel']['bytes']==209530490 and reference['wheel']['sha256']=='0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3'
 assert report['selected_core_files_verified_against_wheel'] is True and report['all_recorded_inputs_unchanged'] is True
 assert len(report['selected_complete_core_files'])==7 and report['entire_reference_environment_qualification_claimed'] is False
 layouts=[dict(label='rank1',shape=[n],stride=[s],offset=1)for s in (1,2,3)for n in (31,32,33,63,64,65)]
 layouts.append(dict(label='rank6_injective_holes',shape=[2]*6,stride=[2,3,4,8,16,32],offset=1))
 layouts.extend(dict(label='non_overlapping_dense_transpose',shape=[2,n],stride=[1,2],offset=1)for n in (16,17,32,33))
 layouts.extend(dict(label='non_overlapping_dense_outer_transpose',shape=[3,2,n],stride=[n,3*n,1],offset=1)for n in (31,32,33,63,64,65))
 empties=[dict(shape=[0],stride=[1],seed_stride=[2]),dict(shape=[2,0,3],stride=[7,3,1],seed_stride=[12,3,1])]
 combinations=list(itertools.product(layouts,empties,PATTERNS.items()))
 assert len(combinations)==348
 totals=dict(first_words=0,second_words=0,incoming_words=0,physical_gradient_words=0,signaling_nan_words_quieted=0,negative_zero_words_added=0)
 for row,(layout,empty,(name,pattern))in zip(report['cases'],combinations):
  assert row['layout']==layout and row['empty_layout']==empty and row['pattern']==name
  shape=layout['shape'];n=math.prod(shape);assert row['size']==n
  first=[pattern[i%len(pattern)]for i in range(n)];second=[half_plus_positive_zero(w)for w in first]
  assert row['seed_words']==row['first_backward_words']==first
  assert row['second_backward_words']==row['dense_control_words']==row['materialized_control_words']==second
  dense=layout['label'].startswith('non_overlapping_dense') or layout['stride']==[1]
  strides=layout['stride'] if dense else canonical(shape)
  initial_version=1 if dense else 0
  geometry=dict(shape=shape,stride=strides,storage_offset=0,storage_bytes=2*n,contiguous=strides==canonical(shape))
  assert row['first_grad_geometry']==geometry and row['second_grad_strides']==strides
  assert row['second_grad_storage_offset']==0 and row['second_grad_storage_bytes']==2*n
  assert row['first_version']==initial_version and row['second_version']==initial_version+1
  assert row['first_grad_physical_words']==physical(first,shape,strides)
  assert row['second_grad_physical_words']==physical(second,shape,strides)
  assert len(row['incoming'])==2
  for index,incoming in enumerate(row['incoming']):
   expected=first if index==0 else [0]*n
   assert incoming['shape']==shape and incoming['stride']==canonical(shape)
   assert incoming['contiguous'] is True and incoming['storage_offset']==0 and incoming['storage_bytes']==2*n
   assert incoming['words']==incoming['physical_words']==expected
   assert incoming['version']==index
  totals['first_words']+=n;totals['second_words']+=n;totals['incoming_words']+=2*n;totals['physical_gradient_words']+=2*n
  totals['signaling_nan_words_quieted']+=sum((w&0x7c00)==0x7c00 and bool(w&0x03ff) and not bool(w&0x0200) for w in first)
  totals['negative_zero_words_added']+=first.count(0x8000)
 proof=json.loads((HERE/'source-inverse.json').read_bytes());source=(HERE/'executed.py').read_bytes()
 assert len(source)==10448 and sha(source)==proof['candidate']['sha256']=='f19b8cb4a42b331dda89b804ba8281ae9eb999e3e61536d772c1ee81b45bb0ee'
 restored=source.decode()
 for edit in reversed(proof['edits']):
  for where in reversed(edit['positions_in_result']):
   assert restored[where:where+len(edit['after'])]==edit['after']
   restored=restored[:where]+edit['before']+restored[where+len(edit['after']):]
 assert len(restored.encode())==9021 and sha(restored.encode())==proof['original']['sha256']=='e283e1ad1acb0f76d2fbc8402cc537a7769c4c09677ebd0982ec15bab03181e3'
 result=dict(schema='heptatorch.f16-empty348.complete-independent-integer-readback.v1',status='PASS_ALL348_ACTUAL_HALF_OBSERVATIONS_INTEGER_READBACK',cases=348,backward_calls=696,layouts=29,empty_layouts=2,patterns=6,report_sha256=sha(raw),gzip_sha256=sha(compressed),producer_sha256=sha(source),all_gradient_physical_words_checked=True,all_incoming_logical_and_physical_words_checked=True,all_recorded_geometry_and_version_fields_checked=True,whole_source_inverse=True,source_inverse_edits=len(proof['edits']),word_counts=totals,numerical_rule='F16 x+positive-zero: quiet NaN with sign/payload preserved, negative-zero becomes positive-zero, all other words unchanged',native_or_Torch_reexecuted=False,native_qualification_added=False,full_pytorch_rewrite_complete=False)
 print(json.dumps(result,indent=2,sort_keys=True))

if __name__=='__main__':main()
