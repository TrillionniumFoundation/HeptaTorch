"""Bounded read-only interpretation of the actual census HIA and its real helper bodies.

This is a source model, not native qualification. The 84 descriptor words and
eight resource tables are read from the complete original case397 census.
Only address lookup and u64 reads are modeled; HIA helper bodies execute unchanged.
The absent state-clock field is an explicit model parameter, never called observed.
"""
import copy,hashlib,json,re
MASK=(1<<64)-1
DBASE=1<<40
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def split(s):return [] if not s else s.split(",")
def cast_unsigned(value,source,target,mode):
 need((source,target) in (("u64","usize"),("u8","u64")) and mode=="wrap","only two actual unsigned cast signatures")
 width={"u8":8,"u64":64,"usize":64}
 need(type(value)is int and 0<=value<(1<<width[source]),"exact unsigned cast input")
 return value&((1<<width[target])-1)
class VM:
 def __init__(self,functions,census,clock):
  self.functions=functions;self.census=copy.deepcopy(census);self.clock=clock
  self.nodes={int(n):list(w) for n,w in self.census["all_live_descriptors84"].items()}
  self.slots=self.census["slots"];self.end=self.census["next_node"]
  self.rows={}
  for kind,table in self.census["all_eight_live_tables"].items():
   for handle,words in table.items():
    handle=int(handle);k=int(kind);index=handle&16777215
    need(len(words)==8,"eight resource words")
    self.rows[128+((k-1)*self.slots+index-1)*64]=list(words)
  self.cache={};self.steps=0;self.calls={};self.reads=0
 def get(self,at,owner=False):
  self.reads+=1
  need(type(at)is int and at>=0 and at%8==0,"aligned modeled read")
  if owner:
   if at==16:return self.slots
   if 128<=at<128+8*self.slots*64:
    row=128+((at-128)//64)*64
    return self.rows.get(row,[0]*8)[(at-row)//8]
   raise AssertionError("unmodeled owner header "+str(at))
  if at==8:return self.end
  if at==120:return self.clock
  if at>=DBASE:
   n=(at-DBASE)//672;off=(at-DBASE)%672
   need(0<=n<self.end and off%8==0,"descriptor bounds")
   return self.nodes.get(n,[0]*84)[off//8]
  raise AssertionError("unmodeled state read "+str(at))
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
   need(len(args)==2 and type(args[1])is int and 0<=args[1]<self.end,"dptr bounds")
   return DBASE+args[1]*672
  if name=="getw" or name.startswith("r43_local_getw_"):return self.get(args[1])
  if name=="so_uget":return self.get(args[1],True)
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
     m=re.fullmatch(r"ret\((.*)\)",line);need(m is not None,"ret syntax");v=take(m[1]);need(len(v)==1,"single u64 return");return v[0]
    m=re.fullmatch(r"(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?",line);need(m is not None,"instruction syntax "+line)
    dest,typ,op,aa,attr=m.groups();a=take(aa);q=json.loads(attr) if attr else {}
    if op=="const":v=q["value"]
    elif op=="call":v=self.call(q["function"],a)
    elif op=="int.cast":
     need(len(a)==1 and len(split(aa))==1,"single cast operand")
     v=cast_unsigned(a[0],types[aa],typ,q.get("mode"))
    elif op=="buffer.load":
     need(typ=="u8" and len(a)==2 and types[split(aa)[0]]=="mutbuf" and types[split(aa)[1]]=="usize","exact u8 buffer read signature")
     at=a[1];aligned=at-at%8
     if 139264<=aligned<139264+128+8*self.slots*64:word=self.get(aligned-139264,True)
     else:word=self.get(aligned)
     v=(word>>(8*(at%8)))&255
    elif op.startswith("compare."):
     cmp=op.split(".")[1];v={"eq":lambda:a[0]==a[1],"ne":lambda:a[0]!=a[1],"lt":lambda:a[0]<a[1],"le":lambda:a[0]<=a[1],"gt":lambda:a[0]>a[1],"ge":lambda:a[0]>=a[1]}[cmp]()
    elif op=="select":v=a[1] if a[0] else a[2]
    elif op=="bool.and":v=a[0] and a[1]
    elif op=="bool.or":v=a[0] or a[1]
    elif op=="bool.not":v=not a[0]
    elif op=="bit.and":v=a[0]&a[1]
    elif op=="bit.or":v=a[0]|a[1]
    elif op=="bit.xor":v=a[0]^a[1]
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

def verify(runtime,spec,census_raw):
 census=json.loads(census_raw)
 need(census["frame"]==2146 and census["next_node"]==50 and census["slots"]==64,"fixed actual case397 census")
 need(len(census["all_live_descriptors84"]["27"])==84,"whole descriptor")
 fn={m[1]:m[0] for m in re.finditer(r"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",runtime,re.M|re.S)}
 name=spec["function"];before=spec["before"]["whole_utf8"];after=spec["after"]["whole_utf8"]
 need(fn[name]==before,"actual parent census body")
 need(pin(before.encode())=={k:spec["before"][k]for k in("bytes","sha256")} and pin(after.encode())=={k:spec["after"][k]for k in("bytes","sha256")},"whole source identity")
 s=before
 for e in spec["edits"]:need(s.count(e["before"])==1,"unique forward");s=s.replace(e["before"],e["after"],1)
 need(s==after,"whole forward")
 for e in reversed(spec["edits"]):need(s.count(e["after"])==1,"unique reverse");s=s.replace(e["after"],e["before"],1)
 need(s==before,"whole reverse")
 oldblocks={m[1]:m[0] for m in re.finditer(r"^block (\w+)\([^\n]*\)\n.*?(?=^block |\Z)",before[:-4],re.M|re.S)}
 newblocks={m[1]:m[0] for m in re.finditer(r"^block (\w+)\([^\n]*\)\n.*?(?=^block |\Z)",after[:-4],re.M|re.S)}
 for block,body in oldblocks.items():
  need(newblocks[block]==(body.replace(spec["edits"][0]["before"],spec["edits"][0]["after"]) if block=="kind" else body),"old block unchanged "+block)
 allowed=spec["field_contract"]["allowed_nonzero_word_indexes"]
 mask=sum(1<<w for w in allowed);need(str(mask)==spec["field_contract"]["exact_mask_decimal"],"exact u64 word mask")
 need('{"value":'+str(mask)+'}' in after,"literal not rounded")
 need(cast_unsigned(255,"u8","u64","wrap")==255 and cast_unsigned(MASK,"u64","usize","wrap")==MASK,"both exact unsigned cast boundaries")
 for value,source,target,mode in ((-1,"u64","usize","wrap"),(256,"u8","u64","wrap"),(1,"i64","usize","wrap"),(True,"u64","usize","wrap"),(1,"u64","usize","checked"),(1,"usize","u64","wrap")):
  try:cast_unsigned(value,source,target,mode)
  except AssertionError:pass
  else:raise AssertionError("invalid modeled cast accepted")
 records=[];all_calls=set()
 def run(label,mutation,expected,body=after,clock=49):
  f=dict(fn);f[name]=body;v=VM(f,census,clock);mutation(v)
  snapshot=copy.deepcopy((v.nodes,v.rows,v.clock))
  answer=v.call(name,[1,22])
  need(answer==expected,"model result "+label+" got "+str(answer))
  need(snapshot==(v.nodes,v.rows,v.clock),"model writes rejected "+label)
  all_calls.update(v.calls)
  records.append(dict(name=label,expected=expected,actual=answer,steps=v.steps,reads=v.reads,calls=v.calls))
 run("original actual census rejects lawful holder",lambda v:None,0,before)
 run("new actual descriptor/resource census accepts holder",lambda v:None,1)
 # Header clock is absent from exported census. These are explicit model values.
 for clock in(27,49,1000,MASK):run("admitted model clock "+str(clock),lambda v:None,1,clock=clock)
 for clock in(0,21,22,26):run("reject model clock "+str(clock),lambda v:None,0,clock=clock)
 for w in range(84):
  if w not in allowed:run("reject holder reserved word "+str(w*8),lambda v,w=w:v.nodes[27].__setitem__(w,1),0)
 cases={8:[0,2],16:[0,(1<<63)+8],32:[0,2],40:[0,17,44,63324],48:[0,23],64:[0,26],72:[0,2],160:[0,(1<<63)+8],192:[0,12901679111+(1<<32)],200:[3,1<<32,(1<<32)+1,MASK],208:[1,4294967296],216:[0,8623489034+(1<<32)],224:[0,8640266246+(1<<32)],240:[0,2],256:[0,86000009221+(1<<32)],304:[0,2],320:[0,22,50],424:[50,51],432:[2]}
 for off,values in cases.items():
  for val in values:run("reject holder field "+str(off)+"="+str(val),lambda v,off=off,val=val:v.nodes[27].__setitem__(off//8,val),0)
 for pub in(0,1,2,(1<<32)+2,(1<<32)+4294967295):
  run("valid public/internal/private encoding "+str(pub),lambda v,pub=pub:v.nodes[27].__setitem__(25,pub),1)
 for nxt in(0,1,23,49):
  def queue(v,nxt=nxt):v.nodes[27][53]=nxt;v.nodes[27][54]=1
  run("valid queued scalar lease "+str(nxt),queue,1)
 run("reject unqueued next",lambda v:v.nodes[27].__setitem__(53,1),0)
 for off,val in((320,0),(320,27),(576,0),(576,4),(576,7),(40,17),(32,0),(88,1),(208,2),(600,0)):
  run("reject parent field "+str(off),lambda v,off=off,val=val:v.nodes[22].__setitem__(off//8,val),0)
 run("same legal bfloat16 leaf and view",lambda v:(v.nodes[22].__setitem__(72,6),v.nodes[23].__setitem__(72,6),v.nodes[32].__setitem__(72,6)),1)
 def rp(kind,handle):return 128+((kind-1)*census["slots"]+(handle&16777215)-1)*64
 table_tests=[("data",2,8623489034,{0:[0,3],8:[0],24:[0,8],32:[0,32],40:[0,2],48:[0,2],56:[1]}),
              ("version",3,8640266246,{0:[0,3],8:[0],16:[1],24:[0,2]}),
              ("tensor",1,12901679111,{0:[0,4],8:[0],16:[0],24:[0],32:[8],40:[0,8],48:[0,26],56:[1]}),
              ("hold",6,86000009221,{0:[0,21],8:[0],16:[0],24:[0,2],32:[1],40:[1],48:[1],56:[1]}),
              ("hold storage",2,21508390923,{0:[0,6],8:[0],24:[0,8],32:[0,32],40:[0,2],48:[0,2],56:[1]})]
 for label,kind,handle,fields in table_tests:
  row=rp(kind,handle)
  need(row in VM(fn,census,49).rows,"actual table target")
  for off,values in fields.items():
   for val in values:run("reject "+label+" field "+str(off)+"="+str(val),lambda v,row=row,off=off,val=val:v.rows[row].__setitem__(off//8,val),0)
 # Old 17/44/no-holder path: remove only the synthetic-accounted lease and one
 # matching parent reference, preserving the original actual view and root retain.
 def noholder(v):
  v.nodes[27][38]=0;v.nodes[22][11]-=1;v.nodes[22][26]-=1
 run("old view-only census before",noholder,1,before)
 run("old view-only census after",noholder,1)
 # Every executed function is retained whole, not a fabricated helper boolean.
 bodies={n:dict(pin(fn[n].encode()),whole_utf8=fn[n]) for n in sorted(all_calls) if n in fn and n!=name}
 return dict(status="PASS_SOURCE_HIA_MODEL_AND_NEGATIVE_CONTROLS",native_executed=False,compiler_executed=False,
  original_census=pin(census_raw),model_clock_parameter_not_original_header=True,
  memory_primitives=["dptr synthetic aligned descriptor addresses","getw/read-only exact exported descriptor u64","so_uget/read-only exact exported eight-table u64"],
  executed_real_helper_bodies=bodies,old_blocks_preserved=list(oldblocks),new_blocks=[n for n in newblocks if n not in oldblocks],
  controls=records,control_count=len(records),negative_controls=sum(r["expected"]==0 for r in records),
  old_actual_result=0,new_actual_descriptor_model_result=1,qualification=None)
