import ast,copy,hashlib,json,re
MEAN_KIND=63324
HOLDER_KIND=63325
def pin(x):
 b=x.encode()if isinstance(x,str)else x
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def split(text):
 head,tail=text.split("\nblock ",1);chunks=("block "+tail).rsplit("\nend\n",1)[0].split("\nblock ");out={}
 for i,x in enumerate(chunks):
  x=x if i==0 else"block "+x;n=x[6:x.index("(")];assert n not in out;out[n]=x+"\n"
 return head+"\n",out
def change(text,old,new,steps):
 assert text.count(old)==1,(old[:120],text.count(old));at=text.index(old)
 steps.append({"before":old,"after":new,"offset":at})
 return text[:at]+new+text[at+len(old):]
def inverse(text,steps):
 for e in reversed(steps):
  at=e["offset"];assert text[at:at+len(e["after"])]==e["after"]
  text=text[:at]+e["before"]+text[at+len(e["after"]):]
 return text
class Code:
 def __init__(self):self.rows=[];self.serial=0
 def block(self,name,params):
  self.rows.append("block "+name+"("+",".join(n+":"+t for n,t in params)+")");self.prefix=name;return[n for n,t in params]
 def op(self,ty,op,args=(),attrs=None):
  self.serial+=1;n=self.prefix+"_x"+str(self.serial)
  self.rows.append("  "+n+":"+ty+" = "+op+"("+",".join(args)+")"+(" "+json.dumps(attrs,separators=(",",":"))if attrs is not None else""));return n
 def c(self,n):return self.op("u64","const",attrs={"value":n})
 def call(self,name,*args):return self.op("u64","call",args,{"function":name})
 def term(self,t):self.rows.append("  "+t)
 def jump(self,n,args):self.term("jump "+n+"("+",".join(args)+")")
 def branch(self,c,n,a,m,b):self.term("branch "+c+" "+n+"("+",".join(a)+") "+m+"("+",".join(b)+")")
 def read(self,s,p,off,getter):
  at=p if off==0 else self.op("u64","int.add.wrap",(p,self.c(off)));return self.call(getter,s,at)
 def text(self):return"\n".join(self.rows)+"\n"
def forward(before):
 head,B=split(before);E=[];old=B["mean_sum"]
 new="""block mean_sum(sum_s:mutbuf,sum_public:u64,sum_keep:u64,sum_input_count:u64,sum_axis_count:u64,sum_tracking:u64)
  sum_no_tracking:u64 = const() {"value":0}
  sum_is_untracked:bool = compare.eq(sum_tracking,sum_no_tracking)
  branch sum_is_untracked real_mean_sum_untracked(sum_s,sum_public,sum_keep,sum_input_count,sum_axis_count,sum_tracking) real_mean_sum_tracked(sum_s,sum_public,sum_keep,sum_input_count,sum_axis_count,sum_tracking)
"""
 untracked=old.replace("block mean_sum(","block real_mean_sum_untracked(",1)
 tracked=old.replace("block mean_sum(","block real_mean_sum_tracked(",1).replace('"function":"sd_sum_tensor"','"function":"sd_mean_tensor_r46_v1"')
 current=change(before,old,new+untracked+tracked,E)
 old=B["mean_graph_constant"]+B["mean_graph_divide"]
 new="""block mean_graph_constant(constant_s:mutbuf,constant_sum:u64,constant_product:u64)
  constant_word:u64 = call(constant_product) {"function":"fromu"}
  constant_pointer:u64 = call(constant_s,constant_sum) {"function":"dptr"}
  constant_eight:u64 = const() {"value":8}
  constant_count_at:u64 = int.add.wrap(constant_pointer,constant_eight)
  constant_count:u64 = call(constant_s,constant_count_at) {"function":"r43_local_getw_scan3920v1_27"}
  constant_zero:u64 = const() {"value":0}
  jump mean_divide(constant_s,constant_sum,constant_count,constant_word,constant_zero)
"""
 current=change(current,old,new,E);assert inverse(current,E)==before;return current,E
def make_mean_sum(before):
 assert before.startswith("fn sd_sum_tensor(")and before.count('v233:u64 = const() {"value":47}')==1
 return before.replace("fn sd_sum_tensor(","fn sd_mean_tensor_r46_v1(",1).replace('v233:u64 = const() {"value":47}',f'v233:u64 = const() {{"value":{MEAN_KIND}}}',1)
def modify_dispatch(before,target):
 h,B=split(before);E=[];hits=[]
 for b in B.values():
  lines=b.splitlines(True)
  for i,l in enumerate(lines):
   m=re.match(r'  (\w+):u64 = const\(\) \{"value":47\}\n',l)
   if m:
    for j in range(i+1,len(lines)):
     z=re.match(r'  (\w+):bool = compare.eq\((\w+),'+m.group(1)+r'\)\n',lines[j])
     if z:hits.append((lines[j],z))
 assert len(hits)==1
 old,z=hits[0];dest,kind=z.groups();base="real_mean_"+target
 new=f'  {base}_kind:u64 = const() {{"value":{MEAN_KIND}}}\n  {base}_selected:bool = compare.eq({kind},{base}_kind)\n'+old.replace(dest+":bool",dest+"_sum:bool",1)+f"  {dest}:bool = bool.or({dest}_sum,{base}_selected)\n"
 return change(before,old,new,E),E
def backward(before):
 head,B=split(before);C=Code();G="r43_local_getw_scan3920v1_15"
 s,n=C.block("real_mean_back_entry",[("v0","mutbuf"),("v1","u64")])
 p=C.call("dptr",s,n);kind=C.read(s,p,40,G);chosen=C.op("bool","compare.eq",(kind,C.c(MEAN_KIND)))
 C.branch(chosen,"real_mean_back_parent",[s,n],"b0",[s,n])
 s,n=C.block("real_mean_back_parent",[("rmp_s","mutbuf"),("rmp_node","u64")])
 z=C.c(0);parent=C.call("gradient_parent_at",s,n,z);absent=C.op("bool","compare.eq",(parent,z))
 C.branch(absent,"b1",[s],"real_mean_back_metadata",[s,n,parent])
 s,n,parent=C.block("real_mean_back_metadata",[("rmm_s","mutbuf"),("rmm_node","u64"),("rmm_parent","u64")])
 ok=C.call("sd_validate_metadata",s,n);bad=C.op("bool","compare.eq",(ok,C.c(0)))
 C.branch(bad,"b3",[s],"real_mean_back_shape",[s,n,parent])
 s,n,parent=C.block("real_mean_back_shape",[("rms_s","mutbuf"),("rms_node","u64"),("rms_parent","u64")])
 np=C.call("dptr",s,n);pp=C.call("dptr",s,parent);rank=C.call("sd_saved_rank",s,n);mask=C.call("sd_saved_mask",s,n)
 count=C.read(s,pp,8,G);z=C.c(0);empty=C.op("bool","compare.eq",(count,z));one=C.c(1)
 C.branch(empty,"b1",[s],"real_mean_back_product",[s,n,parent,np,pp,rank,mask,z,one])
 ps=[("rprod_s","mutbuf"),("rprod_n","u64"),("rprod_parent","u64"),("rprod_np","u64"),("rprod_pp","u64"),("rprod_rank","u64"),("rprod_mask","u64"),("rprod_i","u64"),("rprod_value","u64")]
 a=C.block("real_mean_back_product",ps);s,n,parent,np,pp,rank,mask,i,val=a
 more=C.op("bool","compare.lt",(i,rank));C.branch(more,"real_mean_back_selected",a,"real_mean_back_allocate",a[:7]+[val])
 a=C.block("real_mean_back_selected",[(n.replace("rprod","rsel"),t)for n,t in ps]);s,n,parent,np,pp,rank,mask,i,val=a
 bit=C.op("u64","int.shl.checked",(C.c(1),i));v=C.op("u64","bit.and",(mask,bit));sel=C.op("bool","compare.ne",(v,C.c(0)))
 C.branch(sel,"real_mean_back_multiply",a,"real_mean_back_next",a)
 a=C.block("real_mean_back_multiply",[(n.replace("rprod","rmul"),t)for n,t in ps]);s,n,parent,np,pp,rank,mask,i,val=a
 size=C.call("sd_saved_size",s,n,i);product=C.op("u64","int.mul.checked",(val,size));C.jump("real_mean_back_next",a[:-1]+[product])
 a=C.block("real_mean_back_next",[(n.replace("rprod","rnext"),t)for n,t in ps]);s,n,parent,np,pp,rank,mask,i,val=a
 nxt=C.op("u64","int.add.checked",(i,C.c(1)));C.jump("real_mean_back_product",a[:7]+[nxt,val])
 a=C.block("real_mean_back_allocate",[("ra_s","mutbuf"),("ra_n","u64"),("ra_parent","u64"),("ra_np","u64"),("ra_pp","u64"),("ra_rank","u64"),("ra_mask","u64"),("ra_divisor","u64")])
 s,n,parent,np,pp,rank,mask,divisor=a;count=C.read(s,np,8,G);word=C.call("fromu",divisor)
 size=C.op("u64","int.mul.checked",(count,C.c(4)));scratch=C.call("alloc",s,size);z=C.c(0);ok=C.op("bool","compare.ne",(scratch,z))
 C.branch(ok,"real_mean_back_hold",[s,n,parent,np,pp,rank,mask,count,word,scratch],"b3",[s])
 a=C.block("real_mean_back_hold",[("rh_s","mutbuf"),("rh_n","u64"),("rh_parent","u64"),("rh_np","u64"),("rh_pp","u64"),("rh_rank","u64"),("rh_mask","u64"),("rh_count","u64"),("rh_divisor","u64"),("rh_scratch","u64")])
 s,n,parent,np,pp,rank,mask,count,word,scratch=a;hold=C.call(G,s,C.c(80));z=C.c(0);C.jump("real_mean_back_scale",a+[hold,z])
 sp=[("rs_s","mutbuf"),("rs_n","u64"),("rs_parent","u64"),("rs_np","u64"),("rs_pp","u64"),("rs_rank","u64"),("rs_mask","u64"),("rs_count","u64"),("rs_divisor","u64"),("rs_scratch","u64"),("rs_hold","u64"),("rs_i","u64")]
 a=C.block("real_mean_back_scale",sp);s,n,parent,np,pp,rank,mask,count,word,scratch,hold,i=a
 more=C.op("bool","compare.lt",(i,count));z=C.c(0)
 C.branch(more,"real_mean_back_scale_one",a,"real_mean_expand_b5",[s,n,parent,np,pp,rank,mask,z,scratch,hold])
 a=C.block("real_mean_back_scale_one",[(n.replace("rs_","rso_"),t)for n,t in sp]);s,n,parent,np,pp,rank,mask,count,word,scratch,hold,i=a
 incoming=C.read(s,np,160,G);offset=C.op("u64","int.mul.wrap",(i,C.c(4)));at=C.op("u64","int.add.wrap",(incoming,offset))
 raw=C.call("get4",s,at);scaled=C.call("divf",raw,word);dst=C.op("u64","int.add.wrap",(scratch,offset));write=C.call("put4",s,dst,scaled)
 nxt=C.op("u64","int.add.checked",(i,C.c(1)));C.jump("real_mean_back_scale",a[:-1]+[nxt])
 names=[n for n in B if n not in("b0","b1","b2","b3","b4")];expansions=[]
 for bn in names:
  old=B[bn];params=re.match(r"block \w+\((.*?)\)\n",old).group(1)
  transformed=re.sub(r"\bv[0-9]+\b",lambda m:"real_mean_expand_"+m.group(0),old)
  transformed=re.sub(r"\bb[0-9]+\b",lambda m:"real_mean_expand_"+m.group(0),transformed)
  buf=f"real_mean_expand_{bn}_buffer";hold=f"real_mean_expand_{bn}_hold"
  first,end=transformed.split("\n",1);first=first[:-1]+(","if params else"")+buf+":u64,"+hold+":u64)"
  lines=end.splitlines()
  for k,line in enumerate(lines):
   if line.startswith("  jump ")or line.startswith("  branch "):
    lines[k]=re.sub(r"(real_mean_expand_b[0-9]+)\(([^)]*)\)",lambda m:m.group(1)+"("+m.group(2)+(","if m.group(2)else"")+buf+","+hold+")",line)
  transformed=first+"\n"+"\n".join(lines)+"\n"
  if bn=="b15":
   dead='  real_mean_expand_v179:u64 = const() {"value":160}\n  real_mean_expand_v180:u64 = int.add.wrap(real_mean_expand_v168,real_mean_expand_v179)\n  real_mean_expand_v181:u64 = call(real_mean_expand_v165,real_mean_expand_v180) {"function":"r43_local_getw_scan3920v1_15"}\n'
   assert dead in transformed
   transformed=transformed.replace(dead,"",1).replace("int.add.wrap(real_mean_expand_v181,real_mean_expand_v183)","int.add.wrap("+buf+",real_mean_expand_v183)")
  if bn in("b7","b14","b16"):
   state=re.match(r"block \w+\((\w+):mutbuf",transformed).group(1);needle="\n  ret(";assert transformed.count(needle)==1
   cleanup=f'\n  real_mean_expand_{bn}_release:u64 = call({state},{hold}) {{"function":"hold_release"}}'
   transformed=transformed.replace(needle,cleanup+needle,1)
  expansions.append(transformed)
 append=C.text()+"".join(expansions);newhead=head.replace("entry(b0)","entry(real_mean_back_entry)",1)
 return newhead+"".join(B.values())+append+"end\n",{"old_header":head,"new_header":newhead,"all_original_blocks_unchanged":list(B),"append":append,"expansion_names":names}

def preserve_original_dimensions(before):
 """Extend only the existing private F32 mean wire; untagged masks keep the old path."""
 h,B=split(before);C=Code();E=[]
 a=C.block("real_mean_dims_entry",[("mean_s","mutbuf"),("mean_operation","u64"),("mean_public","u64"),("mean_mask","u64"),("mean_keep","u64")])
 s,op,pub,wire,keep=a;tag=C.op("u64","bit.and",(wire,C.c(1<<63)));has=C.op("bool","compare.ne",(tag,C.c(0)))
 C.branch(has,"real_mean_dims_tagged",a,"mean_start",a+[C.c(0)])
 a=C.block("real_mean_dims_tagged",[("rmd_s","mutbuf"),("rmd_op","u64"),("rmd_public","u64"),("rmd_wire","u64"),("rmd_keep","u64")])
 s,op,pub,wire,keep=a
 allowed=(1<<63)|(((1<<32)-1)<<8)|127
 forbidden=C.op("u64","bit.and",(wire,C.c(((1<<64)-1)^allowed)));clean=C.op("bool","compare.eq",(forbidden,C.c(0)))
 count=C.op("u64","bit.and",(C.op("u64","int.shr.checked",(wire,C.c(4))),C.c(7)));bound=C.op("bool","compare.le",(count,C.c(4)));ok=C.op("bool","bool.and",(clean,bound))
 C.branch(ok,"real_mean_dims_canonical",a+[count],"mean_unsupported",[s])
 a=C.block("real_mean_dims_canonical",[("rmc_s","mutbuf"),("rmc_op","u64"),("rmc_public","u64"),("rmc_wire","u64"),("rmc_keep","u64"),("rmc_count","u64")])
 s,op,pub,wire,keep,count=a;raw=C.op("u64","bit.and",(C.op("u64","int.shr.checked",(wire,C.c(8))),C.c((1<<32)-1)))
 shift=C.op("u64","int.mul.checked",(count,C.c(8)));upper=C.op("u64","int.shr.checked",(raw,shift));valid=C.op("bool","compare.eq",(upper,C.c(0)));mask=C.op("u64","bit.and",(wire,C.c(15)))
 C.branch(valid,"mean_start",[s,op,pub,mask,keep,wire],"mean_unsupported",[s])
 thread={"mean_start","mean_lookup","mean_validate","mean_rank","mean_options","mean_nograd","mean_count","mean_workspace","mean_axes","mean_axis_test","mean_axis_store","mean_axis_next","mean_sum"}
 newblocks={}
 for bn,b in B.items():
  if bn not in thread:newblocks[bn]=b;continue
  rawparam="original_dims_"+bn
  lines=b.splitlines();lines[0]=lines[0][:-1]+","+rawparam+":u64"+(",sum_original_rank:u64"if bn=="mean_sum"else"")+")"
  term=lines[-1]
  def edge(m):
   d,args=m.groups()
   return d+"("+args+(","if args else"")+rawparam+(",axis_rank"if d=="mean_sum"else"")+")"
  term=re.sub(r"\b("+"|".join(sorted(thread,key=len,reverse=True))+r")\(([^()]*)\)",edge,term);lines[-1]=term
  newblocks[bn]="\n".join(lines)+"\n"
 # mean_sum's existing six arguments are the unchanged tracking dispatcher ABI.
 old=B["mean_sum"];assert old.startswith("block mean_sum(")
 assert old.count("branch sum_is_untracked")==1
 tracked_dispatch=old.replace("block mean_sum(","block real_mean_sum_kind(",1)
 ps=[("rmsd_s","mutbuf"),("rmsd_public","u64"),("rmsd_keep","u64"),("rmsd_input_count","u64"),("rmsd_axis_count","u64"),("rmsd_tracking","u64"),("rmsd_wire","u64"),("rmsd_rank","u64")]
 R=Code();a=R.block("mean_sum",[(n,t)for n,t in ps]);s,pub,keep,inp,count,tracking,wire,rank=a
 untag=R.op("bool","compare.eq",(wire,R.c(0)))
 R.branch(untag,"real_mean_sum_kind",a[:6],"real_mean_dims_raw_start",a)
 a=R.block("real_mean_dims_raw_start",[(n.replace("rmsd_","rmds_"),t)for n,t in ps]);s,pub,keep,inp,count,tracking,wire,rank=a
 rawcount=R.op("u64","bit.and",(R.op("u64","int.shr.checked",(wire,R.c(4))),R.c(7)));z=R.c(0)
 R.jump("real_mean_dims_raw_loop",[s,pub,keep,inp,rawcount,tracking,wire,rank,z])
 lp=ps+[("rmsd_i","u64")]
 a=R.block("real_mean_dims_raw_loop",[(n.replace("rmsd_","rmdl_"),t)for n,t in lp]);s,pub,keep,inp,count,tracking,wire,rank,i=a
 more=R.op("bool","compare.lt",(i,count))
 R.branch(more,"real_mean_dims_raw_write",a,"real_mean_dims_raw_validate",a[:-1])
 a=R.block("real_mean_dims_raw_write",[(n.replace("rmsd_","rmdw_"),t)for n,t in lp]);s,pub,keep,inp,count,tracking,wire,rank,i=a
 ix=R.op("u64","int.mul.checked",(i,R.c(8)));shift=R.op("u64","int.add.checked",(ix,R.c(8)));byte=R.op("u64","bit.and",(R.op("u64","int.shr.checked",(wire,shift)),R.c(255)))
 negative=R.op("bool","compare.ge",(byte,R.c(128)));signed=R.op("u64","select",(negative,R.op("u64","int.sub.wrap",(byte,R.c(256))),byte))
 address=R.op("u64","int.add.checked",(R.c(2048),ix));R.call("putw",s,address,signed);nxt=R.op("u64","int.add.checked",(i,R.c(1)));R.jump("real_mean_dims_raw_loop",a[:-1]+[nxt])
 a=R.block("real_mean_dims_raw_validate",[(n.replace("rmsd_","rmdv_"),t)for n,t in ps]);s,pub,keep,inp,count,tracking,wire,rank=a
 mask=R.call("sd_axis_mask",s,rank,count,R.c(2048));expected=R.op("u64","bit.and",(wire,R.c(15)));same=R.op("bool","compare.eq",(mask,expected));zero=R.c(0);err=R.call("r43_local_getw_scan3920v1_27",s,zero);clear=R.op("bool","compare.eq",(err,zero));ok=R.op("bool","bool.and",(same,clear))
 R.branch(ok,"real_mean_sum_kind",a[:6],"real_mean_dims_raw_fail",[s])
 s,=R.block("real_mean_dims_raw_fail",[("rmdf_s","mutbuf")]);R.call("terror",s,R.c(7));R.jump("mean_cleanup_failed",[s])
 newblocks["mean_sum"]=R.text()+tracked_dispatch
 after=h.replace("entry(mean_start)","entry(real_mean_dims_entry)",1)+C.text()+"".join(newblocks.values())+"end\n"
 return after,{"whole_before":before,"whole_after":after,"threaded_blocks":sorted(thread),"old_untagged_wire_preserved":True,"original_dim_count_and_order_and_signed_u64_preserved":True,"raw_mask_rechecked_with_original_sd_axis_mask":True}


def owned_graph_arity():
 C=Code();s,n=C.block("rg_arity",[("ra_s","mutbuf"),("ra_n","u64")]);G="r43_local_getw_scan3920v1_27"
 p=C.call("dptr",s,n);kind=C.read(s,p,40,G)
 z=C.c(0);one=C.c(1);two=C.c(2);unsupported=C.c((1<<64)-1)
 leaf=C.op("bool","compare.eq",(kind,z));result=C.op("u64","select",(leaf,z,unsupported))
 # These exact original graph contracts are proved in the static scope. Unknown
 # logical arities are not guessed from gradient_parent_count (which uses 2).
 for k in (7,8,18,19,47,MEAN_KIND):
  yes=C.op("bool","compare.eq",(kind,C.c(k)));result=C.op("u64","select",(yes,one,result))
 for k in (1,2,3,4):
  yes=C.op("bool","compare.eq",(kind,C.c(k)));result=C.op("u64","select",(yes,two,result))
 C.term("ret("+result+")")
 return "fn native_f32_graph_arity_r46_v1(ra_s:mutbuf,ra_n:u64) -> (u64) effects(read,write,trap) entry(rg_arity)\n"+C.text()+"end\n"
def graph_lease():
 C=Code();G="r43_local_getw_scan3920v1_27"
 s,n,arity=C.block("rgl_start",[("rgl_s","mutbuf"),("rgl_n","u64"),("rgl_arity","u64")])
 z=C.c(0);err=C.call(G,s,z);clean=C.op("bool","compare.eq",(err,z));limit=C.call(G,s,C.c(8));positive=C.op("bool","compare.gt",(n,z));bounded=C.op("bool","compare.lt",(n,limit));ok=C.op("bool","bool.and",(clean,C.op("bool","bool.and",(positive,bounded))))
 C.branch(ok,"rgl_descriptor",[s,n,arity],"rgl_bad",[s])
 s,n,arity=C.block("rgl_descriptor",[("rgld_s","mutbuf"),("rgld_n","u64"),("rgld_arity","u64")]);p=C.call("dptr",s,n);z=C.c(0);one=C.c(1)
 rank=C.read(s,p,0,G);dtype=C.read(s,p,576,G);live=C.read(s,p,304,G);req=C.read(s,p,32,G)
 checks=[C.op("bool","compare.le",(rank,C.c(4))),C.op("bool","compare.eq",(dtype,z)),C.op("bool","compare.eq",(live,one)),C.op("bool","compare.le",(req,one))]
 ok=checks[0]
 for c in checks[1:]:ok=C.op("bool","bool.and",(ok,c))
 C.branch(ok,"rgl_counters",[s,n,p,arity],"rgl_bad",[s])
 s,n,p,arity=C.block("rgl_counters",[("rglc_s","mutbuf"),("rglc_n","u64"),("rglc_p","u64"),("rglc_arity","u64")])
 refs=C.read(s,p,208,G);leafrefs=C.read(s,p,88,G);kind=C.read(s,p,40,G);limit=C.c(4294967295);z=C.c(0)
 space=C.op("bool","compare.lt",(refs,limit));nonleaf=C.op("bool","compare.ne",(kind,z));leafspace=C.op("bool","compare.lt",(leafrefs,limit))
 ok=C.op("bool","bool.and",(space,C.op("bool","bool.or",(nonleaf,leafspace))))
 C.branch(ok,"rgl_new",[s,n,arity],"rgl_overflow",[s])
 s,n,arity=C.block("rgl_new",[("rgln_s","mutbuf"),("rgln_n","u64"),("rgln_arity","u64")]);z=C.c(0);one=C.c(1)
 holder=C.call("tnew",s,z,z,one);ok=C.op("bool","compare.ne",(holder,z))
 C.branch(ok,"rgl_record",[s,n,holder,arity],"rgl_zero",[])
 s,n,h,arity=C.block("rgl_record",[("rglr_s","mutbuf"),("rglr_n","u64"),("rglr_holder","u64"),("rglr_arity","u64")]);z=C.c(0)
 recorded=C.call("mixed_original_record",s,h,C.c(HOLDER_KIND),n,z);ok=C.op("bool","compare.ne",(recorded,z))
 C.branch(ok,"rgl_capture_flag",[s,n,recorded,arity],"rgl_zero",[])
 s,n,h,arity=C.block("rgl_capture_flag",[("rglcf_s","mutbuf"),("rglcf_n","u64"),("rglcf_h","u64"),("rglcf_arity","u64")])
 hp=C.call("dptr",s,h);flag=C.read(s,hp,72,G);zero=C.c(0);one=C.c(1);enabled=C.op("bool","compare.eq",(flag,one))
 C.branch(enabled,"rgl_publish",[s,h,arity],"rgl_capture_leaf",[s,n,h,arity,hp])
 s,n,h,arity,hp=C.block("rgl_capture_leaf",[("rglcl_s","mutbuf"),("rglcl_n","u64"),("rglcl_h","u64"),("rglcl_arity","u64"),("rglcl_hp","u64")])
 np=C.call("dptr",s,n);kind=C.read(s,np,40,G);zero=C.c(0);leaf=C.op("bool","compare.eq",(kind,zero))
 C.branch(leaf,"rgl_capture_leaf_count",[s,h,arity,hp,np],"rgl_bad",[s])
 s,h,arity,hp,np=C.block("rgl_capture_leaf_count",[("rglcc_s","mutbuf"),("rglcc_h","u64"),("rglcc_arity","u64"),("rglcc_hp","u64"),("rglcc_np","u64")])
 # record_body already retained the genuine raw parent once. If its creation-time
 # requires_grad is now false, add only the captured enabled-edge census entry.
 # This is the same native invariant as history_original_record: 88 counts
 # enabled incoming leaf edges; 208 counts every raw incoming ownership edge.
 leaf_at=C.op("u64","int.add.wrap",(np,C.c(88)));count=C.call(G,s,leaf_at);one=C.c(1)
 C.call("putw",s,leaf_at,C.op("u64","int.add.wrap",(count,one)))
 flag_at=C.op("u64","int.add.wrap",(hp,C.c(72)));C.call("putw",s,flag_at,one)
 C.jump("rgl_publish",[s,h,arity])
 s,h,arity=C.block("rgl_publish",[("rglp_s","mutbuf"),("rglp_holder","u64"),("rglp_arity","u64")]);p=C.call("dptr",s,h);at=C.op("u64","int.add.wrap",(p,C.c(176)));stored=C.call("putw",s,at,arity);public=C.call("publish_tensor",s,h);C.term("ret("+public+")")
 s,=C.block("rgl_bad",[("rglb_s","mutbuf")]);x=C.call("terror",s,C.c(7));C.term("ret("+x+")")
 s,=C.block("rgl_overflow",[("rglo_s","mutbuf")]);x=C.call("terror",s,C.c(8));C.term("ret("+x+")")
 C.block("rgl_zero",[]);z=C.c(0);C.term("ret("+z+")")
 return "fn native_f32_graph_lease_r46_v1(rgl_s:mutbuf,rgl_n:u64,rgl_arity:u64) -> (u64) effects(read,write,trap) entry(rgl_start)\n"+C.text()+"end\n"
def graph_query_blocks():
 C=Code();G="r43_local_getw_scan3920v1_27"
 a=C.block("real_graph_query_entry",[("rq_read","readbuf"),("rq_out","mutbuf"),("rq_s","mutbuf"),("rq_work","mutbuf"),("rq_record","u64"),("rq_reply","u64"),("rq_end","u64")]);r,o,s,w,at,reply,end=a
 floor=C.call(G,s,C.c(8));z=C.c(0);handle=C.call("getr",r,C.op("u64","int.add.wrap",(at,C.c(8))))
 mode=C.call("getr",r,C.op("u64","int.add.wrap",(at,C.c(16))));action=C.call("getr",r,C.op("u64","int.add.wrap",(at,C.c(24))));index=C.call("getr",r,C.op("u64","int.add.wrap",(at,C.c(32))))
 reserved=[C.call("getr",r,C.op("u64","int.add.wrap",(at,C.c(off))))for off in(40,48,56)]
 good=C.op("bool","bool.and",(C.op("bool","compare.eq",(mode,C.c(7))),C.op("bool","compare.le",(action,C.c(1)))))
 for v in reserved:good=C.op("bool","bool.and",(good,C.op("bool","compare.eq",(v,z))))
 op=C.c(96);C.branch(good,"real_graph_query_action",[o,s,reply,op,floor,handle,action,index],"gradfn_unsupported",[o,s,reply,op,floor])
 a=C.block("real_graph_query_action",[("rqa_o","mutbuf"),("rqa_s","mutbuf"),("rqa_reply","u64"),("rqa_op","u64"),("rqa_floor","u64"),("rqa_handle","u64"),("rqa_action","u64"),("rqa_index","u64")]);o,s,reply,op,floor,handle,action,index=a
 z=C.c(0);root=C.op("bool","compare.eq",(action,z))
 C.branch(root,"real_graph_query_root",[o,s,reply,op,floor,handle,index],"real_graph_query_holder",[o,s,reply,op,floor,handle,index])
 base=[("rqr_o","mutbuf"),("rqr_s","mutbuf"),("rqr_reply","u64"),("rqr_op","u64"),("rqr_floor","u64"),("rqr_handle","u64"),("rqr_index","u64")]
 a=C.block("real_graph_query_root",base);o,s,reply,op,floor,handle,index=a;valid=C.op("bool","compare.eq",(index,C.c(0)))
 C.branch(valid,"real_graph_query_root_lookup",a[:-1],"gradfn_unsupported",[o,s,reply,op,floor])
 a=C.block("real_graph_query_root_lookup",[(n.replace("rqr_","rql_"),t)for n,t in base[:-1]]);o,s,reply,op,floor,handle=a
 n=C.call("publicinspect_lookup_v1",s,handle,C.c(96),C.c(5));z=C.c(0);ok=C.op("bool","compare.ne",(n,z))
 C.branch(ok,"real_graph_query_root_kind",[o,s,reply,op,floor,n],"gradfn_none",[o,s,reply,op,floor])
 a=C.block("real_graph_query_root_kind",[("rqrk_o","mutbuf"),("rqrk_s","mutbuf"),("rqrk_reply","u64"),("rqrk_op","u64"),("rqrk_floor","u64"),("rqrk_n","u64")]);o,s,reply,op,floor,n=a
 p=C.call("dptr",s,n);kind=C.read(s,p,40,G);isleaf=C.op("bool","compare.eq",(kind,C.c(0)))
 C.branch(isleaf,"gradfn_none",[o,s,reply,op,floor],"real_graph_query_target",a)
 a=C.block("real_graph_query_holder",[(n.replace("rqr_","rqh_"),t)for n,t in base]);o,s,reply,op,floor,handle,index=a
 h=C.call("publicinspect_lookup_v1",s,handle,C.c(96),C.c(5));z=C.c(0);ok=C.op("bool","compare.ne",(h,z))
 C.branch(ok,"real_graph_query_holder_kind",[o,s,reply,op,floor,h,index],"gradfn_unsupported",[o,s,reply,op,floor])
 a=C.block("real_graph_query_holder_kind",[("rqhk_o","mutbuf"),("rqhk_s","mutbuf"),("rqhk_reply","u64"),("rqhk_op","u64"),("rqhk_floor","u64"),("rqhk_h","u64"),("rqhk_i","u64")]);o,s,reply,op,floor,h,index=a
 p=C.call("dptr",s,h);kind=C.read(s,p,40,G);ok=C.op("bool","compare.eq",(kind,C.c(HOLDER_KIND)))
 C.branch(ok,"real_graph_query_held",[o,s,reply,op,floor,h,index],"gradfn_unsupported",[o,s,reply,op,floor])
 a=C.block("real_graph_query_held",[("rqhld_o","mutbuf"),("rqhld_s","mutbuf"),("rqhld_reply","u64"),("rqhld_op","u64"),("rqhld_floor","u64"),("rqhld_h","u64"),("rqhld_i","u64")]);o,s,reply,op,floor,h,index=a
 z=C.c(0);n=C.call("gradient_parent_at",s,h,z);ok=C.op("bool","compare.ne",(n,z))
 C.branch(ok,"real_graph_query_edge_bound",[o,s,reply,op,floor,n,index,h],"gradfn_unsupported",[o,s,reply,op,floor])
 a=C.block("real_graph_query_edge_bound",[("rqeb_o","mutbuf"),("rqeb_s","mutbuf"),("rqeb_reply","u64"),("rqeb_op","u64"),("rqeb_floor","u64"),("rqeb_n","u64"),("rqeb_i","u64"),("rqeb_h","u64")]);o,s,reply,op,floor,n,index,h=a
 hp=C.call("dptr",s,h);arity=C.read(s,hp,176,G);known=C.op("bool","compare.ne",(arity,C.c((1<<64)-1)));bounded=C.op("bool","compare.lt",(index,arity));ok=C.op("bool","bool.and",(known,bounded))
 C.branch(ok,"real_graph_query_edge",a[:-1],"gradfn_unsupported",[o,s,reply,op,floor])
 a=C.block("real_graph_query_edge",[("rqe_o","mutbuf"),("rqe_s","mutbuf"),("rqe_reply","u64"),("rqe_op","u64"),("rqe_floor","u64"),("rqe_n","u64"),("rqe_i","u64")]);o,s,reply,op,floor,n,index=a
 target=C.call("gradient_parent_at",s,n,index);z=C.c(0);ok=C.op("bool","compare.ne",(target,z))
 C.branch(ok,"real_graph_query_target",[o,s,reply,op,floor,target],"gradfn_none",[o,s,reply,op,floor])
 a=C.block("real_graph_query_target",[("rqt_o","mutbuf"),("rqt_s","mutbuf"),("rqt_reply","u64"),("rqt_op","u64"),("rqt_floor","u64"),("rqt_n","u64")]);o,s,reply,op,floor,n=a
 p=C.call("dptr",s,n);rank=C.read(s,p,0,G);dtype=C.read(s,p,576,G);live=C.read(s,p,304,G);z=C.c(0);one=C.c(1)
 yes=C.op("bool","bool.and",(C.op("bool","compare.le",(rank,C.c(4))),C.op("bool","compare.eq",(dtype,z))))
 yes=C.op("bool","bool.and",(yes,C.op("bool","compare.eq",(live,one))))
 C.branch(yes,"gradfn_read",a,"gradfn_unsupported",[o,s,reply,op,floor])
 return C.text()

def graph_metadata_validate():
 C=Code();a=C.block("gradfn_metadata_validate",[("gmv_out","mutbuf"),("gmv_s","mutbuf"),("gmv_reply","u64"),("gmv_floor","u64"),("gmv_node","u64"),("gmv_kind","u64"),("gmv_rank","u64"),("gmv_dtype","u64"),("gmv_birth","u64"),("gmv_epoch","u64"),("gmv_origin","u64"),("gmv_clock","u64")]);o,s,reply,floor,n,kind,rank,dtype,birth,epoch,origin,clock=a;G="r43_local_getw_scan3920v1_27"
 op=C.c(96);z=C.c(0);rankok=C.op("bool","compare.le",(rank,C.c(4)));dtypeok=C.op("bool","compare.eq",(dtype,z))
 bp=C.op("bool","compare.gt",(birth,z));bb=C.op("bool","compare.le",(birth,clock));birthok=C.op("bool","bool.and",(bp,bb))
 fresh=C.op("bool","compare.eq",(epoch,z));after=C.op("bool","compare.gt",(epoch,birth));bounded=C.op("bool","compare.le",(epoch,clock))
 p=C.call("dptr",s,n);row=C.read(s,p,240,G);snapshot=C.op("bool","compare.eq",(row,z));ep=C.op("bool","compare.gt",(epoch,z))
 history=C.op("bool","bool.and",(snapshot,ep));progress=C.op("bool","bool.or",(after,history));rebased=C.op("bool","bool.and",(after,bounded));epochok=C.op("bool","bool.or",(fresh,C.op("bool","bool.and",(progress,bounded))))
 valid=C.op("bool","bool.and",(C.op("bool","bool.and",(rankok,dtypeok)),C.op("bool","bool.and",(birthok,epochok))))
 effective=C.op("u64","select",(fresh,birth,epoch))
 C.branch(valid,"real_graph_class_gate",[o,s,reply,op,floor,n,birth,effective,kind,dtype,origin,rebased,rank],"gradfn_unsupported",[o,s,reply,op,floor])
 a=C.block("real_graph_class_gate",[("rgc_out","mutbuf"),("rgc_s","mutbuf"),("rgc_reply","u64"),("rgc_op","u64"),("rgc_floor","u64"),("rgc_node","u64"),("rgc_birth","u64"),("rgc_epoch","u64"),("rgc_kind","u64"),("rgc_dtype","u64"),("rgc_origin","u64"),("rgc_rebased","bool"),("rgc_rank","u64")]);o,s,reply,op,floor,n,birth,epoch,kind,dtype,origin,rebased,rank=a
 z=C.c(0);klass=z;prov=z
 for k,v in ((0,49),(8,47),(19,48),(MEAN_KIND,48),(18,11),(47,11)):
  yes=C.op("bool","compare.eq",(kind,C.c(k)));klass=C.op("u64","select",(yes,C.c(v),klass));prov=C.op("u64","select",(yes,C.c(k or 1),prov))
 selected=C.op("bool","compare.ne",(klass,z))
 C.branch(selected,"gradfn_classified",[o,s,reply,op,floor,n,birth,epoch,kind,klass,prov],"gradfn_nll_gate_r46",a)
 return C.text()
def graph_payload_blocks():
 C=Code();G="r43_local_getw_scan3920v1_27"
 ps=[("gp_out","mutbuf"),("gp_s","mutbuf"),("gp_reply","u64"),("gp_op","u64"),("gp_floor","u64"),("gp_node","u64"),("gp_birth","u64"),("gp_epoch","u64"),("gp_kind","u64"),("gp_class","u64"),("gp_prov","u64")]
 a=C.block("gradfn_payload",ps);o,s,reply,op,floor,n,birth,epoch,kind,klass,prov=a
 lu=C.op("usize","buffer.len",(o,));ln=C.op("u64","int.cast",(lu,),{"mode":"wrap"});start=C.op("bool","compare.le",(reply,ln));remain=C.op("u64","int.sub.wrap",(ln,reply));space=C.op("bool","compare.le",(C.c(112),remain));ok=C.op("bool","bool.and",(start,space))
 C.branch(ok,"real_graph_payload_lease",a,"gradfn_capacity_error",[o,s,reply,op,floor])
 a=C.block("real_graph_payload_lease",[(n.replace("gp_","rpl_"),t)for n,t in ps]);o,s,reply,op,floor,n,birth,epoch,kind,klass,prov=a
 raw_arity=C.call("native_f32_graph_arity_r46_v1",s,n);allowed=C.op("bool","compare.eq",(klass,C.c(49)))
 for v in (5,6,7,11,13,14,47,48):
  allowed=C.op("bool","bool.or",(allowed,C.op("bool","compare.eq",(klass,C.c(v)))))
 arity=C.op("u64","select",(allowed,raw_arity,C.c((1<<64)-1)))
 p=C.call("dptr",s,n);m0=C.read(s,p,176,G);m1=C.read(s,p,184,G)
 tagged=C.op("bool","compare.eq",(kind,C.c(MEAN_KIND)));z=C.c(0)
 packed0=C.op("u64","select",(tagged,m0,z));packed1=C.op("u64","select",(tagged,m1,z))
 holder=C.call("native_f32_graph_lease_r46_v1",s,n,arity);held=C.op("bool","compare.ne",(holder,z))
 C.branch(held,"gradfn_write",a+[holder,arity,packed0,packed1],"gradfn_none",[o,s,reply,op,floor])
 ps2=ps+[("gp_holder","u64"),("gp_arity","u64"),("gp_meta0","u64"),("gp_meta1","u64")]
 a=C.block("gradfn_write",[(n.replace("gp_","gw_"),t)for n,t in ps2]);z=C.c(0);C.jump("gradfn_write_loop",a+[z])
 ps3=ps2+[("gp_index","u64")]
 a=C.block("gradfn_write_loop",[(n.replace("gp_","gwl_"),t)for n,t in ps3]);o,s,reply,op,floor,n,birth,epoch,kind,klass,prov,holder,arity,m0,m1,index=a
 more=C.op("bool","compare.lt",(index,C.c(10)))
 C.branch(more,"gradfn_write_word",a,"gradfn_write_done",[o,s,reply,op,floor,klass])
 a=C.block("gradfn_write_word",[(n.replace("gp_","gww_"),t)for n,t in ps3]);o,s,reply,op,floor,n,birth,epoch,kind,klass,prov,holder,arity,m0,m1,index=a
 value=C.c(2)
 for i,v in enumerate((holder,n,birth,epoch,kind,prov,arity,m0,m1),1):
  at=C.op("bool","compare.eq",(index,C.c(i)));value=C.op("u64","select",(at,v,value))
 offset=C.op("u64","int.mul.wrap",(index,C.c(8)));address=C.op("u64","int.add.wrap",(reply,C.op("u64","int.add.wrap",(C.c(32),offset))));done=C.call("putw",o,address,value)
 nxt=C.op("u64","int.add.wrap",(index,C.c(1)));C.jump("gradfn_write_loop",a[:-1]+[nxt])
 a=C.block("gradfn_write_done",[("gwd_out","mutbuf"),("gwd_s","mutbuf"),("gwd_reply","u64"),("gwd_op","u64"),("gwd_floor","u64"),("gwd_class","u64")]);o,s,reply,op,floor,klass=a
 size=C.c(80);C.jump("b84",[o,s,reply,op,klass,size,floor]);return C.text()
def make_owned_graph_query(before):
 h,B=split(before);names=set();todo=["gradfn_read"]
 while todo:
  n=todo.pop()
  if n in names:continue
  names.add(n)
  for d in re.findall(r"\b([A-Za-z0-9_]+)\(",B[n].splitlines()[-1]):
   if d in B:todo.append(d)
 assert {"gradfn_payload","b84","b90"}<=names
 selected={n:b for n,b in B.items()if n in names};unchanged={}
 selected["gradfn_leaf"]=selected["gradfn_leaf"].replace("  branch gl_none ", "  gl_not_leaf:bool = compare.ne(gl_kind,gl_zero)\n  gl_currently_untracked_nonleaf:bool = bool.and(gl_untracked,gl_not_leaf)\n  branch gl_currently_untracked_nonleaf ",1)
 selected["gradfn_metadata_validate"]=graph_metadata_validate()
 replacement={"gradfn_payload","gradfn_write","gradfn_write_loop","gradfn_write_word","gradfn_write_done"}
 body=graph_query_blocks()
 for n,b in selected.items():
  if n in replacement:
   if n=="gradfn_payload":body+=graph_payload_blocks()
  else:body+=b
  if b==B[n]and n not in replacement:unchanged[n]=b
 text="fn native_f32_owned_graph_query_r46_v1(rq_read:readbuf,rq_out:mutbuf,rq_s:mutbuf,rq_work:mutbuf,rq_record:u64,rq_reply:u64,rq_end:u64) -> (u64) effects(read,write,trap) entry(real_graph_query_entry)\n"+body+"end\n"
 return text,{"original_classification_whole_blocks":{n:B[n]for n in selected},"unchanged_original_blocks":unchanged,"own_F32_rank4_entry":True,"logical_identity":"history_order = epoch when nonzero else birth; an actual original history snapshot has row240=0 and may have epoch<birth; holder graph edge is rebound by original history_rebind_captured_edges","known_next_functions_arity_kinds":[0,1,2,3,4,7,8,18,19,47,MEAN_KIND],"other_classified_nodes":"real held Node, traversal explicitly unsupported (UINT64_MAX); no arity guessed"}
def modify_inspection_dispatch(before):
 h,B=split(before);C=Code();p=[tuple(x.split(":"))for x in h[h.index("(")+1:h.index(")")].split(",")];a=C.block("real_graph_dispatch",p);r,o,s,w,at,reply,end=a
 opcode=C.call("getr",r,at);mode=C.call("getr",r,C.op("u64","int.add.wrap",(at,C.c(16))))
 yes=C.op("bool","bool.and",(C.op("bool","compare.eq",(opcode,C.c(96))),C.op("bool","compare.eq",(mode,C.c(7)))))
 C.branch(yes,"real_graph_dispatch_call",a,"b0",a)
 a=C.block("real_graph_dispatch_call",[(n.replace("rig_","rigc_"),t)for n,t in p]);result=C.call("native_f32_owned_graph_query_r46_v1",*a);C.term("ret("+result+")")
 return h.replace("entry(b0)","entry(real_graph_dispatch)",1)+C.text()+"".join(B.values())+"end\n"
def modify_frame(before):
 e=[];old="  io_mode_valid:bool = bool.or(io_prior_inspection,io_physical_selected)\n"
 new='  real_graph_query_mode:u64 = const() {"value":7}\n  real_graph_query_selected:bool = compare.eq(io_mode,real_graph_query_mode)\n  real_graph_prior_modes:bool = bool.or(io_prior_inspection,io_physical_selected)\n  io_mode_valid:bool = bool.or(real_graph_prior_modes,real_graph_query_selected)\n'
 return change(before,old,new,e),e


def client_changes(tensor,native):
 edits=[];nedits=[]
 old='    __slots__ = ("_identity", "_description", "__weakref__")\n'
 new='    __slots__ = ("_identity", "_description", "_session", "_lease", "_arity", "_saved_words", "_variable", "_finalizer", "__weakref__")\n'
 tensor=change(tensor,old,new,edits)
 old='    def __init__(self, identity, description, *, _key=None):\n'
 new='    def __init__(self, identity, description, *, _key=None, _session=None,\n                 _lease=None, _arity=None, _saved_words=None):\n'
 tensor=change(tensor,old,new,edits)
 old='        object.__setattr__(self, "_description", description)\n'
 new=old+'''        object.__setattr__(self, "_session", _session)
        object.__setattr__(self, "_lease", _lease)
        object.__setattr__(self, "_arity", _arity)
        object.__setattr__(self, "_saved_words", _saved_words)
        object.__setattr__(self, "_variable", None)
        object.__setattr__(self, "_finalizer",
                           None if _lease is None else weakref.finalize(
                               self, _release_native_graph_lease, _session, _lease))
'''
 tensor=change(tensor,old,new,edits)
 old='class TransposeBackward0(_NativeGradNode):\n'
 new='''    @property
    def next_functions(self):
        """Read each actual native parent edge through an owned graph reference."""
        session = self._session
        if session is None or self._lease is None:
            raise NotImplementedError("this inspection ABI does not own native graph edges")
        if self._arity is None:
            raise NotImplementedError("this native operator has no admitted logical edge schema")
        with session._gate:
            if session.closed:
                raise ProtocolError("the native autograd Node session has been closed")
            return tuple((_native_owned_grad_node(
                session, session.native.command(96, self._lease, 7, 1, index)), 0)
                         for index in range(self._arity))

    def _mean_saved_metadata(self):
        if self._description[1] != 63324 or self._saved_words is None:
            raise AttributeError("this native Node has no multidimensional mean saved metadata")
        low, high = self._saved_words
        rank = (low >> 57) & 7
        if rank > 4 or high >> 56:
            raise ProtocolError("invalid native mean metadata")
        sizes4 = (low & 524287, (low >> 19) & 524287,
                  (low >> 38) & 524287, high & 524287)
        if any(x > 262144 for x in sizes4) or any(sizes4[rank:]):
            raise ProtocolError("invalid native mean saved sizes")
        count = (high >> 21) & 7
        if count > 5:
            raise ProtocolError("invalid native mean saved dimensions")
        if count == 5:
            dims = None
        else:
            # Preserve the pinned Linux64 OptionalArray<int64_t> public getter:
            # PyLong_FromUnsignedLong((uint64_t) prop[i]).
            raw = tuple((high >> (24 + 8 * i)) & 255 for i in range(count))
            dims = tuple((x if x < 128 else x - 256) & ((1 << 64) - 1) for x in raw)
        return sizes4[:rank], dims, bool((high >> 19) & 1)

    @property
    def _saved_self_sym_sizes(self):
        return self._mean_saved_metadata()[0]

    @property
    def _saved_self_sym_numel(self):
        return math.prod(self._mean_saved_metadata()[0])

    @property
    def _saved_dim(self):
        return self._mean_saved_metadata()[1]

    @property
    def _saved_keepdim(self):
        return self._mean_saved_metadata()[2]


def _release_native_graph_lease(session, handle):
    with session._gate:
        if not session.closed:
            session._release_owned_public_reference(handle)


class MeanBackward0(_NativeGradNode):
    __slots__ = ()


class MeanBackward1(_NativeGradNode):
    __slots__ = ()


class AccumulateGrad(_NativeGradNode):
    __slots__ = ()

    @property
    def variable(self):
        session = self._session
        if session is None or self._lease is None:
            raise ProtocolError("the native accumulator has no owned parent")
        with session._gate:
            if session.closed:
                raise ProtocolError("the native accumulator session has been closed")
            cached_variable = self._variable
            if cached_variable is not None and not cached_variable._released:
                return cached_variable
            row = session.native.command(117, self._lease, 0)
            cached = session._tensors.get(row.value)
            result = session._wrap(row)
            if cached is result:
                session._release_owned_public_reference(row.value)
            else:
                result._graph_variable_finalizer = weakref.finalize(
                    result, _release_native_graph_lease, session, row.value)
            object.__setattr__(self, "_variable", result)
            return result


class TransposeBackward0(_NativeGradNode):
'''
 tensor=change(tensor,old,new,edits)
 old='    26: HardswishBackward0,\n'
 new=old+'    47: MeanBackward0,\n    48: MeanBackward1,\n    49: AccumulateGrad,\n'
 tensor=change(tensor,old,new,edits)
 old='class TensorSession:\n'
 new='''def _native_owned_grad_node(session, row):
    if row.value == 0:
        if row.payload:
            raise ProtocolError("native empty Node returned a payload")
        return None
    node_type = _GRAD_NODE_TYPES.get(row.value)
    if node_type is None or len(row.payload) != 80:
        raise ProtocolError("invalid owned native Node result")
    abi, lease, node, birth, logical, kind, provenance, arity, m0, m1 = struct.unpack(
        "<10Q", row.payload)
    if abi != 2 or not lease or not lease >> 32 or (lease >> 24) & 255 != 1:
        raise ProtocolError("invalid native Node lease")
    retained = False
    try:
        if not node or not birth or not logical or not provenance:
            raise ProtocolError("invalid owned native Node identity")
        if (kind == 0) != (row.value == 49):
            raise ProtocolError("invalid native accumulator classification")
        if arity not in (0, 1, 2, (1 << 64) - 1):
            raise ProtocolError("invalid native Node logical arity")
        if kind != 63324 and (m0 or m1):
            raise ProtocolError("unexpected native saved metadata")
        identity = ("owned-native-node", logical)
        description = (row.value, kind, provenance)
        logical_arity = None if arity == (1 << 64) - 1 else arity
        saved = (m0, m1) if kind == 63324 else None
        result = session._grad_nodes.get(identity)
        if result is None:
            result = node_type(identity, description, _key=_TOKEN, _session=session,
                               _lease=lease, _arity=logical_arity, _saved_words=saved)
            retained = True
            if node_type is AccumulateGrad:
                result.variable  # Resolve and own only the actual leaf wrapper.
            session._grad_nodes[identity] = result
        elif (type(result) is not node_type or result._description != description
              or result._arity != logical_arity or result._saved_words != saved):
            raise ProtocolError("native Node identity changed without a new generation")
        return result
    finally:
        if not retained:
            session._release_owned_public_reference(lease)


class TensorSession:
'''
 tensor=change(tensor,old,new,edits)
 old='                row = self._session.native.command(96, handle, 5)\n'
 new='''                physical = self._metadata_native(physical=True)
                owned = physical.dtype is float32 and len(physical.shape) <= 4
                row = self._session.native.command(96, handle, 7 if owned else 5)
'''
 tensor=change(tensor,old,new,edits)
 old='            return _native_grad_node(self._session, row)\n'
 new='            return (_native_owned_grad_node(self._session, row) if owned\n                    else _native_grad_node(self._session, row))\n'
 tensor=change(tensor,old,new,edits)
 old='''                # This private suboperation keeps the existing single-axis protocol unchanged.
                return wrap_result(self._session.native.command(
                    20, 1296384334, handle, mask, keep))
'''
 new='''                # Retain original signed/order metadata separately from normalized mask.
                raw_axes = tuple(int(axis) if isinstance(axis, bool)
                                 else _integer(axis, "dim") for axis in dim)
                packed = (1 << 63) | mask | (len(raw_axes) << 4)
                for index, axis in enumerate(raw_axes):
                    packed |= (axis & 255) << (8 + 8 * index)
                return wrap_result(self._session.native.command(
                    20, 1296384334, handle, packed, keep))
'''
 tensor=change(tensor,old,new,edits)
 old='in (2, 4, 5, 6)'
 assert native.count(old)==1,native.count(old)
 native=change(native,old,'in (2, 4, 5, 6, 7)',nedits)
 old='    __slots__ = ("_session", "_handle", "_released", "_rankn", "_native_selfmul_partial_backward", "_native_reduction_dtype", "_native_normalization_cast_backward", "__weakref__")\n'
 new=old.replace('"_released",', '"_released", "_graph_variable_finalizer",',1)
 tensor=change(tensor,old,new,edits)
 old='        self._session, self._handle, self._released = session, handle, False\n'
 new=old+'        self._graph_variable_finalizer = None\n'
 tensor=change(tensor,old,new,edits)
 old='            if row.value != 1 or row.payload:\n                raise ProtocolError("native Tensor release did not succeed")\n            self._released = True\n'
 new=old+'            if self._graph_variable_finalizer is not None:\n                self._graph_variable_finalizer.detach()\n                self._graph_variable_finalizer = None\n'
 tensor=change(tensor,old,new,edits)
 ast.parse(tensor);ast.parse(native)
 return tensor,native,{"tensor":edits,"native":nedits}


def apply_all(bodies,tensor,native):
 changes={};records={};added={}
 n="f32_multiaxis_reduce_nograd_r46_v1"
 inter,records["forward_record_and_divide"]=forward(bodies[n])
 changes[n],records["original_dimensions"]=preserve_original_dimensions(inter)
 n="sd_backward";changes[n],records["backward"]=backward(bodies[n])
 for n in("leaky_relu_previous_apply_node","triangle60011_previous_partial_check_node"):
  changes[n],records[n]=modify_dispatch(bodies[n],n)
 n="publicinspect_typed_dispatch_v1";changes[n]=modify_inspection_dispatch(bodies[n])
 n="publicinspect_frame_v1";changes[n],records[n]=modify_frame(bodies[n])
 added["sd_mean_tensor_r46_v1"]=make_mean_sum(bodies["sd_sum_tensor"])
 added["native_f32_graph_arity_r46_v1"]=owned_graph_arity()
 added["native_f32_graph_lease_r46_v1"]=graph_lease()
 added["native_f32_owned_graph_query_r46_v1"],records["graph_query"]=make_owned_graph_query(bodies["publicinspect_typed_body_v1"])
 tensor_after,native_after,records["client"]=client_changes(tensor,native)
 return changes,added,tensor_after,native_after,records
