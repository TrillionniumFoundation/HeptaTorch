#!/usr/bin/env python3
"""Integer readback of all actual Half36 observations without numerical execution."""
import gzip,hashlib,itertools,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(shape):
 out=[];n=1
 for d in reversed(shape):out.insert(0,n);n*=max(d,1)
 return out
def addresses(shape,strides):return [sum(i*s for i,s in zip(c,strides))for c in itertools.product(*(range(n)for n in shape))]
def isnan(w):return w&0x7c00==0x7c00 and w&0x3ff!=0
def accumulate_zero(w):return (w&0x8000)|0x7e00 if isnan(w)else 0 if w&0x7fff==0 else w
def tensor(t,shape,strides,offset,physical,logical,version,label):
 need(t==dict(shape=shape,stride=strides,storage_offset=offset,storage_bytes=2*len(physical),physical_words=physical,words=logical,version=version),label+' complete observed fields')
raw=(HERE/'report.json').read_bytes();need(len(raw)==1600870 and sha(raw)=='a33f785669bc73d15f5617c762c01ef465250567840b253f0943eafcce96c23b','whole actual report')
packed=(HERE/'report.json.gz').read_bytes();need(len(packed)==35769 and sha(packed)=='14416a8630e32c7697211b61ea64883f65945176b3d4365486b3e70490c7fc71'and gzip.decompress(packed)==raw,'whole lossless report')
source=(HERE/'executed.py').read_bytes();need(len(source)==12843 and sha(source)=='7b40bf239f1a0ddea0a36a3a4e6b50f1ab13689319645f904580bcaabd0ad0ef','whole actual producer')
proof=json.loads((HERE/'source-inverse.json').read_bytes());inverse=source.decode()
for edit in reversed(proof['edits']):
 need(inverse.count(edit['after'])==edit['occurrences'],'every exact source edit');inverse=inverse.replace(edit['after'],edit['before'])
need(inverse.encode()==(HERE/'basis-bf16-failed-producer.py').read_bytes(),'whole original failed BF16 source remains invertible')
r=json.loads(raw);need(r['status']=='PASS_FIXED_TORCH_F16_PHYSICAL_DIVISION36_OBSERVATIONS_ONLY'and r['cases_count']==len(r['cases'])==36,'whole actual finite population')
need(r['selected_core_files_verified_against_wheel']and r['all_recorded_inputs_unchanged']and len(r['selected_complete_core_files'])==7,'original complete core checks')
need(not r['native_HIA_executed']and not r['entire_reference_environment_qualification_claimed'],'original execution scope')
patterns={'positive_signaling':[0x7c01],'negative_signaling':[0xfc01],'positive_quiet':[0x7e00],'positive_quiet_payload':[0x7e01],'negative_quiet':[0xffff],'mixed':[0x7e01,0xfe02,0x7c01,0xfc02,0x7c00,0xfc00,0,0x8000,1,0x8001,0x3ff,0x83ff,0x3c00,0xbc00,0x3555,0xb555]}
layouts=[('contiguous64',[64],[1]),('transpose2x32',[2,32],[1,2]),('rank6_powers_two_holes',[2]*6,[2,4,8,16,32,64])]
layouts.extend(('rank6_conservative_overlap_scale%d'%s,[2]*6,[s*x for x in (2,3,4,8,16,32)])for s in (1,2,3))
need([(x['layout']['label'],x['pattern'])for x in r['cases']]==[(n,p)for n,_,_ in layouts for p in patterns],'exact36-case product')
physical_count=0;canonicalized_nan_words=0;untouched_copy_nan_words=0
for row in r['cases']:
 label=row['layout']['label'];_,shape,strides=next(x for x in layouts if x[0]==label);positions=addresses(shape,strides);extent=max(positions)+1;pattern=patterns[row['pattern']];bits=[pattern[i%len(pattern)]for i in range(64)]
 need(row['layout']==dict(label=label,shape=shape,stride=strides,offset=1)and len(set(positions))==64 and row['physical_extent']==extent and row['all_relative_physical_addresses']==positions and row['seed_words']==bits,'entire original input geometry')
 maximum=0;maybe=False
 for size,stride in sorted(zip(shape,strides),key=lambda x:x[1]):
  if stride<=maximum:maybe=True;break
  maximum+=(size-1)*stride
 need(maybe==row['maybe_overlap'],'original sufficient non-overlap predicate')
 before=[0]*extent
 for at,word in zip(positions,bits):before[at]=accumulate_zero(word)if maybe else word
 final=[0xfe00 if maybe and i not in set(positions)else before[i]for i in range(extent)];logical=[final[i]for i in positions]
 if maybe:
  need(row['manual_storage_before_division']['physical_words']==before,'whole actual index_add storage')
  need(row['manual_count']['physical_words']==[0x3c00 if i in set(positions)else 0 for i in range(extent)],'whole actual physical count domain')
  need(row['counterfactual']['after']['words']==logical and row['counterfactual']['logical_result_equals_actual'],'Half compact division has no BF16 vector NaN partition');canonicalized_nan_words+=sum(isnan(w)for w in bits)
 else:
  need(row['manual_count']is None and row['counterfactual']is None,'original copy route has no division');untouched_copy_nan_words+=sum(isnan(w)for w in bits)
 tensor(row['actual_incoming'],shape,strides,0,final,logical,2 if maybe else 1,label+' incoming');tensor(row['manual_incoming'],shape,strides,0,final,logical,2 if maybe else 1,label+' manual incoming')
 dense=sorted(positions)==list(range(64));grad_strides=strides if dense else canonical(shape);physical=[None]*64
 for at,word in zip(addresses(shape,grad_strides),logical):physical[at]=word
 tensor(row['actual_leaf_grad'],shape,grad_strides,0,physical,logical,1 if dense else 0,label+' actual leaf gradient')
 need(row['manual_leaf_grad']['words']==logical and row['actual_leaf_grad_matches_manual'],'complete correct manual gradient layout');need(len(row['actual_retained_clone_gradients'])==2,'two retained clones')
 for clone in row['actual_retained_clone_gradients']:tensor(clone,shape,canonical(shape),0,bits,bits,0,label+' retained clone gradient')
 need(row['inputs_unchanged']and row['incoming_version_matches_manual']and row['actual_incoming_matches_manual'],'all original input and incoming observations');physical_count+=extent
print(json.dumps(dict(status='PASS_INTEGER_READBACK_ALL36_HALF_PHYSICAL_DIVISION_OBSERVATIONS',cases=36,logical_incoming_and_leaf_words_each=2304,physical_incoming_words=physical_count,retained_clone_words=4608,canonicalized_nan_words=canonicalized_nan_words,untouched_copy_nan_words=untouched_copy_nan_words,Torch_executed=False,native_executed=False,full_pytorch_rewrite_complete=False),sort_keys=True),flush=True)
