"""Merge exact alpha-equivalent non-entry blocks without changing their actions."""
import hashlib,re
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def rewrite_terminal(line,aliases,B):
 m=B.BRANCH.fullmatch(line)
 if m:return "  branch "+m[1]+" "+aliases.get(m[2],m[2])+"("+m[3]+") "+aliases.get(m[4],m[4])+"("+m[5]+")"
 m=B.JUMP.fullmatch(line)
 if m:return "  jump "+aliases.get(m[1],m[1])+"("+m[2]+")"
 return line
def forward(raw,B):
 f=B.parse_function(raw);groups=B.groups(f);aliases={r["drop"]:r["keep"]for r in groups}
 mapping={n:aliases.get(n,n)for n in f["blocks"]};pieces=[f["header"]+"\n"]
 for name,block in f["blocks"].items():
  if name in aliases:continue
  lines=block["text"].splitlines();lines[-1]=rewrite_terminal(lines[-1],aliases,B);pieces.append("\n".join(lines)+"\n")
 pieces.append("end\n");result="".join(pieces).encode("ascii")
 return result,dict(schema="r47.hia-alpha-block-quotient.v1",before=pin(raw),after=pin(result),mapping=mapping,removed_blocks=groups,whole_before_utf8=raw.decode("ascii"),whole_after_utf8=result.decode("ascii"))
def verify_relation(before,after,proof,B):
 need(pin(before)==proof["before"]and pin(after)==proof["after"],"whole proof identity")
 need(before.decode()==proof["whole_before_utf8"]and after.decode()==proof["whole_after_utf8"],"whole proof source")
 old=B.parse_function(before);new=B.parse_function(after);mapping=proof["mapping"]
 need(old["header"]==new["header"]and old["entry"]==new["entry"],"entry header preserved")
 need(set(mapping)==set(old["blocks"])and set(mapping.values())==set(new["blocks"]),"total surjective block map")
 need(mapping[old["entry"]]==old["entry"],"entry remains entry")
 need(list(new["blocks"])==[n for n in old["blocks"]if n in new["blocks"]],"kept block order")
 for name,block in new["blocks"].items():
  need(name in old["blocks"]and mapping[name]==name,"canonical block remains itself")
  a=old["blocks"][name]["text"].splitlines();b=block["text"].splitlines()
  need(a[:-1]==b[:-1],"all retained declarations and action bytes unchanged")
  need(a[-1]==b[-1]or B.BRANCH.fullmatch(a[-1])or B.JUMP.fullmatch(a[-1]),"only edge targets may change")
 for name,block in old["blocks"].items():
  target=mapping[name];new_block=new["blocks"][target]
  need(B.normalized(block,mapping)==B.normalized(new_block),"whole block relation: "+name)
 removed=set(old["blocks"])-set(new["blocks"])
 need(removed=={r["drop"]for r in proof["removed_blocks"]}and old["entry"]not in removed,"complete exact removed set")
 for row in proof["removed_blocks"]:
  need(row["keep"]==mapping[row["drop"]]and pin(old["blocks"][row["drop"]]["text"].encode())==row["source"],"complete removed body")
 need(proof["whole_before_utf8"].encode()==before and proof["whole_after_utf8"].encode()==after,"byte-exact inverse endpoints")
 return dict(status="PASS_TOTAL_TYPED_ACTION_AND_EDGE_BISIMULATION_ONLY",function=old["name"],before=pin(before),after=pin(after),blocks_before=len(old["blocks"]),blocks_after=len(new["blocks"]),blocks_removed=len(removed),all_old_blocks_related=len(mapping),all_retained_action_bytes_unchanged=True,all_operand_bindings_attributes_calls_order_and_terminals_preserved=True,entry_ABI_unchanged=True,full_native_qualification=None)
