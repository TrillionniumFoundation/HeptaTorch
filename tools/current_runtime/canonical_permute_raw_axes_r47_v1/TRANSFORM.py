#!/usr/bin/env python3
"""One exact canonical permute payload edit, with complete file inverse."""
import ast,copy,hashlib
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def method(raw):
 tree=ast.parse(raw)
 classes=[n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=="Tensor"]
 need(len(classes)==1,"one Tensor class")
 nodes=[n for n in classes[0].body if isinstance(n,ast.FunctionDef)and n.name=="permute"]
 need(len(nodes)==1,"one complete permute method")
 n=nodes[0];return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno]),tree,n
def forward(raw,spec):
 need(type(raw)is bytes and pin(raw)==spec["whole_before"],"whole canonical before")
 before=spec["method_before"]["text"].encode();after=spec["method_after"]["text"].encode()
 need(pin(before)=={k:spec["method_before"][k]for k in("bytes","sha256")},"before method pin")
 need(pin(after)=={k:spec["method_after"][k]for k in("bytes","sha256")},"after method pin")
 a,b=spec["edit"]["before"].encode(),spec["edit"]["after"].encode()
 need(before.count(a)==1 and before.count(b)==0 and before.replace(a,b,1)==after,"one payload argument edit")
 need(method(raw)[0]==before and raw.count(before)==1,"whole method preimage")
 changed=raw.replace(before,after,1)
 need(pin(changed)==spec["whole_after"] and changed.count(after)==1,"whole canonical after")
 return changed
def inverse(raw,spec):
 need(type(raw)is bytes and pin(raw)==spec["whole_after"],"whole canonical after")
 before=spec["method_before"]["text"].encode();after=spec["method_after"]["text"].encode()
 need(method(raw)[0]==after and raw.count(after)==1,"whole method inverse")
 changed=raw.replace(after,before,1)
 need(pin(changed)==spec["whole_before"],"complete file inverse")
 return changed
def verify(before,after,matching,spec):
 need(forward(before,spec)==after and inverse(after,spec)==before,"full file bidirectional")
 need(pin(matching)==spec["matching_whole"],"complete matching source")
 bm,old,oldmethod=method(before);am,new,_=method(after);mm,_,_=method(matching)
 need(am==mm,"entire fixed method equals existing matching method")
 swaps=0
 for node in ast.walk(oldmethod):
  if isinstance(node,ast.Call)and isinstance(node.func,ast.Name)and node.func.id=="Payload":
   need(len(node.args)==1 and not node.keywords,"Payload shape")
   call=node.args[0]
   need(isinstance(call,ast.Call)and isinstance(call.func,ast.Attribute)and isinstance(call.func.value,ast.Name)and call.func.value.id=="struct"and call.func.attr=="pack","raw wire pack")
   stars=[a for a in call.args if isinstance(a,ast.Starred)]
   need(len(stars)==1 and isinstance(stars[0].value,ast.Name)and stars[0].value.id=="axes","unique axes payload")
   stars[0].value.id="dims";swaps+=1
 need(swaps==1 and ast.dump(old,include_attributes=False)==ast.dump(new,include_attributes=False),"only one AST name changes")
 need(bm.replace(spec["edit"]["before"].encode(),spec["edit"]["after"].encode(),1)==am,"all normalization and errors byte-identical")
 return {"schema":"r47.canonical-permute.client-source-proof.v1","status":"PASS_COMPLETE_CLIENT_FILE_INVERSE_ONLY","before":pin(before),"after":pin(after),"matching":pin(matching),"method":pin(am),"ast_name_changes":1,"all_validation_and_route_bytes_preserved":True,"normalized_axes_computation_preserved":True,"native_executed":False}
