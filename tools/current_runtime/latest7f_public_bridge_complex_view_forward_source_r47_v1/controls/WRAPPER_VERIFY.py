"""Exact whole-function alpha relation and forwarding-wrapper checks.
No floating-point algebra, inter-block code motion, or callee substitution is used.
"""
import hashlib,json,re
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def header(raw,B):
 f=B.parse_function(raw);h=B.HEADER.fullmatch(f["header"]);need(h is not None,"whole typed header")
 return f,h
def result_types(h):
 return h[3].split(",")if h[3]else[]
def check_returns(f,h):
 want=result_types(h)
 for b in f["blocks"].values():
  t=b["terminal"]
  if t[0]=="ret":need([v[-1]for v in t[1]]==want,"complete return type/order")
  if t[0]=="branch":need(t[1][-1]=="bool","boolean branch condition")
def declarations(f,B):
 out=[]
 for ordinal,(label,block)in enumerate(f["blocks"].items()):
  for i,(name,kind)in enumerate(block["params"]):out.append(dict(block=ordinal,position=["parameter",i],name=name,type=kind))
  ins=0
  for line in block["text"].splitlines()[1:]:
   m=B.ASSIGN.fullmatch(line)
   if m:
    for j,(name,kind)in enumerate(B.typed(m[1],True)):
     out.append(dict(block=ordinal,position=["result",ins,j],name=name,type=kind))
    ins+=1
 return out
def normalized_function(raw,B):
 f,h=header(raw,B);check_returns(f,h);order=list(f["blocks"]);aliases={n:"block"+str(i)for i,n in enumerate(order)}
 value=dict(parameters=[t for _,t in B.typed(h[2])],results=result_types(h),effects=h[4].split(",")if h[4]else[],entry=aliases[f["entry"]],
  blocks=[json.loads(B.normalized(b,aliases))for b in f["blocks"].values()])
 return f,h,value
def relation(canonical,duplicate,B):
 c,ch,cn=normalized_function(canonical,B);d,dh,dn=normalized_function(duplicate,B)
 need(ch[1]!=dh[1],"different original function identities")
 need(cn==dn,"complete typed actions, attributes, bindings, edges and returns")
 ca=declarations(c,B);da=declarations(d,B);need(len(ca)==len(da),"all declarations paired")
 names=[]
 for x,y in zip(ca,da):
  need({k:v for k,v in x.items()if k!="name"}=={k:v for k,v in y.items()if k!="name"},"typed SSA role/position bijection")
  need((x["name"]=="_")==(y["name"]=="_"),"discard identity")
  names.append(dict(canonical=x,duplicate=y))
 rows=[]
 for (cl,cb),(dl,db),norm in zip(c["blocks"].items(),d["blocks"].items(),cn["blocks"]):
  rows.append(dict(canonical_label=cl,duplicate_label=dl,canonical_whole=pin(cb["text"].encode()),duplicate_whole=pin(db["text"].encode()),
   normalized=norm,canonical_instruction_lines=[x["line"]for x in cb["instructions"]],duplicate_instruction_lines=[x["line"]for x in db["instructions"]]))
 return dict(schema="r47.whole-function-typed-alpha-relation.v1",status="PASS_COMPLETE_TYPED_FUNCTION_RELATION",
  canonical_name=c["name"],duplicate_name=d["name"],canonical=pin(canonical),duplicate=pin(duplicate),
  complete_body_after_header_byte_equal=canonical.split(b"\n",1)[1]==duplicate.split(b"\n",1)[1],
  formal_types=cn["parameters"],return_types=cn["results"],effects=cn["effects"],entry=cn["entry"],
  blocks=rows,declarations=names,normalized=pin(enc(cn)),all_attribute_text_exact=True,all_callee_identities_exact=True,
  all_action_order_and_edge_argument_order_exact=True,all_returns_exact=True,compiler_executed=False,native_executed=False)
def expected_wrapper(canonical,duplicate,B):
 c,ch=header(canonical,B);d,dh=header(duplicate,B)
 need([t for _,t in B.typed(ch[2])]==[t for _,t in B.typed(dh[2])],"forward parameter ABI")
 need(ch[3]==dh[3]=="u64"and ch[4]==dh[4],"fixed single-u64 result/effects ABI")
 formal=B.typed(dh[2]);need(formal==d["blocks"][d["entry"]]["params"],"entry binds exactly original formals")
 need("forwarded"not in {n for n,_ in formal},"fresh wrapper result name")
 args=",".join(n for n,_ in formal)
 raw=(d["header"]+"\n"+"block "+d["entry"]+"("+dh[2]+")\n"+
  "  forwarded:u64 = call("+args+") {\"function\":\""+c["name"]+"\"}\n  ret(forwarded)\nend\n").encode()
 w,wh=header(raw,B);check_returns(w,wh)
 need(w["header"]==d["header"]and len(w["blocks"])==1,"one-block unchanged wrapper ABI")
 return raw
def verify_pair(row,B):
 canonical=row["canonical"]["whole_utf8"].encode("ascii");old=row["before"]["whole_utf8"].encode("ascii");new=row["after"]["whole_utf8"].encode("ascii")
 for field,raw in(("canonical",canonical),("before",old),("after",new)):
  need(pin(raw)=={k:row[field][k]for k in("bytes","sha256")},"whole "+field+" pin")
 r=relation(canonical,old,B)
 need(r["canonical_name"]==row["canonical"]["name"]and r["duplicate_name"]==row["name"],"explicit chosen identities")
 need(r["complete_body_after_header_byte_equal"],"these two frozen bodies differ only by function name")
 need(expected_wrapper(canonical,old,B)==new,"exact single forwarding call and return")
 need(not any(name==row["name"]for name in re.findall(r'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}',canonical.decode())),"no immediate forwarding recursion")
 r["wrapper"]=pin(new);r["wrapper_whole_utf8"]=new.decode()
 r["before_header_utf8"]=old.split(b"\n",1)[0].decode();r["after_header_utf8"]=new.split(b"\n",1)[0].decode()
 r["instructions_before"]=sum(len(b["instructions"])for b in B.parse_function(old)["blocks"].values());r["instructions_after"]=1
 r["blocks_before"]=len(B.parse_function(old)["blocks"]);r["blocks_after"]=1
 return r
def verify_spec(spec,B):
 need(spec["schema"]=="r47.same-unit-forward-capacity.spec.v1","explicit two-pair spec")
 rows=spec["pairs"];need(len(rows)==2 and len({r["name"]for r in rows})==2 and len({r["owner"]for r in rows})==2,"exact two wrappers in two existing units")
 need(not({r["name"]for r in rows}&{r["canonical"]["name"]for r in rows}),"canonical bodies stay separate")
 proofs=[verify_pair(r,B)for r in rows]
 need(sum(r["instructions_before"]-r["instructions_after"]for r in proofs)==708 and sum(r["blocks_before"]-r["blocks_after"]for r in proofs)==27,"exact static reductions")
 return dict(status="PASS_TWO_COMPLETE_FORWARDING_RELATIONS_SOURCE_ONLY",pairs=proofs,functions_removed=0,functions_added=0,ABI_changed=False,
  imports_added=0,exports_changed=False,instructions_removed=708,blocks_removed=27,actual_cold=None,actual_native=None)
