#!/usr/bin/env python3
"""Pure integer readback of every actual word; preserve the diagnostic's failure."""
import gzip,hashlib,itertools,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
 if not ok:raise AssertionError(message)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def canonical(shape):
 result=[];size=1
 for n in reversed(shape):result.insert(0,size);size*=max(1,n)
 return result
def addresses(shape,strides):
 return [sum(i*s for i,s in zip(c,strides))for c in itertools.product(*(range(n)for n in shape))]
def isnan(w):return w&0x7f80==0x7f80 and w&0x7f!=0
def add_zero(w):return 0x7fc0 if isnan(w)else 0 if w&0x7fff==0 else w
def div_one(w,i,extent):return (0xffff if i<32*(extent//32)else 0x7fc0)if isnan(w)else w
def tensor(value,shape,strides,physical,logical,version,label):
 need(value['shape']==list(shape)and value['stride']==list(strides)and value['storage_offset']==0,label+' geometry')
 need(value['storage_bytes']==2*len(physical)and value['physical_words']==physical
  and value['words']==logical and value['version']==version,label+' whole bits, extent and Version')
packed=(HERE/'report.json.gz').read_bytes()
raw=gzip.decompress(packed)
need(len(raw)==1596354 and sha(raw)=='46cb9b808a60b6cfef71f7ef34bbb860744b2ce3f7d2c72a4f469e0895bfaa75','whole original report')
if (HERE/'report.json').exists():need((HERE/'report.json').read_bytes()==raw,'optional raw copy is byte-identical')
need(len(packed)==35497 and sha(packed)=='fc402e6efb928f151fba8128fa7f06093cff04f416e31eb8def0aa727d492612'
 and gzip.decompress(packed)==raw,'whole gzip CRC/EOF and exact original bytes')
source=(HERE/'executed.py').read_bytes()
need(len(source)==12770 and sha(source)=='c42112dc77764bb97b3bca5495a1a958a88c0245962b738cf11fc5c41b1885f8','actual complete source')
for name,digest in [('fixed-grad_layout_contract.h','00bdb91c36867b3b245623c268baf8963ccfc464'),
 ('fixed-accumulate_grad.h','6343aec7c27b0e133eb94a6aed4ba36e4106734b'),
 ('fixed-FunctionsManual.cpp','94f18a437f6e0edf57d44872d46c011b2b1b6853')]:
 need(git((HERE/name).read_bytes())==digest,'whole fixed official source '+name)
r=json.loads(raw)
need(r['status']=='FAIL'and len(r['cases'])==36 and not r['native_HIA_executed']
 and not r['original_special4_executed']and not r['numerical_qualification_granted']
 and not r['full_pytorch_rewrite_complete'],'retain original failure and qualification boundary')
need(r['equalities']==dict(all_logical_and_physical_incoming_equal=True,
 all_logical_and_physical_leaf_grad_equal=False,all_actual_seed_and_leaf_storage_unchanged=True,
 all_incoming_versions_equal=True),'exact original equalities')
need('complete actual fixed-source manual equality including Versions'in r['error'],'original terminal error')
reference=r['reference']
need(reference['version']=='2.15.0+cpu'and reference['git_version']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
 and reference['cpu_capability']=='AVX2'and reference['threads']==reference['interop_threads']==1,'fixed reference')
patterns={'positive_signaling':[0x7f81],'negative_signaling':[0xff81],'positive_quiet':[0x7fc0],
 'positive_quiet_payload':[0x7fc1],'negative_quiet':[0xffff],
 'mixed':[0x7fc1,0xffc2,0x7f81,0xff82,0x7f80,0xff80,0,0x8000,1,0x8001,0x7f,0x807f,0x3f80,0xbf80,0x3eab,0xbeab]}
layouts=[('contiguous64',[64],[1]),('transpose2x32',[2,32],[1,2]),
 ('rank6_powers_two_holes',[2]*6,[2,4,8,16,32,64])]
layouts.extend(('rank6_conservative_overlap_scale%d'%s,[2]*6,[s*x for x in (2,3,4,8,16,32)])for s in (1,2,3))
need([(x['layout']['label'],x['pattern'])for x in r['cases']]==[(n,p)for n,_,_ in layouts for p in patterns],'all36 exact cases')
summaries=[];wrong_layouts=0;wrong_compactions=0;physical_count=0
for row in r['cases']:
 label=row['layout']['label'];pattern=patterns[row['pattern']]
 _,shape,strides=next(x for x in layouts if x[0]==label)
 need(row['layout']==dict(label=label,shape=shape,stride=strides,offset=1),'fixed leaf geometry')
 positions=addresses(shape,strides);extent=max(positions)+1
 need(len(positions)==len(set(positions))==64 and row['all_relative_physical_addresses']==positions
  and row['physical_extent']==extent and row['size']==64,'whole injective physical domain')
 maybe=False;maximum=0
 for size,stride in sorted(zip(shape,strides),key=lambda x:x[1]):
  if size==1:continue
  if stride<=maximum:maybe=True;break
  maximum+=(size-1)*stride
 need(row['maybe_overlap']==maybe,'conservative sufficient non-overlap predicate')
 bits=[pattern[i%len(pattern)]for i in range(64)]
 need(row['seed_words']==bits,'all original seed words')
 before=[0]*extent
 for at,word in zip(positions,bits):before[at]=add_zero(word)if maybe else word
 count=[0x3f80 if i in set(positions)else 0 for i in range(extent)]
 if maybe:
  need(row['manual_storage_before_division']['physical_words']==before
   and row['manual_count']['physical_words']==count,'whole pre-division storage and BF16 counts')
  final=[div_one(before[i]if count[i]else 0x7fc0,i,extent)for i in range(extent)]
 else:
  need(row['manual_storage_before_division']is None and row['manual_count']is None,'copy without division')
  final=before
 logical=[final[i]for i in positions]
 tensor(row['actual_incoming'],shape,strides,final,logical,2 if maybe else 1,label+' incoming')
 tensor(row['manual_incoming'],shape,strides,final,logical,2 if maybe else 1,label+' manual incoming')
 dense=sorted(positions)==list(range(64));grad_strides=strides if dense else canonical(shape)
 grad_physical=[None]*64
 for at,word in zip(addresses(shape,grad_strides),logical):grad_physical[at]=word
 tensor(row['actual_leaf_grad'],shape,grad_strides,grad_physical,logical,1 if dense else 0,label+' actual leaf gradient')
 need(row['manual_leaf_grad']['words']==logical,'manual leaf clone retains every logical word')
 wrong_layouts+=not row['actual_leaf_grad_matches_manual']
 need(row['actual_leaf_grad_matches_manual']==dense,'original failure precisely four non-dense layouts')
 need(len(row['actual_retained_clone_gradients'])==2,'both retained clones')
 for clone in row['actual_retained_clone_gradients']:need(clone['words']==bits,'every retained clone gradient word')
 need(row['inputs_unchanged'],'actual original input unchanged predicate')
 if maybe:
  compact=[0xffff if isnan(add_zero(w))else add_zero(w)for w in bits]
  need(row['counterfactual']['after']['words']==compact,'actual compact64 division control')
  difference=compact!=logical;wrong_compactions+=difference
  need(row['counterfactual']['logical_result_equals_actual']==(not difference),'counterfactual equality')
 physical_count+=extent
 if row['pattern']=='positive_quiet_payload':
  summaries.append(dict(layout=label,extent=extent,maybe_overlap=maybe,actual_gradient_strides=grad_strides,
   actual_gradient_version=row['actual_leaf_grad']['version'],count_ffff=logical.count(0xffff),
   count_7fc0=logical.count(0x7fc0),count_7fc1=logical.count(0x7fc1),
   scalar_visible_positions=[i for i in positions if maybe and i>=32*(extent//32)]))
need(wrong_layouts==24 and wrong_compactions==15,'all manual-layout errors and compact-domain counterexamples')
print(json.dumps(dict(status='PASS_INDEPENDENT_INTEGER_READBACK_OF_ALL36_ACTUAL_OBSERVATIONS',
 original_diagnostic_status='FAIL',original_diagnostic_modified=False,numerical_reference_replayed=False,
 native_HIA_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False,cases=36,
 logical_incoming_and_leaf_words_each=2304,physical_incoming_words=physical_count,
 original_wrong_manual_gradient_layout_cases=wrong_layouts,wrong_compact_division_cases=wrong_compactions,
 observed_layout_summaries=summaries,
 explanation='The original manual clone used preserve_format. Fixed AccumulateGrad requires contiguous gradient storage for four non-dense leaf layouts. All incoming storage words, leaf logical words, actual leaf layouts and Versions match the independent fixed-source contract.'),sort_keys=True,indent=2))
