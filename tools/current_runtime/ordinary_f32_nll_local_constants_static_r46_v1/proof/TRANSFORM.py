import re
TARGET="classnll3410_forward_reduced"
SITES=(
 ("start","start_capacity_dimensions_mode","v17","v17",0),
 ("selected","v51","selected_capacity_dimensions_mode","v51",1),
 ("cascade0","cascade0_capacity_dimensions_mode","v87","v87",0),
 ("cascade1","cascade1_p0","cascade1_capacity_dimensions_mode","cascade1_p0",0),
 ("cascade2","cascade2_p0","cascade2_capacity_dimensions_mode","cascade2_p0",0),
 ("cascade3","cascade3_p0","cascade3_capacity_dimensions_mode","cascade3_p0",0),
 ("cascade4","cascade4_p0","cascade4_capacity_dimensions_mode","cascade4_p0",0),
 ("cascade5","cascade5_p0","cascade5_capacity_dimensions_mode","cascade5_p0",0),
 ("cascade6","cascade6_p0","cascade6_capacity_dimensions_mode","cascade6_p0",0),
)
def transform(I,before):
 p=I.parse_whole(before);assert p["name"]==TARGET and len(p["blocks"])==23
 after=before;edits=[]
 for bn,first,later,canonical,value in SITES:
  b=p["blocks"][bn];ops=b["ops"];ix={o["dst"]:i for i,o in enumerate(ops)}
  assert first!=later and canonical in(first,later) and ix[first]<ix[later]
  for n in(first,later):
   o=ops[ix[n]];assert(o["op"],o["type"],o["args"],o["attrs"])==("const","u64",[],{"value":value})
  raw=b["raw"];removed=ops[ix[later]]["line"]+"\n";assert raw.count(removed)==1
  new=raw.replace(removed,"",1)
  for old in(first,later):
   if old!=canonical:new=re.sub(r"\b"+re.escape(old)+r"\b",canonical,new)
  assert after.count(raw)==1
  edits.append(dict(block=bn,first=first,later=later,canonical=canonical,value=value,whole_before=raw,whole_after=new,old_offset=before.index(raw),new_offset=after.index(raw),removed_instruction=removed))
  after=after.replace(raw,new,1)
 a=I.parse_whole(after);assert p["header"]==a["header"]and p["order"]==a["order"]
 back=after
 for e in reversed(edits):
  assert back.count(e["whole_after"])==1;back=back.replace(e["whole_after"],e["whole_before"],1)
 assert back==before
 return after,dict(target=TARGET,whole_before=before,whole_after=after,edits=edits,full_function_forward_reverse=True)
