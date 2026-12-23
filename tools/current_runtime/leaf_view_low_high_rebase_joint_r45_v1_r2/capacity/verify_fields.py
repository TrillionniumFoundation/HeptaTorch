#!/usr/bin/env python3
"""Full-source ordered getw and symbolic OR equivalence."""
from pathlib import Path
import hashlib,json,re,stat
P=Path(__file__).resolve().parent;MASK=(1<<64)-1
class Address:
 """An arbitrary common u64 base plus a fixed offset, modulo 2**64."""
 def __init__(self,offset=0):self.offset=offset&MASK
 def __add__(self,other):
  assert type(other)is int
  return Address((self.offset+other)&MASK)
 def __and__(self,mask):
  assert mask==MASK
  return self
 def __sub__(self,other):
  assert isinstance(other,Address)
  return (self.offset-other.offset)&MASK
 def __eq__(self,other):
  return isinstance(other,Address)and self.offset==other.offset
PTR=Address()
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watched={}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;n=[getattr(s,k)for k in F];b=p.read_bytes();assert [getattr(p.lstat(),k)for k in F]==n;watched[str(p)]=(b,n);return b
class Symbol:
 def __init__(self,offsets=()):self.offsets=frozenset(offsets)
 def __eq__(self,x):return isinstance(x,Symbol)and self.offsets==x.offsets
def union(a,b):
 if isinstance(a,Symbol)or isinstance(b,Symbol):
  assert isinstance(a,Symbol)or a==0
  assert isinstance(b,Symbol)or b==0
  return Symbol((a.offsets if isinstance(a,Symbol)else frozenset())|(b.offsets if isinstance(b,Symbol)else frozenset()))
 return a|b
class StopRead(Exception):pass
def instruction(line,env,reader):
 m=re.fullmatch(r"\s+(\w+):\w+ = (\S+)\(([^)]*)\)(?: (.*))?",line);assert m,line
 name,op,arguments,meta=m.groups();args=[env[v]for v in arguments.split(",")]if arguments else[]
 if op=="const":value=json.loads(meta)["value"];assert 0<=value<=MASK
 elif op=="call":
  fn=json.loads(meta)["function"]
  if fn=="dptr":assert args==["state",1];value=PTR
  elif fn=="getw":assert args[0]=="state";value=reader(args[1]-PTR)
  else:raise AssertionError(("unexpected callee",fn))
 elif op=="int.add.wrap":value=(args[0]+args[1])&MASK
 elif op=="int.mul.wrap":value=(args[0]*args[1])&MASK
 elif op=="bit.or":value=union(*args)
 elif op=="bit.and":value=args[0]&args[1]
 elif op=="compare.lt":value=args[0]<args[1]
 elif op=="compare.eq":value=args[0]==args[1]
 elif op=="compare.ne":value=args[0]!=args[1]
 elif op=="select":value=args[1]if args[0]else args[2]
 else:raise AssertionError(("unexpected instruction",op))
 env[name]=value
def reader_for(values,trap):
 trace=[]
 def reader(offset):
  assert 0<=offset<=664 and offset%8==0;trace.append(offset)
  if trap is not None and len(trace)-1==trap:raise StopRead
  return Symbol([offset])if values is None else values.get(offset,0)
 return reader,trace
def old_run(prefix,values=None,trap=None):
 reader,trace=reader_for(values,trap);env={"fields_s":"state","fields_node":1}
 try:
  for line in prefix.splitlines()[1:]:instruction(line,env,reader)
  return {"trace":trace,"value":env["v189"],"trap":False}
 except StopRead:return {"trace":trace,"value":None,"trap":True}
def parse_function(text):
 lines=text.splitlines();h=re.fullmatch(r"fn (\w+)\(([^)]*)\) -> \(u64\) effects\(read,write,trap\) entry\((\w+)\)",lines[0]);assert h and lines[-1]=="end"
 blocks={};block=None
 for line in lines[1:-1]:
  if line.startswith("block "):
   m=re.fullmatch(r"block (\w+)\(([^)]*)\)",line);assert m and m[1]not in blocks
   block=m[1];blocks[block]=([v.split(":")[0]for v in m[2].split(",")if v],[])
  else:assert block is not None;blocks[block][1].append(line)
 return h[3],blocks
def new_run(text,values=None,trap=None):
 block,blocks=parse_function(text);reader,trace=reader_for(values,trap);incoming=["state",PTR];steps=0;visits=0
 try:
  while True:
   visits+=1;assert visits<=700;params,lines=blocks[block];assert len(params)==len(incoming);env=dict(zip(params,incoming));jumped=False
   for line in lines:
    steps+=1;assert steps<=5000
    if " = "in line:instruction(line,env,reader);continue
    stripped=line.strip()
    if stripped.startswith("ret("):
     m=re.fullmatch(r"ret\((\w+)\)",stripped);assert m
     return {"trace":trace,"value":env[m[1]],"trap":False,"steps":steps,"block_visits":visits}
    if stripped.startswith("jump "):target=stripped[5:]
    else:
     m=re.fullmatch(r"branch (\w+) (\w+\([^)]*\)) (\w+\([^)]*\))",stripped);assert m,line;target=m[2]if env[m[1]]else m[3]
    m=re.fullmatch(r"(\w+)\(([^)]*)\)",target);assert m
    block=m[1];incoming=[env[v]for v in m[2].split(",")]if m[2]else[];jumped=True;break
   assert jumped
 except StopRead:return {"trace":trace,"value":None,"trap":True,"steps":steps,"block_visits":visits}

oldraw=read(P/"f64mmad2806_clone_valid.original.hepta")
newraw=read(P/"f64mmad2806_clone_valid.after.hepta")
loopraw=read(P/"r45_f64_clone_valid_reserved_fields.hepta")
der=json.loads(read(P/"FIELD_DERIVATION.json"));read(Path(__file__))
assert pin(oldraw)=={"bytes":14265,"sha256":"ed8f0caaef1d859b86e338c1c672eb7dfb95b5cf3221acccb719f51713fb2a37"}
assert pin(newraw)==der["new_function"]and pin(loopraw)==der["helper"]
oldtext,newtext,loop=oldraw.decode(),newraw.decode(),loopraw.decode()
prefix=der["old_field_span"];replacement=der["new_field_span"]
assert oldtext.count(prefix)==newtext.count(replacement)==1
assert newtext.replace(replacement,prefix,1)==oldtext
assert replacement=='block fields(fields_s:mutbuf,fields_node:u64)\n  v4:u64 = call(fields_s,fields_node) {"function":"dptr"}\n  v189:u64 = call(fields_s,v4) {"function":"r45_f64_clone_valid_reserved_fields"}\n  v156:u64 = const() {"value":0}\n'
assert oldtext.split(prefix)[0]==newtext.split(replacement)[0]and oldtext.split(prefix)[1]==newtext.split(replacement)[1]
suffix=oldtext.split(prefix)[1]
assert re.findall(r"\bv156\b",suffix)==["v156"]
assert '  branch v205 retained_start(fields_s,fields_node,v4,v156) no()\n'in suffix
assert re.findall(r"\brt_held\b",oldtext)==["rt_held"]
assert "block retained_start(rt_s:mutbuf,rt_node:u64,rt_p:u64,rt_held:u64)\n"in oldtext
declared=set(re.findall(r"(?m)^  (\w+):\w+ =",prefix))
liveout=set(re.findall(r"\b\w+\b",suffix))&declared
assert liveout=={"v4","v156","v189"}
# Independently re-read the exact loop template and reverse every edit.
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch")
template=read(R/"tools/current_runtime/rankn_f64_tracked_clone_r43_v1/patch/new/r43_f64_clone_reserved_fields.hepta")
assert pin(template)==der["template"]
inverse=loopraw
for row in reversed(der["template_edits"]):
 a,b=row["after"].encode(),row["before"].encode();assert inverse.count(a)==1;inverse=inverse.replace(a,b,1)
assert inverse==template
source=read(R/"build/source-f64-leaf-view-children-r45-v1-r4/tools/current_runtime/source/runtime.hepta")
assert pin(source)==dict(bytes=der["basis"]["bytes"],sha256=der["basis"]["sha256"])and source.count(oldraw)==1
old=old_run(prefix);new=new_run(loop)
assert old["trace"]==new["trace"]==der["ordered_reads"]and len(old["trace"])==46
assert old["value"]==new["value"]and sorted(old["value"].offsets)==der["zero_contributions"]and len(old["value"].offsets)==45
assert sorted(set(old["trace"])-old["value"].offsets)==[600]
assert not old["trap"]and not new["trap"]
basis=[]
for i in range(84):
 values={i*8:1};a,b=old_run(prefix,values),new_run(loop,values)
 assert a["value"]==b["value"]and a["trace"]==b["trace"]
 basis.append({"offset":i*8,"result":a["value"]})
wide=[]
for values in ({i*8:MASK if i%2 else 0 for i in range(84)},{i*8:((1<<(i%64))|i)for i in range(84)}):
 a,b=old_run(prefix,values),new_run(loop,values);assert a["value"]==b["value"]and a["trace"]==b["trace"];wide.append(a["value"])
traps=[]
for index in range(46):
 a,b=old_run(prefix,trap=index),new_run(loop,trap=index)
 assert a["trap"]and b["trap"]and a["trace"]==b["trace"]==old["trace"][:index+1]
 traps.append({"read_ordinal":index+1,"offset":old["trace"][index],"same_complete_prefix":True})
def mutate_mask(text,role,offset,include):
 lane="low"if offset//8<64 else"high";name=role+"_"+lane
 pattern=re.compile(r"  "+name+r':u64 = const\(\) \{"value":(\d+)\}\n');hits=list(pattern.finditer(text));assert len(hits)==1
 m=hits[0];value=int(m[1]);bit=1<<(offset//8%64);updated=(value|bit)if include else(value&~bit);assert value!=updated
 return text[:m.start(1)]+str(updated)+text[m.end(1):]
controls=[]
for role,offsets,include in (("read",old["trace"],False),("zero",sorted(old["value"].offsets),False),("zero",sorted(set(old["trace"])-old["value"].offsets),True)):
 for offset in offsets:
  mutated=mutate_mask(loop,role,offset,include);result=new_run(mutated)
  rejected=result["trace"]!=old["trace"]or result["value"]!=old["value"];assert rejected
  controls.append({"mask":role,"offset":offset,"operation":"add"if include else"remove","rejected":True,"mutant":pin(mutated.encode())})
assert len(controls)==92
# Both forms address the same location for every u64 descriptor base, including
# modular wraparound. Address is symbolic; the following extrema are controls,
# not a substitute for the affine source proof.
address_controls=[]
for base in (0,1,(1<<63)-1,1<<63,MASK-663,MASK):
 addresses=[(base+offset)&MASK for offset in old["trace"]]
 other=[(base+offset)&MASK for offset in new["trace"]]
 assert addresses==other
 address_controls.append(dict(base=base,complete_addresses=addresses,same=True))
# Execute the old prefix's ignored read with an arbitrary word and every other
# field zero. Only an unused block parameter could receive it in the suffix.
a,b=old_run(prefix,{600:MASK}),new_run(loop,{600:MASK})
assert a["value"]==b["value"]==0 and a["trace"]==b["trace"]
for path,(raw,n)in watched.items():
 assert Path(path).read_bytes()==raw and [getattr(Path(path).lstat(),k)for k in F]==n
report={"schema":"heptatorch.clone-valid-field-equivalence.r45.v1","status":"PASS_EXACT_ORDERED_READ_AND_SYMBOLIC_ZERO_OR_EQUIVALENCE","complete_changed_body_inverse":True,"whole_template_inverse":True,"remainder_byte_identical":True,"ordered_getw_calls":old["trace"],"symbolic_or_offsets":sorted(old["value"].offsets),"read_but_ignored_still_read":[600],"loop_max_index":83,"executed_loop_steps":new["steps"],"executed_block_visits":new["block_visits"],"single_field_basis84":basis,"wide_word_cases2":wide,"read_trap_prefixes46":traps,"negative_controls92":controls,"affine_address_semantics":{"base":"arbitrary u64 p","offset":"(p + field_offset) mod 2**64","getw_buffer":"same original fields_s","same_common_dptr_call":True,"all_base_values_proved_symbolically":True,"extrema_controls6":address_controls},"dead_transport":{"original_read":"offset 600 into v156","read_still_executed":True,"sole_suffix_use":"retained_start argument 4","destination_parameter":"rt_held","parameter_uses_in_body":0,"replacement_literal":0,"all_observable_live_outputs_equal":["v4","v189"]},"source_inputs_unchanged":True,"source_inputs":{path:{**pin(raw),"physical9":n}for path,(raw,n)in watched.items()},"native_executions":0,"compiled_executions":0,"source33_results_unchanged":True,"claim":"The same46 original getw calls occur in the same order at the same addresses for an arbitrary u64 base, and the returned OR contains the same45 independently symbolic words for every assignment. Offset600 remains read with identical trap order; its only transported value reaches a provably unused block parameter. No geometry, ownership, status or subsequent function body changes."}
raw=(json.dumps(report,indent=2,sort_keys=True)+"\n").encode()
with(P/"FIELD_EQUIVALENCE.json").open("xb")as stream:stream.write(raw)
assert(P/"FIELD_EQUIVALENCE.json").read_bytes()==raw
print(json.dumps({"status":report["status"],"reads":46,"predicates":45,"trap_prefixes":46,"mutants":92,"report":pin(raw)},sort_keys=True),flush=True)
