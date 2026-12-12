"""Finite CPU I64 nonzero(as_tuple=False) inputs, fixed before observations."""
import hashlib,itertools,json,math
RANKS=tuple(range(65))
OPERATIONS=('nonzero',)
LAYOUTS=('C','transpose','gap','offset','broadcast','overlap')
EXTRA_HIGH_RANKS=(5,8,16,31,32,33,63,64)
MIN_I64=-(1<<63);MAX_I64=(1<<63)-1
PATTERNS={
 'mixed_extremes':(MIN_I64,MAX_I64,MAX_I64,1,-1,0,7,-9,MIN_I64,2),
 'signed':(-11,5,0,3,-2,13,-7,1),
 'positive_wrap':(MAX_I64,MAX_I64,1,MAX_I64,17),
 'negative_wrap':(MIN_I64,MIN_I64,-1,MIN_I64,-17),
 'unit_signs':(1,-1,1,-1,-1,1),
 'power_wrap':(1<<62,4,-8,16,-1,2),
 'zero_front':(0,MAX_I64,MIN_I64,-1,3,7),
 'zero_middle':(MAX_I64,-1,0,MIN_I64,3,7),
 'min_negone':(MIN_I64,-1,MIN_I64,-1,1),
 'max_square':(MAX_I64,MAX_I64,3,-3,1),
 'cancellation':(MAX_I64,1,MIN_I64,-1,MAX_I64,-MAX_I64,7,-7),
 'alternating_extremes':(MAX_I64,MIN_I64,MAX_I64,MIN_I64,1,-1,0,2),
 'all_zero':(0,),
 'all_one':(1,)}
def product(values):return math.prod(values)
def c_strides(shape):
 result=[0]*len(shape);z=1
 for i in range(len(shape)-1,-1,-1):result[i]=z;z*=max(1,shape[i])
 return result
def dimensions(rank):
 values=[];seen=set()
 def add(kind,value,category):
  key=(kind,value)
  if key not in seen:seen.add(key);values.append(dict(kind=kind,value=value,category=category))
 # cumprod requires an explicit signed dimension; there is no flatten overload.
 extent=max(rank,1)
 axes=range(extent) if rank<=8 else sorted({0,1,rank//2,rank-2,rank-1})
 for axis in axes:
  add('int',axis,'valid_nonnegative_axis')
  add('int',axis-extent,'valid_negative_axis')
 for axis in (extent,-extent-1,MIN_I64,MAX_I64):add('int',axis,'invalid_axis_boundary')
 return values
def shape_variants(rank):
 if rank==0:return [('scalar',())]
 if rank<=4:base=(5,) if rank==1 else tuple((2,3,2,2)[:rank])
 else:
  temp=[1]*rank
  for axis,size in ((0,2),(rank//2,3),(rank-1,2)):temp[axis]=size
  base=tuple(temp)
 values=[];seen=set()
 def add(name,shape):
  shape=tuple(shape)
  if shape not in seen:seen.add(shape);values.append((name,shape))
 add('nonempty',base);add('singletons',(1,)*rank)
 if rank<=4:
  for axis in range(rank):
   shape=list(base);shape[axis]=0;add('empty_axis_'+str(axis),shape)
  if rank>=2:
   shape=list(base);shape[0]=shape[-1]=0;add('empty_first_and_last',shape)
   shape=list(base);shape[0]=1;add('singleton_first',shape)
   shape=list(base);shape[-1]=1;add('singleton_last',shape)
 else:
  for axis in sorted({0,rank//2,rank-1}):
   shape=list(base);shape[axis]=0;add('empty_axis_'+str(axis),shape)
  if rank in EXTRA_HIGH_RANKS:
   shape=list(base);shape[0]=shape[-1]=0;add('empty_first_and_last',shape)
 return values
def base_geometries():
 output=[]
 for rank in RANKS:
  for shape_name,base_shape in shape_variants(rank):
   layouts=LAYOUTS if rank<=4 or shape_name=='nonempty' or rank in EXTRA_HIGH_RANKS else ('C',)
   for layout in layouts:
    if rank==0 and layout not in ('C','gap','offset'):continue
    shape=list(base_shape);stride=c_strides(shape);offset=0
    if layout=='transpose':
     if rank<2:continue
     shape.reverse();stride.reverse()
    elif layout=='gap':stride=[2*s for s in stride];offset=1
    elif layout=='offset':offset=3
    elif layout=='broadcast':
     if not rank:continue
     axis=next((i for i,n in enumerate(shape) if n>1),0);stride[axis]=0
    elif layout=='overlap':stride=[1]*rank
    patterns=('mixed_extremes',)
    if layout=='C' and shape_name in ('nonempty','scalar'):
     patterns=tuple(PATTERNS) if rank<=4 else ('mixed_extremes',('positive_wrap' if rank%2 else 'negative_wrap'))
    for pattern in patterns:
     count=product(shape)
     last=offset+sum((n-1)*s for n,s in zip(shape,stride)) if count else offset
     slots=max(1,last+1)+3
     words=PATTERNS[pattern]
     raw=b''.join(int(words[i%len(words)]).to_bytes(8,'little',signed=True) for i in range(slots))
     output.append(dict(index=len(output),rank=rank,shape_case=shape_name,layout=layout,pattern=pattern,
       dtype=2,dtype_name='int64',element_width=8,shape=shape,strides=stride,offset=offset,
       numel=count,physical_hex=raw.hex(),storage_elements=slots))
 return output
def inherited_geometries():
 original=base_geometries();result=[]
 for item in original:
  result.append(dict(item,index=len(result),origin_geometry_index=item['index'],case_extension='original'))
 seen=set()
 for item in original:
  if item['numel']<=1:continue
  key=(tuple(item['shape']),tuple(item['strides']),item['offset'],item['storage_elements'])
  if key in seen:continue
  seen.add(key)
  raw=(-7).to_bytes(8,'little',signed=True)*item['storage_elements']
  result.append(dict(item,index=len(result),origin_geometry_index=item['index'],case_extension='all_equal_ties',
                     pattern='all_equal_ties',physical_hex=raw.hex()))
 for item in prefix_geometries():result.append(dict(item,index=len(result)))
 return result
def prefix_geometries():
 output=[]
 def add(shape,layout,pattern,category):
  rank=len(shape);shape=list(shape);strides=c_strides(shape);offset=0
  if layout=='transpose':shape.reverse();strides.reverse()
  elif layout=='gap':strides=[2*x for x in strides];offset=1
  elif layout=='broadcast':
   axis=next(i for i,n in enumerate(shape)if n>1);strides[axis]=0
  count=product(shape);last=offset+sum((n-1)*s for n,s in zip(shape,strides))if count else offset
  slots=max(1,last+1)+3;words=PATTERNS[pattern]
  raw=b''.join(int(words[i%len(words)]).to_bytes(8,'little',signed=True)for i in range(slots))
  output.append(dict(index=-1,origin_geometry_index=None,case_extension=category,rank=rank,
    shape_case=category,layout=layout,pattern=pattern,dtype=2,dtype_name='int64',element_width=8,
    shape=shape,strides=strides,offset=offset,numel=count,physical_hex=raw.hex(),storage_elements=slots))
 for length in(15,16,17,31,32,33,63,64,65,127,128,129,255,256,257,1023,1024,1025,8192):
  for layout in('C','gap','broadcast'):
   for pattern in('cancellation','positive_wrap'):add((length,),layout,pattern,'long_prefix_axis')
 for shape in((2,33,3),(3,65,2),(2,257,2),(2,1,33,1,2),(2,1,1,65,1,1,1,2)):
  for layout in('C','transpose','gap','broadcast'):
   for pattern in('cancellation','negative_wrap'):add(shape,layout,pattern,'multiple_scan_lanes')
 return output
def geometries():
 original=inherited_geometries();result=[dict(x)for x in original];seen=set()
 variants=('all_zero','first_reachable_storage_word_nonzero','last_reachable_storage_word_nonzero','alternating_physical_zero','all_nonzero_extremes')
 for item in original:
  key=(tuple(item['shape']),tuple(item['strides']),item['offset'],item['storage_elements'])
  if key in seen:continue
  seen.add(key)
  first=item['offset'];last=first+sum((n-1)*s for n,s in zip(item['shape'],item['strides']))if item['numel']else first
  for variant in variants:
   words=[0]*item['storage_elements']
   if variant=='first_reachable_storage_word_nonzero'and item['numel']:words[first]=MIN_I64
   elif variant=='last_reachable_storage_word_nonzero'and item['numel']:words[last]=MAX_I64
   elif variant=='alternating_physical_zero':words=[0 if i%2==0 else MIN_I64 for i in range(len(words))]
   elif variant=='all_nonzero_extremes':words=[MIN_I64 if i%2==0 else MAX_I64 for i in range(len(words))]
   raw=b''.join(int(x).to_bytes(8,'little',signed=True)for x in words)
   result.append(dict(item,index=len(result),reference_parent_geometry_index=item['index'],
    case_extension='nonzero_zero_density',nonzero_input_variant=variant,pattern=variant,physical_hex=raw.hex()))
 return result
def rows():
 return[dict(index=i,geometry=geometry,operation='nonzero',as_tuple=False)for i,geometry in enumerate(geometries())]
def digest(rows):
 raw=json.dumps(rows,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
 return hashlib.sha256(raw).hexdigest()
def census(rows):
 geometries_by_id={row['geometry']['index']:row['geometry'] for row in rows}
 ranks={str(rank):sum(row['geometry']['rank']==rank for row in rows)for rank in RANKS}
 assert all(n>0 for n in ranks.values())
 assert {row['operation']for row in rows}==set(OPERATIONS)
 assert all(row['as_tuple']is False and 'dim'not in row and 'keepdim'not in row for row in rows)
 variants=sorted({row['geometry'].get('nonzero_input_variant','inherited')for row in rows})
 return dict(cases=len(rows),geometries=len(geometries_by_id),ranks=list(RANKS),rank_cases=ranks,
  operations={name:sum(row['operation']==name for row in rows)for name in OPERATIONS},
  layouts={name:sum(row['geometry']['layout']==name for row in rows)for name in LAYOUTS},
  empty_input_cases=sum(row['geometry']['numel']==0 for row in rows),
  scalar_input_cases=sum(row['geometry']['rank']==0 for row in rows),
  singleton_input_cases=sum(row['geometry']['numel']==1 for row in rows),
  nonzero_input_variants={name:sum(row['geometry'].get('nonzero_input_variant','inherited')==name for row in rows)for name in variants},
  inherited_geometry_cases=sum(row['geometry'].get('nonzero_input_variant','inherited')=='inherited'for row in rows),
  largest_numel=max(row['geometry']['numel']for row in rows),as_tuple_false_only=True,
  single_storage_word_may_alias_multiple_logical_elements=True,
  output_shape_stride_offset_version_not_assumed=True,no_native_outputs_used_to_construct_inputs=True)
