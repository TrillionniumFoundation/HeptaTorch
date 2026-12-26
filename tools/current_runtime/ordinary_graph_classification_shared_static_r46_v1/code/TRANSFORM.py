"""Extract the identical ordinary graph classification block into one HIA helper."""
import hashlib,re
TARGETS=("publicinspect_typed_body_v1","native_f32_owned_graph_query_r46_v1")
HELPER="capacity_graph_classification_shared_r46_v1"
PARAMS="gcl_s:mutbuf,gcl_node:u64,gcl_kind:u64,gcl_dtype:u64,gcl_origin:u64,gcl_rebased:bool,gcl_rank:u64"
BEFORE={"bytes":643064,"sha256":"2433f6cf81eadce4a01c24962f5cc4347add1025ae52b836fe264f3f0ae5bccf"}
AFTER={"bytes":630572,"sha256":"215b67088be1ab11e8cc28613434a261a2b97f94eecf894e32a19cde3aa247c2"}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def whole_function(text,name):
 m=re.search(r"^fn "+re.escape(name)+r"\([^\n]*entry\(\w+\)\n",text,re.M);assert m,name
 end=text.find("\nend\n",m.end());assert end>=0
 return text[m.start():end+5]
def block(text):
 m=re.search(r"^block gradfn_classify\([^\n]*\)\n",text,re.M);assert m
 end=re.search(r"^(?:block |end$)",text[m.end():],re.M);assert end
 return text[m.start():m.end()+end.start()]
def transform_owner(raw):
 assert pin(raw)==BEFORE;before=raw.decode("utf-8");assert HELPER not in before
 old={n:whole_function(before,n)for n in TARGETS};blocks={n:block(t)for n,t in old.items()}
 assert len(set(blocks.values()))==1;original=next(iter(blocks.values()));lines=original.splitlines()
 assert len(lines[1:-1])==239
 helper="fn "+HELPER+"("+PARAMS+") -> (u64,u64,u64) effects(read,write,trap) entry(gradfn_classify)\nblock gradfn_classify("+PARAMS+")\n"+"\n".join(lines[1:-1])+"\n"
 helper+='  r46_class_group_bit:u64 = select(gcl_f64_group,gcl_one,gcl_zero)\n'
 helper+='  r46_class_sum_bit:u64 = select(gcl_sum_selected,gcl_two,gcl_zero)\n'
 helper+='  r46_class_selection_bit:u64 = select(gcl_selection_float,gcl_four,gcl_zero)\n'
 helper+='  r46_class_group_sum:u64 = bit.or(r46_class_group_bit,r46_class_sum_bit)\n'
 helper+='  r46_class_flags:u64 = bit.or(r46_class_group_sum,r46_class_selection_bit)\n'
 helper+='  ret(gcl_class12,gcl_prov9,r46_class_flags)\nend\n'
 wrapper=lines[0]+"\n"
 wrapper+='  gcl_class12:u64,gcl_prov9:u64,r46_class_return_flags:u64 = call('+",".join(x.split(":")[0]for x in PARAMS.split(","))+') {"function":"'+HELPER+'"}\n'
 for name,value in(("one",1),("two",2),("four",4)):wrapper+='  r46_class_mask_'+name+':u64 = const() {"value":'+str(value)+'}\n'
 for name,mask in(("group","one"),("sum","two"),("selection","four")):wrapper+='  r46_class_'+name+'_read:u64 = bit.and(r46_class_return_flags,r46_class_mask_'+mask+')\n'
 for dest,name,mask in(("gcl_f64_group","group","one"),("gcl_sum_selected","sum","two"),("gcl_selection_float","selection","four")):wrapper+='  '+dest+':bool = compare.eq(r46_class_'+name+'_read,r46_class_mask_'+mask+')\n'
 wrapper+=lines[-1]+"\n"
 new={n:t.replace(blocks[n],wrapper)for n,t in old.items()};after=before;edits=[]
 def replace(a,b):
  nonlocal after
  assert after.count(a)==1;at=after.index(a);edits.append(dict(offset=at,before=a,after=b));after=after[:at]+b+after[at+len(a):]
 export=after.splitlines()[1];assert export.startswith("exports(")and export.endswith(")")
 replace(export,export[:-1]+","+HELPER+")")
 for n in TARGETS:replace(old[n],new[n])
 edits.append(dict(offset=len(after),before="",after=helper));after+=helper
 assert pin(after.encode())==AFTER
 reverse=after
 for e in reversed(edits):
  at=e["offset"];assert reverse[at:at+len(e["after"])]==e["after"];reverse=reverse[:at]+e["before"]+reverse[at+len(e["after"]):]
 assert reverse==before
 return dict(before=before,after=after,old_functions=old,new_functions=new,helper=helper,original_block=original,wrapper=wrapper,edits=edits)
