"""Independent source/ABI/SSA checks for the fixed ordinary F32 view component."""
import hashlib,json,re,types
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(x):return {k:x[k]for k in("bytes","sha256")}
def functions(raw):
 text=raw.decode();rows={m[1]:m[0]for m in re.finditer(r"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",text,re.M|re.S)}
 need(len(rows)==len(re.findall(r"^fn .* entry\(",text,re.M)),"every full definition")
 return rows
def blocks(text):
 matches=list(re.finditer(r"^block (\w+)\([^\n]*\)\n",text,re.M));out={}
 for i,m in enumerate(matches):
  need(m[1]not in out,"unique blocks")
  out[m[1]]=text[m.start():matches[i+1].start() if i+1<len(matches)else text.rfind("end\n")]
 return out
def calls(text):return re.findall(r'"function":"([^"]+)"',text)
def unique_declarations(text):
 lines=text.splitlines();header=re.fullmatch(r"fn \w+\((.*)\) -> \(.*\) effects\(.*\) entry\((\w+)\)",lines[0])
 need(header is not None,"typed complete header")
 formal=header[1];entry=header[2];names={};count=0
 def add(raw):
  nonlocal count
  if not raw:return
  for token in raw.split(","):
   m=re.fullmatch(r"(\w+):(\w+)",token.strip());need(m is not None,"typed declaration")
   need(m[1]not in names,"all instruction and block declarations unique");names[m[1]]=m[2];count+=1
 entry_found=False
 for line in lines[1:-1]:
  if line.startswith("block "):
   m=re.fullmatch(r"block (\w+)\((.*)\)",line);need(m is not None,"whole block header")
   if m[1]==entry:need(m[2]==formal,"formal/entry identical binding");entry_found=True
   add(m[2])
  elif line.startswith("  ")and" = "in line:
   lhs=line.split(" = ",1)[0].strip()
   if lhs=="_":continue
   if lhs.startswith("("):need(lhs.endswith(")"),"whole multi result");lhs=lhs[1:-1]
   add(lhs)
 need(entry_found,"defined entry")
 return len(names)
def verify(spec_raw,owner_raw,transform_raw,checker_raw):
 S=json.loads(spec_raw);need(S["schema"]=="r47.f32-ordinary-view-owned-graph-classification.v1","fixed component schema")
 need(pin(checker_raw)=={"bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"},"original SSA checker unchanged")
 T=types.ModuleType("exact_view_component");exec(compile(transform_raw,"TRANSFORM.py","exec"),T.__dict__)
 C=types.ModuleType("original_ssa");C.__file__="SSA_CHECK.original.py";exec(compile(checker_raw,C.__file__,"exec"),C.__dict__)
 before=functions(owner_raw);after_raw=T.apply_owner(owner_raw,S);after=functions(after_raw)
 need(T.apply_owner(after_raw,S,True)==owner_raw,"whole owner inverse")
 need(set(before)==set(after)and len(before)==116,"all original116 owner definitions")
 expected={"capacity_graph_classification_shared_r46_v1":"gradfn_classify","native_f32_owned_graph_query_r46_v1":"real_graph_payload_lease"}
 need({n for n in before if before[n]!=after[n]}==set(expected),"only two declared bodies differ")
 result=[]
 for r in S["functions"]:
  n=r["name"];a=before[n];z=after[n];need(a==r["before"]["text"]and z==r["after"]["text"],"complete actual endpoints")
  need(a.splitlines()[0]==z.splitlines()[0],"whole ABI/effect/entry unchanged")
  ab=blocks(a);zb=blocks(z);need(ab.keys()==zb.keys(),"whole control-flow block population")
  need({k for k in ab if ab[k]!=zb[k]}=={expected[n]},"one exact existing block only")
  for k in ab:need(ab[k].splitlines()[0]==zb[k].splitlines()[0],"all original block parameters")
  need(calls(a)==calls(z),"ordered full direct-callee sequence unchanged")
  da=unique_declarations(a);dz=unique_declarations(z);ha=C.highest_slot(a.encode());hz=C.highest_slot(z.encode())
  need(da-1==ha and dz-1==hz and hz<=2047,"all multi-result declarations equal original native SSA checker")
  result.append(dict(name=n,before=pin(a.encode()),after=pin(z.encode()),blocks=len(ab),unchanged_blocks=len(ab)-1,before_names=da,after_names=dz,highest_before=ha,highest_after=hz,unchanged_calls=calls(a)))
 imports=lambda raw:re.findall(rb"^fn .* external\(\)$",raw,re.M)
 need(imports(owner_raw)==imports(after_raw),"whole imports and imported ABIs unchanged")
 need(len(imports(owner_raw))+len(before)==256,"original256 signature bound")
 instructions=lambda raw:len(re.findall(rb"^  .* = ",raw,re.M))
 need(instructions(owner_raw)==8030 and instructions(after_raw)==8033,"actual assignment instruction counts")
 need(len(after_raw)<=1048576 and instructions(after_raw)<=8192,"source/instruction unit bounds unchanged")
 need(all(len(blocks(x))<=256 for x in after.values()),"all owner per-function block bounds")
 need(sum(len(blocks(x))for x in after.values())<=2560,"whole owner block bound")
 need(all(C.highest_slot(x.encode())<=2047 for x in after.values()),"all116 owner native SSA bounds")
 return dict(schema="r47.f32-ordinary-view-source-structure.v1",status="PASS_COMPONENT_STRUCTURE_ONLY",parent_index=S["parent_index"],owner_before=pin(owner_raw),owner_after=pin(after_raw),functions=result,unchanged_functions=114,imports=len(imports(owner_raw)),definitions=116,signatures=256,instructions_before=8030,instructions_after=8033,whole_owner_inverse=True,original_SSA_checker=pin(checker_raw),SOURCE_gate_executed=False,compiler_executed=False,native_executed=False)
