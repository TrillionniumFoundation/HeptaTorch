"""Independent lexical declaration uniqueness for complete typed HIA functions.
This supplements the unchanged original builder and SSA capacity checker.
A formal list and its identical entry list are one entry binding; every other
non-discard block parameter and instruction result defines one function name.
Instruction operands and attribute strings never declare names.
"""
import hashlib,re
NAME=rb"[A-Za-z_][A-Za-z_0-9]*"
TYPED=re.compile(rb"("+NAME+rb"):("+NAME+rb")")
HEADER=re.compile(rb"fn ("+NAME+rb")\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(("+NAME+rb")\)\n")
BLOCK=re.compile(rb"block ("+NAME+rb")\(([^\n]*)\)")
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def typed(raw,multi=False):
 if not raw:return []
 if raw.startswith(b"("):
  need(multi and raw.endswith(b")"),"complete parenthesized instruction results")
  raw=raw[1:-1]
 out=[]
 for part in raw.split(b","):
  m=TYPED.fullmatch(part.strip());need(m is not None,"complete typed declaration")
  out.append(m.groups())
 return out
def inspect_function(body):
 need(isinstance(body,bytes),"whole body bytes")
 h=HEADER.match(body);need(h is not None and body.endswith(b"\nend\n"),"complete defined HIA function")
 formal=typed(h[2]);entry=h[5];blocks={};definitions={};duplicates=[];block=None;result_count=0;parameter_count=0;discards=0
 def add(items,line,kind):
  nonlocal result_count,parameter_count,discards
  for name,type_name in items:
   if name==b"_":discards+=1;continue
   row=dict(name=name.decode(),type=type_name.decode(),block=block.decode(),line=line,kind=kind)
   if kind=="block_parameter":parameter_count+=1
   else:result_count+=1
   if name in definitions:duplicates.append(dict(first=definitions[name],second=row))
   else:definitions[name]=row
 for line_no,line in enumerate(body[h.end():].splitlines(),2):
  if line.startswith(b"block "):
   bm=BLOCK.fullmatch(line);need(bm is not None,"complete block declaration")
   block=bm[1];need(block not in blocks,"unique block label")
   rows=typed(bm[2]);blocks[block]=rows;add(rows,line_no,"block_parameter")
  elif line.startswith(b"  ")and b" = "in line:
   need(block is not None,"instruction follows a block")
   lhs=line.split(b" = ",1)[0].strip()
   if lhs==b"_":discards+=1
   else:add(typed(lhs,True),line_no,"instruction_result")
 need(entry in blocks,"declared entry block")
 need(formal==blocks[entry],"formal and entry names, order, types are the same binding")
 return dict(function=h[1].decode(),source=pin(body),status="FAIL_DUPLICATE_DECLARATION"if duplicates else"PASS_UNIQUE_DECLARATIONS",
  formal_entry_same_binding=True,blocks=len(blocks),named_block_parameters=parameter_count,named_instruction_results=result_count,
  named_declarations=parameter_count+result_count,unique_names=len(definitions),discard_results_or_parameters=discards,duplicates=duplicates)
def scan(parser,runtime,units):
 rp=parser.parse_source(runtime)
 aggregate=[inspect_function(body)for body in rp["definitions"].values()]
 unit_rows=[]
 for entry,raw,parsed in units:
  checked=parser.parse_source(raw,unit=True)
  need(checked["definitions"]==parsed["definitions"],"complete unit parse")
  unit_rows.append(dict(name=entry["name"],source=pin(raw),functions=[inspect_function(body)for body in checked["definitions"].values()]))
 violations=[dict(scope="aggregate",**r)for r in aggregate if r["duplicates"]]
 violations +=[dict(scope=u["name"],**r)for u in unit_rows for r in u["functions"]if r["duplicates"]]
 return dict(schema="r47.complete-hia-declaration-uniqueness.v1",status="FAIL_DECLARATION_UNIQUENESS"if violations else"PASS_COMPLETE_DECLARATION_UNIQUENESS",
  runtime=pin(runtime),aggregate_functions=len(aggregate),unit_count=len(unit_rows),unit_function_instances=sum(len(u["functions"])for u in unit_rows),
  aggregate=aggregate,units=unit_rows,violations=violations,original_builder_unchanged=True,original_ssa_capacity_checker_unchanged=True,
  compiler_executed=False,native_executed=False)
def negative_controls():
 base=b'fn declaration_control(s:mutbuf,n:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,n:u64)\n  zero:u64 = const() {"value":0}\n  pair0:u64,pair1:bool = int.add.checked(n,zero)\n  branch pair1 done(pair0) done(n)\nblock done(value:u64)\n  ret(value)\nend\n'
 good=inspect_function(base);need(not good["duplicates"]and good["named_declarations"]==6,"formal alias counted once and all multi-results")
 mutants=[
  ("instruction_duplicate",base.replace(b"zero:u64 =",b"n:u64 =",1)),
  ("block_parameter_duplicate",base.replace(b"done(value:u64)",b"done(n:u64)",1)),
  ("multi_result_duplicate",base.replace(b"pair1:bool =",b"zero:bool =",1)),
  ("multi_result_parenthesized_duplicate",base.replace(b"pair0:u64,pair1:bool =",b"(pair0:u64,n:bool) =",1))]
 results=[]
 for name,raw in mutants:
  r=inspect_function(raw);need(r["duplicates"],"negative control rejected "+name)
  results.append(dict(name=name,source=pin(raw),duplicate_count=len(r["duplicates"])))
 changed=base.replace(b"fn declaration_control(s:mutbuf,n:u64)",b"fn declaration_control(s:mutbuf,other:u64)",1)
 try:inspect_function(changed)
 except ValueError as e:need(str(e)=="formal and entry names, order, types are the same binding","specific formal rejection")
 else:raise ValueError("formal binding mutation accepted")
 results.append(dict(name="formal_entry_mismatch",source=pin(changed),expected_rejection=True))
 operands=base.replace(b'{"value":0}',b'{"value":0,"label":"n:u64,zero:u64"}',1)
 need(not inspect_function(operands)["duplicates"],"attribute strings are not declarations")
 discards=base.replace(b"  ret(value)",b'  _:u64 = const() {"value":0}\n  _:u64 = const() {"value":1}\n  _ = call(value) {"function":"discard_control"}\n  ret(value)',1)
 need(not inspect_function(discards)["duplicates"]and inspect_function(discards)["discard_results_or_parameters"]==3,"explicit discard results")
 return dict(status="PASS_DECLARATION_CONTROLS",positive_controls=3,negative_controls=5,controls=results,base=pin(base))
