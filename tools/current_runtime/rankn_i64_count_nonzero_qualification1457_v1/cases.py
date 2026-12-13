"""Finite CPU I64 rank-N count_nonzero inputs, fixed before any observations."""
import hashlib,itertools,json,math
RANKS=tuple(range(65))
OPERATIONS=('count_nonzero',)
LAYOUTS=('C','transpose','gap','offset','broadcast','overlap','all_zero_stride')
EXTRA_HIGH_RANKS=(5,8,16,31,32,33,63,64)
MIN_I64=-(1<<63);MAX_I64=(1<<63)-1
PATTERNS={
 'mixed_extremes':(MIN_I64,MAX_I64,MAX_I64,1,-1,0,7,-9,MIN_I64,2),
 'signed':(-11,5,0,3,-2,13,-7,1),
 'positive_wrap':(MAX_I64,MAX_I64,1,MAX_I64,17),
 'negative_wrap':(MIN_I64,MIN_I64,-1,MIN_I64,-17),
 'all_zero':(0,),
 'alternating_zero':(0,MIN_I64,0,MAX_I64,0,-1,0,1),
 'all_nonzero':(MIN_I64,MAX_I64,-1,1,7)}
def product(values):return math.prod(values)
def c_strides(shape):
 result=[0]*len(shape);z=1
 for i in range(len(shape)-1,-1,-1):result[i]=z;z*=max(1,shape[i])
 return result
def dimensions(rank):
 values=[];seen=set()
 def add(kind,dims,label):
  dims=tuple(dims);key=(kind,dims)
  if key not in seen:seen.add(key);values.append(dict(kind=kind,axes=list(dims),category=label))
 add('none',(),'all_axes_none')
 if rank<=4:
  for mask in range(1<<rank):
   axes=tuple(i for i in range(rank) if mask&(1<<i))
   for kind in ('tuple','list'):
    add(kind,axes,'complete_axis_subset')
    if axes:add(kind,(i-rank for i in axes),'negative_axis_subset')
    if len(axes)>1:add(kind,reversed(axes),'reordered_axis_subset')
    if len(axes)>2:add(kind,axes[1:]+axes[:1],'rotated_axis_subset')
 else:
  mid=rank//2;last=rank-1
  for kind in ('tuple','list'):
   for axes in ((),tuple(range(rank)),(0,),(mid,),(last,),(0,last),(0,mid,last),(1,rank-2)):
    add(kind,axes,'representative_axis_subset')
   for axes in ((-rank,),(-1,),(-rank,-1),tuple(reversed(range(rank))),(last,0,mid),(0,mid,-1)):
    add(kind,axes,'negative_or_reordered_axes')
 if rank==0:single=(0,-1,1,-2);invalid=((0,),(-1,),(0,-1),(0,0),(-1,-1),(1,),(-2,))
 elif rank<=4:single=tuple(range(-rank-1,rank+1));invalid=((0,0),(0,-rank),(rank,),(-rank-1,),(0,rank))
 else:
  single=(0,rank//2,rank-1,-rank,-1,rank,-rank-1)
  invalid=((0,0),(0,-rank),(rank,),(-rank-1,),(0,rank))
 for axis in single:add('int',(axis,),'single_integer_axis')
 for kind in ('tuple','list'):
  for axes in invalid:add(kind,axes,'duplicate_or_out_of_range')
 for kind in ('int','tuple','list'):
  for axis in (MIN_I64,MAX_I64):add(kind,(axis,),'signed_axis_extreme')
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
def geometries():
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
    elif layout=='all_zero_stride':stride=[0]*rank;offset=1
    patterns=('mixed_extremes',)
    if layout=='C' and shape_name in ('nonempty','scalar'):
     patterns=tuple(PATTERNS) if rank<=4 else ('mixed_extremes',('positive_wrap' if rank%2 else 'negative_wrap'),'all_zero','alternating_zero','all_nonzero')
    if layout=='all_zero_stride':patterns=('mixed_extremes','all_zero')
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
def rows():
 output=[]
 for geometry in geometries():
  for dim in dimensions(geometry['rank']):
   output.append(dict(index=len(output),geometry=geometry,operation='count_nonzero',dim=dim))
 return output
def digest(rows):
 raw=json.dumps(rows,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
 return hashlib.sha256(raw).hexdigest()
def census(rows):
 geometries_by_id={row['geometry']['index']:row['geometry'] for row in rows}
 counts={}
 for row in rows:
  rank=row['geometry']['rank'];counts[str(rank)]=counts.get(str(rank),0)+1
 assert set(counts)=={str(x) for x in RANKS}
 assert {row['operation'] for row in rows}==set(OPERATIONS)
 return dict(cases=len(rows),geometries=len(geometries_by_id),ranks=list(RANKS),rank_cases=counts,
   operations={name:sum(row['operation']==name for row in rows) for name in OPERATIONS},
   layouts={name:sum(row['geometry']['layout']==name for row in rows) for name in LAYOUTS},
   dimension_representations={name:sum(row['dim']['kind']==name for row in rows) for name in ('none','int','tuple','list')},
   patterns={name:sum(row['geometry']['pattern']==name for row in rows) for name in PATTERNS},
   empty_input_cases=sum(row['geometry']['numel']==0 for row in rows),
   empty_axis_tuple_cases=sum(row['dim']['kind']=='tuple' and not row['dim']['axes'] for row in rows),
   empty_axis_list_cases=sum(row['dim']['kind']=='list' and not row['dim']['axes'] for row in rows),
   explicit_none_cases=sum(row['dim']['kind']=='none' for row in rows),
   signed_axis_extreme_cases=sum(row['dim']['category']=='signed_axis_extreme' for row in rows),
   low_rank_complete_axis_subsets=True,high_rank_representative_subsets_only=True,
   no_native_outputs_used_to_construct_inputs=True)
