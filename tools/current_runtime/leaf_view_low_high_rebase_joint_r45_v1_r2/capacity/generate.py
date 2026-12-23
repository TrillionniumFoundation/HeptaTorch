"""Create only the clone_valid field-loop delta; do not modify the basis tree."""
import ast,hashlib,json,re,stat,sys
from pathlib import Path
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch")
P=R/"build/clone-valid-field-prefix-capacity-r45-v2"
B=R/"build/source-f64-leaf-view-children-r45-v1-r4/tools/current_runtime/source/runtime.hepta"
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
inputs={}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,expected=None):
 s=path.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 n=[getattr(s,k)for k in F];raw=path.read_bytes();assert [getattr(path.lstat(),k)for k in F]==n
 if expected:assert pin(raw)==expected,(str(path),pin(raw),expected)
 row=dict(**pin(raw),physical9=n);assert str(path)not in inputs or inputs[str(path)]==row
 inputs[str(path)]=row;return raw
def write(path,raw):
 with path.open("xb")as stream:stream.write(raw)
 assert path.read_bytes()==raw
def dump(path,value):write(path,(json.dumps(value,indent=2,sort_keys=True)+"\n").encode())
read(Path(__file__))
source=read(B,dict(bytes=13299700,sha256="d339b1c362c2af21eb9debe160de056b7e64f1d758eca5a62a646ab69b524422"))
old=read(P/"f64mmad2806_clone_valid.original.hepta",dict(bytes=14265,sha256="ed8f0caaef1d859b86e338c1c672eb7dfb95b5cf3221acccb719f51713fb2a37"))
assert source.count(old)==1
start=old.index(b"block fields(fields_s:mutbuf,fields_node:u64)\n")
end=old.index(b'  v190:u64 = const() {"value":0}\n',start)
span=old[start:end]
replacement=b'block fields(fields_s:mutbuf,fields_node:u64)\n  v4:u64 = call(fields_s,fields_node) {"function":"dptr"}\n  v189:u64 = call(fields_s,v4) {"function":"r45_f64_clone_valid_reserved_fields"}\n  v156:u64 = const() {"value":0}\n'
after=old[:start]+replacement+old[end:]
assert after.count(replacement)==1 and after.replace(replacement,span,1)==old
assert old[:start]==after[:start]and old[end:]==after[start+len(replacement):]
# The original read result at offset600 is a dead transported word; it is still
# read by the helper. Do not add a second getw or leave an undefined SSA value.
assert re.findall(rb"\bv156\b",old[end:])==[b"v156"]
assert b"  branch v205 retained_start(fields_s,fields_node,v4,v156) no()\n"in old[end:]
assert re.findall(rb"\brt_held\b",old)==[b"rt_held"]
assert b"block retained_start(rt_s:mutbuf,rt_node:u64,rt_p:u64,rt_held:u64)\n"in old
defs=set(re.findall(rb"(?m)^  (\w+):\w+ =",span))
needed=set(re.findall(rb"\b\w+\b",old[end:]))&defs
assert needed=={b"v4",b"v156",b"v189"},needed
# Parse the complete linear source prefix to independently derive each read and
# the symbolic bitwise-OR polynomial. No expected offset list is substituted.
env={"fields_s":("state",),"fields_node":("node",)};reads=[];calls=[]
for line in span.decode().splitlines()[1:]:
 m=re.fullmatch(r"  (\w+):u64 = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?",line);assert m,line
 name,op,args,meta=m.groups();args=[env[v]for v in args.split(",")]if args else[];meta=json.loads(meta)if meta else{}
 if op=="const":value=meta["value"];assert type(value)is int and 0<=value<(1<<64)
 elif op=="call":
  target=meta["function"];calls.append(target)
  if target=="dptr":assert args==[("state",),("node",)];value=("pointer",0)
  else:
   assert target=="getw"and args[0]==("state",)and args[1][0]=="pointer"
   off=args[1][1];assert 0<=off<=664 and off%8==0
   reads.append(off);value=frozenset([off])
 elif op=="int.add.wrap":
  assert args[0][0]=="pointer"and type(args[1])is int;value=("pointer",(args[0][1]+args[1])&((1<<64)-1))
 elif op=="bit.or":
  assert all(isinstance(x,frozenset)or x==0 for x in args)
  value=frozenset().union(*(x if isinstance(x,frozenset)else frozenset()for x in args))
 else:raise AssertionError(op)
 env[name]=value
used=sorted(env["v189"]);ignored=sorted(set(reads)-set(used))
assert len(reads)==len(set(reads))==46 and reads==sorted(reads)
assert len(used)==45 and ignored==[600]
def mask(offsets,half):
 return sum(1<<(i//8%64)for i in offsets if(i//8<64)==(half=="low"))
masks={role+"_"+half:mask(offsets,half)for role,offsets in(("read",reads),("zero",used))for half in("low","high")}
assert masks==dict(read_low=18444729869354926088,read_high=1048319,zero_low=18444729869354926088,zero_high=1046271),masks
template_path=R/"tools/current_runtime/rankn_f64_tracked_clone_r43_v1/patch/new/r43_f64_clone_reserved_fields.hepta"
template=read(template_path,dict(bytes=1949,sha256="e5c51bef1c0642786b1ea6c6864c38daa2b00e55e11e512047068472b5ccd3a0"))
helper=template;edits=[]
a=b"fn r43_f64_clone_reserved_fields(";b=b"fn r45_f64_clone_valid_reserved_fields("
assert helper.count(a)==1;helper=helper.replace(a,b,1);edits.append(dict(before=a.decode(),after=b.decode()))
for name,value in masks.items():
 pattern=re.compile(rb"  "+name.encode()+rb':u64 = const\(\) \{"value":(\d+)\}\n')
 found=list(pattern.finditer(helper));assert len(found)==1
 oldline=found[0][0];newline=b"  "+name.encode()+b':u64 = const() {"value":'+str(value).encode()+b'}\n'
 if oldline!=newline:
  assert helper.count(oldline)==1;helper=helper.replace(oldline,newline,1);edits.append(dict(before=oldline.decode(),after=newline.decode()))
inverse=helper
for row in reversed(edits):
 assert inverse.count(row["after"].encode())==1
 inverse=inverse.replace(row["after"].encode(),row["before"].encode(),1)
assert inverse==template
assert b"fn r45_f64_clone_valid_reserved_fields("not in source
newdefs=set(re.findall(rb"(?m)^  (\w+):\w+ =",after))
# Function-wide SSA definitions remain unique, including all block parameters.
names=[]
for line in after.decode().splitlines():
 if line.startswith("block "):
  params=line.split("(",1)[1][:-1];names +=[x.split(":")[0]for x in params.split(",")if x]
 elif m:=re.match(r"  (\w+):\w+ =",line):names.append(m[1])
assert len(names)==len(set(names))
# Earlier accepted HIA repeats signature parameter names in its entry block;
# only block/assignment SSA definitions enter the uniqueness check above.
write(P/"f64mmad2806_clone_valid.after.hepta",after)
write(P/"r45_f64_clone_valid_reserved_fields.hepta",helper)
der=dict(schema="heptatorch.clone-valid-field-loop.derivation.r45.v1",status="DERIVED_SOURCE_ONLY",basis=inputs[str(B)],old_function=pin(old),new_function=pin(after),template=pin(template),helper=pin(helper),template_edits=edits,whole_template_inverse=True,old_field_span=span.decode(),new_field_span=replacement.decode(),whole_changed_function_inverse=True,remainder_byte_identical=True,ordered_reads=reads,zero_contributions=used,ignored_read_offsets=ignored,masks=masks,dead_transport=dict(original_result="v156",source_offset=600,sole_use="retained_start argument 4",destination_parameter="rt_held",destination_use_count=0,replacement_value=0,all_existing_reads_preserved=True,live_out_values=["v4","v189"],kept_dead_transport_definition=True),static_calls=dict(original_field_getw=46,new_field_helper=1,new_helper_getw=1,net_total_call_instruction_reduction=44,unit_external_reduction_not_yet_measured=True),source_modified=False,cold_build_executed=False,inputs=inputs)
for path,row in list(inputs.items()):read(Path(path),dict(bytes=row["bytes"],sha256=row["sha256"]))
dump(P/"FIELD_DERIVATION.json",der)
print(json.dumps(dict(status=der["status"],path=str(P),old=pin(old),after=pin(after),helper=pin(helper),reads=len(reads),or_fields=len(used),masks=masks,dead_transport=der["dead_transport"],derivation=pin((P/"FIELD_DERIVATION.json").read_bytes())),sort_keys=True))
