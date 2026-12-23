import hashlib,itertools,json,math,os
from pathlib import Path
R=Path('/home/qq/heptatorch-c491-r41-recovery/HeptaTorch')
P=R/'tools/current_runtime/rankn_seed_axes_r41_v1'
raw=(R/'tools/current_runtime/rankn_f64_regression_r41_v1/reduction-fixtures.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='82382d3c27854b8bfa504916ffd21effd38d8e35b615a5db9ea65cc16e84fa5f'
f=json.loads(raw);old=next(x for x in f['cases']if x['kind']=='gap')['original_case']
seedraw=bytes.fromhex(old['seed']['data_hex']);words=[seedraw[i:i+8]for i in range(0,64,8)]
basewords=[bytes.fromhex(old['right']['data_hex'])[i:i+8]for i in range(0,32,8)]
geometries=[
 ('three_coalesced',[2,2,64],[2,2,1],[2,1,0],[256,128,2],512,True),
 ('scalar_outer_three',[2,31,3],[2,1,3],[3,0,1],[256,8,2],512,False),
 ('vector_outer_three',[2,10,12],[2,1,12],[12,0,1],[256,16,1],512,False),
 ('five_three_zero',[2,2,4,4,4],[2,2,1,1,1],[2,1,0,0,0],[256,128,32,8,2],512,True),
 ('no_zero_three',[2,2,3],[2,2,3],[6,3,1],[24,12,2],48,False),
 ('overlapping_three',[2,2,3],[2,1,3],[3,0,1],[0,6,2],12,False),
 ('singleton_gap_three',[2,1,31,3],[2,1,1,3],[3,99,0,1],[256,511,8,2],512,False)]
cases=[]
for rank in(5,64):
 for kind,shape,bshape,vstride,sstride,storage,unchanged in geometries:
  n=math.prod(shape);assert n<=256 and len(shape)<=rank
  if unchanged:incoming=seedraw
  else:
   cells=[bytes.fromhex('0000000000002440')]*storage
   for indices in itertools.product(*(range(x)for x in shape)):
    address=1+sum(i*s for i,s in zip(indices,sstride));assert 0<=address<storage
    if kind in('scalar_outer_three','vector_outer_three','singleton_gap_three'):p=(indices[-2]+3*indices[0]+5*indices[-1])%8
    else:p=((address-1)//2*3+1)%8
    cells[address]=words[p]
   incoming=b''.join(cells)
  base=b''.join(basewords[i%4]for i in range(math.prod(bshape)))
  cases.append({'id':'f64-rank'+str(rank)+'-axes-'+kind,'rank':rank,'kind':kind,'active_axes':sum(x>1 for x in shape),'target_zero_axes':[i for i,(n,s)in enumerate(zip(shape,vstride))if n>1 and s==0],'numel':n,
   'original_case':{'id':'rankn-seed-axes/'+kind,'dtype':'float64','operation':'direct_as_strided_backward',
    'right':{'shape':bshape,'data_hex':base.hex(),'view':{'kind':'as_strided','offset':0,'size':shape,'stride':vstride}},
    'seed':{'shape':[storage],'data_hex':incoming.hex(),'view':{'kind':'as_strided','offset':1,'size':shape,'stride':sstride}}},
   'input_provenance':{'source_case':'zero-axis-control/add/axis1/4x64/gap','original_storage_bytes_unchanged':unchanged,'literal_base_words':'original four F64 words repeated as needed','literal_seed_words':'original first eight F64 words mapped by prepare_cases.py into finite storage gaps','non_dyadic_original_bit_patterns':True}})
q={'schema':'heptatorch.rankn-seed-axes.cases.r41.v1','source':{'path':'tools/current_runtime/rankn_f64_regression_r41_v1/reduction-fixtures.json','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()},'cases':cases,'native_executions':0,'expected_values_generated':False}
P.mkdir(parents=True,exist_ok=True);out=(json.dumps(q,sort_keys=True,indent=2)+'\n').encode()
with(P/'cases.json').open('xb')as f:f.write(out);f.flush();os.fsync(f.fileno())
print(json.dumps({'cases':len(cases),'bytes':len(out),'sha256':hashlib.sha256(out).hexdigest()},sort_keys=True))
