#!/usr/bin/env python3
"""Interpret exact checked rank-N HIA against independent unbounded coordinate arithmetic."""
from pathlib import Path
import argparse,ast,hashlib,itertools,json,math,stat,sys,time,re
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
SOURCE=B/"continuation-inputs/rankn-checked-linear-offset-v1.hepta"
SOURCE_SHA="b51b53abef01c1f80aef472701e9ffa222b2eae40ca387a73cbaadca3bad5302"
AGG=B/"is-set-to1317-draft-v1/source-v1/aggregate.hepta"
AGG_SHA="f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79"
OLD=B/"continuation-inputs/model-is-contiguous1304-fixed2730-v2.py"
OLD_SHA="103c27d42911cf9f1da7bbe00d6bcb3ecc8be513d09780662c469849966f919c"
PHASE=B/"HeptaTorch/tools/current_runtime/integrated_activation1177_gradfn_mode/phase_model.py"
PHASE_SHA="6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9"
MASK=(1<<64)-1;WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p,expected=None):
 p=Path(p);st=p.lstat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"regular single-link source")
 raw=p.read_bytes();after=p.lstat()
 need((st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns,st.st_mode)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns,after.st_mode),"stable whole source")
 need(len(raw)==st.st_size and(expected is None or sha(raw)==expected),"complete source identity")
 record=(raw,stat.S_IMODE(st.st_mode));need(str(p)not in WATCH or WATCH[str(p)]==record,"unchanged bytes and mode");WATCH[str(p)]=record;return raw
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 need(p.read_bytes()==b,"written whole result")
def reference(shape,strides,index,available,rank):
 if rank>64 or available==0:return 0
 need(rank==len(shape)==len(strides),"complete geometry")
 count=math.prod(shape)
 if index>=count:return 0
 coords=[(index//math.prod(shape[i+1:]))%shape[i]for i in range(rank)]
 offset=sum(c*s for c,s in zip(coords,strides))
 return offset+1 if offset<available else 0
def build_cases():
 rows=[];seen=set()
 def add(shape,strides,index,available,rank=None):
  shape=tuple(shape);strides=tuple(strides);rank=len(shape)if rank is None else rank
  need(all(type(x)is int and 0<=x<=MASK for x in shape+strides+(index,available,rank)),"u64 domain")
  k=(shape,strides,index,available,rank)
  if k not in seen:seen.add(k);rows.append(k)
 for shape,strides,index,available,rank in [
  ((),(),0,1,0),((),(),1,1,0),((),(),0,0,0),((2,3),(3,1),5,6,2),
  ((2,3),(3,1),5,5,2),((2,3),(3,1),6,100,2),((2,3),(9,2),4,100,2),
  ((0,3),(3,1),0,100,2),((2,0),(1,1),0,100,2),
  ((3,),(MASK,),2,MASK,1),((2,),(MASK,),1,MASK,1),
  ((2,),(MASK-1,),1,MASK,1),((2,),(0,),1,1,1),
  ((1,2),(MASK,1),1,2,2),((1,)*65,(1,)*65,0,1,65),
  ((),(),0,1,MASK),((MASK,),(0,),MASK-1,1,1),
  ((1<<32,1<<32),(0,0),MASK,1,2),((2,)*64,(0,)*64,MASK,1,64)]:
  add(shape,strides,index,available,rank)
 shapes=[s for r in range(5)for s in itertools.product((0,1,2,3),repeat=r)]
 for r in (5,6,8,16,31,32,63,64):
  shapes.extend([(1,)*r,(2,)+(1,)*(r-2)+(3,),(1,)*(r-1)+(0,),(0,)+(1,)*(r-1)])
 for shape in shapes:
  rank=len(shape);count=math.prod(shape);cs=tuple(math.prod(max(v,1)for v in shape[i+1:])for i in range(rank));fs=tuple(math.prod(max(v,1)for v in shape[:i])for i in range(rank))
  layouts={cs,fs,tuple(2*x for x in cs),(0,)*rank,(1,)*rank,tuple((MASK if n==1 else(i+1)*3)for i,n in enumerate(shape))}
  for strides in sorted(layouts):
   if any(x>MASK for x in strides):continue
   span=sum(max(n-1,0)*s for n,s in zip(shape,strides));capacities={0,1,MASK,min(span,MASK),min(span+1,MASK)};indices={0,1,MASK}
   indices.update(x for x in(count//2,count-1,count,count+1)if 0<=x<=MASK)
   for index in sorted(indices):
    for available in sorted(capacities):add(shape,strides,index,available)
 state=0x9E3779B97F4A7C15
 def next64():
  nonlocal state
  state=(state*6364136223846793005+1442695040888963407)&MASK;return state
 for _ in range(256):
  r=next64()%65;shape=[1]*r
  for _ in range(min(r,5)):shape[next64()%r]=(0,2,3,7)[next64()%4]
  strides=[(0,1,2,7,1<<32,(1<<63)-1,MASK)[next64()%7]for _ in range(r)];count=math.prod(shape);span=sum(max(n-1,0)*s for n,s in zip(shape,strides))
  for index in {0,min(MASK,max(count-1,0)),min(MASK,count),next64()}:
   for available in {1,min(MASK,span+1),MASK}:add(shape,strides,index,available)
 return rows
def check(parent,run,row):
 shape,strides,index,available,rank=row;shape_base=16384;stride_base=32768;words={0:0x123456789ABCDEF0}
 words.update({shape_base+i*8:n for i,n in enumerate(shape)});words.update({stride_base+i*8:n for i,n in enumerate(strides)})
 memory=parent.Words(words);before=dict(memory)
 actual=run("rankn_checked_linear_offset",(0,rank,shape_base,stride_base,index,available),memory);expected=reference(*row)
 need(actual==expected,("offset-or-refusal",row,actual,expected));need(dict(memory)==before and not memory.writes,"whole readonly model state")
 valid_addresses={shape_base+i*8 for i in range(len(shape))}|{stride_base+i*8 for i in range(len(strides))}
 need(set(memory.reads)<=valid_addresses,"only geometry arrays read")
 if rank>64 or available==0:need(not memory.reads,"outer bounds rejected before reads")
 return dict(shape=shape,strides=strides,index=index,available_elements=available,rank=rank,expected=expected,actual=actual,reads=memory.reads,zero_writes=True)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed isolated interpreter");need(sys.version_info[:2]==(3,12),"fixed3.12")
 O=a.output;need(O.is_absolute()and not O.exists(),"fresh output");O.mkdir();started=time.monotonic()
 source=read(SOURCE,SOURCE_SHA);aggregate=read(AGG,AGG_SHA);old=read(OLD,OLD_SHA);phase=read(PHASE,PHASE_SHA);self_raw=read(Path(__file__))
 parent=type(sys)("rankn_original_hia_integer_model");parent.__file__=str(OLD);sys.modules[parent.__name__]=parent;exec(compile(old,str(OLD),"exec",dont_inherit=True,optimize=0),parent.__dict__)
 run_ast=next(n for n in ast.parse(phase).body if isinstance(n,ast.FunctionDef)and n.name=="run")
 bodies={m[1].decode():m[0]for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",aggregate,re.M|re.S)}
 need(len(bodies)==1317 and "getw"in bodies,"entire original1317 closure");closed={"rankn_checked_linear_offset":source,"getw":bodies["getw"]}
 for name,body in closed.items():write(O/"actual-bodies"/(name+".hepta"),body)
 write(O/"complete-original-model.py",old);write(O/"complete-original-phase.py",phase);write(O/"model.py",self_raw)
 run,counts=parent.engine(closed,run_ast);cases=build_cases();success=refused=0
 with(O/"results.jsonl").open("x")as f:
  for i,row in enumerate(cases):
   result=check(parent,run,row);result["case"]=i;f.write(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n")
   if result["actual"]:success+=1
   else:refused+=1
   if(i+1)%10000==0:print(json.dumps(dict(stage="rankn-iterator-model",completed=i+1,total=len(cases))),flush=True)
 mutations=[
 ("rank-bound-removed",b"compare.gt(rank,limit)",b"compare.gt(limit,limit)"),
 ("zero-capacity-accepted",b"compare.eq(available,zero)",b"compare.ne(zero,zero)"),
 ("empty-axis-accepted",b"compare.eq(size,zero_d)",b"compare.ne(zero_d,zero_d)"),
 ("wrong-coordinate",b"int.rem.checked(ci,csize)",b"int.div.checked(ci,csize)"),
 ("wrong-remaining-index",b"int.div.checked(ci,csize)",b"int.rem.checked(ci,csize)"),
 ("wrong-stride-array",b"int.add.wrap(cstrides,crel)",b"int.add.wrap(cshape,crel)"),
 ("strict-capacity-off-by-one",b"compare.gt(vstride,stride_limit)",b"compare.ge(vstride,stride_limit)"),
 ("overflow-bound-removed",b"compare.gt(vstride,stride_limit)",b"compare.ne(vstride,vstride)"),
 ("wrong-stride-bound",b"int.div.checked(remaining,vcoord)",b"int.mul.wrap(remaining,vcoord)"),
 ("drop-prior-contributions",b"int.add.wrap(xo,contribution)",b"int.sub.wrap(contribution,contribution)"),
 ("ignore-excess-index",b"compare.eq(fi,zero_f)",b"compare.eq(fi,fi)"),
 ("wrong-success-encoding",b"int.add.wrap(result_offset,one_s)",b"int.sub.wrap(result_offset,one_s)")]
 controls=[]
 for label,before,after in mutations:
  need(source.count(before)==1,"unique semantic mutation");changed=source.replace(before,after);altered,_=parent.engine(dict(closed,rankn_checked_linear_offset=changed),run_ast);counter=None
  for i,row in enumerate(cases):
   try:check(parent,altered,row)
   except(AssertionError,KeyError,ValueError,ZeroDivisionError)as e:counter=dict(case=i,reason=str(e),exception=type(e).__name__);break
  need(counter is not None,"independent arithmetic detects "+label);write(O/"semantic-controls"/(label+".hepta"),changed);controls.append(dict(label=label,sha256=sha(changed),counterexample=counter))
 write(O/"semantic-controls.json",js(controls))
 for path,(raw,mode)in list(WATCH.items()):need(read(path)==raw and WATCH[path][1]==mode,"all originals unchanged")
 results=(O/"results.jsonl").read_bytes();write(O/"input-inventory.json",js({p:dict(bytes=len(b),sha256=sha(b),mode=m)for p,(b,m)in WATCH.items()}))
 report=dict(status="PASS_EXACT_HIA_RANKN_CHECKED_ITERATOR_MODEL",cases=len(cases),successful_offsets=success,refusals=refused,rank_domain="0..64 plus explicit rejected65/u64max",maximum_coordinate_word=MASK,zero_state_writes=True,shape_and_stride_reads_bounded=True,semantic_controls=len(controls),source_sha256=SOURCE_SHA,source_bytes=len(source),parent_source_sha256=AGG_SHA,original_model_sha256=OLD_SHA,original_phase_sha256=PHASE_SHA,original_run_ast_sha256=sha(ast.dump(run_ast,include_attributes=False).encode()),results_bytes=len(results),results_sha256=sha(results),actual_function_calls=counts,native_executed=False,Torch_executed=False,full_descriptor_ownership_modeled=False,caller_must_validate_geometry_buffers=True,all_input_bytes_and_modes_unchanged=True,seconds=time.monotonic()-started)
 write(O/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
