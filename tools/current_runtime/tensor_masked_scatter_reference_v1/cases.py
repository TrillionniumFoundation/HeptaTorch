"""Fixed CPU masked_scatter input matrix only; no Torch or candidate-derived expected outputs."""
import hashlib,itertools,json,math
RANKS=tuple(range(65))
OPERATIONS=('masked_scatter',)
PUBLIC_DTYPES=(0,1,2,4,5,6)
DTYPES={0:('float32',4),1:('bool',1),2:('int64',8),4:('float64',8),5:('float16',2),6:('bfloat16',2)}
DATA_WORDS={
 0:(0,0x80000000,0x3f800000,0xbf800000,1,0x007fffff,0x00800000,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc12345,0xffcabcde,0x7f812345,0xff812345,0x40400000),
 1:(0,1,0,1,1,0,1,0),
 2:(0,1,(1<<64)-1,1<<63,(1<<63)-1,7,(1<<64)-9,1<<32,0x0123456789abcdef),
 4:(0,1<<63,0x3ff0000000000000,0xbff0000000000000,1,0x000fffffffffffff,0x0010000000000000,0x7fefffffffffffff,0xffefffffffffffff,0x7ff0000000000000,0xfff0000000000000,0x7ff8123456789abc,0xfff8abcdef012345,0x7ff0123456789abc,0xfff0123456789abc,0x4008000000000000),
 5:(0,0x8000,0x3c00,0xbc00,1,0x03ff,0x0400,0x7bff,0xfbff,0x7c00,0xfc00,0x7e15,0xfe2a,0x7c15,0xfc15,0x4200),
 6:(0,0x8000,0x3f80,0xbf80,1,0x007f,0x0080,0x7f7f,0xff7f,0x7f80,0xff80,0x7fc5,0xffc6,0x7f85,0xff85,0x4040)}
MASK_WORDS={'false':(0,),'true':(1,),'alternating':(0,1,1,0,1,0,0,1),'noncanonical':(0,2,128,255,1,0,2,255)}
LAYOUTS=('C','reverse_axes','gap','offset','overlap','zero_stride')
KEY_RANKS=(0,1,2,3,4,5,8,16,31,32,33,63,64)
def c_strides(shape):
 stride=[0]*len(shape);running=1
 for axis in range(len(shape)-1,-1,-1):stride[axis]=running;running*=max(1,shape[axis])
 return stride
def geometry(shape,dtype,layout='C',pattern='data',shared_raw=None):
 shape=list(shape);rank=len(shape);strides=c_strides(shape);offset=0
 if layout=='reverse_axes':shape.reverse();strides.reverse()
 elif layout=='gap':strides=[2*x for x in strides];offset=1
 elif layout=='offset':offset=3
 elif layout=='overlap':strides=[1]*rank
 elif layout=='zero_stride':strides=[0]*rank;offset=1
 elif layout!='C':raise ValueError('unknown layout')
 numel=math.prod(shape);last=offset+sum((n-1)*s for n,s in zip(shape,strides)) if numel else offset
 slots=max(1,last+1)+3;name,width=DTYPES[dtype]
 words=DATA_WORDS[dtype] if pattern=='data' else MASK_WORDS[pattern]
 raw=b''.join(words[i%len(words)].to_bytes(width,'little') for i in range(slots))
 if shared_raw is not None:raw=bytes.fromhex(shared_raw);slots=len(raw)//width
 return dict(rank=rank,dtype=dtype,dtype_name=name,element_width=width,shape=shape,strides=strides,offset=offset,numel=numel,
  storage_elements=slots,physical_hex=raw.hex(),layout=layout,pattern=pattern,requires_grad=False)
def base_shape(rank):
 if rank==0:return ()
 out=[1]*rank
 for axis,size in ((0,2),(rank//2,3),(rank-1,2)):out[axis]=size
 return tuple(out)
def shape_pairs(rank):
 base=base_shape(rank)
 if rank==0:return [('scalar_pair',(),()),('scalar_to_vector',(),(3,)),('vector_to_scalar',(3,),())]
 ones=(1,)*rank;left=list(base);right=list(base)
 for axis in range(rank):
  if axis%2:left[axis]=1
  else:right[axis]=1
 values=[('same',base,base),('input_scalar',(),base),('mask_scalar',base,()),('input_lower_rank',base[1:],base),
  ('mask_lower_rank',base,base[1:]),('input_singleton',ones,base),('mask_singleton',base,ones),('complementary',tuple(left),tuple(right))]
 for axis in sorted({0,rank//2,rank-1}):
  empty=list(base);empty[axis]=0;singleton=list(base);singleton[axis]=1
  values.extend([('empty_same_'+str(axis),tuple(empty),tuple(empty)),('empty_one_'+str(axis),tuple(empty),tuple(singleton)),
   ('empty_nonunit_'+str(axis),tuple(empty),base)])
 mismatch=list(base);mismatch[-1]=3 if base[-1]==2 else 2
 values.append(('incompatible_nonempty',base,tuple(mismatch)))
 return values
def original_masked_select_rows():
 out=[]
 def add(category,input_geometry,mask_geometry,relation='independent'):
  out.append(dict(index=len(out),operation='masked_select',category=category,input=input_geometry,mask=mask_geometry,relation=relation))
 # Every shape pair over ranks 0..2 and extents 0/1/2/3, in deterministic order.
 small=[tuple(x) for rank in range(3) for x in itertools.product(range(4),repeat=rank)]
 for left in small:
  for right in small:
   for dtype in PUBLIC_DTYPES:
    for pattern in ('false','true','alternating'):add('complete_small_shapes',geometry(left,dtype),geometry(right,1,pattern=pattern))
 # Every rank has real two-input broadcasting and all six public input dtypes.
 for rank in RANKS:
  pairs=shape_pairs(rank)
  chosen=[p for p in pairs if p[0]in('same','input_scalar','mask_scalar','complementary','incompatible_nonempty') or p[0]=='empty_one_'+str(rank//2)]
  for label,left,right in chosen:
   for dtype in PUBLIC_DTYPES:
    for pattern in ('false','true','alternating'):
     add('all_ranks_'+label,geometry(left,dtype,'C'),geometry(right,1,'C',pattern))
 # Layout and rank-transition axes are deliberately independent from shape-order cases.
 for rank in KEY_RANKS:
  pairs=shape_pairs(rank)
  selected=[p for p in pairs if p[0]in('same','complementary','input_lower_rank','mask_lower_rank') or p[0]=='empty_same_'+str(rank//2)]
  for label,left,right in selected:
   for layout in LAYOUTS[1:]:
    for dtype in PUBLIC_DTYPES:
     for pattern in ('true','alternating'):
      add('layout_'+label,geometry(left,dtype,layout),geometry(right,1,layout,pattern))
      if layout in ('gap','zero_stride'):add('mixed_layout_'+label,geometry(left,dtype,layout),geometry(right,1,'C',pattern))
 # Read every special physical word under several actual mask patterns/layouts.
 for dtype in PUBLIC_DTYPES:
  for layout in LAYOUTS:
   for pattern in ('true','alternating','noncanonical'):
    add('raw_words_and_mask_bytes',geometry((4,4),dtype,layout),geometry((4,4),1,layout,pattern))
 # Canonical and noncanonical Bool data are observed as physical bytes, never guessed.
 for layout in LAYOUTS:
  for pattern in ('true','alternating','noncanonical'):
   add('noncanonical_bool_data',geometry((4,4),1,layout,'noncanonical'),geometry((4,4),1,layout,pattern))
 # Two inputs may be one object or separate detached aliases with shared Version.
 for rank in KEY_RANKS:
  for layout in LAYOUTS:
   for pattern in ('false','true','alternating'):
    x=geometry(base_shape(rank),1,layout,pattern)
    add('same_tensor_mask',x,dict(x),'same_tensor')
    add('detached_shared_mask',x,dict(x),'detached_alias')
    if rank and math.prod(x['shape']) and layout=='C':
     mask=geometry((1,)*rank,1,'C',pattern,x['physical_hex'])
     add('shared_storage_different_geometry',x,mask,'detached_alias')
 # Mask dtype validation must occur through the actual operator, even for empty tensors.
 for shape in ((),(0,),(2,3),(1,1,2,1,3)):
  for dtype in PUBLIC_DTYPES:
   for mask_dtype in (0,2,4,5,6):add('non_bool_mask',geometry(shape,dtype),geometry(shape,mask_dtype,pattern='true'))
 return out
def digest(rows):return hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def original_masked_select_census(rows):
 counter=lambda key: {str(value):sum(key(row)==value for row in rows) for value in sorted({key(row) for row in rows},key=str)}
 return dict(cases=len(rows),ranks=list(RANKS),operations={'masked_select':len(rows)},
  input_dtypes=counter(lambda r:r['input']['dtype']),mask_dtypes=counter(lambda r:r['mask']['dtype']),
  input_ranks=counter(lambda r:r['input']['rank']),mask_ranks=counter(lambda r:r['mask']['rank']),
  category_counts=counter(lambda r:r['category']),relations=counter(lambda r:r['relation']),
  input_layouts=counter(lambda r:r['input']['layout']),mask_layouts=counter(lambda r:r['mask']['layout']),
  mask_patterns=counter(lambda r:r['mask']['pattern']),
  empty_input_cases=sum(r['input']['numel']==0 for r in rows),empty_mask_cases=sum(r['mask']['numel']==0 for r in rows),
  scalar_input_cases=sum(r['input']['rank']==0 for r in rows),scalar_mask_cases=sum(r['mask']['rank']==0 for r in rows),
  max_input_numel=max(r['input']['numel'] for r in rows),max_mask_numel=max(r['mask']['numel'] for r in rows),
  max_physical_bytes=max(len(bytes.fromhex(g['physical_hex'])) for r in rows for g in (r['input'],r['mask'])),
  complete_small_shape_pair_domain={'ranks':[0,1,2],'extents':[0,1,2,3],'shape_pairs':441,'dtype_count':6,'mask_patterns':3},
  higher_rank_geometry_representative_only=True,no_candidate_or_expected_outputs_used=True)

# Fixed masked_scatter inputs only. These functions choose source fixtures,
# never an expected masked_scatter output.
TAIL_LENGTHS=(0,1,2,7,15,16,17,31,32,33,63,64,65,127,128,129)
RAW_LAYOUTS=('C','outer_gap','outer_gap_offset','reverse_axes','gap','expand','overlap')
def broadcast_shape(left,right):
 rank=max(len(left),len(right));out=[]
 a=(1,)*(rank-len(left))+tuple(left);b=(1,)*(rank-len(right))+tuple(right)
 for x,y in zip(a,b):
  if x==y:out.append(x)
  elif x==1:out.append(y)
  elif y==1:out.append(x)
  else:return None
 return tuple(out)
def phase_words(g,phase=3):
 out=dict(g);width=out['element_width'];dtype=out['dtype']
 words=DATA_WORDS[dtype] if out['pattern']=='data' else MASK_WORDS[out['pattern']]
 out['physical_hex']=b''.join(words[(i+phase)%len(words)].to_bytes(width,'little') for i in range(out['storage_elements'])).hex()
 out['word_phase']=phase
 return out
def source_shape(rank,count):
 if rank==0:return () if count==1 else (count,)
 shape=[1]*rank;shape[-1]=count
 if rank>=2 and count>1:
  factor=next((x for x in (2,3,5,7) if count%x==0),1)
  shape[rank//2 if rank//2!=rank-1 else 0]=factor
  shape[-1]=count//factor
 return tuple(shape)
def logical_mask_ones(g,shape):
 # Fixture sizing only; not an expected output tensor.
 raw=bytes.fromhex(g['physical_hex']);pad=len(shape)-g['rank'];answer=0
 for index in itertools.product(*(range(n) for n in shape)):
  off=g['offset']
  for axis,(n,stride) in enumerate(zip(g['shape'],g['strides'])):
   off+=(0 if n==1 else index[pad+axis])*stride
  answer+=raw[off]!=0
 return answer
def raw_layout(length,dtype,layout,pattern='data',phase=0):
 shape=(2,length)
 if layout in ('C','reverse_axes','gap','overlap'):
  g=geometry(shape,dtype,layout,pattern)
 elif layout=='expand':
  g=geometry(shape,dtype,'zero_stride',pattern);g['layout']='expand'
 elif layout in ('outer_gap','outer_gap_offset'):
  strides=(max(1,length)+5,1);offset=3 if layout=='outer_gap_offset' else 0
  slots=(offset+strides[0]+max(0,length-1)+1 if length else offset+1)+3
  name,width=DTYPES[dtype];words=DATA_WORDS[dtype] if pattern=='data' else MASK_WORDS[pattern]
  g=dict(rank=2,dtype=dtype,dtype_name=name,element_width=width,shape=list(shape),strides=list(strides),
   offset=offset,numel=2*length,storage_elements=slots,
   physical_hex=b''.join(words[i%len(words)].to_bytes(width,'little') for i in range(slots)).hex(),
   layout=layout,pattern=pattern,requires_grad=False)
 else:raise ValueError('raw layout')
 return phase_words(g,phase) if phase else g
def binding(kind='new',of=None):
 out={'kind':kind}
 if of is not None:out['of']=of
 return out

def rows():
 out=[]
 def add(category,self_g,mask_g,source_g,bindings=None,construction=None,**details):
  bind={'self':binding(),'mask':binding(),'source':binding()}
  if bindings:bind.update(bindings)
  constructors={name:'as_strided' for name in ('self','mask','source')}
  if construction:constructors.update(construction)
  out.append(dict(index=len(out),operation='masked_scatter',category=category,self=self_g,mask=mask_g,source=source_g,
   bindings=bind,construction=constructors,details=details))
 # Every original160 pair remains in the full baseline, with an independent source.
 for old in original_masked_select_rows():
  shape=broadcast_shape(old['input']['shape'],old['mask']['shape'])
  capacity=math.prod(shape) if shape is not None else max(old['input']['numel'],old['mask']['numel'])
  src=phase_words(geometry((capacity+3,),old['input']['dtype'],'offset'),3)
  bind={}
  if old['relation']=='same_tensor':bind['mask']=binding('same','self')
  elif old['relation']=='detached_alias':bind['mask']=binding('detached','self')
  elif old['relation']!='independent':raise AssertionError('old relation')
  add('complete_parent_pair_domain',old['input'],old['mask'],src,bind,
   parent160_index=old['index'],parent160_category=old['category'],source_policy='broadcast_capacity_plus3')
 # Source C-logical layouts and zero/short/exact/surplus boundaries.
 for rank in KEY_RANKS:
  shape=base_shape(rank)
  for dtype in PUBLIC_DTYPES:
   for pattern in ('false','true','alternating','noncanonical'):
    x=geometry(shape,dtype);m=geometry(shape,1,pattern=pattern);selected=logical_mask_ones(m,shape)
    for policy,count in (('empty',0),('one_short',max(0,selected-1)),('exact',selected),('one_surplus',selected+1)):
     for layout in LAYOUTS:
      src=phase_words(geometry(source_shape(rank,count),dtype,layout),3)
      add('source_length_and_layout',x,m,src,source_policy=policy,source_selected_fixture_count=selected,source_layout=layout)
 # Input aliases retain their actual Tensor/Storage/Version relationship.
 def alias_frame(shape,layout,pattern,empty=False):
  for dtype in PUBLIC_DTYPES:
   x=geometry(shape,dtype,layout);m=geometry(x['shape'],1,pattern=pattern)
   for kind in ('same','detached'):
    add('empty_alias' if empty else 'self_source_alias',x,m,dict(x),
     {'source':binding(kind,'self')},alias_kind=kind)
  x=geometry(shape,1,layout,pattern);m=geometry(x['shape'],1,pattern=pattern)
  src=phase_words(geometry((max(1,x['numel'])+3,),1),3)
  for kind in ('same','detached'):
   add('empty_alias' if empty else 'self_mask_alias',x,dict(x),src,{'mask':binding(kind,'self')},alias_kind=kind)
   add('empty_alias' if empty else 'mask_source_alias',x,m,dict(m),{'source':binding(kind,'mask')},alias_kind=kind)
   add('empty_alias' if empty else 'triple_alias',x,dict(x),dict(x),
    {'mask':binding(kind,'self'),'source':binding(kind,'self')},alias_kind=kind)
 for rank in KEY_RANKS:
  for layout in LAYOUTS:
   for pattern in ('false','true','alternating','noncanonical'):alias_frame(base_shape(rank),layout,pattern)
 for rank in KEY_RANKS:
  if rank==0:continue
  for pattern in ('false','true','alternating','noncanonical'):
   x=geometry(base_shape(rank),1,'C',pattern)
   m=geometry((),1,'C',pattern,x['physical_hex']);m['offset']=1
   src=geometry((x['numel'],),1,'C',pattern,x['physical_hex'])
   add('triple_detached_different_geometry',x,m,src,
    {'mask':binding('detached','self'),'source':binding('detached','self')})
 for shape in ((0,),(0,3),(2,0),(1,)*63+(0,)):alias_frame(shape,'C','false',empty=True)

 # Bool inner/outer layout cross, vector thresholds and tails.
 for length in TAIL_LENGTHS:
  for self_layout in RAW_LAYOUTS:
   for source_layout in RAW_LAYOUTS:
    for pattern in ('false','true','alternating','noncanonical'):
     x=raw_layout(length,1,self_layout,'noncanonical');m=geometry(x['shape'],1,pattern=pattern)
     src=raw_layout(length,1,source_layout,'noncanonical',phase=2)
     constructors={}
     if self_layout=='expand':constructors['self']='expand'
     if source_layout=='expand':constructors['source']='expand'
     add('rawBool_layout_tail_cross',x,m,src,construction=constructors,
      inner_length=length,self_layout=self_layout,source_layout=source_layout)
 # Special typed words, independent self/source layouts, and a 66-element length.
 for dtype in PUBLIC_DTYPES:
  for self_layout in LAYOUTS:
   for source_layout in LAYOUTS:
    for pattern in ('false','true','alternating','noncanonical'):
     x=geometry((4,4),dtype,self_layout);m=geometry(x['shape'],1,pattern=pattern)
     src=phase_words(geometry((4,4),dtype,source_layout),3);add('typed_special_words',x,m,src)
 for dtype in (0,2,4,5,6):
  for self_layout in LAYOUTS:
   for source_layout in LAYOUTS:
    for pattern in ('true','alternating'):
     x=geometry((2,33),dtype,self_layout);m=geometry(x['shape'],1,pattern=pattern)
     src=phase_words(geometry((2,33),dtype,source_layout),3);add('typed_copy_length66',x,m,src)
 # Record actual source dtype refusals, including scalar and empty output fixtures.
 for shape in ((),(0,),(2,3),(1,1,2,1,3)):
  for dtype in PUBLIC_DTYPES:
   for source_dtype in PUBLIC_DTYPES:
    if source_dtype==dtype:continue
    for pattern in ('false','true'):
     x=geometry(shape,dtype);m=geometry(shape,1,pattern=pattern);src=geometry((x['numel']+3,),source_dtype)
     add('source_dtype_mismatch',x,m,src)
 # Constructors and operator overflow remain separate observation stages.
 for zero_axis in (0,1):
  shape=[262144]*5;shape[zero_axis]=0
  for dtype in (0,2):
   for pattern in ('false','true'):
    x=geometry(shape,dtype,'zero_stride');m=geometry((),1,pattern=pattern);src=geometry((0,),dtype)
    add('huge_empty_stride_boundary',x,m,src,zero_axis=zero_axis)
 return out
def census(rows):
 counter=lambda key:{str(v):sum(key(r)==v for r in rows)for v in sorted({key(r)for r in rows},key=str)}
 return dict(cases=len(rows),categories=counter(lambda r:r['category']),
  self_dtypes=counter(lambda r:r['self']['dtype']),mask_dtypes=counter(lambda r:r['mask']['dtype']),
  source_dtypes=counter(lambda r:r['source']['dtype']),self_ranks=counter(lambda r:r['self']['rank']),
  mask_ranks=counter(lambda r:r['mask']['rank']),source_ranks=counter(lambda r:r['source']['rank']),
  construction_kinds=counter(lambda r:','.join(r['construction'][n]for n in ('self','mask','source'))),
  same_or_shared_input_cases=sum(any(v['kind']!='new'for v in r['bindings'].values())for r in rows),
  empty_source_cases=sum(r['source']['numel']==0 for r in rows),empty_self_cases=sum(r['self']['numel']==0 for r in rows),
  scalar_self_cases=sum(r['self']['rank']==0 for r in rows),scalar_source_cases=sum(r['source']['rank']==0 for r in rows),
  max_source_numel=max(r['source']['numel']for r in rows),max_nonempty_self_numel=max(r['self']['numel']for r in rows),
  max_physical_bytes=max(len(bytes.fromhex(r[n]['physical_hex']))for r in rows for n in ('self','mask','source')),
  original_pair_fixtures=20640,rawBool_inner_lengths=list(TAIL_LENGTHS),rawBool_self_layouts=list(RAW_LAYOUTS),
  rawBool_source_layouts=list(RAW_LAYOUTS),representative_higher_rank_and_alias_domain=True,
  source_length_counting_is_fixture_selection_only=True,no_Torch_candidate_or_expected_output_computation=True)
