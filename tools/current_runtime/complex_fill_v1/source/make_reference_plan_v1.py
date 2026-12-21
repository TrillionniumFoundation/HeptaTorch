#!/usr/bin/env python3
"""Freeze ordinary complex fill observations before implementation."""
import hashlib,json,math,struct
from pathlib import Path
W=Path(__file__).resolve().parent
def real64(v):return struct.pack('<d',v).hex()
def scalar(real,imag=None,kind='complex'):
 if kind=='bool':return {'kind':'bool','value':bool(real)}
 if kind=='int':return {'kind':'int','value':int(real)}
 if kind=='real':return {'kind':'real','real64_le':real64(real)}
 return {'kind':'complex','real64_le':real64(real),'imag64_le':real64(imag)}
def initial(dtype,shape):
 fmt='<ff' if dtype=='complex64' else '<dd'
 return b''.join(struct.pack(fmt,(i%7)-2.5,1.25-(i%5)) for i in range(math.prod(shape))).hex()
rows=[]
for dtype in ('complex64','complex128'):
 minsub=struct.unpack('<f',bytes.fromhex('01000000'))[0] if dtype=='complex64' else struct.unpack('<d',bytes.fromhex('0100000000000000'))[0]
 choices=[
 ('scalar',[],[],[],[scalar(2.25,-3.5)]),
 ('rank1-repeat',[5],[],[],[scalar(-0.0,kind='real'),scalar(4.5,kind='real')]),
 ('rank2-int',[2,3],[],[],[scalar(-3,kind='int')]),
 ('rank3-bool',[2,1,2],[],[],[scalar(True,kind='bool')]),
 ('rank4',[1,2,1,2],[],[],[scalar(0.125,-8.0)]),
 ('boundary256',[16,16],[],[],[scalar(1.25,-2.5)]),
 ('transpose',[2,3],[{'name':'view','parent':'root','op':'transpose','dims':[0,1]}],[],[scalar(2.0,-1.0),scalar(-0.0,-0.0)]),
 ('permute',[2,3,2],[{'name':'view','parent':'root','op':'permute','dims':[2,0,1]}],[],[scalar(-1.5,2.75)]),
 ('offset-gap',[12],[{'name':'view','parent':'root','op':'as_strided','shape':[2,3],'strides':[4,1],'offset':2}],[],[scalar(3.125,-4.25)]),
 ('overlap',[5],[{'name':'view','parent':'root','op':'as_strided','shape':[2,3],'strides':[1,1],'offset':0}],[],[scalar(-0.0,3.5)]),
 ('zero-stride',[1],[{'name':'view','parent':'root','op':'as_strided','shape':[2,3],'strides':[0,0],'offset':0}],[],[scalar(4.0,-0.0)]),
 ('empty-root',[2,0,3],[{'name':'view','parent':'root','op':'as_strided','shape':[0,2],'strides':[2,1],'offset':0}],[],[scalar(5.0,6.0),scalar(-0.0,-0.0)]),
 ('empty-end-offset',[5],[{'name':'view','parent':'root','op':'as_strided','shape':[0],'strides':[1],'offset':5}],[],[scalar(7.0,8.0)]),
 ('root-release',[12],[{'name':'view','parent':'root','op':'as_strided','shape':[2,3],'strides':[4,1],'offset':2},{'name':'watch','parent':'root','op':'as_strided','shape':[6],'strides':[1],'offset':2}],['root'],[scalar(-7.0,2.0),scalar(1.0,-3.0)]),
 ('middle-root-release',[2,3],[{'name':'middle','parent':'root','op':'transpose','dims':[0,1]},{'name':'view','parent':'middle','op':'permute','dims':[1,0]}],['middle','root'],[scalar(2.5,-1.5)]),
 ('nonfinite',[3],[],[],[scalar(float('inf'),float('nan')),scalar(float('-inf'),float('inf'))]),
 ('signed-zero',[3],[],[],[scalar(-0.0,-0.0),scalar(0.0,-0.0)]),
 ('subnormal',[3],[],[],[scalar(minsub,-minsub)]),
 ]
 for name,shape,views,releases,values in choices:
  rows.append({'id':f'p{len(rows):03d}','name':dtype+'-'+name,'dtype':dtype,'shape':shape,'input_le_hex':initial(dtype,shape),'views':views,'release_before_fill':releases,'target':'view' if views else 'root','fills':values,'expected_outcome':'capture-return-and-alias-state'})
 for kind,value in [('list',[1,2]),('tuple',[1,2]),('string','1+2j'),('none',None)]:
  rows.append({'id':f'n{len(rows):03d}','name':dtype+'-invalid-'+kind,'dtype':dtype,'shape':[2,2],'input_le_hex':initial(dtype,[2,2]),'views':[{'name':'view','parent':'root','op':'transpose','dims':[0,1]}],'release_before_fill':[],'target':'view','fills':[{'kind':kind,'value':value}],'expected_outcome':'capture-exception-and-unchanged-state'})
assert len(rows)==44 and sum(x['id'].startswith('p') for x in rows)==36
plan={'schema':'heptatorch.complex-fill.ordinary-reference-plan.v1','scope':{'dtype':['complex64','complex128'],'rank_max':4,'count_max':256,'requires_grad':False,'cases':44,'positive_cases':36,'python_value_rejection_cases':8,'no_complex_AD':True,'no_cross_dtype_view':True},'source_basis':{'runtime_sha256':'60f747ef99b4a689ec8cd7fc7ecb5a730e479a0979c3807d12758e312a605c60','native_sha256':'a3694c00ff6b36d35fd0878da80bc23ab436df922db04a381689753f68eabae2'},'observations':['whole logical little-endian bytes','shape/strides/dtype/offset/noAD/is_leaf','exact version before/after each attempted fill','return-is-target','all surviving alias values','shared-storage pair relations','survival after root or middle public reference removal','complete exception class and message without guessing parity'],'policy':{'raw_words':'exact including sign and NaN payload; record every mismatch','version':'successful fill increments once including empty; check only after actual reference returns','finite_reference_only':True,'full_reference_installation_qualified':False,'default_or_full_gate_qualification':False},'cases':rows}
p=W/'reference-plan-v1.json'
with p.open('x') as f:json.dump(plan,f,indent=2,sort_keys=True);f.write('\n')
b=p.read_bytes();print(json.dumps({'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'cases':len(rows)}))
