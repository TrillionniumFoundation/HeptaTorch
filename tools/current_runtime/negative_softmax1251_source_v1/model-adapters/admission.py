"""Exact local source admission for Neg+Softmax1251 model adapters only."""
import hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
N=T/"negative_f32_preserve_format_v1"
D=B/"negative-softmax1251-composition-v1"
SOURCE="c5e448bb4ad371ba6290ce73069bf9fa4a4faa65445f0446f705dc612777f0ca"
PARENT="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
CHANGED=("unary","to_original_incoming_describe","scalar_previous_incoming_mark_preserve_targets")
ADDED=("negative_layout_previous_unary","negative_layout_previous_incoming_describe","native_f32_negative_preserve","native_negative_incoming_layout")
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError("Neg+Softmax model source admission: "+m)
def read(p,pin=None):
 p=Path(p);a=p.lstat();need(p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"canonical complete input")
 raw=p.read_bytes();z=p.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(z)and(pin is None or sha(raw)==pin),"whole stable source "+str(p));return raw
def rows(raw):return{m[1].decode():m[0]for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",raw,re.M|re.S)}
def once(raw,a,b):
 need(a and a!=b and raw.count(a)==1,"one complete body");return raw.replace(a,b,1)
def frozen_negative():
 pin="dfb2f83ec3896242e62e7d60ce2d69e2d9dfdfd0ef9936ef929fda8e508b5d20"
 raw=read(N/"project.py",pin);spec=importlib.util.spec_from_file_location("frozen_neg_for_same_source_models",N/"project.py");p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
 exec(compile(raw,str(N/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
 raw=read(N/"source-contract.json","650a97ae677f8e8a826931e660c4622fdb379b4b6a77965a2f20495b051c3c27")
 need(json.loads(raw)==p.contract(),"entire frozen independent Neg contract");return p
def extend(raw):
 p=frozen_negative();before=rows(raw);result=raw
 for name in CHANGED:
  original=read(N/"original"/(name+".hepta"));after=read(N/"changes"/(name+".hepta"))
  need(before[name]==original,"full actual parent matches independent Neg original "+name);result=once(result,original,after)
 for old,alias in p.ALIASES.items():
  need(read(N/"helpers"/(alias+".hepta"))==before[old].replace(("fn "+old+"(").encode(),("fn "+alias+"(").encode(),1),"entire current-parent alias")
 tail=b"".join(read(N/"helpers"/(name+".hepta"))for name in ADDED)
 need(not(set(ADDED)&set(before)),"four unique new functions");result+=tail
 inverse=result[:-len(tail)]
 for name in reversed(CHANGED):inverse=once(inverse,read(N/"changes"/(name+".hepta")),read(N/"original"/(name+".hepta")))
 need(inverse==raw,"entire actual parent inverse");return result
def admit(candidate=None):
 parent=read(B/"softmax-exact-words-draft-v1/source-v2/aggregate.hepta",PARENT)
 read(T/"softmax_exact_f32_v2/project.py","0b5622b96e1f3444e5c2e0196dac11296532797bd532844b50e325ca7c558d6e")
 read(T/"softmax_exact_f32_v2/source-contract.json","44726b8272aa5edeaae4c399438649240b953b3e59a14549919f3eb89f5a51b9")
 actual=read(D/"aggregate.hepta",SOURCE)
 need(candidate is None or candidate==actual,"whole supplied source")
 need(extend(parent)==actual,"entire frozen composition")
 old=rows(parent);new=rows(actual)
 need(len(new)==1251 and set(new)==set(old)|set(ADDED)and {n for n in old if new[n]!=old[n]}==set(CHANGED),"all and only declared complete functions")
 need(new["command"]==old["command"] and new["entry"]==old["entry"],"complete public dispatch unchanged; no wire142")
 proof=json.loads(read(D/"report.json","e27713318d0bad2969ef47aadab46acd22834f4a9a3ff2162dfbb82af95556a5"))
 need(proof["source_sha256"]==SOURCE and proof["functions"]==1251 and proof["no_wire142_added"]is True,"actual composition proof")
 return dict(status="PASS_LOCAL_SOURCE_COMPOSITION_ADMISSION_ONLY",source_sha256=SOURCE,functions=1251,whole_parent_inverse=True,whole800_reexecution=False,model_or_native_qualification_transferred=False)
def geometry_parent(original,pin):
 need(pin=="e81b6582c2e03a8579f9f4a74b6772fe4605dba31b02148926169e59352c2d4c" and sha(original)==pin and len(rows(original))==1231,"complete old same-math common1231")
 actual=extend(original);need(len(rows(actual))==1235,"same math and Neg compatibility parent count")
 p=frozen_negative();need(p.builder().parse_source(actual)["functions"]==1235,"original strict parent parser");return actual
