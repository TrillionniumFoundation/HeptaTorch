"""Finite structural regressions; no HIA execution or tensors."""
def unit(body,external=b""):
 return b"hia-asm.v1 hepta.hia.program.v8 regression\nexports(probe)\n"+external+body.encode()
def run(C,T,V):
 rows=[]
 def good(name,raw,removed):
  after,proof=T.transform(C,raw);v=V.verify(C,raw,after)
  assert proof["removed_parameters"]==v["deleted_parameters"]==removed
  assert T.inverse(after,proof)==raw
  again,p2=T.transform(C,after);assert again==after and p2["removed_parameters"]==0
  rows.append(dict(name=name,status="PASS_STATIC",before=C.pin(raw),after=C.pin(after),removed=removed,whole_inverse=True,idempotent=True))
  return after,proof
 def bad(name,before,after):
  try:V.verify(C,before,after)
  except ValueError as e:rows.append(dict(name=name,status="PASS_REJECTED",message=str(e)));return
  raise AssertionError("invalid projection accepted: "+name)
 deadloop=unit("""fn probe(x:u64,c:bool) -> (u64) effects() entry(start)
block start(x:u64,c:bool)
  jump loop(x,c)
block loop(lx:u64,lc:bool)
  branch lc back(lx,lc) done()
block back(bx:u64,bc:bool)
  jump loop(bx,bc)
block done()
  zero:u64 = const() {"value":0}
  ret(zero)
end
""")
 a,p=good("loop_carried_only_dead_values_removed",deadloop,2)
 assert b"block loop(lc:bool)\n"in a and b"block back(bc:bool)\n"in a
 liveback=unit("""fn probe(x:u64,c:bool) -> (u64) effects() entry(start)
block start(x:u64,c:bool)
  jump loop(x,c)
block loop(lx:u64,lc:bool)
  jump back(lx,lc)
block back(bx:u64,bc:bool)
  branch bc loop(bx,bc) done(bx)
block done(result:u64)
  ret(result)
end
""")
 a,p=good("live_value_propagates_across_backedge",liveback,0);assert a==liveback
 opaque=unit("""fn probe(s:mutbuf,x:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,x:u64)
  jump work(s,x)
block work(ws:mutbuf,wx:u64)
  unused:u64 = call(ws,wx) {"function":"opaque"}
  zero:u64 = const() {"value":0}
  ret(zero)
end
""",external=b"fn opaque(s:mutbuf,x:u64) -> (u64) effects(read,write,trap) external()\n")
 a,p=good("unused_call_result_keeps_all_call_operands",opaque,0);assert a==opaque
 good("discard_call_result_keeps_operands",opaque.replace(b"unused:u64 = call",b"_ = call"),0)
 empty=unit("""fn probe(x:u64) -> (u64) effects() entry(start)
block start(x:u64)
  jump done(x)
block done(unused:u64)
  result:u64 = const() {"value":18446744073709551615}
  ret(result)
end
""")
 e,p=good("all_internal_parameters_can_become_empty",empty,1)
 assert b"jump done()\n"in e and b"block done()\n"in e
 branch=unit("""fn probe(x:u64,y:u64,c:bool) -> (u64) effects() entry(start)
block start(x:u64,y:u64,c:bool)
  branch c done(x,y) done(y,x)
block done(value:u64,unused:u64)
  ret(value)
end
""")
 a,p=good("same_target_edges_preserve_independent_positions",branch,1)
 bad("wrong_same_type_edge_projection",branch,a.replace(b"done(x) done(y)",b"done(y) done(y)"))
 bad("deleted_live_return_parameter",branch,a.replace(b"block done(value:u64)",b"block done()").replace(b"done(x) done(y)",b"done() done()"))
 bad("changed_branch_condition",branch,a.replace(b"branch c",b"branch x"))
 bad("changed_nonfunction_exports",branch,a.replace(b"exports(probe)",b"exports(other)"))
 bad("changed_constant_operation",empty,e.replace(b'{"value":18446744073709551615}',b'{"value":0}'))
 late=unit("""fn probe(x:u64) -> (u64) effects() entry(start)
block done(unused:u64)
  answer:u64 = const() {"value":0}
  ret(answer)
block start(x:u64)
  jump done(x)
end
""")
 a,p=good("entry_not_physical_first",late,1)
 assert a.index(b"block done(")<a.index(b"block start(")and b"block start(x:u64)"in a
 pure=unit("""fn probe(x:u64) -> (u64) effects() entry(start)
block start(x:u64)
  jump work(x)
block work(wx:u64)
  c:u64 = const() {"value":1}
  unused:u64 = int.add.checked(wx,c)
  answer:u64 = const() {"value":0}
  ret(answer)
end
""")
 a,p=good("unused_checked_result_preserves_operand_and_trap",pure,0);assert a==pure
 bad("operation_deletion",pure,a.replace(b"  unused:u64 = int.add.checked(wx,c)\n",b""))
 return dict(status="PASS_FINITE_STRUCTURAL_REGRESSIONS",cases=rows,count=len(rows),
  no_HIA_execution=True,no_native_or_Torch=True,no_numeric_or_GC_qualification=True)
