#!/usr/bin/env python3
"""Interpret exact checked rank-N HIA against independent unbounded coordinate arithmetic."""
from pathlib import Path
import argparse,ast,hashlib,itertools,json,math,stat,sys,time,re
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
SOURCE=B/"continuation-inputs/rankn-checked-broadcast-offset-v1.hepta"
SOURCE_SHA="04047061b832daac0ba0f048d0204bc2e14b5da23ed850de8acef011926b2aaa"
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
def reference(oshape,ishape,strides,index,available,orank,irank):
 if orank>64 or irank>orank or available==0:return 0
 need(orank==len(oshape)and irank==len(ishape)==len(strides),"complete broadcast geometry")
 count=math.prod(oshape)
 if index>=count:return 0
 shift=orank-irank
 if any(n!=1 and n!=oshape[shift+j]for j,n in enumerate(ishape)):return 0
 coords=[(index//math.prod(oshape[i+1:]))%oshape[i]for i in range(orank)]
 offset=sum((0 if n==1 else coords[shift+j])*strides[j]for j,n in enumerate(ishape))
 return offset+1 if offset<available else 0
def build_cases():
 rows=[];seen=set()
 def add(os,ins,st,index,available,orank=None,irank=None):
  os=tuple(os);ins=tuple(ins);st=tuple(st);orank=len(os)if orank is None else orank;irank=len(ins)if irank is None else irank
  need(all(type(x)is int and 0<=x<=MASK for x in os+ins+st+(index,available,orank,irank)),"u64 broadcast domain")
  k=(os,ins,st,index,available,orank,irank)
  if k not in seen:seen.add(k);rows.append(k)
 for os,ins,st,i,a in[
  ((),(),(),0,1),((),(),(),1,1),((),(),(),0,0),
  ((2,3),(1,3),(100,1),4,3),((2,3),(3,),(1,),5,3),
  ((2,3),(2,3),(9,2),4,12),((3,),(2,),(1,),1,8),
  ((2,),(1,2),(2,1),1,8),((0,3),(1,3),(3,1),0,8),
  ((2,0),(1,),(1,),0,8),((3,),(3,),(MASK,),2,MASK),
  ((2,),(2,),(MASK-1,),1,MASK),((2,),(2,),(0,),1,1),
  ((2,3),(2,3),(3,1),5,5),((2,3),(2,3),(3,1),6,100),
  ((1,)*65,(),(),0,1),((2,)*64,(2,)*64,(0,)*64,MASK,1)]:
  add(os,ins,st,i,a)
 add((),(),(),0,1,MASK,0)
 shapes=[s for r in range(4)for s in itertools.product((0,1,2,3),repeat=r)]
 for r in(4,5,6,8,16,31,32,63,64):
  shapes.extend([(1,)*r,(2,)+(1,)*(r-2)+(3,),(1,)*(r-1)+(0,),(0,)+(1,)*(r-1)])
 for os in shapes:
  r=len(os);count=math.prod(os)
  ranks=range(r+1)if r<=3 else sorted({0,1,r//2,r})
  for ir in ranks:
   tail=os[r-ir:]if ir else()
   inputs=set(itertools.product(*[sorted({1,n})for n in tail]))if r<=3 else{tail,(1,)*ir,tuple(1 if j%2 else n for j,n in enumerate(tail))}
   if ir:
    invalid=list(tail);invalid[0]=4 if invalid[0]!=4 else 5;inputs.add(tuple(invalid))
   for ins in sorted(inputs):
    cs=tuple(math.prod(max(n,1)for n in ins[j+1:])for j in range(ir));fs=tuple(math.prod(max(n,1)for n in ins[:j])for j in range(ir))
    layouts={cs,fs,(0,)*ir,(1,)*ir,tuple(2*s for s in cs),tuple(MASK if n==1 else(j+1)*3 for j,n in enumerate(ins))}
    for st in sorted(layouts):
     if any(v>MASK for v in st):continue
     span=sum(max(n-1,0)*s for n,s in zip(ins,st))
     capacities={0,1,MASK,min(span,MASK),min(span+1,MASK)};indices={0,1,MASK}
     indices.update(v for v in(count//2,count-1,count,count+1)if 0<=v<=MASK)
     for i in sorted(indices):
      for a in sorted(capacities):add(os,ins,st,i,a)
 return rows
def check(parent,run,row):
 os,ins,st,index,available,orank,irank=row;ob=8192;ib=16384;sb=32768;words={0:0x123456789ABCDEF0}
 words.update({ob+j*8:n for j,n in enumerate(os)});words.update({ib+j*8:n for j,n in enumerate(ins)});words.update({sb+j*8:n for j,n in enumerate(st)})
 memory=parent.Words(words);before=dict(memory)
 actual=run("rankn_checked_broadcast_offset",(0,orank,ob,irank,ib,sb,index,available),memory);expected=reference(*row)
 need(actual==expected,("broadcast-offset-or-refusal",row,actual,expected));need(dict(memory)==before and not memory.writes,"whole readonly state")
 allowed={ob+j*8 for j in range(len(os))}|{ib+j*8 for j in range(len(ins))}|{sb+j*8 for j in range(len(st))}
 need(set(memory.reads)<=allowed,"only three validated geometry arrays read")
 if orank>64 or irank>orank or available==0:need(not memory.reads,"outer bounds reject before reads")
 return dict(output_shape=os,input_shape=ins,strides=st,index=index,available_elements=available,output_rank=orank,input_rank=irank,expected=expected,actual=actual,reads=memory.reads,zero_writes=True)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed isolated interpreter");need(sys.version_info[:2]==(3,12),"fixed3.12")
 O=a.output;need(O.is_absolute()and not O.exists(),"fresh output");O.mkdir();started=time.monotonic()
 source=read(SOURCE,SOURCE_SHA);aggregate=read(AGG,AGG_SHA);old=read(OLD,OLD_SHA);phase=read(PHASE,PHASE_SHA);self_raw=read(Path(__file__))
 parent=type(sys)("rankn_original_hia_integer_model");parent.__file__=str(OLD);sys.modules[parent.__name__]=parent;exec(compile(old,str(OLD),"exec",dont_inherit=True,optimize=0),parent.__dict__)
 run_ast=next(n for n in ast.parse(phase).body if isinstance(n,ast.FunctionDef)and n.name=="run")
 bodies={m[1].decode():m[0]for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",aggregate,re.M|re.S)}
 need(len(bodies)==1317 and "getw"in bodies,"entire original1317 closure");closed={"rankn_checked_broadcast_offset":source,"getw":bodies["getw"]}
 for name,body in closed.items():write(O/"actual-bodies"/(name+".hepta"),body)
 write(O/"complete-original-model.py",old);write(O/"complete-original-phase.py",phase);write(O/"model.py",self_raw)
 run,counts=parent.engine(closed,run_ast);cases=build_cases();success=refused=0
 with(O/"results.jsonl").open("x")as f:
  for i,row in enumerate(cases):
   result=check(parent,run,row);result["case"]=i;f.write(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n")
   if result["actual"]:success+=1
   else:refused+=1
   if(i+1)%10000==0:print(json.dumps(dict(stage="rankn-broadcast-iterator-model",completed=i+1,total=len(cases))),flush=True)
 mutations=[
 ("output-rank-bound-removed",b"compare.gt(orank,limit)",b"compare.gt(limit,limit)"),
 ("input-rank-bound-removed",b"compare.gt(irank,orank)",b"compare.gt(irank,irank)"),
 ("zero-capacity-accepted",b"compare.eq(available,zero)",b"compare.ne(zero,zero)"),
 ("empty-output-accepted",b"compare.eq(output_size,zero_d)",b"compare.ne(zero_d,zero_d)"),
 ("wrong-alignment",b"int.sub.wrap(br,bir)",b"int.add.wrap(br,bir)"),
 ("wrong-coordinate",b"int.rem.checked(ci,csize)",b"int.div.checked(ci,csize)"),
 ("wrong-remaining-index",b"int.div.checked(ci,csize)",b"int.rem.checked(ci,csize)"),
 ("incompatible-shape-accepted",b"compare.eq(input_size,osize)",b"compare.eq(input_size,input_size)"),
 ("singleton-not-broadcast",b"bool.or(psingleton,zero_coordinate)",b"bool.and(psingleton,zero_coordinate)"),
 ("wrong-stride-array",b"int.add.wrap(sst,sdisp)",b"int.add.wrap(sis,sdisp)"),
 ("strict-capacity-off-by-one",b"compare.gt(value,stride_limit)",b"compare.ge(value,stride_limit)"),
 ("overflow-bound-removed",b"compare.gt(value,stride_limit)",b"compare.ne(value,value)"),
 ("wrong-stride-bound",b"int.div.checked(remaining,scoord)",b"int.mul.wrap(remaining,scoord)"),
 ("ignore-excess-index",b"compare.eq(fi,zero_f)",b"compare.eq(fi,fi)"),
 ("wrong-success-encoding",b"int.add.wrap(result_offset,one_s)",b"int.sub.wrap(result_offset,one_s)")]
 controls=[]
 for label,before,after in mutations:
  need(source.count(before)==1,"unique semantic mutation");changed=source.replace(before,after);altered,_=parent.engine(dict(closed,rankn_checked_broadcast_offset=changed),run_ast);counter=None
  for i,row in enumerate(cases):
   try:check(parent,altered,row)
   except(AssertionError,KeyError,ValueError,ZeroDivisionError)as e:counter=dict(case=i,reason=str(e),exception=type(e).__name__);break
  need(counter is not None,"independent arithmetic detects "+label);write(O/"semantic-controls"/(label+".hepta"),changed);controls.append(dict(label=label,sha256=sha(changed),counterexample=counter))
 write(O/"semantic-controls.json",js(controls))
 for path,(raw,mode)in list(WATCH.items()):need(read(path)==raw and WATCH[path][1]==mode,"all originals unchanged")
 results=(O/"results.jsonl").read_bytes();write(O/"input-inventory.json",js({p:dict(bytes=len(b),sha256=sha(b),mode=m)for p,(b,m)in WATCH.items()}))
 report=dict(status="PASS_EXACT_HIA_RANKN_CHECKED_BROADCAST_ITERATOR_MODEL",cases=len(cases),successful_offsets=success,refusals=refused,rank_domain="0..64 plus explicit rejected65/u64max",maximum_coordinate_word=MASK,zero_state_writes=True,shape_and_stride_reads_bounded=True,semantic_controls=len(controls),source_sha256=SOURCE_SHA,source_bytes=len(source),parent_source_sha256=AGG_SHA,original_model_sha256=OLD_SHA,original_phase_sha256=PHASE_SHA,original_run_ast_sha256=sha(ast.dump(run_ast,include_attributes=False).encode()),results_bytes=len(results),results_sha256=sha(results),actual_function_calls=counts,native_executed=False,Torch_executed=False,full_descriptor_ownership_modeled=False,caller_must_validate_geometry_buffers=True,all_input_bytes_and_modes_unchanged=True,seconds=time.monotonic()-started)
 write(O/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
