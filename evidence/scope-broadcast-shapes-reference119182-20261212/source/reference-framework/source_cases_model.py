#!/usr/bin/env python3
"""Interpret exact checked rank-N HIA shape planning with complete guarded memory observations."""
from pathlib import Path
import argparse,ast,hashlib,itertools,json,math,stat,sys,time,re
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
SOURCE=B/"continuation-inputs/rankn-checked-broadcast-shape-v1.hepta"
SOURCE_SHA="dfee16b7a0338bf7b62e540832a3a64ab4b76d2e9530c11007b299edcdc89403"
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
def reference(sa,sb,ar,br):
 if ar>64 or br>64:return None
 need(ar==len(sa)and br==len(sb),"complete input shape buffers")
 result=[]
 for left,right in itertools.zip_longest(reversed(sa),reversed(sb),fillvalue=1):
  values={left,right}-{1}
  if len(values)>1:return None
  result.append(next(iter(values))if values else 1)
 return tuple(reversed(result))
def build_cases():
 rows=[];seen=set()
 def add(sa,sb,ar=None,br=None):
  sa=tuple(sa);sb=tuple(sb);ar=len(sa)if ar is None else ar;br=len(sb)if br is None else br
  need(all(type(x)is int and 0<=x<=MASK for x in sa+sb+(ar,br)),"u64 shape domain")
  key=(sa,sb,ar,br)
  if key not in seen:seen.add(key);rows.append(key)
 for sa,sb in[
  ((),()),((2,3),(1,3)),((2,1),(1,3)),((0,3),(1,3)),((1,3),(0,3)),
  ((0,),(2,)),((2,3),(4,3)),((3,),(2,3)),((2,3),(3,)),((1,),(1,)),
  ((2,),(3,)),((0,),(0,)),((MASK,),(1,)),((1,),(MASK,)),((MASK,),(0,)),
  ((1,)*64,(1,)),((2,)*64,(1,)*64),((1,)*65,()),((),(1,)*65)]:
  add(sa,sb)
 add((),(),MASK,0);add((),(),0,MASK)
 shapes=[s for r in range(5)for s in itertools.product((0,1,2,3),repeat=r)]
 for sa in shapes:
  for sb in shapes:add(sa,sb)
 for rank in(5,6,8,16,31,32,63,64):
  inputs={(1,)*rank,(2,)+(1,)*(rank-1),(1,)*(rank-1)+(3,),(0,)+(1,)*(rank-1),(1,)*(rank-1)+(0,),
          (0,)*rank,(2,)*rank,(1,2,3)+(1,)*(rank-3),(MASK,)+(1,)*(rank-1)}
  for sa in sorted(inputs):
   for sb in sorted(inputs):add(sa,sb)
   for ir in(0,1,rank//2,rank-1):
    for sb in((),(1,)*ir,sa[rank-ir:]if ir else(),(2,)*ir):
     add(sa,sb);add(sb,sa)
  for axis in range(rank):
   sa=[1]*rank;sb=[1]*rank;sa[axis]=2;sb[axis]=3;add(sa,sb)
   sb[axis]=1;add(sa,sb);add(sb,sa)
   sa[axis]=0;add(sa,sb);add(sb,sa)
 return rows
def check(parent,run,row):
 sa,sb,ar,br=row;ab=8192;bb=16384;ob=32768;capacity=max(ar,br)if max(ar,br)<=64 else 64
 words={0:0x123456789ABCDEF0,ab-8:0xA0,ab+len(sa)*8:0xA1,bb-8:0xB0,bb+len(sb)*8:0xB1,ob-8:0xC0,ob+capacity*8:0xC1}
 words.update({ab+j*8:n for j,n in enumerate(sa)});words.update({bb+j*8:n for j,n in enumerate(sb)})
 words.update({ob+j*8:0xF00D000000000000+j for j in range(capacity)})
 class EventWords(parent.Words):
  def __init__(self,w):super().__init__(w);self.events=[]
  def __getitem__(self,k):self.events.append(("read",k));return super().__getitem__(k)
  def __setitem__(self,k,v):self.events.append(("write",k));return super().__setitem__(k,v)
 memory=EventWords(words);before=dict(memory)
 actual=run("rankn_checked_broadcast_shape",(0,ar,ab,br,bb,ob),memory);shape=reference(*row);expected=0 if shape is None else len(shape)+1
 need(actual==expected,("broadcast-shape-or-refusal",row,actual,expected))
 allowed={ab+j*8 for j in range(len(sa))}|{bb+j*8 for j in range(len(sb))}
 need(set(memory.reads)<=allowed,"only two complete validated shape arrays read")
 wanted=dict(before)
 if shape is None:
  need(dict(memory)==before and not memory.writes,"refusal has zero memory writes")
 else:
  output_cells={ob+j*8:n for j,n in enumerate(shape)};wanted.update(output_cells)
  need(dict(memory)==wanted,"complete output with all input and guard words unchanged")
  need(len(memory.writes)==len(shape)and {p for p,_ in memory.writes}==set(output_cells),"each output word written exactly once")
  if memory.writes:
   prefix=[]
   for event,key in memory.events:
    if event=="write":break
    prefix.append(key)
   need(set(prefix)==allowed,"all dimensions validated before the first output write")
 if ar>64 or br>64:need(not memory.reads and not memory.writes,"rank refusal before buffer access")
 return dict(left_shape=sa,right_shape=sb,left_rank=ar,right_rank=br,expected_shape=shape,expected=expected,actual=actual,reads=memory.reads,writes=memory.writes,complete_guarded_state_equal=True,refusal_zero_writes=shape is None,all_validation_precedes_output=True)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed isolated interpreter");need(sys.version_info[:2]==(3,12),"fixed3.12")
 O=a.output;need(O.is_absolute()and not O.exists(),"fresh output");O.mkdir();started=time.monotonic()
 source=read(SOURCE,SOURCE_SHA);aggregate=read(AGG,AGG_SHA);old=read(OLD,OLD_SHA);phase=read(PHASE,PHASE_SHA);self_raw=read(Path(__file__))
 parent=type(sys)("rankn_original_hia_integer_model");parent.__file__=str(OLD);sys.modules[parent.__name__]=parent;exec(compile(old,str(OLD),"exec",dont_inherit=True,optimize=0),parent.__dict__)
 run_ast=next(n for n in ast.parse(phase).body if isinstance(n,ast.FunctionDef)and n.name=="run")
 bodies={m[1].decode():m[0]for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",aggregate,re.M|re.S)}
 need(len(bodies)==1317 and {"getw","putw"}<=set(bodies),"entire original1317 closure");closed={"rankn_checked_broadcast_shape":source,"getw":bodies["getw"],"putw":bodies["putw"]}
 for name,body in closed.items():write(O/"actual-bodies"/(name+".hepta"),body)
 write(O/"complete-original-model.py",old);write(O/"complete-original-phase.py",phase);write(O/"model.py",self_raw)
 run,counts=parent.engine(closed,run_ast);cases=build_cases();success=refused=0
 with(O/"results.jsonl").open("x")as f:
  for i,row in enumerate(cases):
   result=check(parent,run,row);result["case"]=i;f.write(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n")
   if result["actual"]:success+=1
   else:refused+=1
   if(i+1)%10000==0:print(json.dumps(dict(stage="rankn-broadcast-shape-model",completed=i+1,total=len(cases))),flush=True)
 mutations=[
 ("left-rank-bound-removed",b"compare.gt(arank,limit)",b"compare.gt(arank,arank)"),
 ("right-rank-bound-removed",b"compare.gt(brank,limit)",b"compare.gt(brank,brank)"),
 ("minimum-rank-selected",b"select(left_larger,bar,bbr)",b"select(left_larger,bbr,bar)"),
 ("axis-limit-off-by-one",b"compare.lt(xaxis,xrank)",b"compare.le(xaxis,xrank)"),
 ("left-axis-off-by-one",b"compare.lt(laxis,lar)",b"compare.le(laxis,lar)"),
 ("right-axis-off-by-one",b"compare.lt(raxis,rbr)",b"compare.le(raxis,rbr)"),
 ("missing-left-zero",b"missing_left:u64 = const() {\"value\":1}",b"missing_left:u64 = const() {\"value\":0}"),
 ("missing-right-zero",b"missing_right:u64 = const() {\"value\":1}",b"missing_right:u64 = const() {\"value\":0}"),
 ("left-alignment-reversed",b"int.sub.wrap(last_a,aa)",b"int.add.wrap(last_a,aa)"),
 ("right-alignment-reversed",b"int.sub.wrap(last_b,ba2)",b"int.add.wrap(last_b,ba2)"),
 ("incompatible-dimensions-accepted",b"compare.eq(cleft,cright)",b"compare.eq(cleft,cleft)"),
 ("left-singleton-rule-removed",b"compare.eq(cleft,one_c)",b"compare.eq(cleft,cright)"),
 ("right-singleton-rule-removed",b"compare.eq(cright,one_c)",b"compare.eq(cright,cleft)"),
 ("wrong-merged-dimension",b"select(left_one,cright,cleft)",b"select(left_one,cleft,cright)"),
 ("write-before-validation",b"compare.eq(mpass,write_phase)",b"compare.ne(mpass,write_phase)"),
 ("skip-writing-pass",b"compare.eq(epass,zero_e)",b"compare.ne(epass,zero_e)"),
 ("skip-first-output-axis",b"axis(es,ear,eas,ebr,ebs,eout,erank,zero_e,next_pass)",b"axis(es,ear,eas,ebr,ebs,eout,erank,next_pass,next_pass)"),
 ("output-axis-reversed",b"int.sub.wrap(last_w,waxis)",b"int.add.wrap(last_w,waxis)"),
 ("write-input-buffer",b"int.add.wrap(wout,delta_w)",b"int.add.wrap(was,delta_w)"),
 ("wrong-rank-encoding",b"int.add.wrap(result_rank,one_s)",b"int.sub.wrap(result_rank,one_s)")]
 controls=[]
 for label,before,after in mutations:
  need(source.count(before)==1,"unique semantic mutation");changed=source.replace(before,after);altered,_=parent.engine(dict(closed,rankn_checked_broadcast_shape=changed),run_ast);counter=None
  for i,row in enumerate(cases):
   try:check(parent,altered,row)
   except(AssertionError,KeyError,ValueError,ZeroDivisionError)as e:counter=dict(case=i,reason=str(e),exception=type(e).__name__);break
  need(counter is not None,"independent arithmetic detects "+label);write(O/"semantic-controls"/(label+".hepta"),changed);controls.append(dict(label=label,sha256=sha(changed),counterexample=counter))
 write(O/"semantic-controls.json",js(controls))
 for path,(raw,mode)in list(WATCH.items()):need(read(path)==raw and WATCH[path][1]==mode,"all originals unchanged")
 results=(O/"results.jsonl").read_bytes();write(O/"input-inventory.json",js({p:dict(bytes=len(b),sha256=sha(b),mode=m)for p,(b,m)in WATCH.items()}))
 report=dict(status="PASS_EXACT_HIA_RANKN_CHECKED_BROADCAST_SHAPE_MODEL",cases=len(cases),successful_shapes=success,refusals=refused,rank_domain="0..64 plus explicit rejected65/u64max",maximum_dimension_word=MASK,zero_writes_on_refusal=True,all_dimensions_validated_before_output=True,bounded_shape_reads_and_output_writes=True,all_input_and_guard_words_unchanged=True,semantic_controls=len(controls),source_sha256=SOURCE_SHA,source_bytes=len(source),parent_source_sha256=AGG_SHA,original_model_sha256=OLD_SHA,original_phase_sha256=PHASE_SHA,original_run_ast_sha256=sha(ast.dump(run_ast,include_attributes=False).encode()),results_bytes=len(results),results_sha256=sha(results),actual_function_calls=counts,native_executed=False,Torch_executed=False,full_descriptor_ownership_modeled=False,caller_must_validate_disjoint_output_and_geometry_buffers=True,numel_and_storage_capacity_validation_in_scope=False,all_input_bytes_and_modes_unchanged=True,seconds=time.monotonic()-started)
 write(O/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
