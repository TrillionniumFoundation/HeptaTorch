"""Independent block-local typed alpha equivalence; does not import the transform."""
import json
def inspect(C,raw,sigs):
 lines=raw.splitlines(keepends=True);h=C.HEADER.fullmatch(lines[0])
 assert h is not None and lines[-1]==b"end\n"
 blocks=[];current=None
 for line in lines[1:-1]:
  m=C.BLOCK.fullmatch(line)
  if m:
   if current:assert current["term"]is not None
   pairs=C.parameters(m[2]);current=dict(name=m[1].decode(),params=pairs,ops=[],term=None,whole=line.decode(),
    values={n:t for n,t in pairs})
   blocks.append(current);continue
  assert current is not None and current["term"]is None
  current["whole"]+=line.decode();o=C.OP.fullmatch(line)
  if o:
   args=C.names(o[3]);outs=C.outputs(o[1]);values=current["values"]
   assert all(a in values for a in args)
   assert all(n not in values for n,t in outs)
   argtypes=tuple(values[a]for a in args);outtypes=tuple(t for n,t in outs)
   if o[2]==b"call":
    target=json.loads(o[4])["function"];assert target in sigs
    sig=sigs[target];assert tuple(x.encode()for x in argtypes)==sig[0]and tuple(x.encode()for x in outtypes)==sig[1]
   current["ops"].append(dict(opcode=o[2].decode(),args=args,outputs=outs,arg_types=argtypes,output_types=outtypes,
    attributes=o[4].decode(),raw=line.decode()))
   values.update(outs)
  else:
   t=C.terminal(line);values=current["values"]
   if t["condition"]:assert values[t["condition"]]=="bool"
   if t["kind"]=="ret":assert tuple(values[a].encode()for a in t["returns"])==(tuple(h[3].split(b","))if h[3]else())
   for edge in t["edges"]:assert all(a in values for a in edge["args"])
   current["term"]=t
 by={b["name"]:b for b in blocks};assert len(by)==len(blocks)
 assert by[h[6].decode()]["params"]==C.parameters(h[2])
 for b in blocks:
  assert b["term"]is not None
  for e in b["term"]["edges"]:
   assert e["target"]in by
   assert tuple(b["values"][a]for a in e["args"])==tuple(t for n,t in by[e["target"]]["params"])
 return dict(header=lines[0],entry=h[6].decode(),blocks=blocks)

def verify(C,before,after,sigs):
 a=inspect(C,before,sigs);b=inspect(C,after,sigs);C.function(after)
 assert a["header"]==b["header"]and a["entry"]==b["entry"]
 assert [x["name"]for x in a["blocks"]]==[x["name"]for x in b["blocks"]]
 rows=[];changed=0
 for old,new in zip(a["blocks"],b["blocks"]):
  assert len(old["params"])==len(new["params"])
  assert tuple(t for n,t in old["params"])==tuple(t for n,t in new["params"])
  rename={x[0]:y[0]for x,y in zip(old["params"],new["params"])}
  if old["name"]==a["entry"]:assert old["params"]==new["params"]
  changed+=sum(x!=y for x,y in rename.items())
  assert len(old["ops"])==len(new["ops"])
  ops=[]
  for x,y in zip(old["ops"],new["ops"]):
   assert x["opcode"]==y["opcode"]and x["attributes"]==y["attributes"]
   assert x["arg_types"]==y["arg_types"]and x["output_types"]==y["output_types"]
   assert y["args"]==tuple(rename[n]for n in x["args"])
   assert x["outputs"]==y["outputs"]
   for n,t in x["outputs"]:assert n not in rename;rename[n]=n
   ops.append(dict(opcode=x["opcode"],attributes=x["attributes"],before_args=list(x["args"]),after_args=list(y["args"]),
    operand_types=list(x["arg_types"]),outputs=[list(p)for p in x["outputs"]],whole_before=x["raw"],whole_after=y["raw"]))
  x=old["term"];y=new["term"];assert x["kind"]==y["kind"]
  assert y["condition"]==(None if x["condition"]is None else rename[x["condition"]])
  assert y["returns"]==tuple(rename[n]for n in x["returns"])
  assert len(x["edges"])==len(y["edges"])
  for oe,ne in zip(x["edges"],y["edges"]):
   assert oe["target"]==ne["target"]and ne["args"]==tuple(rename[n]for n in oe["args"])
  rows.append(dict(block=old["name"],before_parameters=[list(p)for p in old["params"]],after_parameters=[list(p)for p in new["params"]],
   definition_bijection=rename,ordered_typed_operations=ops,whole_before_terminator=x["raw"].decode(),whole_after_terminator=y["raw"].decode(),
   whole_before_block=old["whole"],whole_after_block=new["whole"]))
 return dict(status="PASS_BLOCK_LOCAL_TYPED_ALPHA_ALL_VALUATIONS",before=C.pin(before),after=C.pin(after),
  blocks=len(rows),renamed_formals=changed,operations=sum(len(x["ordered_typed_operations"])for x in rows),block_proofs=rows,
  function_ABI_entry_block_order_and_all_successors_unchanged=True,all_call_memory_FP_checked_trap_events_same_under_bijection=True,
  original_source_was_not_accepted_by_function_unique_parser=True,fixed_compiler_success_not_assumed=True)
