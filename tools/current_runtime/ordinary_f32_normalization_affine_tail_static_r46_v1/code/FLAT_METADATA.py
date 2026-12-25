"""Lossless flat transport for complete UTF-8 metadata; no external IO or execution."""
import base64,collections,hashlib,json,re
SCHEMA="r46-lossless-flat-metadata-v1"
STRING_TOKEN=re.compile(r'"(?:\\.|[^"\\])*"')
def _object(pairs):
 out={}
 for k,v in pairs:
  assert k not in out,("duplicate JSON key",k)
  out[k]=v
 return out
def _json(s):
 return json.loads(s,object_pairs_hook=_object)
def _pin(s):
 b=s.encode("utf-8");return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode_flat(data):
 assert isinstance(data,bytes)
 text=data.decode("utf-8");nodes=[]
 def add(s,from_blob):
  i=len(nodes);nodes.append(None)
  try:
   parsed=_json(s);isjson=from_blob or isinstance(parsed,(dict,list))
  except (ValueError,RecursionError):isjson=False
  if isjson:
   parts=[];pos=0
   for m in STRING_TOKEN.finditer(s):
    token=m.group();value=json.loads(token)
    assert isinstance(value,str)
    modes=[mode for mode in(True,False)if json.dumps(value,ensure_ascii=mode)==token]
    assert modes,("noncanonical original JSON quote",i,m.start(),_pin(token))
    parts.append(s[pos:m.start()])
    j=len(nodes);nodes.append(None);k=add(value,False)
    nodes[j]=dict(kind="quote",ascii=modes[0],node=k)
    parts.append(j);pos=m.end()
   parts.append(s[pos:]);nodes[i]=dict(kind="json",parts=parts)
  else:
   decoded=None;case=None
   if len(s)>=16 and len(s)%2==0 and re.fullmatch(r"[0-9a-fA-F]+",s):
    try:d=bytes.fromhex(s).decode("utf-8")
    except (ValueError,UnicodeError):d=None
    if d is not None and all(c.isprintable()or c in"\r\n\t"for c in d):
     if s==s.lower():case="lower"
     elif s==s.upper():case="upper"
     else:raise AssertionError(("mixed-case hex requires an explicit encoding proof",i,_pin(s)))
     decoded=d
   if decoded is not None:
    k=add(decoded,True);nodes[i]=dict(kind="hex",case=case,node=k)
   else:
    if len(s)>=16 and len(s)%4==0 and re.fullmatch(r"[A-Za-z0-9+/]+={0,2}",s):
     try:d=base64.b64decode(s,validate=True).decode("utf-8")
     except (ValueError,UnicodeError):d=None
     if d is not None and all(c.isprintable()or c in"\r\n\t"for c in d):
      assert base64.b64encode(d.encode("utf-8")).decode()==s,("noncanonical base64",i)
      decoded=d
    if decoded is not None:
     k=add(decoded,True);nodes[i]=dict(kind="base64",node=k)
    else:nodes[i]=dict(kind="utf8",text=s)
  return i
 assert add(text,True)==0
 graph=dict(schema=SCHEMA,root=0,nodes=nodes)
 assert decode_flat(graph)==data
 return graph
def decode_nodes(graph):
 assert set(graph)=={"schema","root","nodes"}and graph["schema"]==SCHEMA and type(graph["root"])is int and graph["root"]==0
 rows=graph["nodes"];assert isinstance(rows,list)and rows
 vals=[None]*len(rows);refs=[0]*len(rows)
 def child(i,j):
  assert type(j)is int and i<j<len(rows),(i,j)
  refs[j]+=1;return vals[j]
 for i in range(len(rows)-1,-1,-1):
  row=rows[i];kind=row["kind"]
  if kind=="utf8":
   assert set(row)=={"kind","text"}and isinstance(row["text"],str)
   vals[i]=row["text"]
  elif kind=="json":
   assert set(row)=={"kind","parts"}and isinstance(row["parts"],list)and len(row["parts"])%2==1
   pieces=[]
   for j,p in enumerate(row["parts"]):
    if j%2:
     assert rows[p]["kind"]=="quote";pieces.append(child(i,p))
    else:assert isinstance(p,str);pieces.append(p)
   vals[i]="".join(pieces);_json(vals[i])
  elif kind=="quote":
   assert set(row)=={"kind","ascii","node"}and type(row["ascii"])is bool
   vals[i]=json.dumps(child(i,row["node"]),ensure_ascii=row["ascii"])
  elif kind=="hex":
   assert set(row)=={"kind","case","node"}and row["case"]in("lower","upper")
   s=child(i,row["node"]).encode("utf-8").hex()
   vals[i]=s if row["case"]=="lower"else s.upper()
  elif kind=="base64":
   assert set(row)=={"kind","node"}
   vals[i]=base64.b64encode(child(i,row["node"]).encode("utf-8")).decode()
  else:raise AssertionError(("unknown flat node",kind))
 assert refs[0]==0 and all(n==1 for n in refs[1:]),"flat graph must be a complete tree"
 return vals
def decode_flat(graph):
 return decode_nodes(graph)[0].encode("utf-8")
def verify_projection(before,after,project_string,replacements,privacy):
 assert set(before)==set(after)and before["schema"]==after["schema"]==SCHEMA and before["root"]==after["root"]==0
 assert len(before["nodes"])==len(after["nodes"])
 bv=decode_nodes(before);av=decode_nodes(after);events=[];kinds=collections.Counter()
 numeric=[];seen=set();scanned=0
 for i,(a,b)in enumerate(zip(before["nodes"],after["nodes"])):
  assert a["kind"]==b["kind"];kind=a["kind"];kinds[kind]+=1
  edits=[]
  if kind=="utf8":
   s=a["text"];assert set(a)==set(b)=={"kind","text"}
   for old,new in replacements:
    count=s.count(old)
    if count:
     t=s.replace(old,new);edits.append(dict(old=old,new=new,count=count,before=_pin(s),after=_pin(t)));s=t
   assert s==project_string(a["text"],0)==b["text"],("non-literal leaf modification",i)
  else:assert a==b,("changed encoding, JSON punctuation, or numeric token",i)
  if kind=="json":
   tokens=[]
   for p in a["parts"][::2]:
    tokens.extend(re.findall(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?|true|false|null|NaN|Infinity",p))
   numeric.append(dict(node=i,original_numeric_and_literal_tokens=tokens,all_literal_gaps_exact=True))
  # Scan every complete reconstructed typed layer, including all joins and decoded payloads.
  sig=_pin(av[i])["sha256"]
  if sig not in seen:
   privacy(av[i].encode("utf-8"));seen.add(sig);scanned+=1
  events.append(dict(node=i,kind=kind,before=_pin(bv[i]),after=_pin(av[i]),edits=edits,
   exact_nonprivacy_structure=a==b if kind!="utf8"else True))
 privacy(av[0].encode("utf-8"))
 return dict(nodes=len(events),kinds=dict(kinds),events=events,numeric_layers=numeric,
  distinct_complete_layers_scanned=scanned,all_original_numeric_tokens_and_json_gaps_exact=True,
  all_quote_hex_base64_boundaries_exact=True,all_nonprivacy_leaf_bytes_exact=True,
  every_reassembled_layer_checked=True,root_before=_pin(bv[0]),root_after=_pin(av[0]))
