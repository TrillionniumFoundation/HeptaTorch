"""Lexical identity projection. JSON number tokens are never reserialized."""
import base64,hashlib,json,re
KNOWN_HOSTS=()
TOKEN=re.compile(r'"(?:[^"\\]|\\.)*"')
HOME=re.compile(r'/home/[A-Za-z0-9_.-]+')
JOB=re.compile(r'(?<![A-Za-z0-9])[0-9a-f]{11}-[0-9a-f]{4}-[0-9a-f]{5}(?![A-Za-z0-9])')
HEX32=re.compile(r'(?<![0-9a-fA-F])[0-9a-f]{32}(?![0-9a-fA-F])')
UUID=re.compile(r'(?<![0-9a-f])[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}(?![0-9a-f])')
def embedded(s):
 if len(s)>=48 and len(s)%2==0 and re.fullmatch(r"[0-9a-fA-F]+",s):
  try:return "hex",bytes.fromhex(s).decode()
  except (ValueError,UnicodeError):pass
 if len(s)>=48 and len(s)%4==0 and re.fullmatch(r"[A-Za-z0-9+/]+={0,2}",s):
  try:return "base64",base64.b64decode(s,validate=True).decode()
  except (ValueError,UnicodeError):pass
 return None
def collect(s,tokens,depth=0):
 if depth>16:raise ValueError("projection nesting exceeds 16")
 for kind,rx in (("home",HOME),("job",JOB),("nonce",HEX32),("uuid",UUID)):
  for v in rx.findall(s):tokens.setdefault(v,kind)
 for v in KNOWN_HOSTS:
  if v in s:tokens.setdefault(v,"host")
 try:o=json.loads(s)
 except (ValueError,TypeError):o=None
 if isinstance(o,(dict,list)):
  def walk(v):
   if isinstance(v,str):collect(v,tokens,depth+1)
   elif isinstance(v,dict):
    for k,x in v.items():collect(k,tokens,depth+1);walk(x)
   elif isinstance(v,list):
    for x in v:walk(x)
  walk(o)
 else:
  e=embedded(s)
  if e:collect(e[1],tokens,depth+1)
def aliases(raws):
 tokens={}
 for b in raws:collect(b.decode(),tokens)
 out={}
 for i,(v,kind)in enumerate(sorted(tokens.items()),1):
  if kind=="home":alias="/evidence/operator_"+str(i)
  elif kind=="host":alias="public-host-"+str(i)
  elif kind=="nonce":alias=hashlib.sha256(("public-identity:"+str(i)).encode()).hexdigest()[:32]
  else:alias="public-"+kind+"-"+str(i)
  out[v]=dict(alias=alias,kind=kind)
 return out
def project(b,mapping):
 pairs=sorted(((v,x["alias"])for v,x in mapping.items()),key=lambda z:len(z[0]),reverse=True)
 def direct(s):
  for a,b in pairs:
   if mapping[a]["kind"]=="nonce":s=re.sub(r"(?<![0-9a-fA-F])"+re.escape(a)+r"(?![0-9a-fA-F])",lambda m:b,s)
   else:s=s.replace(a,b)
  return s
 def rec(s,depth=0):
  if depth>16:raise ValueError("projection nesting exceeds 16")
  try:o=json.loads(s)
  except (ValueError,TypeError):o=None
  if isinstance(o,(dict,list)):
   def token(m):
    old=json.loads(m.group());new=rec(old,depth+1)
    return m.group()if new==old else json.dumps(new,ensure_ascii=True)
   out=TOKEN.sub(token,s)
   assert TOKEN.sub('""',s)==TOKEN.sub('""',out)
   return out
  e=embedded(s)
  if e:
   new=rec(e[1],depth+1)
   if new!=e[1]:return new.encode().hex()if e[0]=="hex"else base64.b64encode(new.encode()).decode()
  return direct(s)
 return rec(b.decode()).encode()
def audit_public(raw,mapping):
 seen={}
 collect(raw.decode(),seen)
 forbidden=set(mapping)-{v["alias"]for v in mapping.values()}
 bad=forbidden.intersection(seen)
 assert not bad,("unprojected identities",sorted(bad))
