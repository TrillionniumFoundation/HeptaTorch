"""Independent complete-source inverse, ABI, SSA and effect inventory."""
import ast,hashlib,json,re,stat,sys,types
from pathlib import Path
P=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch/build/clone-valid-field-prefix-capacity-r45-v2")
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch")
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
watched={}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 before=path.lstat();n=[getattr(before,k)for k in F];assert stat.S_ISREG(before.st_mode)and before.st_nlink==1
 raw=path.read_bytes();assert [getattr(path.lstat(),k)for k in F]==n
 row=dict(**pin(raw),physical9=n);assert str(path)not in watched or watched[str(path)]==row
 watched[str(path)]=row;return raw
def write(path,raw):
 with path.open("xb")as stream:stream.write(raw)
 assert path.read_bytes()==raw
def dump(path,obj):write(path,(json.dumps(obj,indent=2,sort_keys=True)+"\n").encode())
read(Path(__file__))
module=types.ModuleType("clonevalid_capacity_apply");module.__file__=str(P/"apply.py")
raw=read(P/"apply.py");exec(compile(raw,module.__file__,"exec"),module.__dict__)
for filename in module.PINS:read(P/filename)
basis=read(R/"build/source-f64-leaf-view-children-r45-v1-r4/tools/current_runtime/source/runtime.hepta")
candidate=module.transform(basis);assert module.transform(candidate,True)==basis
pattern=rb"(?m)^fn (\w+)\([^\n]+ entry\([^\n]+\)\n.*?^end\n"
def functions(raw):
 matches=list(re.finditer(pattern,raw,re.S));result={m[1].decode():m[0]for m in matches};assert len(matches)==len(result);return result
before,after=functions(basis),functions(candidate)
changed=[n for n in before if before[n]!=after[n]]
assert changed==["f64mmad2806_clone_valid"]
assert set(after)-set(before)=={"r45_f64_clone_valid_reserved_fields"}and set(before)<=set(after)
def params(spelling):
 result=[]
 for v in spelling.split(",")if spelling else[]:
  m=re.fullmatch(r"(\w+):(\w+)",v);assert m,v;result.append((m[1],m[2]))
 return result
abis={}
for name,body in after.items():
 line=body.decode().splitlines()[0]
 m=re.fullmatch(r"fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)",line);assert m and m[1]==name
 abis[name]=dict(arguments=[t for _,t in params(m[2])],results=m[3].split(","),effects=m[4],entry=m[5])
def check(name):
 lines=after[name].decode().splitlines();blocks={};current=None;allnames=[]
 for line in lines[1:-1]:
  if m:=re.fullmatch(r"block (\w+)\(([^)]*)\)",line):
   assert m[1]not in blocks;current=m[1];ps=params(m[2]);blocks[current]=(ps,[]);allnames.extend(n for n,_ in ps)
  else:assert current;blocks[current][1].append(line)
 assert lines[-1]=="end"and abis[name]["entry"]in blocks
 calls=[];operations=[];edges=[]
 for label,(ps,instructions)in blocks.items():
  env=dict(ps)
  def args(spelling):
   names=spelling.split(",")if spelling else[];assert all(n in env for n in names),(name,label,names,env.keys())
   return [env[n]for n in names]
  for i,line in enumerate(instructions):
   m=re.fullmatch(r"  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?",line)
   if m:
    n,typ,op,spelling,meta=m.groups();assert n not in env
    types=args(spelling);extra=json.loads(meta)if meta else{};operations.append(op)
    if op=="call":
     assert set(extra)=={"function"};target=extra["function"]
     assert target in abis and types==abis[target]["arguments"]and[typ]==abis[target]["results"],(name,label,target,types)
     calls.append(target)
    elif op=="const":
     assert typ=="u64"and not types and set(extra)=={"value"}and type(extra["value"])is int and 0<=extra["value"]<(1<<64)
    elif op.startswith("compare."):assert typ=="bool"and len(types)==2 and types[0]==types[1]=="u64"and not extra
    elif op in("int.add.wrap","int.mul.wrap","bit.or","bit.and"):assert typ=="u64"and types==["u64","u64"]and not extra
    elif op in("bool.and","bool.or"):assert typ=="bool"and types==["bool","bool"]and not extra
    elif op=="select":assert len(types)==3 and types[0]=="bool"and types[1]==types[2]==typ and not extra
    else:raise AssertionError(("unexpected actual operation",name,op))
    env[n]=typ;allnames.append(n);continue
   assert i==len(instructions)-1,(name,label,"one complete terminator")
   if ret:=re.fullmatch(r"  ret\((\w+)\)",line):
    assert args(ret[1])==abis[name]["results"];continue
   if jump:=re.fullmatch(r"  jump (\w+)\(([^)]*)\)",line):targets=[(jump[1],jump[2])]
   else:
    branch=re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line);assert branch,line
    assert args(branch[1])==["bool"];targets=[(branch[2],branch[3]),(branch[4],branch[5])]
   for target,values in targets:
    assert target in blocks and args(values)==[t for _,t in blocks[target][0]],(name,label,target)
    edges.append((label,target))
 assert len(allnames)==len(set(allnames)),(name,"global SSA uniqueness")
 seen={abis[name]["entry"]}
 while True:
  new=seen|{b for a,b in edges if a in seen}
  if new==seen:break
  seen=new
 assert seen==set(blocks)
 return dict(blocks=len(blocks),ssa_definitions=len(allnames),static_calls=calls,operations=sorted(set(operations)),all_blocks_reachable=True,all_uses_defined=True,all_call_abis_matched=True,all_edge_abis_matched=True,no_new_mutation_primitive=True)
checks={n:check(n)for n in changed+["r45_f64_clone_valid_reserved_fields"]}
proof=json.loads(read(P/"FIELD_EQUIVALENCE.json"));assert proof["status"]=="PASS_EXACT_ORDERED_READ_AND_SYMBOLIC_ZERO_OR_EQUIVALENCE"
assert len(proof["single_field_basis84"])==84 and len(proof["read_trap_prefixes46"])==46 and len(proof["negative_controls92"])==92
assert all(row["rejected"]is True for row in proof["negative_controls92"])
for path,row in proof["source_inputs"].items():
 raw=read(Path(path));assert pin(raw)==dict(bytes=row["bytes"],sha256=row["sha256"])
 assert watched[path]["physical9"]==row["physical9"]
countcalls=lambda bodies:sum(body.count(b'{"function":')for body in bodies.values())
assert countcalls(before)-countcalls(after)==44
for path,row in list(watched.items()):assert pin(read(Path(path)))==dict(bytes=row["bytes"],sha256=row["sha256"])
report=dict(status="PASS_COMPLETE_SOURCE_INVERSE_ABI_AND_SSA",basis=pin(basis),candidate=pin(candidate),whole_runtime_inverse=True,function_counts=dict(before=len(before),after=len(after)),changed_functions=changed,added_functions=["r45_f64_clone_valid_reserved_fields"],all_other_functions_byte_identical=len(before)-1,static_call_instructions=dict(before=countcalls(before),after=countcalls(after),saved=44),abi_and_ssa=checks,inputs=watched,all_inputs_unchanged=True,source_tree_modified=False,cold_builds_executed=0,native_executions=0,external_unit_call_count_not_measured=True)
dump(P/"POSTCHECK.json",report)
manifest={p.name:pin(p.read_bytes())for p in sorted(P.iterdir())if p.is_file()and p.name!="TRANSFER_MANIFEST.json"}
dump(P/"TRANSFER_MANIFEST.json",dict(schema="heptatorch.clone-valid-field-capacity.transfer.r45.v1",files=manifest,complete_bytes=sum(r["bytes"]for r in manifest.values()),source_only=True))
print(json.dumps(dict(status=report["status"],candidate=report["candidate"],counts=report["function_counts"],saved_calls=44,postcheck=pin((P/"POSTCHECK.json").read_bytes()),manifest=pin((P/"TRANSFER_MANIFEST.json").read_bytes()),files=len(manifest)),sort_keys=True))
