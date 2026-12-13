#!/usr/bin/env python3
"""Generate a reversible, inactive where conversion-layout increment; no HIA execution."""
from pathlib import Path
import ast, hashlib, json, re

P=Path(__file__).parent
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(s):
 b=s.encode()if isinstance(s,str)else s
 return dict(bytes=len(b),sha256=sha(b),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def js(x):return json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n'
parent=(P/'parent1493-data-alias-fixed.hepta').read_text()
assert pin(parent)==dict(bytes=4886611,sha256='0433ad83c6a84c62a2b9d25fb5835d06af13c1757ada8fa972ce883a1d072ec9',git_blob_sha1='28854607c07c251218a7f051f70d98fcdc2a0891')
bodies=dict(re.findall(r'^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n)',parent,re.M))
bodies={name:body for body,name in bodies.items()}
assert len(bodies)==1493
added={};derived={};modified={}
def emit(name,s):
 assert name not in bodies and name not in added and s.startswith('fn '+name+'(')and s.endswith('end\n')
 added[name]=s;return name
def replacements(old,edits):
 out=old
 for before,after in edits:
  count=out.count(before);assert count>0,(before,count)
  out=out.replace(before,after)
 inverse=out
 for before,after in reversed(edits):inverse=inverse.replace(after,before)
 assert inverse==old
 return out
def derive(original,name,edits=()):
 full=[('fn '+original+'(','fn '+name+'('),*edits]
 text=replacements(bodies[original],full)
 emit(name,text);derived[name]=dict(original=original,original_pin=pin(bodies[original]),derived_pin=pin(text),edits=[dict(before=a,after=b,count=bodies[original].count(a)if i==0 else None)for i,(a,b)in enumerate(full)])
 return name
class F:
 def __init__(self,name,params):
  self.name=name;self.counter=0;self.lines=[f'fn {name}('+','.join('start_'+n+':'+t for n,t in params)+') -> (u64) effects(read,write,trap) entry(start)'];self.a=self.block('start',params)
 def block(self,label,params):
  self.lines.append('block '+label+'('+','.join(label+'_'+n+':'+t for n,t in params)+')');return {n:label+'_'+n for n,t in params}
 def inst(self,op,args=(),typ='u64',attrs=None):
  v='v'+str(self.counter);self.counter+=1;s='  '+v+':'+typ+' = '+op+'('+','.join(args)+')'
  if attrs is not None:s+=' '+json.dumps(attrs,separators=(',',':'))
  self.lines.append(s);return v
 def const(self,n):return self.inst('const',attrs={'value':n})
 def call(self,name,*args):return self.inst('call',args,attrs={'function':name})
 def op(self,op,*args,typ='u64'):return self.inst(op,args,typ)
 def at(self,p,n):return self.op('int.add.wrap',p,self.const(n))
 def get(self,s,p,n=0):return self.call('getw',s,self.at(p,n))if n else self.call('getw',s,p)
 def put(self,s,p,n,value):return self.call('putw',s,self.at(p,n)if n else p,value)
 def jump(self,label,*args):self.lines.append('  jump '+label+'('+','.join(args)+')')
 def branch(self,c,yes,ya,no,na):self.lines.append('  branch '+c+' '+yes+'('+','.join(ya)+') '+no+'('+','.join(na)+')')
 def ret(self,v):self.lines.append('  ret('+v+')')
 def finish(self):self.lines.append('end');return '\n'.join(self.lines)+'\n'
def pure_record_accessor(name,offset=None):
 f=F(name,[('s','mutbuf'),('record','u64')]);a=f.a;f.ret(a['record']if offset is None else f.get(a['s'],a['record'],offset));emit(name,f.finish())
pure_record_accessor('rankn_where_geometry_pointer')
pure_record_accessor('rankn_where_geometry_shape',16)
pure_record_accessor('rankn_where_geometry_strides',24)
pure_record_accessor('rankn_where_geometry_dtype',32)
record_refs=[('"function":"dptr"','"function":"rankn_where_geometry_pointer"'),('"function":"rankn_shape_base"','"function":"rankn_where_geometry_shape"'),('"function":"rankn_stride_base"','"function":"rankn_where_geometry_strides"')]
for tail in ('equal','contiguous','channels_last','dense'):
 old='rankn_i64_default_'+tail
 used=[x for x in record_refs if x[0] in bodies[old]]
 derive(old,'rankn_where_geometry_'+tail,used)
derive('rankn_where_byte_stride','rankn_where_geometry_byte_stride',record_refs+[('"function":"tensor_dtype"','"function":"rankn_where_geometry_dtype"')])
derive('rankn_where_operand_compare','rankn_where_geometry_operand_compare',[('"function":"rankn_where_byte_stride"','"function":"rankn_where_geometry_byte_stride"')])
derive('rankn_where_compare','rankn_where_geometry_compare',[
 ('  v5:u64 = const() {"value":32}\n','  v5:u64 = const() {"value":224}\n'),
 ('  v11:u64 = const() {"value":24}\n','  v11:u64 = const() {"value":232}\n'),
 ('  v17:u64 = const() {"value":168}\n','  v17:u64 = const() {"value":240}\n'),
 ('"function":"rankn_where_operand_compare"','"function":"rankn_where_geometry_operand_compare"')])
derive('rankn_where_permutation','rankn_where_geometry_permutation',[('"function":"rankn_where_compare"','"function":"rankn_where_geometry_compare"')])
derive('rankn_where_layout','rankn_where_geometry_layout',[
 ('  v0:u64 = const() {"value":24}\n','  v0:u64 = const() {"value":232}\n'),
 ('  v3:u64 = const() {"value":32}\n','  v3:u64 = const() {"value":224}\n'),
 ('  v6:u64 = const() {"value":168}\n','  v6:u64 = const() {"value":240}\n'),
 *[(f'"function":"rankn_i64_default_{n}"',f'"function":"rankn_where_geometry_{n}"')for n in ('equal','contiguous','channels_last','dense')],
 ('"function":"rankn_stride_base"','"function":"rankn_where_geometry_strides"'),
 ('"function":"rankn_where_permutation"','"function":"rankn_where_geometry_permutation"')])

# ExpandUtils.cpp infer_dense_strides comparison: zero is ambiguous; compare element strides; equal strides use sizes.
f=F('rankn_where_conversion_compare',[('s','mutbuf'),('record','u64'),('first','u64'),('second','u64')]);a=f.a
strides=f.get(a['s'],a['record'],24);width=f.const(8)
fd=f.op('int.mul.wrap',a['first'],width);sd=f.op('int.mul.wrap',a['second'],width)
left=f.get(a['s'],f.op('int.add.wrap',strides,fd));right=f.get(a['s'],f.op('int.add.wrap',strides,sd));zero=f.const(0)
zl=f.op('compare.eq',left,zero,typ='bool');zr=f.op('compare.eq',right,zero,typ='bool');amb=f.op('bool.or',zl,zr,typ='bool')
f.branch(amb,'ambiguous',[],'order',[a['s'],a['record'],fd,sd,left,right])
a=f.block('order',[('s','mutbuf'),('record','u64'),('first_delta','u64'),('second_delta','u64'),('left','u64'),('right','u64')]);small=f.op('compare.lt',a['left'],a['right'],typ='bool');f.branch(small,'before',[],'greater',[a[n]for n in ('s','record','first_delta','second_delta','left','right')])
a=f.block('greater',[('s','mutbuf'),('record','u64'),('first_delta','u64'),('second_delta','u64'),('left','u64'),('right','u64')]);large=f.op('compare.gt',a['left'],a['right'],typ='bool');f.branch(large,'after',[],'tie',[a[n]for n in ('s','record','first_delta','second_delta')])
a=f.block('tie',[('s','mutbuf'),('record','u64'),('first_delta','u64'),('second_delta','u64')]);shape=f.get(a['s'],a['record'],16);l=f.get(a['s'],f.op('int.add.wrap',shape,a['first_delta']));r=f.get(a['s'],f.op('int.add.wrap',shape,a['second_delta']));greater=f.op('compare.gt',l,r,typ='bool');f.branch(greater,'after',[],'ambiguous',[])
for label,result in [('before',2),('after',1),('ambiguous',0)]:f.block(label,[]);f.ret(f.const(result))
emit(f.name,f.finish())
derive('rankn_where_permutation','rankn_where_conversion_permutation',[
 ('  v0:u64 = const() {"value":48}\n  v1:u64 = int.add.wrap(start_ctx,v0)\n  v2:u64 = call(start_s,v1) {"function":"getw"}\n','  v2:u64 = call(start_s,start_ctx) {"function":"getw"}\n'),
 ('"function":"rankn_where_compare"','"function":"rankn_where_conversion_compare"')])

# Write converted dense element strides, with exact checked products and no Tensor/Storage allocation.
f=F('rankn_where_conversion_strides',[('s','mutbuf'),('record','u64'),('out','u64'),('perm','u64')]);a=f.a
rank=f.get(a['s'],a['record']);shape=f.get(a['s'],a['record'],16);count=f.get(a['s'],a['record'],8)
f.jump('position',a['s'],a['out'],a['perm'],rank,shape,count,f.const(0),f.const(1))
a=f.block('position',[('s','mutbuf'),('out','u64'),('perm','u64'),('rank','u64'),('shape','u64'),('count','u64'),('position','u64'),('step','u64')]);more=f.op('compare.lt',a['position'],a['rank'],typ='bool');f.branch(more,'axis',[a[n]for n in ('s','out','perm','rank','shape','count','position','step')],'complete',[a['s'],a['step'],a['count']])
a=f.block('axis',[('s','mutbuf'),('out','u64'),('perm','u64'),('rank','u64'),('shape','u64'),('count','u64'),('position','u64'),('step','u64')]);delta=f.op('int.mul.wrap',a['position'],f.const(8));idx=f.get(a['s'],f.op('int.add.wrap',a['perm'],delta));ok=f.op('compare.lt',idx,a['rank'],typ='bool');f.branch(ok,'write',[a[n]for n in ('s','out','perm','rank','shape','count','position','step')]+[idx],'corrupt',[a['s']])
a=f.block('write',[('s','mutbuf'),('out','u64'),('perm','u64'),('rank','u64'),('shape','u64'),('count','u64'),('position','u64'),('step','u64'),('index','u64')]);delta=f.op('int.mul.wrap',a['index'],f.const(8));f.call('putw',a['s'],f.op('int.add.wrap',a['out'],delta),a['step']);extent=f.get(a['s'],f.op('int.add.wrap',a['shape'],delta));one=f.const(1);many=f.op('compare.gt',extent,one,typ='bool');factor=f.op('select',many,extent,one);bound=f.op('int.div.checked',f.const(9223372036854775807),factor);safe=f.op('compare.le',a['step'],bound,typ='bool');f.branch(safe,'multiply',[a[n]for n in ('s','out','perm','rank','shape','count','position','step')]+[factor],'shape_error',[a['s']])
a=f.block('multiply',[('s','mutbuf'),('out','u64'),('perm','u64'),('rank','u64'),('shape','u64'),('count','u64'),('position','u64'),('step','u64'),('factor','u64')]);step=f.op('int.mul.wrap',a['step'],a['factor']);position=f.op('int.add.wrap',a['position'],f.const(1));f.jump('position',a['s'],a['out'],a['perm'],a['rank'],a['shape'],a['count'],position,step)
a=f.block('complete',[('s','mutbuf'),('step','u64'),('count','u64')]);valid=f.op('compare.eq',a['step'],a['count'],typ='bool');f.branch(valid,'done',[],'corrupt',[a['s']])
f.block('done',[]);f.ret(f.const(1))
for label,status in [('shape_error',2),('corrupt',9)]:a=f.block(label,[('s','mutbuf')]);f.ret(f.call('terror',a['s'],f.const(status)))
emit(f.name,f.finish())

# A private eight-word layout record; original node stays in word5 and is never published as a Tensor.
f=F('rankn_where_conversion_record',[('s','mutbuf'),('node','u64'),('target','u64'),('record','u64'),('new_strides','u64'),('perm','u64')]);a=f.a
p=f.call('dptr',a['s'],a['node']);rank=f.get(a['s'],p);count=f.get(a['s'],p,8);shape=f.call('rankn_shape_base',a['s'],a['node']);strides=f.call('rankn_stride_base',a['s'],a['node']);actual=f.call('tensor_dtype',a['s'],a['node']);changes=f.op('compare.ne',actual,a['target'],typ='bool');one=f.const(1);zero=f.const(0);flag=f.op('select',changes,one,zero)
for off,value in [(0,rank),(8,count),(16,shape),(24,strides),(32,a['target']),(40,a['node']),(48,flag),(56,zero)]:f.put(a['s'],a['record'],off,value)
f.branch(changes,'density',[a[n]for n in ('s','node','record','new_strides','perm')],'done',[])
a=f.block('density',[('s','mutbuf'),('node','u64'),('record','u64'),('new_strides','u64'),('perm','u64')]);dense=f.call('rankn_i64_default_dense',a['s'],a['node']);keep=f.op('compare.eq',dense,f.const(1),typ='bool');f.branch(keep,'done',[],'sort',[a[n]for n in ('s','record','new_strides','perm')])
a=f.block('sort',[('s','mutbuf'),('record','u64'),('new_strides','u64'),('perm','u64')]);sort=f.call('rankn_where_conversion_permutation',a['s'],a['record'],a['perm']);ok=f.op('compare.eq',sort,f.const(1),typ='bool');f.branch(ok,'strides',[a[n]for n in ('s','record','new_strides','perm')],'zero',[])
a=f.block('strides',[('s','mutbuf'),('record','u64'),('new_strides','u64'),('perm','u64')]);written=f.call('rankn_where_conversion_strides',a['s'],a['record'],a['new_strides'],a['perm']);ok=f.op('compare.eq',written,f.const(1),typ='bool');f.branch(ok,'publish_private',[a[n]for n in ('s','record','new_strides')],'zero',[])
a=f.block('publish_private',[('s','mutbuf'),('record','u64'),('new_strides','u64')]);f.put(a['s'],a['record'],24,a['new_strides']);f.jump('done')
f.block('done',[]);f.ret(f.const(1));f.block('zero',[]);f.ret(f.const(0));emit(f.name,f.finish())

# Existing 256+32r bytes retain all original offsets. Append3*64 records,2*r strides and one*r permutation.
f=F('rankn_where_conversion_geometry',[('s','mutbuf'),('ctx','u64')]);a=f.a
rank=f.get(a['s'],a['ctx'],48);rbytes=f.op('int.mul.wrap',rank,f.const(8));oldbytes=f.op('int.mul.wrap',rank,f.const(32));base=f.op('int.add.wrap',f.at(a['ctx'],256),oldbytes)
cond_record=base;self_record=f.at(base,64);other_record=f.at(base,128);self_strides=f.at(base,192);other_strides=f.op('int.add.wrap',self_strides,rbytes);perm=f.op('int.add.wrap',other_strides,rbytes)
for off,value in [(224,cond_record),(232,self_record),(240,other_record)]:f.put(a['s'],a['ctx'],off,value)
condition=f.get(a['s'],a['ctx'],32);dtype=f.call('tensor_dtype',a['s'],condition);ok=f.call('rankn_where_conversion_record',a['s'],condition,dtype,cond_record,self_strides,perm);good=f.op('compare.eq',ok,f.const(1),typ='bool');f.branch(good,'self',[a['s'],a['ctx'],self_record,other_record,self_strides,other_strides,perm],'zero',[])
a=f.block('self',[('s','mutbuf'),('ctx','u64'),('self_record','u64'),('other_record','u64'),('self_strides','u64'),('other_strides','u64'),('perm','u64')]);node=f.get(a['s'],a['ctx'],24);target=f.get(a['s'],a['ctx'],8);ok=f.call('rankn_where_conversion_record',a['s'],node,target,a['self_record'],a['self_strides'],a['perm']);good=f.op('compare.eq',ok,f.const(1),typ='bool');f.branch(good,'other',[a['s'],a['ctx'],a['other_record'],a['other_strides'],a['perm']],'zero',[])
a=f.block('other',[('s','mutbuf'),('ctx','u64'),('record','u64'),('strides','u64'),('perm','u64')]);node=f.get(a['s'],a['ctx'],168);target=f.get(a['s'],a['ctx'],8);f.ret(f.call('rankn_where_conversion_record',a['s'],node,target,a['record'],a['strides'],a['perm']))
f.block('zero',[]);f.ret(f.const(0));emit(f.name,f.finish())
f=F('rankn_where_conversion_layout',[('s','mutbuf'),('ctx','u64')]);a=f.a;ok=f.call('rankn_where_conversion_geometry',a['s'],a['ctx']);good=f.op('compare.eq',ok,f.const(1),typ='bool');f.branch(good,'layout',[a['s'],a['ctx']],'zero',[])
a=f.block('layout',[('s','mutbuf'),('ctx','u64')]);f.ret(f.call('rankn_where_geometry_layout',a['s'],a['ctx']));f.block('zero',[]);f.ret(f.const(0));emit(f.name,f.finish())

tensor_edits=[('  v23:u64 = const() {"value":256}\n','  v23:u64 = const() {"value":448}\n'),('  v24:u64 = const() {"value":32}\n','  v24:u64 = const() {"value":56}\n'),('"function":"rankn_where_layout"','"function":"rankn_where_conversion_layout"')]
modified['rankn_where_tensor']=dict(before=bodies['rankn_where_tensor'],after=replacements(bodies['rankn_where_tensor'],tensor_edits),edits=tensor_edits)
before=bodies['rankn_where_promoted_dtype']
old='''  ch_zero:u64 = const() {"value":0}
  ch_nonempty:bool = compare.ne(ch_count,ch_zero)
  branch ch_nonempty dense(ch_s,ch_node,ch_p,ch_target) rejected()
block dense(de_s:mutbuf,de_node:u64,de_p:u64,de_target:u64)
  de_dense:u64 = call(de_s,de_node) {"function":"rankn_i64_default_dense"}
  de_one:u64 = const() {"value":1}
  de_valid:bool = compare.eq(de_dense,de_one)
  branch de_valid prepare(de_s,de_node,de_p,de_target) rejected()
'''
new='''  ch_dense:u64 = call(ch_s,ch_node) {"function":"rankn_i64_default_dense"}
  ch_one:u64 = const() {"value":1}
  ch_preserve:bool = compare.eq(ch_dense,ch_one)
  branch ch_preserve prepare(ch_s,ch_node,ch_p,ch_target) bounded_conversion(ch_s,ch_node,ch_p,ch_target,ch_count)
block bounded_conversion(bc_s:mutbuf,bc_node:u64,bc_p:u64,bc_target:u64,bc_count:u64)
  bc_limit:u64 = const() {"value":262144}
  bc_bounded:bool = compare.le(bc_count,bc_limit)
  branch bc_bounded prepare(bc_s,bc_node,bc_p,bc_target) rejected()
'''
modified['rankn_where_promoted_dtype']=dict(before=before,after=replacements(before,[(old,new)]),edits=[(old,new)])
candidate=parent
for name,row in modified.items():assert candidate.count(row['before'])==1;candidate=candidate.replace(row['before'],row['after'],1)
candidate+=''.join(added.values())
back=candidate[:-sum(len(x)for x in added.values())]
for row in reversed(list(modified.values())):assert back.count(row['after'])==1;back=back.replace(row['after'],row['before'],1)
assert back==parent and len(added)==19

# Execute only unchanged parser definitions extracted from original fixed builder; never its main or compiler.
builder=(P/'fixed-builder.py').read_bytes();assert len(builder)==18770 and sha(builder)=='6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead'
tree=ast.parse(builder);names={'require','signature','parse_source'};selected=[]
for node in tree.body:
 if isinstance(node,ast.FunctionDef)and node.name in names:selected.append(node)
 elif isinstance(node,ast.Assign)and any(isinstance(t,ast.Name)and t.id in {'LIMITS','NAME','HEADER','CALL'}for t in node.targets):selected.append(node)
env={'re':re};exec(compile(ast.Module(body=selected,type_ignores=[]),'unchanged-fixed-builder-parser','exec'),env)
parsed=env['parse_source'](candidate.encode());oldparsed=env['parse_source'](parent.encode());assert parsed['functions']==1512
assert all(parsed['definitions'][n]==raw for n,raw in oldparsed['definitions'].items()if n not in modified)
assert set(parsed['definitions'])==set(oldparsed['definitions'])|set(added)
O=P/'inactive-v1';O.mkdir(exist_ok=False)
for name,text in added.items():(O/'added').mkdir(exist_ok=True);(O/'added'/f'{name}.hepta').write_text(text)
for name,row in modified.items():
 for role in ('before','after'):(O/role).mkdir(exist_ok=True);(O/role/f'{name}.hepta').write_text(row[role])
(O/'aggregate.hepta').write_text(candidate)
for n,r in derived.items():
 cur=bodies[r['original']]
 for e in r['edits']:e['count']=cur.count(e['before']);assert e['count']>0;cur=cur.replace(e['before'],e['after'])
 assert cur==added[n]
inverse=dict(schema='heptatorch.where-conversion-layout1512-inactive-source-inverse.v1',parent=pin(parent),candidate=pin(candidate),functions=1512,parent_functions=1493,added_functions=list(added),modified_functions={n:dict(before=pin(r['before']),after=pin(r['after']),edits=[dict(before=a,after=b,count=r['before'].count(a))for a,b in r['edits']])for n,r in modified.items()},whole_parent_inverse=True,unchanged_parent_functions=1491,derived_new_helpers=derived,context=dict(original_header_bytes=256,original_rank_bytes=32,derived_header_bytes=448,derived_rank_bytes=56,maximum_rank64_bytes=4032,private_record_offsets=[224,232,240],private_record_fields=['rank','numel','shape_pointer','stride_pointer','effective_dtype','original_node','conversion_flag','reserved'],public_Tensors_added=0,public_Storage_added=0,public_Version_added=0),semantics=dict(existing_two_promotion_pairs_preserved=True,existing_same_dtype_paths_preserved=True,changed_non_dense_input_count_bound=262144,empty_changed_inputs_allowed_when_original_dense_predicate_accepts=True,non_dense_conversion_layout='fixed upstream infer_dense_strides; logical input reads retain original strides',integer_to_float='unchanged direct integer_i64_to_f32 through unchanged half_mul_cast',opaque_same_dtype_words_unchanged=True,old44_45_Torch_broadcast_errors_retained=True),execution=dict(local_fixed_parser_only=True,SOURCE_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False,new_reference_observed=False))
(O/'whole-source-inverse.json').write_text(js(inverse))
summary=dict(status='INACTIVE_GENERATED_LOCAL_FIXED_PARSER_PASSED',parent=pin(parent),candidate=pin(candidate),functions=parsed['functions'],blocks=parsed['blocks'],instructions=parsed['instructions'],added=len(added),modified=len(modified),unchanged=1491,new_reference_observed=False,SOURCE_executed=False,compiler_executed=False,native_executed=False)
(O/'local-generation-report.json').write_text(js(summary));print(json.dumps(summary,sort_keys=True))
