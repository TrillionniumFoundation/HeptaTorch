import copy,hashlib,json,re
MASK=(1<<64)-1
HELPER="nll_saved_constant_fields32_r46_v1"
EXPECTED={
"nll_saved_failure_owner32_r46_v1":"a5a3b3a74b0477278a661e014d582a311832bc3abff005b53ee148f2113f9eea",
"nll_saved_metadata32_r46_v1":"98c258a134305ef8542a40020f5d57403d6ba059a786eb8ef7f62936686bbc77",
"nll_saved_private_logsoftmax_header32_r46_v1":"d727a24ab881f0be7fc6b2fdd5f8515d9b61d2fd81703031217678fb6aff7d93"}
TABLES={
"metadata":[[48,0],[56,0],[72,0],[80,0],[280,0],[288,0],[296,0],[328,0]],
"owner":[[32,1],[72,1],[80,0],[328,0],[584,0],[664,0]],
"private":[[304,1],[576,0],[40,21],[32,1],[72,1],[56,0],[80,0],[88,0],[200,0],[232,0],[240,0],[280,0],[288,0],[312,0],[328,0],[400,0],[584,0],[600,0],[632,0]]}
def packed(rows):
 words=[0,0,0,0]
 for i,(off,val)in enumerate(rows):
  assert off%8==0 and 0<=off//8<128 and 0<=val<32 and i<20
  words[i//5]|=(off//8+128*val)<<(12*(i%5))
 return words
def c(name,val):return "  "+name+':u64 = const() {"value":'+str(val)+"}\n"
def setup(prefix,which,buf,ptr,initial=None):
 words=packed(TABLES[which]);z=c(prefix+"_count",len(TABLES[which]))
 for i,w in enumerate(words):z+=c(prefix+"_w"+str(i),w)
 if initial is None:z+="  "+prefix+"_initial:bool = compare.eq("+prefix+"_count,"+prefix+"_count)\n";initial=prefix+"_initial"
 args=",".join([buf,ptr,prefix+"_count",*[prefix+"_w"+str(i)for i in range(4)],initial])
 return z+"  "+prefix+'_ok:bool = call('+args+') {"function":"'+HELPER+'"}\n'
def helper():
 return '''fn nll_saved_constant_fields32_r46_v1(s:mutbuf,p:u64,count:u64,w0:u64,w1:u64,w2:u64,w3:u64,initial:bool) -> (bool) effects(read,write,trap) entry(start)
block start(s:mutbuf,p:u64,count:u64,w0:u64,w1:u64,w2:u64,w3:u64,initial:bool)
  first:u64 = const() {"value":0}
  jump fields(s,p,count,w0,w1,w2,w3,first,initial)
block fields(ks:mutbuf,kp:u64,kcount:u64,kw0:u64,kw1:u64,kw2:u64,kw3:u64,ki:u64,kok:bool)
  more:bool = compare.lt(ki,kcount)
  branch more field(ks,kp,kcount,kw0,kw1,kw2,kw3,ki,kok) done(kok)
block field(js:mutbuf,jp:u64,jcount:u64,jw0:u64,jw1:u64,jw2:u64,jw3:u64,ji:u64,jok:bool)
  five:u64 = const() {"value":5}
  group:u64 = int.div.checked(ji,five)
  lane:u64 = int.rem.checked(ji,five)
  zero:u64 = const() {"value":0}
  one:u64 = const() {"value":1}
  two:u64 = const() {"value":2}
  g0:bool = compare.eq(group,zero)
  g1:bool = compare.eq(group,one)
  g2:bool = compare.eq(group,two)
  word23:u64 = select(g2,jw2,jw3)
  word123:u64 = select(g1,jw1,word23)
  word:u64 = select(g0,jw0,word123)
  twelve:u64 = const() {"value":12}
  shift:u64 = int.mul.wrap(lane,twelve)
  shifted:u64 = int.shr.checked(word,shift)
  mask:u64 = const() {"value":4095}
  pair:u64 = bit.and(shifted,mask)
  indexmask:u64 = const() {"value":127}
  index:u64 = bit.and(pair,indexmask)
  eight:u64 = const() {"value":8}
  offset:u64 = int.mul.wrap(index,eight)
  at:u64 = int.add.wrap(jp,offset)
  value:u64 = call(js,at) {"function":"getw"}
  seven:u64 = const() {"value":7}
  expected:u64 = int.shr.checked(pair,seven)
  matches:bool = compare.eq(value,expected)
  ok:bool = bool.and(jok,matches)
  next:u64 = int.add.wrap(ji,one)
  jump fields(js,jp,jcount,jw0,jw1,jw2,jw3,next,ok)
block done(result:bool)
  ret(result)
end
'''
def once(text,old,new):
 assert text.count(old)==1,(old[:100],text.count(old));return text.replace(old,new,1)
def blocks(text):
 h,tail=text.split("\nblock ",1);tail="block "+tail;assert tail.endswith("end\n")
 out={}
 for part in re.split(r"(?=^block )",tail[:-4],flags=re.M):
  if not part:continue
  lines=part.splitlines();m=re.fullmatch(r"block (\w+)\(([^()]*)\)",lines[0]);assert m
  assert m[1]not in out
  params=[tuple(x.split(":"))for x in m[2].split(",")]if m[2]else[]
  out[m[1]]={"params":params,"lines":lines,"text":part}
 return h,out
def transform(before):
 assert set(before)==set(EXPECTED)
 for name,text in before.items():assert hashlib.sha256(text.encode()).hexdigest()==EXPECTED[name]
 after=dict(before);deltas={}
 name="nll_saved_metadata32_r46_v1";old=before[name];start=old.index('  nv21:u64 = const() {"value":0}\n');end=old.index('  nv54:u64 = const() {"value":0}\n',start)
 made=old[:start]+setup("nll_meta_fields","metadata","vs_s","vs_pointer")+old[end:]
 made=once(made,'  nv64:u64 = const() {"value":0}\n  nv65:bool = compare.eq(nv53,nv64)\n',"")
 made=once(made,"  nv72:bool = bool.and(nv71,nv65)\n","  nv72:bool = bool.and(nv71,nll_meta_fields_ok)\n")
 after[name]=made;deltas[name]={"blocks":["view_state"]}
 name="nll_saved_failure_owner32_r46_v1";old=before[name];start=old.index('  nv54:u64 = const() {"value":32}\n');end=old.index('  nv72:u64 = const() {"value":0}\n',start)
 made=old[:start]+setup("nll_parent_fields","owner","ps","pp")+old[end:]
 start=made.index('  nv78:u64 = const() {"value":1}\n');end=made.index('  nv90:u64 = const() {"value":17179869184}\n',start);made=made[:start]+made[end:]
 start=made.index("  nv101:bool = bool.and(nv100,nv79)\n");end=made.index("  nv107:bool = bool.and(nv106,nv91)\n",start)
 made=made[:start]+"  nv101:bool = bool.and(nv100,nll_parent_fields_ok)\n"+made[end:]
 made=once(made,"  nv107:bool = bool.and(nv106,nv91)\n","  nv107:bool = bool.and(nv101,nv91)\n")
 after[name]=made;deltas[name]={"blocks":["parents"]}
 name="nll_saved_private_logsoftmax_header32_r46_v1";old=before[name];bh,bb=blocks(old)
 made=once(old,"  jump constant_fields(hs,hn,he,nhp,nhr,nhzero,nhrankok)\n",setup("nll_private_fields","private","hs","nhp","nhrankok")+"  jump identity(hs,hn,he,nhp,nhr,nll_private_fields_ok)\n")
 for block in ("constant_fields","constant_field"):made=once(made,bb[block]["text"],"")
 after[name]=made;deltas[name]={"blocks":["header","constant_fields","constant_field"]}
 for name in before:
  bh,bb=blocks(before[name]);ah,ab=blocks(after[name]);assert bh==ah
  changed=set(deltas[name]["blocks"]);assert [n for n in bb if n not in changed]==[n for n in ab if n not in changed]
  for bn in bb:
   if bn not in changed:assert bb[bn]["text"]==ab[bn]["text"]
  deltas[name].update(whole_before=before[name],whole_after=after[name],before_blocks={n:bb[n]["text"]for n in changed},after_blocks={n:ab[n]["text"]for n in changed if n in ab})
  restored=after[name]
  if name!="nll_saved_private_logsoftmax_header32_r46_v1":
   bn=deltas[name]["blocks"][0];restored=once(restored,ab[bn]["text"],bb[bn]["text"])
  else:restored=once(restored,ab["header"]["text"],bb["header"]["text"]+bb["constant_fields"]["text"]+bb["constant_field"]["text"])
  assert restored==before[name]
 return after,{HELPER:helper()},deltas

class Model:
 def __init__(self):self.nodes=[];self.keys={};self.values={};self.checked=[]
 def node(self,v):
  key=json.dumps(v,sort_keys=True,separators=(",",":"))
  if key not in self.keys:self.keys[key]=len(self.nodes);self.nodes.append(v)
  return self.keys[key]
 def const(self,ty,v):
  assert (ty=="u64"and type(v)is int and 0<=v<=MASK)or(ty=="bool"and type(v)is bool)
  n=self.node(["constant",ty,v]);self.values[n]=(ty,v);return n
 def logical(self,op,args):
  assert op in("bool.and","bool.or")
  identity=op=="bool.and";out=[]
  for a in args:
   if a in self.values:
    assert self.values[a][0]=="bool"
    if self.values[a][1]!=identity:return self.const("bool",not identity)
    continue
   n=self.nodes[a]
   out.extend(n[2]if n[:2]==["logical",op]else[a])
  out=sorted(set(out))
  if not out:return self.const("bool",identity)
  if len(out)==1:return out[0]
  return self.node(["logical",op,out])
 def op(self,op,ty,args,attrs):
  assert attrs=={}
  v=[self.values.get(a)for a in args]
  if op in("int.div.checked","int.rem.checked","int.shr.checked"):
   assert len(v)==2 and all(x is not None and x[0]=="u64"for x in v),(op,v)
   x,y=[a[1]for a in v]
   if op=="int.div.checked":assert y!=0;z=x//y
   elif op=="int.rem.checked":assert y!=0;z=x%y
   else:assert y<64;z=x>>y
   self.checked.append({"op":op,"operands":[x,y],"result":z,"total_under_closed_loop_index":True})
   return self.const(ty,z)
  if op in("bool.and","bool.or"):return self.logical(op,args)
  if op=="bool.not"and v[0]is not None:return self.const("bool",not v[0][1])
  if op.startswith("compare."):
   assert len(args)==2
   if args[0]==args[1]:return self.const("bool",op in("compare.eq","compare.le","compare.ge"))
   if all(x is not None for x in v):
    assert v[0][0]==v[1][0];a,b=[x[1]for x in v]
    z={"compare.eq":lambda:a==b,"compare.ne":lambda:a!=b,"compare.lt":lambda:a<b,"compare.le":lambda:a<=b,"compare.gt":lambda:a>b,"compare.ge":lambda:a>=b}[op]()
    return self.const("bool",z)
   if op=="compare.eq":
    zero=self.const("u64",0)
    other=args[1]if args[0]==zero else args[0]if args[1]==zero else None
    if other is not None:
     n=self.nodes[other]
     if n[0]=="bitwise_or":return self.logical("bool.and",[self.op("compare.eq","bool",[a,zero],{})for a in n[1]])
   return self.node(["pure",op,ty,args])
  if op=="select":
   if v[0]is not None:assert v[0][0]=="bool";return args[1]if v[0][1]else args[2]
   if args[1]==args[2]:return args[1]
  if ty=="u64":
   if len(args)==2 and all(x is not None for x in v):
    assert all(x[0]=="u64"for x in v);a,b=[x[1]for x in v]
    calc={"int.add.wrap":lambda:(a+b)&MASK,"int.sub.wrap":lambda:(a-b)&MASK,"int.mul.wrap":lambda:(a*b)&MASK,"bit.and":lambda:a&b,"bit.or":lambda:a|b,"bit.xor":lambda:a^b}
    if op in calc:return self.const("u64",calc[op]())
   zero=self.const("u64",0);one=self.const("u64",1)
   if op in("int.add.wrap","bit.xor"):
    if args[0]==zero:return args[1]
    if args[1]==zero:return args[0]
   if op=="int.sub.wrap"and args[1]==zero:return args[0]
   if op=="int.mul.wrap":
    if zero in args:return zero
    if args[0]==one:return args[1]
    if args[1]==one:return args[0]
   if op=="bit.or":
    out=[]
    for a in args:
     if a==zero:continue
     n=self.nodes[a];out.extend(n[1]if n[0]=="bitwise_or"else[a])
    out=sorted(set(out))
    if not out:return zero
    if len(out)==1:return out[0]
    return self.node(["bitwise_or",out])
  assert op in("int.add.wrap","int.sub.wrap","int.mul.wrap","bit.and","bit.or","bit.xor","bool.not","select"),(op,ty)
  return self.node(["pure",op,ty,args])
 def execute(self,text,entry,args,allowed,helpers,events):
  _,bb=blocks(text);name=entry;steps=0;visits={}
  while True:
   steps+=1;assert steps<=100,("closed CFG unroll exceeded",name)
   assert name in allowed
   block=bb[name];params=block["params"];assert len(params)==len(args);env={n:a for(n,t),a in zip(params,args)};visits[name]=visits.get(name,0)+1
   for line in block["lines"][1:-1]:
    m=re.fullmatch(r'  (\w+):(\w+) = ([\w.]+)\(([^()]*)\)(?: (.*))?',line);assert m,line
    dest,ty,op,argv,at=m.groups();avs=[env[x]for x in argv.split(",")]if argv else[];attrs=json.loads(at)if at else{}
    if op=="const":assert avs==[]and set(attrs)=={"value"};out=self.const(ty,attrs["value"])
    elif op=="call":
     callee=attrs["function"];assert set(attrs)=={"function"}
     if callee in helpers:
      ret,hv=self.execute(helpers[callee],"start",avs,set(blocks(helpers[callee])[1]),helpers,events)
      assert ret[0]=="ret"and len(ret[1])==1;out=ret[1][0]
     else:
      assert callee in("getw","dptr"),callee
      events.append({"callee":callee,"type":ty,"args":avs})
      out=self.node(["opaque_result",len(events)-1,callee,ty,avs])
    else:out=self.op(op,ty,avs,attrs)
    assert dest not in env;env[dest]=out
   term=block["lines"][-1]
   if term.startswith("  ret("):return ["ret",[env[x]for x in term[6:-1].split(",")]if term[6:-1]else[]],visits
   edges=[[m[1],[env[x]for x in m[2].split(",")]if m[2]else[]]for m in re.finditer(r"(\w+)\(([^()]*)\)",term)]
   if term.startswith("  branch "):
    assert len(edges)==2;condition=env[term.split()[1]]
    if condition not in self.values:
     assert all(e[0]not in allowed for e in edges),(name,term)
     return ["branch",condition,edges],visits
    assert self.values[condition][0]=="bool";edge=edges[0]if self.values[condition][1]else edges[1]
   else:assert term.startswith("  jump ")and len(edges)==1;edge=edges[0]
   if edge[0]not in allowed:return ["jump",edge],visits
   name,args=edge
def verify(before,after,new,deltas):
 assert new=={HELPER:helper()};result={}
 for name in before:
  _,bb=blocks(before[name]);_,ab=blocks(after[name])
  if name=="nll_saved_private_logsoftmax_header32_r46_v1":entry="header";oldallowed={"header","constant_fields","constant_field"};newallowed={"header"};which="private"
  elif name=="nll_saved_metadata32_r46_v1":entry="view_state";oldallowed=newallowed={entry};which="metadata"
  else:entry="parents";oldallowed=newallowed={entry};which="owner"
  params=bb[entry]["params"];assert params==ab[entry]["params"];M=Model();args=[M.node(["parameter",n,t])for n,t in params]
  oe=[];ot,ov=M.execute(before[name],entry,args,oldallowed,{},oe);oldchecks=list(M.checked);M.checked=[]
  ae=[];at,av=M.execute(after[name],entry,args,newallowed,new,ae);newchecks=list(M.checked)
  assert oe==ae and ot==at,(name,oe==ae,ot==at)
  if which=="private":assert oldchecks==newchecks and len(oldchecks)==76
  else:assert oldchecks==[]and len(newchecks)==4*len(TABLES[which])
  count=len(TABLES[which]);words=packed(TABLES[which]);decoded=[]
  for i in range(count):
   g,r=divmod(i,5);word=words[g];assert g<=3 and 0<=12*r<64
   pair=(word>>(12*r))&4095;row=[(pair&127)*8,pair>>7];assert row==TABLES[which][i];decoded.append(row)
  assert count in(6,8,19)
  result[name]={"whole_before":before[name],"whole_after":after[name],"entry":entry,"old_region":sorted(oldallowed),"new_region":sorted(newallowed),"ordered_opaque_read_calls":oe,"same_terminator":ot,"symbolic_nodes":M.nodes,"original_total_checked_operations":oldchecks,"new_total_checked_operations":newchecks,"old_region_visits":ov,"new_region_visits":av,"count":count,"packed_words":words,"decoded_complete_table":decoded,"all_read_results_and_full_u64_pointers_are_symbolic":True,"first_trapping_read_and_all_earlier_read_events_preserved":True}
 return {"schema":"heptatorch.nll-constant-fields.whole-effect-proof.r46.v1","functions":result,"new_helper":new,"whole_block_inverse":deltas,"algebraic_rules":{"boolean_conjunction":"associative, commutative, idempotent with true identity","zero_word_or":"bitwise_or(a_0,...,a_n)==0 iff every a_i==0 for every u64 word","wrap_add":"addresses use original pointer plus identical full u64 offset modulo 2^64","closed_counts":"only actual call sites use 6,8,19, index begins0 and increments1, no wrap, stops at count","checked":"divisor5, shift12*(i%5) in{0,12,24,36,48}, expected shift7, all new operations total; original private checks remain exact"},"complete_effect_sequence_and_control_equal":True}
def produce(before):
 after,new,delta=transform(before);proof=verify(before,after,new,delta);return after,new,proof
