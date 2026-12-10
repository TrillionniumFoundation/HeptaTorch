#!/usr/bin/env python3
"""Interpret the actual metadata dispatcher and validate SSA/branch ABI; no native claim."""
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
def dispatch(body,opcode,resolved,public,delegated):
 name,entry,args,blocks=parse(body)
 label=entry;arguments=[11,22,33,64,256];trace=[]
 for iteration in range(4):
  params,lines=blocks[label];need(len(params)==len(arguments),"entry/branch actual argument count")
  scope={n:v for (n,t),v in zip(params,arguments)}
  for line in lines:
   line=line.strip()
   match=re.match(r"(\w+):(\w+) = ([A-Za-z0-9_.]+)\((.*?)\)(.*)",line)
   if match:
    target,kind,op,raw_args,attrs=match.groups()
    operands=[] if not raw_args else [scope[x] for x in raw_args.split(",")]
    if op=="const":value=json.loads(attrs)["value"]
    elif op=="compare.eq":value=operands[0]==operands[1]
    elif op=="int.add.wrap":value=(operands[0]+operands[1])&((1<<64)-1)
    elif op=="call":
     callee=json.loads(attrs)["function"];trace.append(dict(function=callee,arguments=operands))
     if callee=="getr":
      need(operands[0]==11 and operands[1] in (64,72),"exact original packet reads")
      value=opcode if operands[1]==64 else 0x12340001
     elif callee=="resolve_handle":need(operands==[33,0x12340001],"same exact public handle resolution");value=resolved
     elif callee in ("public_node","to_view_public"):need(operands==[33,resolved],"same resolved public Tensor argument");value=public
     elif callee=="view_previous_inspect_command":need(operands==[11,22,33,64,256],"all original delegation arguments");value=delegated
     else:raise AssertionError("undeclared metadata dispatcher call: "+callee)
    else:raise AssertionError("undeclared metadata dispatcher instruction: "+op)
    scope[target]=value;continue
   if line.startswith("ret("):return dict(value=scope[line[4:-1]],trace=trace)
   if line.startswith("branch "):
    match=re.fullmatch(r"branch (\w+) (\w+)\((.*?)\) (\w+)\((.*?)\)",line)
    target,raw_args=(match.group(2),match.group(3)) if scope[match.group(1)] else (match.group(4),match.group(5))
   elif line.startswith("jump "):
    match=re.fullmatch(r"jump (\w+)\((.*?)\)",line);target,raw_args=match.groups()
   else:raise AssertionError("unknown actual source terminator")
   label=target;arguments=[] if not raw_args else [scope[x] for x in raw_args.split(",")];break
 raise AssertionError("bounded native dispatcher interpretation did not return")
def observe(p,parent,candidate):
 old,new=p.bodies(parent),p.bodies(candidate);name="inspect_command"
 abi=block_abi(new[name]);count=0
 for opcode in tuple(range(128))+((1<<64)-1,):
  for resolved,public,delegated in itertools.product((0,41,(1<<64)-1),(0,41),(0,99)):
   before=dispatch(old[name],opcode,resolved,public,delegated)
   after=dispatch(new[name],opcode,resolved,public,delegated)
   expected=[dict(row,function="public_node") if row["function"]=="to_view_public" else row for row in before["trace"]]
   need(after["trace"]==expected and after["value"]==before["value"]==delegated,"only opcode13 validated public read replaces full history refresh")
   need(sum(row["function"]=="public_node" for row in after["trace"])==int(opcode==13),"no extra validation on unrelated opcodes")
   need(not any(row["function"] in ("to_view_public","to_view_refresh","to_view_sync_requires") for row in after["trace"]),"metadata never rebuilds history or scans unrelated views")
   count+=1
 for unchanged in ("public_node","resolve_handle","view_previous_inspect_command","to_view_refresh","history_capture",
  "history_retained_target","history_retained_enabled","leaf_requires_grad","to_view_sync_requires"):
  need(old[unchanged]==new[unchanged],"complete inherited behavior unchanged: "+unchanged)
 need(b'"function":"to_view_sync_requires"' in old["leaf_requires_grad"],"normal successful leaf requires changes already synchronize view metadata")
 return dict(status="PASS_ACTUAL_METADATA_SOURCE_DISPATCH_ONLY",cases=count,source_sha256=p.sha(candidate),ssa_and_block_abi=abi,
  original_handle_validation_preserved=True,old_hook_removal_on_real_refresh_unchanged=True,existing_requires_sync_unchanged=True,
  actual_native_execution=False,numerical_qualification_transferred=False)
