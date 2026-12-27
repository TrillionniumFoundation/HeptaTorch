"""Whole source overlay with explicit function additions and owner moves.
The original published source_check, builder, limits and client delta are used unchanged.
"""
import hashlib,json
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def signature(value):
 if value is None:return None
 if type(value)is bytes:return {"bytes_hex":value.hex()}
 need(type(value)is tuple,"original signature tuple/bytes")
 return {"tuple":[signature(item)for item in value]}
def template(raw,definitions):
 out=[];cursor=0
 for name,body in definitions.items():
  at=raw.find(body,cursor);need(at>=cursor,"complete ordered function "+name)
  out.extend(({"raw_utf8":raw[cursor:at].decode()},{"function":name}));cursor=at+len(body)
 out.append({"raw_utf8":raw[cursor:].decode()});return out
def assemble(parts,definitions):
 seen=[]
 def part(row):
  if set(row)=={"raw_utf8"}:return row["raw_utf8"].encode()
  need(set(row)=={"function"},"template row");seen.append(row["function"]);return definitions[row["function"]]
 result=b"".join(part(row)for row in parts)
 need(seen==list(definitions),"complete ordered template definitions");return result
def diff_facts(D,M,before,after):
 B,BU,BS,BO,BC=D.source_check(M,before,"published0387")
 A,AU,AS,AO,AC=D.source_check(M,after,"unified68ce")
 need(before.keys()==after.keys()and len(before)==82,"complete fixed82 membership")
 need(before[D.BUILDER]==after[D.BUILDER]and M.LIMITS==D.LIMITS,"fixed original builder and14 limits")
 common=set(B["definitions"])&set(A["definitions"]);added=set(A["definitions"])-set(B["definitions"]);removed=set(B["definitions"])-set(A["definitions"])
 need(not removed,"this increment removes no original functions")
 need(all(B["signatures"][n]==A["signatures"][n]for n in common),"original global function ABI")
 changed={n for n in common if B["definitions"][n]!=A["definitions"][n]}
 moved={n:{"before":BO[n],"after":AO[n]}for n in common if BO[n]!=AO[n]}
 owners={}
 for (be,br,bp),(ae,ar,ap)in zip(BU,AU):
  name=be["name"];need(name==ae["name"]and be["path"]==ae["path"],"original64 owner order/path")
  for n in set(bp["signatures"])&set(ap["signatures"]):need(bp["signatures"][n]==ap["signatures"][n],"owner common signature "+name+"/"+n)
  owners[name]=dict(before=pin(br),after=pin(ar),definitions_before=list(bp["definitions"]),definitions_after=list(ap["definitions"]),
   imports_before=sorted(bp["imports"]),imports_after=sorted(ap["imports"]),exports_before=sorted(bp["exports"]),exports_after=sorted(ap["exports"]),
   functions=ap["functions"],signatures=len(ap["signatures"]),blocks=ap["blocks"],instructions=ap["instructions"],
   changed=(br!=ar))
 facts=dict(before_counts=BC,after_counts=AC,added_functions=sorted(added),removed_functions=sorted(removed),changed_functions=sorted(changed),
  moved_functions=moved,unchanged_function_bodies=len(common)-len(changed),all64_units=owners,limits=D.LIMITS,
  original64_before=BS,original64_after=AS,
  changed_files=sorted(r for r in before if before[r]!=after[r]))
 need(set(facts["changed_files"])<={D.RUNTIME,D.MANIFEST}|{D.UNIT_PREFIX+n+".hepta"for n in owners},"only complete runtime/owner/manifest changes")
 return B,A,BO,AO,facts
def make_source_delta(D,M,before,after,label,native):
 B,A,BO,AO,facts=diff_facts(D,M,before,after)
 changed=set(facts["changed_functions"])|set(facts["added_functions"])|set(facts["removed_functions"])
 rows={}
 for name in sorted(changed):
  row={}
  for side,parsed,owners in(("before",B,BO),("after",A,AO)):
   b=parsed["definitions"].get(name);row[side]=None if b is None else pin(b)
   row["whole_"+side+"_utf8"]=None if b is None else b.decode()
   row["owner_"+side]=owners.get(name);row["signature_"+side]=signature(parsed["signatures"].get(name))
  rows[name]=row
 files={}
 for rel in facts["changed_files"]:
  if rel==D.RUNTIME:continue
  files[rel]=dict(before=pin(before[rel]),after=pin(after[rel]),whole_before_utf8=before[rel].decode(),whole_after_utf8=after[rel].decode())
 delta=dict(schema="heptatorch.current96.explicit-added-functions.source-delta.v1",label=label,before=D.pins(before),after=D.pins(after),
  function_changes=rows,whole_files=files,template_before=template(before[D.RUNTIME],B["definitions"]),
  template_after=template(after[D.RUNTIME],A["definitions"]),facts=facts,native=native,full_SOURCE_admission=None)
 verify_source_delta(D,M,before,after,delta)
 need(apply_source(D,M,before,delta)==after and apply_source(D,M,after,delta,True)==before,"whole82 forward and reverse")
 return delta
def apply_source(D,M,source,delta,reverse=False):
 pre,post=("after","before")if reverse else("before","after")
 need(D.pins(source)==delta[pre],"complete source preimage")
 parsed=M.parse_source(source[D.RUNTIME]);funcs=dict(parsed["definitions"])
 for name,row in delta["function_changes"].items():
  b=row["whole_"+pre+"_utf8"];a=row["whole_"+post+"_utf8"]
  if b is None:need(name not in funcs and row[pre]is None,"absent definition preimage")
  else:need(funcs.get(name)==b.encode()and pin(b.encode())==row[pre],"whole definition preimage "+name)
  if a is None:
   need(row[post]is None and name in funcs,"removed definition inverse");del funcs[name]
  else:
   need(pin(a.encode())==row[post],"whole definition after pin");funcs[name]=a.encode()
 order=[r["function"]for r in delta["template_"+post]if "function"in r]
 need(set(order)==set(funcs)and len(order)==len(funcs),"full final function set")
 out=dict(source);out[D.RUNTIME]=assemble(delta["template_"+post],{n:funcs[n]for n in order})
 for rel,row in delta["whole_files"].items():
  b=row["whole_"+pre+"_utf8"].encode();a=row["whole_"+post+"_utf8"].encode()
  need(out[rel]==b and pin(b)==row[pre]and pin(a)==row[post],"whole owner/manifest preimage "+rel);out[rel]=a
 need(D.pins(out)==delta[post],"complete source postimage");return out
def verify_source_delta(D,M,before,after,delta):
 need(delta["schema"]=="heptatorch.current96.explicit-added-functions.source-delta.v1","explicit delta schema")
 need(D.pins(before)==delta["before"]and D.pins(after)==delta["after"],"all82 exact endpoints")
 B,A,BO,AO,facts=diff_facts(D,M,before,after)
 need(facts==delta["facts"],"all independently recomputed structural facts")
 need(template(before[D.RUNTIME],B["definitions"])==delta["template_before"]and template(after[D.RUNTIME],A["definitions"])==delta["template_after"],"complete ordered runtime framing")
 changed=set(facts["changed_functions"])|set(facts["added_functions"])|set(facts["removed_functions"])
 need(set(delta["function_changes"])==changed,"complete function edit membership")
 for n,row in delta["function_changes"].items():
  for side,parsed,owners in(("before",B,BO),("after",A,AO)):
   raw=parsed["definitions"].get(n)
   need(row[side]==(None if raw is None else pin(raw))and row["whole_"+side+"_utf8"]==(None if raw is None else raw.decode()),"independent whole body "+n)
   need(row["owner_"+side]==owners.get(n)and row["signature_"+side]==signature(parsed["signatures"].get(n)),"complete function owner/ABI "+n)
 need(set(delta["whole_files"])==set(facts["changed_files"])-{D.RUNTIME},"complete changed owner/manifest set")
 for rel,row in delta["whole_files"].items():
  need(row["whole_before_utf8"].encode()==before[rel]and row["whole_after_utf8"].encode()==after[rel]and row["before"]==pin(before[rel])and row["after"]==pin(after[rel]),"complete changed file "+rel)
 need(apply_source(D,M,before,delta)==after and apply_source(D,M,after,delta,True)==before,"independent whole82 forward/reverse")
 return facts
