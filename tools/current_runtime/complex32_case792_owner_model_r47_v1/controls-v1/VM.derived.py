"""Read-only HIA model over the complete actual case400 Owner buffer.
Only pinned address and little-endian read primitives are abstracted. All real
validation helper bodies execute unchanged. Mutations are explicit model controls,
not native executions or reconstructed historical observations.
"""
import copy,hashlib,json,re
MASK=(1<<64)-1
DBASE=1<<40
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def split(s):return [] if not s else s.split(",")
def cast_unsigned(value,source,target,mode):
 need((source,target) in (("u64","usize"),("u8","u64"),("usize","u64"),("u64","u8")) and mode=="wrap","only two actual unsigned cast signatures")
 width={"u8":8,"u64":64,"usize":64}
 need(type(value)is int and 0<=value<(1<<width[source]),"exact unsigned cast input")
 return value&((1<<width[target])-1)
class VM:
 def __init__(self,functions,raw):
  self.functions=functions;self.memory=bytearray(raw);self.cache={};self.steps=0;self.calls={};self.reads=0
  self.end=self.physical(8);self.slots=self.physical(139264+16)
  self.pool_base=139264+552*self.slots+144
  need(self.end<=262144 and 0<self.slots<=1048576 and self.pool_base<=len(self.memory),"bounded actual raw layout")
 def modeled_buffer(self,handle,kind):
  if handle==1 and kind=="mutbuf":return self.memory
  if handle==2 and kind=="readbuf" and isinstance(getattr(self,"request_body",None),bytes):return self.request_body
  if handle==3 and kind=="mutbuf" and isinstance(getattr(self,"output",None),bytearray):return self.output
  raise AssertionError("unknown exact modeled buffer handle/type")
 def physical(self,at):
  need(type(at)is int and 0<=at<=len(self.memory)-8,"complete exact raw u64 range")
  return int.from_bytes(self.memory[at:at+8],"little")
 def address(self,at):
  need(type(at)is int and 0<=at<=MASK,"u64 address")
  return ((self.pool_base+(at&((1<<63)-1)))&MASK) if at>=1<<63 else at
 def get(self,at,owner=False):
  self.reads+=1
  return self.physical(139264+at if owner else self.address(at))
 def node_pointer(self,node):
  need(type(node)is int and 0<=node<self.end,"bounded modeled descriptor")
  return (self.get(4096+(node>>8)*8)+(node&255)*672)&MASK
 def word(self,at,value,owner=False):
  need(type(value)is int and 0<=value<=MASK,"u64 mutation value")
  at=139264+at if owner else self.address(at)
  need(0<=at<=len(self.memory)-8,"mutation whole u64 range")
  self.memory[at:at+8]=value.to_bytes(8,"little")
 def byte(self,at,value):
  need(type(value)is int and 0<=value<=255,"u8 mutation")
  at=self.address(at);need(0<=at<len(self.memory),"mutation byte range");self.memory[at]=value
 def parse(self,name):
  if name in self.cache:return self.cache[name]
  body=self.functions[name]
  head=re.match(r"fn "+re.escape(name)+r"\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\((\w+)\)\n",body)
  need(head is not None,"whole HIA function")
  matches=list(re.finditer(r"^block (\w+)\(([^\n]*)\)\n",body,re.M));blocks={}
  for j,m in enumerate(matches):
   stop=matches[j+1].start() if j+1<len(matches) else body.rfind("end\n")
   params=[x.split(":")[0] for x in split(m[2])]
   lines=[x.strip() for x in body[m.end():stop].splitlines() if x.strip()]
   blocks[m[1]]=(params,{x.split(":")[0]:x.split(":")[1] for x in split(m[2])},lines)
  self.cache[name]=(head[1],blocks)
  return self.cache[name]
 def call(self,name,args):
  self.calls[name]=self.calls.get(name,0)+1
  if name=="dptr":
   need(len(args)==2,"dptr arity")
   need(pin(self.functions[name].encode())==PRIMITIVES["dptr"],"whole actual dptr primitive")
   return self.node_pointer(args[1])
  if name=="getw" or name.startswith("r43_local_getw_") or name=="selfmul_getw_capacity_pub4_v1":
   body=self.functions[name];canonical=re.sub(r"^fn \w+\(","fn getw(",body,count=1)
   need(pin(canonical.encode())==PRIMITIVES["getw"],"whole actual u64 read primitive "+name)
   return self.get(args[1])
  if name=="so_uget":
   need(pin(self.functions[name].encode())==PRIMITIVES["so_uget"],"whole actual owner u64 read primitive")
   return self.get(args[1],True)
  need(name in self.functions,"unmodeled helper "+name)
  entry,blocks=self.parse(name);target=entry;values=args
  while True:
   self.steps+=1;need(self.steps<=2500000,"bounded HIA model")
   params,types,lines=blocks[target];need(len(params)==len(values),"block arity "+name+"."+target)
   env=dict(zip(params,values));types=dict(types);jump=None
   def take(s):return [env[v] for v in split(s)]
   for line in lines:
    if line.startswith("jump "):
     m=re.fullmatch(r"jump (\w+)\((.*)\)",line);need(m is not None,"jump syntax")
     jump=(m[1],take(m[2]));break
    if line.startswith("branch "):
     m=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line);need(m is not None,"branch syntax")
     jump=(m[2],take(m[3])) if env[m[1]] else (m[4],take(m[5]));break
    if line.startswith("ret("):
     m=re.fullmatch(r"ret\((.*)\)",line);need(m is not None,"ret syntax");v=take(m[1]);decl=re.search(r" -> \(([^)]*)\)",self.functions[name])[1].split(",");need(len(v)==len(decl),"exact declared return arity");return v[0] if len(v)==1 else tuple(v)
    if line.startswith("_ = buffer."):
     em=re.fullmatch(r"_ = buffer\.(store|fill_range)\(([^)]*)\)",line);need(em is not None,"modeled exact byte write")
     aa=em[2];a=take(aa);names=split(aa);need(a[0]in(1,3) and types[names[0]]=="mutbuf","whole modeled state or output write buffer");memory=self.modeled_buffer(a[0],"mutbuf")
     if em[1]=="store":
      need(len(a)==3 and types[names[1]]=="usize" and types[names[2]]=="u8","byte store signature")
      need(0<=a[1]<len(memory) and 0<=a[2]<=255,"byte store bounds");memory[a[1]]=a[2]
     else:
      need(len(a)==4 and types[names[1]]=="usize" and types[names[2]]=="usize" and types[names[3]]=="u8","byte fill signature")
      need(0<=a[1]<=len(memory) and 0<=a[2]<=len(memory)-a[1] and 0<=a[3]<=255,"byte fill bounds");memory[a[1]:a[1]+a[2]]=bytes([a[3]])*a[2]
     continue
    multi=re.fullmatch(r"(\w+:\w+(?:,\w+:\w+)+) = call\(([^)]*)\) (.*)",line)
    if multi:
     decl=[x.split(":")for x in multi[1].split(",")];result=self.call(json.loads(multi[3])["function"],take(multi[2]))
     need(isinstance(result,tuple) and len(result)==len(decl),"exact multiple result arity")
     for (dest,typ),value in zip(decl,result):
      need(dest not in env and typ in("u8","u64","usize","bool"),"exact multi declaration")
      need((type(value)is bool) if typ=="bool" else (type(value)is int and 0<=value<(1<<{"u8":8,"u64":64,"usize":64}[typ])),"multi result type")
      env[dest]=value;types[dest]=typ
     continue
    m=re.fullmatch(r"(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?",line);need(m is not None,"instruction syntax "+line)
    dest,typ,op,aa,attr=m.groups();a=take(aa);q=json.loads(attr) if attr else {}
    if op=="const":v=q["value"]
    elif op=="call":v=self.call(q["function"],a)
    elif op=="int.cast":
     need(len(a)==1 and len(split(aa))==1,"single cast operand")
     v=cast_unsigned(a[0],types[aa],typ,q.get("mode"))
    elif op=="buffer.load":
     need(typ=="u8" and len(a)==2 and types[split(aa)[0]]in("mutbuf","readbuf") and types[split(aa)[1]]=="usize","exact u8 buffer read signature")
     memory=self.modeled_buffer(a[0],types[split(aa)[0]])
     at=a[1];need(type(at)is int and 0<=at<len(memory),"actual buffer byte range")
     v=memory[at];self.reads+=1
    elif op.startswith("compare."):
     cmp=op.split(".")[1];v={"eq":lambda:a[0]==a[1],"ne":lambda:a[0]!=a[1],"lt":lambda:a[0]<a[1],"le":lambda:a[0]<=a[1],"gt":lambda:a[0]>a[1],"ge":lambda:a[0]>=a[1]}[cmp]()
    elif op=="select":v=a[1] if a[0] else a[2]
    elif op=="bool.and":v=a[0] and a[1]
    elif op=="bool.or":v=a[0] or a[1]
    elif op=="bool.not":v=not a[0]
    elif op=="bit.and":v=a[0]&a[1]
    elif op=="bit.or":v=a[0]|a[1]
    elif op=="bit.xor":v=a[0]^a[1]
    elif op=="buffer.len":need(len(a)==1 and typ=="usize","exact whole modeled buffer length");v=len(self.modeled_buffer(a[0],types[split(aa)[0]]))
    elif op=="int.add.checked":v=a[0]+a[1];need(0<=v<=MASK,"checked add overflow")
    elif op=="int.sub.checked":v=a[0]-a[1];need(0<=v<=MASK,"checked sub overflow")
    elif op=="int.mul.checked":v=a[0]*a[1];need(0<=v<=MASK,"checked mul overflow")
    elif op=="int.add.wrap":v=(a[0]+a[1])&MASK
    elif op=="int.sub.wrap":v=(a[0]-a[1])&MASK
    elif op=="int.mul.wrap":v=(a[0]*a[1])&MASK
    elif op=="int.shr.checked":need(a[1]<64,"shift bound");v=a[0]>>a[1]
    elif op=="int.shl.checked":need(a[1]<64,"shift bound");v=(a[0]<<a[1])&MASK
    elif op in("int.div.checked","int.div.u.checked"):need(a[1]!=0,"division");v=a[0]//a[1]
    elif op in("int.rem.checked","int.rem.u.checked"):need(a[1]!=0,"remainder");v=a[0]%a[1]
    else:raise AssertionError("unsupported or write/effect instruction "+op)
    need(typ in("u8","u64","usize","bool"),"read-only exact unsigned scalar path")
    if typ!="bool":need(type(v)is int and 0<=v<1<<({"u8":8,"u64":64,"usize":64}[typ]),"exact unsigned value")
    else:need(type(v)is bool,"boolean value")
    need(dest not in env,"SSA local unique");env[dest]=v;types[dest]=typ
   need(jump is not None,"block terminator");target,values=jump

PRIMITIVES={
 "dptr":{"bytes":475,"sha256":"627f829d54a0c64dd485990989efbcb37d34f56b23d6e6e819dd110f9c12f038"},
 "getw":{"bytes":795,"sha256":"2f6a7b7f74b8c36a49e439d4760e03c9bdae8cd0e150471bb8a2bea945a4c317"},
 "so_uget":{"bytes":813,"sha256":"a8edf70b7ac20e2aff3d29f13c7a39859df14a2a640863ee302afc8feda1e1c4"}}
RAW={"bytes":436880,"sha256":"d6672d0e0bd0f86db30459105e9223d59b86b8f29d722600985c7a59dec50d0e"}
CENSUS={"bytes":15121,"sha256":"84a0428855a55a255c3a81e95b4e1a340db25c821332c9de4bc6b0f88d83c353"}
def verify(runtime,spec,census_raw,raw):
 need(pin(raw)==RAW and pin(census_raw)==CENSUS,"fixed actual raw/census identities")
 census=json.loads(census_raw)
 need(census["frame"]==5219 and census["label"]=="case-400-after" and census["next_node"]==118 and census["slots"]==64,"actual case400 snapshot")
 fn={m[1]:m[0]for m in re.finditer(r"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",runtime,re.M|re.S)}
 need(len(fn)==4453,"complete fixed source function population")
 name=spec["function"];before=spec["before_utf8"];after=spec["after_utf8"]
 need(fn[name]==before and pin(before.encode())==spec["before"] and pin(after.encode())==spec["after"],"whole current function endpoints")
 s=before
 for e in spec["edits"]:need(s.count(e["before"])==1,"unique forward");s=s.replace(e["before"],e["after"],1)
 need(s==after,"whole forward")
 for e in reversed(spec["edits"]):need(s.count(e["after"])==1,"unique inverse");s=s.replace(e["after"],e["before"],1)
 need(s==before,"whole inverse")
 for key in("validator","release_existing"):
  e=spec[key];need(fn[e["name"]]==e["whole_utf8"] and pin(fn[e["name"]].encode())=={k:e[k]for k in("bytes","sha256")},"fixed whole lifecycle helper")
 original=VM(fn,raw)
 need(original.end==census["next_node"] and original.slots==census["slots"],"raw header identity")
 tables={}
 for kind in range(1,9):
  rows={}
  for index in range(1,original.slots+1):
   at=128+((kind-1)*original.slots+index-1)*64
   words=[original.get(at+i*8,True)for i in range(8)]
   if words[1]==1:rows[str((words[0]<<32)|(kind<<24)|index)]=words
  tables[str(kind)]=rows
 nodes={}
 for node in range(1,original.end):
  p=original.node_pointer(node)
  words=[original.get(p+i*8)for i in range(84)]
  if words[38]==1:nodes[str(node)]=words
 need(tables==census["all_eight_live_tables"] and nodes==census["all_live_descriptors84"],"all eight actual tables and every live84 descriptor match raw")
 p=original.node_pointer(91);root=original.node_pointer(90);hold=original.get(p+184)
 need(hold==68820140034 and original.get(p+192)==21491613699,"actual failed public view/hold")
 hold_row=128+(5*original.slots+(hold&16777215)-1)*64
 storage=original.get(hold_row+16,True)
 need(storage==25803358212,"actual saved hold storage")
 storage_row=128+(original.slots+(storage&16777215)-1)*64
 data=(1<<63)+original.get(storage_row+16,True)
 actual_data=original.address(data)
 payload=bytes(original.memory[actual_data:actual_data+128])
 need(len(payload)==128,"whole actual saved payload")
 all_calls=set();records=[]
 def run(label,mutation,expected,body=after,target=name,node=91):
  f=dict(fn);f[name]=body;v=VM(f,raw);mutation(v);snapshot=bytes(v.memory)
  answer=v.call(target,[1,node])
  need(answer==expected,"actual HIA model "+label+" expected "+str(expected)+" got "+str(answer))
  need(bytes(v.memory)==snapshot,"model has no state mutation "+label)
  all_calls.update(v.calls)
  records.append(dict(name=label,target=target,node=node,expected=expected,actual=answer,steps=v.steps,reads=v.reads,calls=v.calls))
 def unchanged(v):pass
 run("original actual Permute view rejected",unchanged,0,before)
 run("candidate actual Permute view accepted",unchanged,1)
 run("candidate actual full typedview valid",unchanged,1,target="typedview2765_view_valid")
 run("original full typedview valid rejects",unchanged,0,before,target="typedview2765_view_valid")
 run("actual root leaf census remains valid",unchanged,1,target="typedclone2711_leaf_census",node=90)
 run("private retained projection structure",lambda v:v.word(p+200,0),1)
 run("private retained projection full view",lambda v:v.word(p+200,0),1,target="typedview2765_view_valid")
 for body,label in((before,"original"),(after,"candidate")):
  run(label+" zero184 retains old admission",lambda v:v.word(p+184,0),1,body)
  run(label+" zero origin zero hold",lambda v:(v.word(p+176,0),v.word(p+184,0)),1,body)
  run(label+" zero origin nonzero hold rejected",lambda v:(v.word(p+176,0),v.word(data+40,0)),0,body)
 run("half AsStrided111 hold remains rejected",lambda v:(v.word(p+176,111),v.word(data+40,111)),0)
 run("same legal transpose112 saved axes",lambda v:(v.word(p+176,112),v.word(data+40,112)),1)
 run("same legal negative permutation axes",lambda v:(v.byte(data+64,255),v.byte(data+65,254)),1)
 def bfloat(v):
  for node,words in nodes.items():
   if words[72]==5:v.word(v.node_pointer(int(node))+576,6)
 run("bfloat16 same structural ownership projection",bfloat,1)
 for value in(hold+(1<<32),hold-(1<<32),hold^(1<<24),6<<24,(16<<32)|(6<<24)|65):
  run("reject hold handle "+str(value),lambda v,value=value:v.word(p+184,value),0)
 for off,values in {0:[0,15,17],8:[0,2],16:[0,storage+(1<<32)],24:[0,2],32:[1],40:[1],48:[1],56:[1]}.items():
  for value in values:run("reject hold row "+str(off)+"="+str(value),lambda v,off=off,value=value:v.word(hold_row+off,value,True),0)
 for off,values in {0:[0,5,7],8:[0,2],24:[0,127,129]}.items():
  for value in values:run("reject hold storage "+str(off)+"="+str(value),lambda v,off=off,value=value:v.word(storage_row+off,value,True),0)
 for off in range(0,64,8):
  value=original.get(data+off)^1
  run("reject saved header "+str(off),lambda v,off=off,value=value:v.word(data+off,value),0)
 for off in range(66,128):
  run("reject nonzero raw tail byte "+str(off),lambda v,off=off:v.byte(data+off,1),0)
 for label,a,b in(("duplicate",0,0),("positive out of bounds",2,0),("negative out of bounds",253,0)):
  run("reject raw axes "+label,lambda v,a=a,b=b:(v.byte(data+64,a),v.byte(data+65,b)),0)
 reserved=(24,56,80,88,160,168,248,256,264,272,280,288,296,312,328,344,352,360,368,376,384,392,400,416,424,432,440,448,456,464,472,480,488,496,504,512,520,528,536,544,552,560,568,584,592,600,608,616,624,632)
 for off in reserved:
  need(original.get(p+off)==0,"actual reserved field zero")
  run("original reserved rejection "+str(off),lambda v,off=off:v.word(p+off,1),0)
 for off,value in((40,17),(48,91),(72,0),(408,0),(640,91),(648,0),(664,0),(320,90),(576,4),(216,0),(224,0)):
  run("original structure guard "+str(off),lambda v,off=off,value=value:v.word(p+off,value),0)
 bodies={n:dict(pin(fn[n].encode()),whole_utf8=fn[n])for n in sorted(all_calls)if n in fn and n!=name}
 return dict(status="PASS_ACTUAL_CASE400_RAW_SOURCE_MODEL",native_executed=False,compiler_executed=False,
  raw_owner=pin(raw),actual_census=pin(census_raw),all_raw_tables_and_descriptors_exact=True,
  observed_state_clock_word120=original.get(120),state_clock_synthesized=False,
  actual_view_pointer_decimal=str(p),actual_saved_payload_hex=payload.hex(),
  original_structure_result=0,candidate_structure_result=1,control_count=len(records),
  negative_controls=sum(r["expected"]==0 for r in records),controls=records,
  primitive_contracts={n:dict(PRIMITIVES[n],whole_utf8=fn[n])for n in PRIMITIVES},
  executed_real_helper_bodies=bodies,qualification=None)
