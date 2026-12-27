"""Independent complete-client byte/AST and commuting-splice verification."""
import ast,difflib,hashlib
TENSOR="heptatorch/_tensor.py";FUNCTIONAL="heptatorch/_functional_binary.py"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def require(x,m):
 if not x:raise AssertionError(m)
def original_pairs(original):
 t=ast.parse(original);f={n.name:n for n in t.body if isinstance(n,ast.FunctionDef)}
 a=[n for n in f["transform_tensor"].body if isinstance(n,ast.Assign)and any(isinstance(v,ast.Name)and v.id=="pairs"for v in n.targets)]
 require(len(a)==1,"unique original pair assignment");p=ast.literal_eval(a[0].value)
 require(len(p)==3 and all(type(a)is str and type(b)is str for a,b in p),"original three literal tensor pairs")
 vals={}
 for n in f["transform_functional"].body:
  if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id in("before","after"):
   require(n.targets[0].id not in vals,"unique functional literal");vals[n.targets[0].id]=ast.literal_eval(n.value)
 require(set(vals)=={"before","after"}and all(type(x)is bytes for x in vals.values()),"original functional pair")
 return{TENSOR:[(a.encode(),b.encode())for a,b in p],FUNCTIONAL:[(vals["before"],vals["after"])]}
def apply_pairs(raw,pairs,reverse=False):
 result=raw
 for a,b in(reversed(pairs)if reverse else pairs):
  if reverse:a,b=b,a
  require(result.count(a)==1,"unique literal preimage or inverse");result=result.replace(a,b,1)
 return result
def method_span(raw,path):
 tree=ast.parse(raw);rows=tree.body
 for i,name in enumerate(path):
  candidates=[n for n in rows if isinstance(n,(ast.ClassDef,ast.FunctionDef))and n.name==name]
  require(len(candidates)==1,"unique full AST method");node=candidates[0]
  if i<len(path)-1:require(isinstance(node,ast.ClassDef),"class qualifier");rows=node.body
 require(isinstance(node,ast.FunctionDef),"method node")
 lines=raw.splitlines(keepends=True);starts=[0]
 for line in lines:starts.append(starts[-1]+len(line))
 start=starts[node.lineno-1];end=starts[node.end_lineno]
 return start,end,raw[start:end],ast.dump(node,include_attributes=False)
def indexed(raw,edits):
 result=raw
 for e in sorted(edits,key=lambda x:x["start"],reverse=True):
  require(result[e["start"]:e["end"]]==e["before"],"complete indexed edit preimage")
  result=result[:e["start"]]+e["after"]+result[e["end"]:]
 return result
def inverses(edits):
 out=[];delta=0
 for e in sorted(edits,key=lambda x:x["start"]):
  start=e["start"]+delta;out.append(dict(start=start,end=start+len(e["after"]),before=e["after"],after=e["before"]))
  delta+=len(e["after"])-len(e["before"])
 return out
def advanced_edits(base,advanced):
 bl=base.splitlines(keepends=True);al=advanced.splitlines(keepends=True);offs=[0]
 for line in bl:offs.append(offs[-1]+len(line))
 out=[]
 for tag,i,j,x,y in difflib.SequenceMatcher(None,bl,al,autojunk=False).get_opcodes():
  if tag!="equal":out.append(dict(start=offs[i],end=offs[j],before=b"".join(bl[i:j]),after=b"".join(al[x:y])))
 require(indexed(base,out)==advanced and indexed(advanced,inverses(out))==base,"complete advanced client delta inverse")
 return out
def disjoint(a,b):
 if a["start"]==a["end"]:return not(b["start"]<=a["start"]<b["end"])
 if b["start"]==b["end"]:return not(a["start"]<=b["start"]<a["end"])
 return a["end"]<=b["start"]or b["end"]<=a["start"]
def serial(edits):return[dict(start=e["start"],end=e["end"],before_utf8=e["before"].decode(),after_utf8=e["after"].decode())for e in edits]
def verify(before,after,public_base,default,original):
 require(set(before)==set(after)==set(public_base)==set(default)=={"client14","canonical_client14"},"both client roles")
 pairs=original_pairs(original);facts={};whole={}
 for group in sorted(before):
  require(len(before[group])==len(after[group])==len(public_base[group])==len(default[group])==14,"complete fourteen clients")
  require(set(before[group])==set(after[group])==set(public_base[group])==set(default[group]),"complete unchanged membership")
  facts[group]={};whole[group]={}
  for name,b in before[group].items():
   a=after[group][name];base=public_base[group][name];d=default[group][name]
   ast.parse(b,name);ast.parse(a,name);ast.parse(base,name);ast.parse(d,name)
   if name not in pairs:require(a==b and d==base,"other complete client files unchanged")
   else:
    pp=pairs[name];require(apply_pairs(base,pp)==d,"original complete default client reproduced")
    require(apply_pairs(b,pp)==a and apply_pairs(a,pp,True)==b,"independent complete original forward/inverse")
    target=("Tensor","_binary")if name==TENSOR else("_alpha_binary",)
    b0,b1,bmethod,bast=method_span(b,target);a0,a1,amethod,aast=method_span(a,target)
    require(b[:b0]+b"METHOD\n"+b[b1:]==a[:a0]+b"METHOD\n"+a[a1:],"all bytes outside the sole method unchanged")
    base0,base1,basemethod,baseast=method_span(base,target)
    require(bmethod==basemethod and bast==baseast,"advanced method is exact original int64 preimage")
    d0,d1,dmethod,dast=method_span(d,target);require(amethod==dmethod and aast==dast,"final method exactly equals original default method")
    ie=[]
    for old,new in pp:
     require(base.count(old)==1,"independent indexed integer preimage");at=base.index(old);ie.append(dict(start=at,end=at+len(old),before=old,after=new))
    require(all(disjoint(x,y)for i,x in enumerate(ie)for y in ie[i+1:]),"original int64 spans disjoint")
    require(indexed(base,ie)==d,"original index and sequential transformations agree")
    ae=advanced_edits(base,b);require(all(disjoint(x,y)for x in ae for y in ie),"advanced and int64 edits disjoint")
    adjusted=[]
    for e in ae:
     shift=sum(len(x["after"])-len(x["before"])for x in ie if x["end"]<=e["start"])
     adjusted.append(dict(e,start=e["start"]+shift,end=e["end"]+shift))
    require(indexed(d,adjusted)==a,"default then advanced equals advanced then original int64")
    require(indexed(a,inverses(adjusted))==d,"whole inverse to default")
    facts[group][name]=dict(before=pin(b),after=pin(a),public_base=pin(base),default=pin(d),method=".".join(target),original_splices=len(pp),advanced_edits=len(ae),all_other_bytes_equal=True,final_method_equals_default=True,all_two_orders_equal=True,complete_inverse_to_cde=True,complete_inverse_to_default=True,int64_indexed_edits=serial(ie),advanced_indexed_edits=serial(ae),advanced_on_default_edits=serial(adjusted))
   whole[group][name]=dict(public_base_utf8=base.decode(),default_utf8=d.decode(),cde_utf8=b.decode(),after_utf8=a.decode(),pins=dict(public_base=pin(base),default=pin(d),cde=pin(b),after=pin(a)))
 return dict(status="PASS_COMPLETE28_ORIGINAL_INT64_AND_ADVANCED_CLIENT_COMMUTATION",files=28,changed_files=4,original_tensor_splices_each=3,original_functional_splices_each=1,functions_changed_each=["Tensor._binary","_alpha_binary"],facts=facts,full_files=whole)

def verify_public_restoration(before,restored,final,public_spec,original):
 pp=[(e["before"].encode(),e["after"].encode())for e in public_spec["canonical_client_edits"]]
 require(len(pp)==2,"original public-cast two exact literal edits")
 for g in before:
  require(set(before[g])==set(restored[g])==set(final[g])and len(before[g])==14,"complete original CDE clients")
  for name,b in before[g].items():
   m=restored[g][name]
   if(g,name)!=("canonical_client14",TENSOR):require(b==m,"all other twenty-seven originals unchanged")
 b=before["canonical_client14"][TENSOR];m=restored["canonical_client14"][TENSOR];a=final["canonical_client14"][TENSOR]
 require(apply_pairs(b,pp)==m and apply_pairs(m,pp,True)==b,"whole canonical public-cast forward and inverse")
 require(len(m)-len(b)==85,"exact original public-cast increment")
 bt=ast.parse(b);mt=ast.parse(m)
 classes=[x for x in mt.body if isinstance(x,ast.ClassDef)and x.name=="ToCopyBackward0"]
 require(len(classes)==1 and not any(isinstance(x,ast.ClassDef)and x.name=="ToCopyBackward0"for x in bt.body),"unique original class added")
 expected=ast.parse('class ToCopyBackward0(_NativeGradNode):\n    __slots__ = ()\n').body[0]
 require(ast.dump(classes[0],include_attributes=False)==ast.dump(expected,include_attributes=False),"exact original empty native class")
 mt.body.remove(classes[0])
 maps=[x for x in mt.body if isinstance(x,ast.Assign)and len(x.targets)==1 and isinstance(x.targets[0],ast.Name)and x.targets[0].id=="_GRAD_NODE_TYPES"]
 require(len(maps)==1 and isinstance(maps[0].value,ast.Dict),"unique native classification map")
 mp=maps[0].value;hits=[i for i,k in enumerate(mp.keys)if isinstance(k,ast.Constant)and k.value==25]
 require(len(hits)==1,"unique class25 map entry");i=hits[0]
 require(isinstance(mp.values[i],ast.Name)and mp.values[i].id=="ToCopyBackward0","original class25 mapping")
 del mp.keys[i];del mp.values[i]
 require(ast.dump(mt,include_attributes=False)==ast.dump(bt,include_attributes=False),"entire remaining canonical AST unchanged")
 ip=original_pairs(original)[TENSOR]
 integer_first=apply_pairs(b,ip)
 require(apply_pairs(integer_first,pp)==a==apply_pairs(m,ip),"public-cast and original integer three-splice order commutes")
 require(apply_pairs(apply_pairs(a,pp,True),ip,True)==b,"complete reverse through both original deltas")
 return dict(status="PASS_ORIGINAL_CANONICAL_PUBLIC_CAST_TWO_SPLICES",before=pin(b),after_public_cast=pin(m),after_both=pin(a),whole_before_utf8=b.decode(),whole_after_public_cast_utf8=m.decode(),whole_int64_first_utf8=integer_first.decode(),whole_after_both_utf8=a.decode(),public_cast_edits=[dict(before=x.decode(),after=y.decode())for x,y in pp],two_orders_equal=True,all_other_ast_unchanged=True,all_other27_files_equal=True)
