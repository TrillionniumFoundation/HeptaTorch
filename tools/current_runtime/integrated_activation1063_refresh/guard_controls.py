#!/usr/bin/env python3
"""Interpret actual inserted HIA guards; this is source verification, never native qualification."""
import itertools,json,re,struct
MAX32_AS64=5183643170566569984
INF64=9218868437227405312
MASK64=9223372036854775807
def need(value,message):
 if not value:raise AssertionError(message)
def split_params(text):
 return [] if not text else [tuple(x.split(":")) for x in text.split(",")]
def parse(body):
 text=body.decode();header=text.splitlines()[0]
 match=re.fullmatch(r"fn (\w+)\((.*?)\) -> \(u64\) effects\(read,write,trap\) entry\((\w+)\)",header)
 need(match is not None,"actual full function header")
 blocks={}
 for item in re.finditer(r"(?m)^block (\w+)\((.*?)\)\n([\s\S]*?)(?=^block |^end\n)",text):
  name=item.group(1);need(name not in blocks,"unique actual HIA block")
  blocks[name]=(split_params(item.group(2)),item.group(3).splitlines())
 need(match.group(3) in blocks,"entry is an actual block")
 need([t for n,t in split_params(match.group(2))]==[t for n,t in blocks[match.group(3)][0]],"full function entry ABI")
 return match.group(1),match.group(3),split_params(match.group(2)),blocks
def block_abi(body):
 name,entry,args,blocks=parse(body);count=0
 for label,(params,lines) in blocks.items():
  scope=dict(params);need(len(scope)==len(params),"unique block parameters")
  for line in lines:
   line=line.strip()
   instruction=re.match(r"(\w+):(\w+) = ([A-Za-z0-9_.]+)\((.*?)\)",line)
   if instruction:
    target,kind,operation,operands=instruction.groups()
    need(target not in scope,"unique local SSA definition")
    operands=[] if not operands else operands.split(",")
    need(all(x in scope for x in operands),"all actual instruction operands defined in block")
    scope[target]=kind;continue
   if line.startswith("branch "):
    match=re.fullmatch(r"branch (\w+) (\w+)\((.*?)\) (\w+)\((.*?)\)",line)
    need(match is not None and scope.get(match.group(1))=="bool","typed real conditional branch")
    routes=((match.group(2),match.group(3)),(match.group(4),match.group(5)))
   elif line.startswith("jump "):
    match=re.fullmatch(r"jump (\w+)\((.*?)\)",line);need(match is not None,"real unconditional branch")
    routes=((match.group(1),match.group(2)),)
   elif line.startswith("ret("):
    result=line[4:-1];need(scope.get(result)=="u64","actual scalar return ABI");continue
   else:need(not line,"no unparsed HIA source");continue
   for target,values in routes:
    actual=[] if not values else values.split(",")
    need(target in blocks and len(actual)==len(blocks[target][0]),"all complete branch arities")
    need(all(x in scope and scope[x]==kind for x,(parameter,kind) in zip(actual,blocks[target][0])),"all branch argument types")
    count+=1
 return dict(function=name,blocks=len(blocks),branch_routes=count)
def run_prefix(body,values,refresh_result,entry_override=None):
 name,entry,args,blocks=parse(body);label=entry if entry_override is None else entry_override
 arguments=list(values);refreshes=[];descriptor_reads=[]
 for step in range(20):
  if label in ("start","failure","b8","b9","b15","b16"):
   return dict(target=label,arguments=arguments,refreshes=refreshes,descriptor_reads=descriptor_reads)
  params,lines=blocks[label];need(len(params)==len(arguments),"actual entry arguments")
  scope={n:v for (n,t),v in zip(params,arguments)};selected=False
  for line in lines:
   line=line.strip()
   match=re.match(r"(\w+):(\w+) = ([A-Za-z0-9_.]+)\((.*?)\)(.*)",line)
   if match:
    target,kind,op,raw_args,attrs=match.groups();operands=[] if not raw_args else [scope[x] for x in raw_args.split(",")]
    if op=="const":value=json.loads(attrs)["value"]
    elif op=="bit.and":value=operands[0]&operands[1]
    elif op=="bool.and":value=bool(operands[0] and operands[1])
    elif op=="bool.or":value=bool(operands[0] or operands[1])
    elif op=="compare.eq":value=operands[0]==operands[1]
    elif op=="compare.ne":value=operands[0]!=operands[1]
    elif op=="compare.gt":value=operands[0]>operands[1]
    elif op=="compare.lt":value=operands[0]<operands[1]
    elif op=="call":
     callee=json.loads(attrs)["function"]
     if callee=="to_view_refresh":
      refreshes.append(operands);value=refresh_result
     elif callee=="dptr":
      descriptor_reads.append(operands);need(len(refreshes)==1,"descriptor recomputed only after refresh");value=987654
     else:raise AssertionError("unexpected call in new native prefix: "+callee)
    else:raise AssertionError("unexpected operation in inserted actual HIA prefix: "+op)
    scope[target]=value;continue
   if line.startswith("branch "):
    match=re.fullmatch(r"branch (\w+) (\w+)\((.*?)\) (\w+)\((.*?)\)",line);need(match is not None,"parsed native branch")
    target,raw_args=(match.group(2),match.group(3)) if scope[match.group(1)] else (match.group(4),match.group(5))
   elif line.startswith("jump "):
    match=re.fullmatch(r"jump (\w+)\((.*?)\)",line);need(match is not None,"parsed native jump");target,raw_args=match.groups()
   else:raise AssertionError("unexpected line in inserted actual HIA prefix: "+line)
   label=target;arguments=[] if not raw_args else [scope[x] for x in raw_args.split(",")];selected=True;break
  need(selected,"inserted guard reaches a complete branch")
 raise AssertionError("bounded native prefix did not reach the original body")
def observe(p,parent,candidate):
 before,after=p.bodies(parent),p.bodies(candidate)
 converter=before["native_hardtanh_bound_convert"]
 need(str(MAX32_AS64).encode() in converter and str(INF64).encode() in converter,
      "actual original scalar converter contains the declared IEEE limits")
 table=p.patches();abi=[block_abi(after[row["function"]]) for row in table]
 magnitudes=(0,1,0x3ff0000000000000,MAX32_AS64-1,MAX32_AS64,MAX32_AS64+1,0x47f0000000000000,INF64-1,INF64,INF64+1,0x7ff8000000000000)
 words=tuple(dict.fromkeys(x|sign for x in magnitudes for sign in (0,1<<63)))
 counts={};rows=[]
 for row in table:
  name=row["function"]
  if name=="softmax":continue
  body=after[name];_,_,args,blocks=parse(body)
  converted=row["converted_parameters"];counter=0
  for selected in itertools.product(words,repeat=len(converted)):
   selected=dict(zip(converted,selected))
   original_values={"s":123,"x":456,"kind":1,**selected}
   values=[original_values[n.removeprefix("early_")] for n,t in args]
   bad=any(MAX32_AS64<(x&MASK64)<INF64 for x in selected.values())
   if name=="native_parameterized_hardtanh" and any((x&MASK64)>INF64 for x in selected.values()):bad=False
   for result in (0,1):
    observed=run_prefix(body,values,result)
    if bad:
     need(observed["target"]=="start" and observed["arguments"]==values and not observed["refreshes"],
          "invalid parameter preserves the entire original OOM/allocation/errno path")
    elif result:
     need(observed["target"]=="start" and observed["arguments"]==values and observed["refreshes"]==[[123,456]],
          "valid call refreshes the real view exactly once before unchanged original body")
    else:
     need(observed["target"]=="failure" and observed["arguments"]==[] and observed["refreshes"]==[[123,456]],
          "refresh refusal reaches original zero return without fabricated errno")
    counter+=1
  counts[name]=counter
  rows.append(dict(function=name,cases=counter,actual_complete_hia_prefix_interpreted=True))
 soft=after["softmax"];counter=0
 for op in (20,21):
  for result in (0,1):
   scalar=run_prefix(soft,[123,op,456],result,"early_scalar_refresh")
   need(scalar["refreshes"]==[[123,456]],"one scalar actual refresh call")
   need(scalar["target"]==("b8" if result else "b9"),"original scalar allocation/error block")
   need(scalar["arguments"]==([123,op,456,987654] if result else [123]),"scalar ABI and fresh descriptor")
   counter+=1
   for rank in (1,2,3,4):
    for dim in range(rank):
     ranked=run_prefix(soft,[123,op,456,dim,rank],result,"early_rank_refresh")
     need(ranked["refreshes"]==[[123,456]],"one rank actual refresh call")
     need(ranked["target"]==("b15" if result else "b16"),"original ranked allocation/error block")
     need(ranked["arguments"]==([123,op,456,dim,987654,rank] if result else [123]),"rank ABI and normalized dimension preserved")
     counter+=1
 counts["softmax"]=counter;rows.append(dict(function="softmax",cases=counter,actual_complete_hia_prefix_interpreted=True))
 return dict(status="PASS_SOURCE_GUARD_INTERPRETATION_ONLY",scalar_word_patterns=len(words),cases=sum(counts.values()),
  cases_by_function=counts,functions=rows,complete_ssa_and_block_abi=abi,
  original_converter_sha256=p.sha(converter),original_parameter_reject_paths_preserved=True,
  hardtanh_nan_overflow_cross_product_covered=True,softmax_both_preallocation_paths_covered=True,
  native_runtime_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
