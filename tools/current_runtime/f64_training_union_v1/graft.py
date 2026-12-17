"""Whole-function union of exact3152 with exact3151 layout and exact3161 AD."""
import hashlib,re
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
BASE=dict(bytes=10305105,sha256="281c6a06c73978cab0b4c4bd7c2aebb9495ba66ac76fdeb0337b6ead815152e3")
STRIDED=dict(bytes=10302617,sha256="3093c9717719a0eca3552d2f087e12e606030e7fad6613fd6b2140d2a3548b00")
BINARY=dict(bytes=10346908,sha256="b67fb776f1e55ed7529b75dd6a83303a006916c324d47f57949f3a417ad693eb")
PARENT3150=dict(bytes=10302012,sha256="c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3")
PARENT3147=dict(bytes=10297811,sha256="3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0")
BINARY_CHANGED=("binary","f64ad_node_valid","f64ad_backward","tensor_row_release","dtype_original_graph_node_release")
LAYOUT_CHANGED="f64sgd2971_step"
LAYOUT_ADDED="f64sgd3150_layout_admitted"
BINARY_ADDED=("f64binaryad_add_leaf","f64binaryad_add_tensor","f64binaryad_backward","f64binaryad_computed_leaf","f64binaryad_multiply_tensor","f64binaryad_node_valid","f64binaryad_previous_binary","f64binaryad_previous_dtype_original_graph_node_release","f64binaryad_previous_f64ad_backward","f64binaryad_previous_f64ad_node_valid","f64binaryad_previous_tensor_row_release","f64binaryad_retain","f64binaryad_saved_check","f64binaryad_sum_computed")
CHANGED=(LAYOUT_CHANGED,)+BINARY_CHANGED
ADDED=(LAYOUT_ADDED,)+BINARY_ADDED
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def bodies(raw,count):
 need(raw.startswith(HEADER),"whole production header");cursor=len(HEADER);result={}
 for m in FUNCTION.finditer(raw):
  name=m[1].decode();need(m.start()==cursor and name not in result,"complete ordered unique function")
  result[name]=m[0];cursor=m.end()
 need(cursor==len(raw) and len(result)==count,"every byte through complete EOF and function census")
 return result
def generate(base,strided,binary,parent3150,parent3147):
 for raw,expected,label in ((base,BASE,'3152'),(strided,STRIDED,'3151'),(binary,BINARY,'3161'),(parent3150,PARENT3150,'3150'),(parent3147,PARENT3147,'3147')):
  need(pin(raw)==expected,'entire exact actual source '+label)
 old=bodies(base,3152);layout=bodies(strided,3151);ad=bodies(binary,3161)
 prior3150=bodies(parent3150,3150);prior3147=bodies(parent3147,3147)
 need(not set(ADDED)&set(old),'all15 additions absent from complete3152')
 need(set(layout)-set(prior3150)=={LAYOUT_ADDED},'whole original3151 addition inventory')
 need(set(ad)-set(prior3147)==set(BINARY_ADDED),'whole original3161 addition inventory')
 need(old[LAYOUT_CHANGED]==prior3150[LAYOUT_CHANGED],'3152 retains entire3150 SGD step')
 need(all(layout[n]==v for n,v in prior3150.items() if n!=LAYOUT_CHANGED),'entire3151 protects all3149 other bodies')
 need(all(ad[n]==v for n,v in prior3147.items() if n not in BINARY_CHANGED),'entire3161 protects all3142 other bodies')
 aliases={}
 for name in BINARY_CHANGED:
  need(old[name]==prior3147[name],'entire3152 and3147 original wrapper body identical: '+name)
  alias='f64binaryad_previous_'+name
  needle=('fn '+alias+'(').encode();replacement=('fn '+name+'(').encode()
  need(ad[alias].count(needle)==1 and ad[alias].replace(needle,replacement,1)==old[name],'complete donor previous alias restores actual3152: '+name)
  aliases[name]=dict(alias=alias,old=pin(old[name]),whole_alias=pin(ad[alias]),declaration_only_inverse=True)
 replacements={LAYOUT_CHANGED:layout[LAYOUT_CHANGED],**{n:ad[n] for n in BINARY_CHANGED}}
 additions={LAYOUT_ADDED:layout[LAYOUT_ADDED],**{n:ad[n] for n in BINARY_ADDED}}
 source=base
 for name in CHANGED:
  need(source.count(old[name])==1,'one complete old replacement '+name)
  source=source.replace(old[name],replacements[name],1)
 suffix=b''.join(additions[n] for n in ADDED);source+=suffix
 current=bodies(source,3167);inverse=source[:-len(suffix)]
 for name in reversed(CHANGED):
  need(inverse.count(replacements[name])==1,'one entire inverse body '+name)
  inverse=inverse.replace(replacements[name],old[name],1)
 need(inverse==base,'every3152 byte restored by whole-function inverse')
 need(all(current[n]==v for n,v in old.items() if n not in CHANGED),'all3146 other3152 bodies remain byte-identical')
 need(all(current[n]==additions[n] for n in ADDED),'all15 original added bodies transferred without edits')
 return source,dict(schema='heptatorch.f64-training-union.whole-graft.v1',parent=BASE,source=pin(source),functions=len(current),
  changed=list(CHANGED),added=list(ADDED),complete_parent_inverse=True,all3146_other_parent_bodies_unchanged=True,
  full_donor_sources={'3151':STRIDED,'3161':BINARY,'3150':PARENT3150,'3147':PARENT3147},
  complete_previous_aliases=aliases,complete_replacements={n:dict(original=pin(old[n]),donor=pin(replacements[n])) for n in CHANGED},
  complete_additions={n:pin(additions[n]) for n in ADDED},numeric_qualification_transferred=False)
