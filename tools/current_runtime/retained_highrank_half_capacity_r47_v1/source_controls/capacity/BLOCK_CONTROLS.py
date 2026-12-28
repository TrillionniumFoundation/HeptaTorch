"""Adversarial controls for typed block action and edge equivalence."""
import copy
def run(B,T):
 source=b'''fn tail_control(s:mutbuf,x:u64,b:bool) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,x:u64,b:bool)
  branch b left(s,x) right(s,x)
block left(ls:mutbuf,lx:u64)
  lzero:u64 = const() {"value":0}
  _ = call(ls,lzero) {"function":"effect_mark"}
  lsum:u64 = int.add.wrap(lx,lzero)
  ret(lsum)
block right(rs:mutbuf,rx:u64)
  rzero:u64 = const() {"value":0}
  _ = call(rs,rzero) {"function":"effect_mark"}
  rsum:u64 = int.add.wrap(rx,rzero)
  ret(rsum)
end
'''
 after,proof=T.forward(source,B);positive=T.verify_relation(source,after,proof,B)
 T.need(positive["blocks_removed"]==1 and len(proof["mapping"])==3,"positive complete block quotient")
 variants=[
 ("constant_value",after.replace(b'{"value":0}',b'{"value":1}',1),None),
 ("side_effect_callee",after.replace(b'"effect_mark"',b'"different_effect"',1),None),
 ("integer_operator",after.replace(b"int.add.wrap",b"int.sub.wrap",1),None),
 ("return_operand",after.replace(b"  ret(lsum)",b"  ret(lzero)",1),None),
 ("action_order",after.replace(b'  _ = call(ls,lzero) {"function":"effect_mark"}\n  lsum:u64 = int.add.wrap(lx,lzero)',b'  lsum:u64 = int.add.wrap(lx,lzero)\n  _ = call(ls,lzero) {"function":"effect_mark"}',1),None),
 ("edge_argument_order",after.replace(b"left(s,x)",b"left(x,s)",1),None),
 ("lost_mapping",after,{"drop":"right"}),
 ("entry_mapping",after,{"entry":"left"}),
 ("nonexistent_target",after,{"right":"ghost"}),
 ("formal_entry_mismatch",after.replace(b"tail_control(s:mutbuf,x:u64,b:bool)",b"tail_control(s:mutbuf,other:u64,b:bool)",1),None),
 ("cross_block_use",after.replace(b"int.add.wrap(lx,lzero)",b"int.add.wrap(x,lzero)",1),None)]
 checks=[]
 for name,mutated,mapping_edit in variants:
  p=copy.deepcopy(proof);p["after"]=T.pin(mutated);p["whole_after_utf8"]=mutated.decode()
  if mapping_edit:
   if "drop"in mapping_edit:del p["mapping"][mapping_edit["drop"]]
   elif "entry"in mapping_edit:p["mapping"]["start"]=mapping_edit["entry"]
   else:p["mapping"].update(mapping_edit)
  try:T.verify_relation(source,mutated,p,B)
  except (ValueError,KeyError)as error:checks.append(dict(name=name,status="REJECTED",source=T.pin(mutated),error=str(error)))
  else:raise ValueError("invalid block relation accepted: "+name)
 different=source.replace(b'  rzero:u64 = const() {"value":0}',b'  rzero:u64 = const() {"value":1}',1)
 d,p=T.forward(different,B);T.need(d==different and not p["removed_blocks"],"distinct actions never merge");T.verify_relation(different,d,p,B)
 again,p=T.forward(after,B);T.need(again==after and not p["removed_blocks"],"minimal fixture idempotent")
 return dict(schema="r47.alpha-equivalent-block-controls.v1",status="PASS_TYPED_ACTION_EDGE_RELATION_CONTROLS",positive_controls=3,negative_controls=len(checks),checks=checks,whole_before_utf8=source.decode(),whole_after_utf8=after.decode(),proof=proof,actual_native=False)
