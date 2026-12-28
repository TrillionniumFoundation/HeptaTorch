"""Verify only the exact factory metadata projection; no Owner/HIA execution."""
import ast,hashlib,json
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def restore(model_raw,inverse_raw):
 I=json.loads(inverse_raw);before=I["before"]["whole_utf8"].encode()
 need(pin(before)==dict(bytes=168862,sha256="b806103b7e89869277a750ea4fb86bc91de65dc5b49e2d858680cb8a801d5e1d"),"exact original parallel42 model")
 need(pin(model_raw)==dict(bytes=171372,sha256="35de060c7f020dcf9462153769100cc5b1a18bef7f456e41643c0847bf754de9"),"exact new factory-only model")
 need(pin(before)==ident(I["before"])and pin(model_raw)==ident(I["after"])and I["after"]["whole_utf8"].encode()==model_raw and len(I["edits"])==2,"both complete model endpoints")
 text=before.decode()
 for e in I["edits"]:
  at=e["offset"];need(text[at:at+len(e["before_utf8"])]==e["before_utf8"]and text.count(e["before_utf8"])==1,"unique exact forward control span")
  text=text[:at]+e["after_utf8"]+text[at+len(e["before_utf8"]):]
 need(text.encode()==model_raw,"whole factory projection forward")
 for e in reversed(I["edits"]):
  at=e["offset"];need(text[at:at+len(e["after_utf8"])]==e["after_utf8"],"exact reverse control span")
  text=text[:at]+e["before_utf8"]+text[at+len(e["after_utf8"]):]
 need(text.encode()==before,"whole original parallel model restored")
 a=ast.parse(before);z=ast.parse(model_raw);compile(z,"OWNER_MODEL.factory-projection.py","exec")
 need(len(a.body)==len(z.body),"unchanged module member count")
 changed=[]
 for old,new in zip(a.body,z.body):
  if ast.dump(old,include_attributes=False)!=ast.dump(new,include_attributes=False):
   need(isinstance(old,ast.FunctionDef)and isinstance(new,ast.FunctionDef)and old.name==new.name=="factory","only factory input metadata can change");changed.append(old.name)
 need(changed==["factory"],"one complete factory-only AST difference")
 return before,dict(schema="r47.owner196.factory-metadata-control-proof.v1",status="PASS_EXACT_FACTORY_ONLY_PROJECTION",before=pin(before),after=pin(model_raw),inverse=pin(inverse_raw),whole_inverse=True,changed_functions=changed,all42_fixture_bodies_and_original_VM_unchanged=True)
