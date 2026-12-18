"""Whole3167 union plus the exact original signaling-parameter NaN repair."""
import hashlib,re
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
PARENT=dict(bytes=10354807,sha256="78da6325064c97f3626aafeb6baf564feae41c0ddfccdd348bf5bf4fd07d1e88")
DONOR=dict(bytes=10303788,sha256="23586dda1812e468f875b2cff0e9face38bb750874d0ea7726cd7db248249063")
DONOR_PARENT=dict(bytes=10302012,sha256="c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3")
CHANGED=("f64sgd2971_value",)
ADDED=("f64sgd3150_previous_value",)
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def bodies(raw,count):
 need(raw.startswith(HEADER),"whole production header");cursor=len(HEADER);result={}
 for match in FUNCTION.finditer(raw):
  name=match[1].decode();need(match.start()==cursor and name not in result,"complete ordered unique function")
  result[name]=match[0];cursor=match.end()
 need(cursor==len(raw) and len(result)==count,"every source byte and complete function population")
 return result
def generate(parent,donor,donor_parent):
 for raw,expected,label in ((parent,PARENT,"3167"),(donor,DONOR,"parameter-NaN3151"),(donor_parent,DONOR_PARENT,"3150")):
  need(pin(raw)==expected,"whole fixed actual source "+label)
 old=bodies(parent,3167);fixed=bodies(donor,3151);basis=bodies(donor_parent,3150)
 name=CHANGED[0];alias=ADDED[0]
 need(old[name]==basis[name] and len(old[name])==847,"entire union retains exact original3150 value")
 need(set(fixed)-set(basis)=={alias} and alias not in old,"exact donor addition and unused current alias")
 need(all(fixed[n]==body for n,body in basis.items() if n!=name),"every other complete donor-parent function unchanged")
 prefix=("fn "+alias+"(").encode();original=("fn "+name+"(").encode()
 need(fixed[alias].count(prefix)==1 and fixed[alias].replace(prefix,original,1)==old[name],"entire847-byte original value restored from donor alias")
 callers=sorted(n for n,body in old.items() if b'"function":"f64sgd2971_value"' in body)
 need(callers==["f64sgd2971_step"],"all actual union value callers retain complete strided SGD admission")
 need(parent.count(old[name])==1,"one complete replacement")
 candidate=parent.replace(old[name],fixed[name],1)+fixed[alias]
 current=bodies(candidate,3168)
 inverse=candidate[:-len(fixed[alias])]
 need(inverse.count(fixed[name])==1,"one whole inverse replacement")
 inverse=inverse.replace(fixed[name],old[name],1)
 need(inverse==parent,"every3167 byte restored by complete function inverse")
 need(all(current[n]==body for n,body in old.items() if n!=name),"all3166 other union functions unchanged")
 need(current[name]==fixed[name] and current[alias]==fixed[alias],"both complete repaired donor bodies transferred unchanged")
 return candidate,dict(schema="heptatorch.f64-training-union.parameter-nan-whole-graft.v2",parent=PARENT,source=pin(candidate),functions=len(current),
  complete_parent_inverse=True,all3166_other_parent_bodies_unchanged=True,changed=list(CHANGED),added=list(ADDED),
  original_value=pin(old[name]),complete_donor_value=pin(fixed[name]),complete_original_fallback=pin(fixed[alias]),
  donor=DONOR,donor_parent=DONOR_PARENT,all_actual_value_callers=callers,numeric_qualification_transferred=False)
