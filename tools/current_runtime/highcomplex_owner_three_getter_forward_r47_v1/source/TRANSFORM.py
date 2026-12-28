"""Exact whole-body factoring for three original getters. No execution or primitive shortcuts."""
import hashlib,re
EXPECTED=("r45_leaf_view_getw","f64selection_state_word_v1","f64selection_low_state_word_r43_v1")
EXTERNAL='fn getw(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) external()\n'
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def body(raw,name):
 matches=list(re.finditer(rb"^fn "+re.escape(name.encode())+rb"\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\(\w+\)\n",raw,re.M))
 need(len(matches)==1,"one complete definition "+name)
 a=matches[0].start();z=raw.index(b"\nend\n",matches[0].end())+5
 return a,z,raw[a:z]
def check_spec(S):
 need(S["schema"]=="r47.highcomplex-owner-three-getter-forwarders.v1"and set(S["functions"])==set(EXPECTED),"exact three source functions")
 for name,e in S["functions"].items():
  for side in("before","after"):
   raw=e[side]["whole_utf8"].encode();need(pin(raw)==ident(e[side]),"complete function identity")
  need(e["before"]["whole_utf8"].splitlines()[0]==e["after"]["whole_utf8"].splitlines()[0],"unchanged complete function ABI")
 return True
def forward_container(raw,S,owner=None):
 check_spec(S);need(type(raw)is bytes,"whole raw bytes")
 if owner is None:
  targets=EXPECTED;need(b"\nexports("not in raw,"aggregate has no export envelope")
  _,_,canonical=body(raw,"getw");need(pin(canonical)==ident(S["canonical"])and canonical.decode()==S["canonical"]["whole_utf8"],"whole canonical aggregate body")
 else:
  need(owner in S["owners"],"exact component owner")
  need(raw.startswith(("hia-asm.v1 hepta.hia.program.v8 "+owner+"\n").encode()),"complete owner header")
  targets=tuple(n for n in EXPECTED if S["functions"][n]["owner"]==owner);need(len(targets)==1,"one component function per owner")
 spans=[]
 for name in targets:
  a,z,actual=body(raw,name);e=S["functions"][name]
  need(actual==e["before"]["whole_utf8"].encode(),"whole original target "+name)
  spans.append(dict(kind="whole_function",name=name,start=a,stop=z,before_utf8=actual.decode(),after_utf8=e["after"]["whole_utf8"]))
 added=False
 if owner is not None:
  declarations=list(re.finditer(rb"^fn getw\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) [^\n]*\n",raw,re.M))
  if declarations:need(len(declarations)==1 and declarations[0][0]==EXTERNAL.encode(),"existing complete canonical import ABI")
  else:
   need(owner=="scan3920v1_01","only declared new import owner")
   first=raw.index(b"\n")+1;need(raw.startswith(b"exports(",first),"original whole export line")
   at=raw.index(b"\n",first)+1
   spans.append(dict(kind="import",name="getw",start=at,stop=at,before_utf8="",after_utf8=EXTERNAL));added=True
 spans.sort(key=lambda e:e["start"]);parts=[];cursor=0;delta=0;edits=[]
 for e in spans:
  need(cursor<=e["start"]<=e["stop"],"disjoint exact spans")
  old=e["before_utf8"].encode();new=e["after_utf8"].encode();need(raw[e["start"]:e["stop"]]==old,"exact source span")
  parts.extend((raw[cursor:e["start"]],new));cursor=e["stop"]
  edits.append(dict(kind=e["kind"],name=e["name"],before_offset=e["start"],after_offset=e["start"]+delta,before_utf8=e["before_utf8"],after_utf8=e["after_utf8"]));delta+=len(new)-len(old)
 parts.append(raw[cursor:]);changed=b"".join(parts)
 proof=dict(schema="r47.three-getter-container-exact-inverse.v1",owner=owner,before=pin(raw),after=pin(changed),edits=edits,canonical_import_added=added,all_other_bytes_unchanged=True)
 need(inverse_container(changed,S,proof)==raw,"complete inverse immediately")
 return changed,proof
def inverse_container(raw,S,proof):
 check_spec(S);need(pin(raw)==proof["after"],"whole after-container identity")
 changed=raw
 for e in reversed(proof["edits"]):
  at=e["after_offset"];old=e["after_utf8"].encode();new=e["before_utf8"].encode()
  need(changed[at:at+len(old)]==old,"exact inverse span")
  changed=changed[:at]+new+changed[at+len(old):]
 need(pin(changed)==proof["before"],"whole original-container identity")
 return changed
def forward_units(units,S):
 check_spec(S);changed=dict(units);proof={}
 for owner in S["owners"]:
  path="tools/current_runtime/source/units/"+owner+".hepta"
  need(path in units,"exact source owner path")
  changed[path],proof[path]=forward_container(units[path],S,owner)
 return changed,proof
def inverse_units(units,S,proof):
 changed=dict(units)
 need(set(proof)=={"tools/current_runtime/source/units/"+n+".hepta"for n in S["owners"]},"complete three owner inverse")
 for path,p in proof.items():changed[path]=inverse_container(units[path],S,p)
 return changed
