"""Execute the complete two HIA functions with explicit bounded caller contracts.
No tensor kernel, native Owner validation or PyTorch execution is claimed here.
"""
import functools,hashlib,itertools,json,math,re
MASK=(1<<64)-1
EXTRA=(5,6,7,8,13,14,15,16,17)
FLOATING=(0,4,*EXTRA)
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
@functools.lru_cache(maxsize=32)
def parse(body):
 lines=body.splitlines();entry=re.search(r" entry\((\w+)\)$",lines[0]).group(1);blocks={};current=None
 for line in lines[1:]:
  m=re.fullmatch(r"block (\w+)\(([^)]*)\)",line)
  if m:
   params=[x.split(":")[0]for x in m[2].split(",")if x];assert len(params)==len(set(params))and m[1]not in blocks
   current=dict(params=params,lines=[]);blocks[m[1]]=current
  elif line=="end":current=None
  elif line:assert current is not None;current["lines"].append(line)
 return entry,blocks
def args(raw,env):return[env[x]for x in raw.split(",")if x]
def dest(raw,env):
 m=re.fullmatch(r"(\w+)\(([^)]*)\)",raw);assert m,raw;return m[1],args(m[2],env)
class VM:
 def __init__(self,body,external):
  self.entry,self.blocks=parse(body);self.external=external;self.calls=[]
 def run(self,values,stop=()):
  block,values=self.entry,list(values)
  for step in range(5000):
   if block in stop:return dict(reached=block,arguments=values,calls=self.calls)
   row=self.blocks[block];assert len(values)==len(row["params"]);env=dict(zip(row["params"],values));transferred=False
   for line in row["lines"]:
    m=re.fullmatch(r"  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?",line)
    if m:
     name,typ,op,raw,attrs=m.groups();a=args(raw,env);attrs=json.loads(attrs)if attrs else{}
     if op=="const":value=attrs["value"]
     elif op=="call":
      target=attrs["function"];self.calls.append([target,list(a)]);value=self.external(target,a)
     elif op.startswith("compare."):
      relation=op.split(".")[1];value={"eq":lambda:a[0]==a[1],"ne":lambda:a[0]!=a[1],"lt":lambda:a[0]<a[1],"le":lambda:a[0]<=a[1],"gt":lambda:a[0]>a[1],"ge":lambda:a[0]>=a[1]}[relation]()
     elif op=="bool.and":value=a[0]and a[1]
     elif op=="bool.or":value=a[0]or a[1]
     elif op=="bool.not":value=not a[0]
     elif op=="select":value=a[1]if a[0]else a[2]
     elif op in("bit.and","bit.or","bit.xor"):value={"bit.and":lambda:a[0]&a[1],"bit.or":lambda:a[0]|a[1],"bit.xor":lambda:a[0]^a[1]}[op]()
     elif op.startswith("int."):
      _,kind,mode=op.split(".")
      if kind=="add":value=a[0]+a[1]
      elif kind=="sub":value=a[0]-a[1]
      elif kind=="mul":value=a[0]*a[1]
      elif kind=="div":assert a[1]!=0;value=a[0]//a[1]
      elif kind=="rem":assert a[1]!=0;value=a[0]%a[1]
      else:raise AssertionError(op)
      if mode=="wrap":value&=MASK
      else:assert mode=="checked"and 0<=value<=MASK,(op,a)
     else:raise AssertionError(op)
     if typ=="bool":assert type(value)is bool,(line,value)
     if typ=="u64":assert type(value)is int and 0<=value<=MASK,(line,value)
     env[name]=value
    elif line.startswith("  branch "):
     m=re.fullmatch(r"  branch (\w+) (\w+\([^)]*\)) (\w+\([^)]*\))",line);assert m and type(env[m[1]])is bool,line
     block,values=dest(m[2]if env[m[1]]else m[3],env);transferred=True;break
    elif line.startswith("  jump "):block,values=dest(line[7:],env);transferred=True;break
    elif line.startswith("  ret("):
     result=args(line[6:-1],env);assert len(result)==1;return dict(value=result[0],calls=self.calls)
    else:raise AssertionError(line)
   assert transferred,block
  raise AssertionError("bounded HIA model exhausted")
def dispatch(body,source,target,rank,mode,requires=1,grad_mode=0,valid=True):
 memory={10000:rank,10576:source,10032:requires,4080:grad_mode}
 def external(name,a):
  if name=="valid":assert a==["s",11];return int(valid)
  if name=="dptr":assert a==["s",11];return 10000
  if name=="getw":assert a[0]=="s"and a[1]in memory;return memory[a[1]]
  if name=="normalization_cast_complex_type_r47_v1":return a[0]in(7,8,13)
  raise AssertionError(("dispatch reached an unmodelled callee",name))
 return VM(body,external).run(["s",11,target,mode],{"refresh","previous","format_rank_error"})
def route(result):return{key:value for key,value in result.items()if key!="calls"}
def expected_route(source,target,rank,mode,requires,grad_mode,valid,new):
 if not valid:return dict(value=0)
 original_pair=source in(0,4)and target in(0,4)
 original_half=source in(5,6)and target in FLOATING
 extension=new and source in(0,4)and target in EXTRA and requires==1 and grad_mode==0
 selected=rank<=4 and ((original_pair and mode<=1)or((original_half or extension)and mode<=3))
 if not selected:return dict(reached="previous",arguments=["s",11,target,mode])
 if mode<=1 or(mode==2 and rank==4):return dict(reached="refresh",arguments=["s",11,target,mode])
 return dict(reached="format_rank_error",arguments=["s"])
def layout(body,kind,source,parent,shape,parent_strides,old_strides,new_strides,dense,new_contiguous,rank_override=None,count_override=None):
 rank=len(shape)if rank_override is None else rank_override;count=math.prod(shape)if count_override is None else count_override
 pointers={11:10000,12:20000,13:30000};types={11:parent,12:source,13:parent};memory={10000:rank,20008:count}
 for j,n in enumerate(shape):memory[10096+8*j]=n
 for base,values in((10128,parent_strides),(20128,old_strides),(30128,new_strides)):
  for j,n in enumerate(values):memory[base+8*j]=n
 def external(name,a):
  if name=="dptr":return pointers[a[1]]
  if name=="tensor_dtype":return types[a[1]]
  if name=="getw":assert a[0]=="s"and a[1]in memory,(a,memory);return memory[a[1]]
  if name=="normalization_cast_complex_type_r47_v1":return a[0]in(7,8,13)
  if name=="is_dense":assert a==["s",11];return int(dense)
  if name=="is_contiguous":assert a==["s",13];return int(new_contiguous)
  raise AssertionError(("layout reached an unmodelled callee",name))
 result=VM(body,external).run(["s",kind,12,13,11]);assert set(result)=={"value","calls"};return result
def layout_oracle(kind,source,parent,shape,parent_strides,old_strides,new_strides,dense,new_contiguous,new):
 if kind!=64162 or source not in(7,8,13):return 0
 if parent not in(5,6)and not(new and parent in(0,4)and len(shape)<=4):return 0
 component={7:0,8:4,13:5}[source];count=math.prod(shape);preserves=component==parent or count<=1
 chosen=old_strides if preserves else new_strides;scale=2 if preserves else 1
 if dense:
  obeys=all((stride*scale!=0 if dim==1 else stride*scale==expected)for dim,stride,expected in zip(shape,chosen,parent_strides))
 else:obeys=count<=1 if preserves else new_contiguous
 return int(not obeys)

def verify(spec):
 names=("cast_public_to_copy_r48_v1","normalization_cast_real_gradient_layout_r47_v1")
 assert set(spec["functions"])==set(names) and not spec["new_functions"]and not spec["import_additions"]
 fixed={
 names[0]:("008e5dfdbe79d2a6a3c54d77d0712aeaf11ebb8a805918b9275408643fb17f15","e35fae10c2a93750f876a6b2a16cff4f090a3ade39cb24f48b1531fc9ad80e88"),
 names[1]:("f9365f6c5b35b16ec09d1e4f00979c7c23eca06517c6656d61059137ef5c203b","3e085a00ee17d0be4a97f0e34982e193d0ce48cbdda03db10226ef7375f477ce")}
 for name in names:
  row=spec["functions"][name]
  assert pin(row["before"]["text"])=={k:row["before"][k]for k in("bytes","sha256")}
  assert pin(row["after"]["text"])=={k:row["after"][k]for k in("bytes","sha256")}
  assert(row["before"]["sha256"],row["after"]["sha256"])==fixed[name]
 before=spec["functions"][names[0]]["before"]["text"];after=spec["functions"][names[0]]["after"]["text"]
 states=set()
 for s,t,r,m in itertools.product((0,4,5,6,7,8,13,14,17,1,18,MASK),(*range(18),MASK),(0,1,4,5,64),(0,1,2,3,4,MASK)):states.add((s,t,r,m,1,0,True))
 for s,t,r,m,(req,ng),valid in itertools.product((0,4),EXTRA,(0,1,4,5,64),(0,1,2,3,4,MASK),((0,0),(1,0),(2,0),(1,1),(1,2),(MASK,0),(1,MASK)),(False,True)):states.add((s,t,r,m,req,ng,valid))
 dispatch_rows=[];added=preserved=0
 for state in sorted(states):
  old,new=dispatch(before,*state),dispatch(after,*state);expected_old=expected_route(*state,False);expected_new=expected_route(*state,True)
  assert route(old)==expected_old and route(new)==expected_new,("dispatch route",state,old,new,expected_old,expected_new)
  permitted={"valid","dptr","getw","normalization_cast_complex_type_r47_v1"}
  assert all(c[0]in permitted for c in old["calls"]+new["calls"]),"pre-allocation state must have no mutating call"
  if route(old)==route(new):preserved+=1
  else:added+=1;assert state[0]in(0,4)and state[1]in EXTRA and state[2]<=4 and state[4:]==(1,0,True)
  dispatch_rows.append(dict(state=list(state),before=old.get("reached","return"),after=new.get("reached","return"),before_value=old.get("value"),after_value=new.get("value"),no_mutating_calls=True))
 old_layout=spec["functions"][names[1]]["before"]["text"];new_layout=spec["functions"][names[1]]["after"]["text"]
 shape_set=((),(1,),(2,),(2,3),(1,2),(2,1,3),(0,),(2,0,3),(1,1,1,2),(1,1,1,1))
 def dense_strides(shape):
  result=[];size=1
  for d in reversed(shape):result.append(size);size*=max(1,d)
  return list(reversed(result))
 layout_rows=[];new_copy=0;old_trace_preserved=0
 for parent,source,shape,variant,dense,contig in itertools.product((0,4,5,6),(7,8,13),shape_set,range(4),(False,True),(False,True)):
  expected=dense_strides(shape);old_strides=list(expected);new_strides=list(expected)
  if variant==1:old_strides=[2*x for x in old_strides]
  elif variant==2:new_strides=[2*x for x in new_strides]
  elif variant==3:old_strides=[0 for x in old_strides];new_strides=[0 for x in new_strides]
  arguments=(64162,source,parent,shape,expected,old_strides,new_strides,dense,contig)
  old=layout(old_layout,*arguments);new=layout(new_layout,*arguments)
  assert old["value"]==layout_oracle(*arguments,False) and new["value"]==layout_oracle(*arguments,True),("layout formula",arguments,old,new)
  if parent in(5,6):assert old==new;old_trace_preserved+=1
  if parent in(0,4)and new["value"]:new_copy+=1
  layout_rows.append(dict(parent=parent,source=source,shape=list(shape),variant=variant,dense=dense,new_contiguous=contig,before=old["value"],after=new["value"],no_writes=True))
 rejection_rows=[]
 for kind,source,parent,rank in itertools.product((0,43,64162),(0,4,5,6,7,8,13,14,17),(0,4,1,7,8,13,14),(0,1,4,5,64,MASK)):
  shape0=(() if rank==0 else (2,)+(1,)*(rank-1))if rank<=4 else(2,)
  strides0=tuple(dense_strides(shape0))
  args0=(kind,source,parent,shape0,strides0,strides0,strides0,True,True)
  old=layout(old_layout,*args0,rank_override=rank);new=layout(new_layout,*args0,rank_override=rank)
  if kind!=64162 or source not in(7,8,13)or parent not in(0,4)or rank>4:
   assert old["value"]==new["value"]==0,(kind,source,parent,rank,old,new)
   rejection_rows.append(dict(kind=kind,source=source,parent=parent,rank=rank,result=0))
  else:assert new["value"]==layout_oracle(*args0,True)
 mutations=[]
 def mutate(text,before,after):
  assert text.count(before)==1;return text.replace(before,after,1)
 def reject_dispatch(name,old,new,state):
  mutant=mutate(after,old,new);assert route(dispatch(mutant,*state))!=expected_route(*state,True),name;mutations.append(dict(name=name,detected=True))
 reject_dispatch("missing-requires-grad","real224_tracked:bool = compare.eq(real224_requires,so)",'real224_tracked:bool = const() {"value":true}',(0,5,1,0,0,0,True))
 reject_dispatch("missing-grad-mode","real224_enabled:bool = compare.eq(real224_mode,sz)",'real224_enabled:bool = const() {"value":true}',(4,6,1,0,1,1,True))
 reject_dispatch("missing-lowrank-limit","lowrank:bool = compare.le(sr,s4)",'lowrank:bool = const() {"value":true}',(0,5,5,0,1,0,True))
 reject_dispatch("integer-target-admitted","real224_extra_target:bool = bool.or(real224_reduced_target,complex_target_type)",'real224_extra_target:bool = const() {"value":true}',(0,2,1,0,1,0,True))
 reject_dispatch("complex-source-admitted","real224_pair:bool = bool.and(source_pair,real224_extra_target)","real224_pair:bool = bool.or(source_pair,real224_extra_target)",(7,5,1,0,1,0,True))
 reject_dispatch("wrong-channels-last-rank","fc_rank_four:bool = compare.eq(fc_rank,fc_four)",'fc_rank_four:bool = const() {"value":true}',(0,5,1,2,1,0,True))
 a=(64162,7,0,(2,),(1,),(1,),(1,),True,True)
 assert layout(old_layout,*a)["value"]!=layout_oracle(*a,True);mutations.append(dict(name="missing-real-parent-layout",detected=True))
 mutant=mutate(new_layout,"conversion_scale:u64 = select(conversion_preserves,conversion_two,conversion_one)","conversion_scale:u64 = select(conversion_preserves,conversion_one,conversion_one)")
 assert layout(mutant,*a)["value"]!=layout_oracle(*a,True);mutations.append(dict(name="lost-complex-component-stride",detected=True))
 a=(64162,7,0,(1,),(1,),(0,),(1,),True,True)
 mutant=mutate(new_layout,"dimension_nonzero:bool = compare.ne(dimension_virtual_stride,dimension_zero)",'dimension_nonzero:bool = const() {"value":true}')
 assert layout(mutant,*a)["value"]!=layout_oracle(*a,True);mutations.append(dict(name="zero-singleton-component-stride",detected=True))
 return dict(schema="r47.real-source-low-cast.bounded-model.v1",status="PASS_REAL_SOURCE_LOW_CAST_ROUTING_AND_GRADIENT_LAYOUT_MODEL_ONLY",functions={n:dict(before=spec["functions"][n]["before"]["sha256"],after=spec["functions"][n]["after"]["sha256"])for n in names},dispatch_states=len(dispatch_rows),new_dispatch_states=added,unchanged_dispatch_states=preserved,dispatch_rows=dispatch_rows,layout_states=len(layout_rows),new_real_parent_layout_copy_states=new_copy,original_half_layout_complete_trace_preserved=old_trace_preserved,layout_rows=layout_rows,rejection_states=len(rejection_rows),rejection_rows=rejection_rows,mutations=mutations,external_predicates="Explicit synthetic descriptor reads, complex-type equality and density/contiguity predicates; forward execution stops before allocation, conversion and graph validation.",numeric_conversion_executed=False,native_Owner_validated=False,compiler_executed=False,native_executed=False,Torch_executed=False,original224_native_qualification=None)
