#!/usr/bin/env python3
"""Independent complete-domain, emitter-phase and complete-source checks for RBP MOV64 disp8."""
from pathlib import Path
from types import FunctionType
import argparse,ast,copy,gzip,hashlib,importlib.util,itertools,json,os,stat,sys,time
sys.dont_write_bytecode=True
U64=1<<64
U32=1<<32
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
INPUTS={
 "old_authoring":("parent","mov32-source-v2/compiler/authoring.txt",100542,"c390b9fd2d574678e092ad574ca6944e7d46ea99afb76e3792af0b9bcf6ceef3"),
 "old_HIA":("parent","mov32-source-v2/compiler/source.hepta",491392,"74008f4fbdf48128788ce1403c5db5e4210c4dad349fd4cd1594ff655767dce8"),
 "names":("parent","mov32-source-v2/compiler/functions.json",3225,"f2269c179e48a66d6a030ed305c9872872ad4fa6fd5d09aed1fb5a64143ae1b7"),
 "new_authoring":("candidate","compiler/authoring.txt",100773,"bc717b175eddbf45ee0dcccd9cd00dfa7ddddde37c37bb2575ff63ba4da7ba17"),
 "new_HIA":("candidate","compiler/source.hepta",492654,"d4eacb7bbce4d8a370e956cdf8fd40d8239f8c559c05fe4f4b08b15fcd405bcb"),
 "frontend":("candidate","partition/frontend.hepta",332180,"cd4201b19d7a75e52797f73d93d1fdaf9bea641bfcb61370caf2a56391a9476c"),
 "backend":("candidate","partition/backend.hepta",163974,"6cf7b5891eda91435f35739a4ee7586599f45b0d96a16cc3881f0aedfb49e141"),
 "candidate_report":("candidate","REPORT.json",68782,"4d8ba6a5513b2833a3cef2dd6e08f44360da53831f1789291d4be74334288239"),
 "source_relation":("candidate","COMPLETE_SOURCE_RELATION.json",1329112,"8aa48ac4b5563c463020e6b407fd5107ae9bfd6a0e68bb245e55b136e7ebe5e5"),
 "builder":("parent","fixed-heptatorch/tools/current_runtime/build.py",18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
 "decoder":("parent","controls/ORIGINAL_ABI3_MACHINE_DECODER.txt",10326,"12fbfd3747ddfd62ddec44ed24986e9db85ae8956f4456f4dc8ccbf3918b7492"),
 "upstream":("parent","controls/FIXED_UPSTREAM34.json",8010,"5a91880c43263999099914126195d5d7959bd859a3dd40266741e4310adb1092"),
}
ORIGINAL_MEM="""def mem(o: mutbuf, w: mutbuf, opcode: u64, reg: u64, base: u64, disp: u64) -> u64:
    emit(o, w, 72)
    emit(o, w, opcode)
    emit(o, w, 128 + reg * 8 + base)
    emit4(o, w, disp)
    return 0"""
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def read(p,want=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode),"regular input")
 with p.open("rb") as f:b=f.read();c=os.fstat(f.fileno())
 d=p.lstat();s=lambda q:{k:getattr(q,k) for k in FIELDS}
 need(s(a)==s(c)==s(d),"stable whole physical read")
 if want:need((len(b),pin(b)["sha256"])==want,"fixed complete input "+str(p))
 return b,{"path":str(p),**pin(b),"nine_fields":s(a)}
def write(p,obj):
 b=(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with p.open("xb") as f:f.write(b)
 return pin(b)
def functions(text):
 nodes=ast.parse(text).body;need(all(isinstance(n,ast.FunctionDef) for n in nodes),"complete function-only authoring")
 result={n.name:(n,ast.get_source_segment(text,n)) for n in nodes}
 need(len(result)==len(nodes),"unique functions");return result
def dump(n):return ast.dump(n,include_attributes=False)
def literal(n):
 need(isinstance(n,ast.Constant) and type(n.value) is int and 0<=n.value<U64,"unsigned literal")
 return n.value
def bitexpr(n,env):
 if isinstance(n,ast.Name):
  need(n.id in env,"bound pure expression");return env[n.id]
 if isinstance(n,ast.Constant):
  k=literal(n);return tuple((k>>i)&1 for i in range(64))
 need(isinstance(n,ast.BinOp),"pure bit expression")
 a=bitexpr(n.left,env)
 if isinstance(n.op,(ast.RShift,ast.LShift)):
  k=literal(n.right);need(k<64,"bounded shift")
  return a[k:]+(0,)*k if isinstance(n.op,ast.RShift) else (0,)*k+a[:64-k]
 b=bitexpr(n.right,env)
 if isinstance(n.op,(ast.Add,ast.Mult)):
  need(all(type(x) is int for x in a+b),"arithmetic only on fixed opcode/register/base")
  av=sum(x<<i for i,x in enumerate(a));bv=sum(x<<i for i,x in enumerate(b))
  v=(av+bv if isinstance(n.op,ast.Add) else av*bv)&(U64-1)
  return tuple((v>>i)&1 for i in range(64))
 need(isinstance(n.op,(ast.BitAnd,ast.BitOr)),"only total allowed bit operations")
 def one(x,y):
  if isinstance(n.op,ast.BitAnd):
   if x==0 or y==0:return 0
   if x==1:return y
   if y==1 or x==y:return x
   return ("and",x,y)
  if x==1 or y==1:return 1
  if x==0:return y
  if y==0 or x==y:return x
  return ("or",x,y)
 return tuple(one(x,y) for x,y in zip(a,b))
def simp(bit,lo,hi):
 if type(bit) is int:return bit
 if type(bit) is str:
  i=int(bit[4:])
  if i<32 and lo>>i==hi>>i:return (lo>>i)&1
  return bit
 op,x,y=bit;x=simp(x,lo,hi);y=simp(y,lo,hi)
 if op=="and":
  if x==0 or y==0:return 0
  if x==1:return y
  if y==1 or x==y:return x
 else:
  if x==1 or y==1:return 1
  if x==0:return y
  if y==0 or x==y:return x
 return (op,x,y)
def guard_nodes(n):
 if isinstance(n,ast.BoolOp):
  need(isinstance(n.op,(ast.And,ast.Or)) and len(n.values)>=2,"Boolean connective")
  for c in n.values:yield from guard_nodes(c)
 else:
  need(isinstance(n,ast.Compare) and len(n.ops)==len(n.comparators)==1,"pure simple guard")
  need(isinstance(n.left,ast.Name) and n.left.id in ("opcode","reg","base","d"),"guard depends only on explicit operands")
  need(isinstance(n.ops[0],(ast.Eq,ast.NotEq,ast.Lt,ast.LtE,ast.Gt,ast.GtE)),"known unsigned comparison")
  yield n.left.id,literal(n.comparators[0]),n.ops[0]
def guard(n,box):
 if isinstance(n,ast.BoolOp):
  values=[guard(x,box) for x in n.values]
  return all(values) if isinstance(n.op,ast.And) else any(values)
 name,k,op=next(guard_nodes(n));lo,hi=box[name]
 def at(x):
  if isinstance(op,ast.Eq):return x==k
  if isinstance(op,ast.NotEq):return x!=k
  if isinstance(op,ast.Lt):return x<k
  if isinstance(op,ast.LtE):return x<=k
  if isinstance(op,ast.Gt):return x>k
  return x>=k
 need(at(lo)==at(hi),"guard constant on complete interval")
 need(not lo<k<hi,"guard cuts contain interior threshold")
 return at(lo)
def path_calls(nodes,box,calls):
 for n in nodes:
  if isinstance(n,ast.Assign):
   need(len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="d","only pure d assignment")
  elif isinstance(n,ast.If):
   if path_calls(n.body if guard(n.test,box) else n.orelse,box,calls):return True
  elif isinstance(n,ast.Return):
   need(literal(n.value)==0,"same return value");return True
  else:
   need(isinstance(n,ast.Expr) and isinstance(n.value,ast.Call),"only ordered emitter effects")
   c=n.value;need(isinstance(c.func,ast.Name) and c.func.id in ("emit","emit4"),"only original byte/four-byte emitters")
   need(not c.keywords and len(c.args)==3,"emitter ABI")
   need([dump(x) for x in c.args[:2]]==[dump(x) for x in ast.parse("emit(o,w,0)").body[0].value.args[:2]],"original output and workspace operands")
   calls.append(c)
 return False
def eligible(box):
 return box["opcode"][0]==box["opcode"][1] and box["opcode"][0] in (137,139) and box["base"]==(5,5) and box["reg"][1]<=7 and (box["d"][1]<=127 or box["d"][0]>=U32-128)
def prove(old_text,new_text,decoder,collect=True):
 old=ast.parse(old_text).body[0];new=ast.parse(new_text).body[0]
 need(dump(old)==dump(ast.parse(ORIGINAL_MEM).body[0]),"complete original mem semantics")
 need(isinstance(new,ast.FunctionDef) and new.name=="mem" and dump(new.args)==dump(old.args) and dump(new.returns)==dump(old.returns),"whole typed ABI unchanged")
 need([dump(x) for x in new.body[:2]]==[dump(x) for x in old.body[:2]],"original REX.W and opcode writes retained first")
 need([dump(x) for x in new.body[-3:]]==[dump(x) for x in old.body[-3:]],"complete original fallback retained")
 assignments=[x for x in ast.walk(new) if isinstance(x,ast.Assign)]
 need(len(assignments)==1,"single explicit pure displacement projection")
 ass=assignments[0];need(len(ass.targets)==1 and isinstance(ass.targets[0],ast.Name) and ass.targets[0].id=="d","projection target")
 dispbits=tuple("disp"+str(i) for i in range(64))
 dbits=bitexpr(ass.value,{"disp":dispbits})
 need(dbits==dispbits[:32]+(0,)*32,"all low32 bits retained and high32 bits ignored exactly as original emit4")
 need(new.body[2] is ass,"pure projection precedes all guards")
 for x in ast.walk(new):
  need(not isinstance(x,(ast.While,ast.For,ast.Try,ast.With,ast.Delete,ast.AugAssign,ast.Raise,ast.Lambda)),"no hidden effect or loop")
 cuts={"opcode":{0,137,138,139,140,U64},"reg":{*range(9),U64},"base":{0,5,6,U64},"d":{0,128,U32-128,U32}}
 for x in ast.walk(new):
  if isinstance(x,ast.If):
   for name,k,op in guard_nodes(x.test):
    top=U32 if name=="d" else U64
    cuts[name].update(v for v in (k,k+1) if 0<=v<=top)
 intervals={n:[(a,b-1) for a,b in zip(sorted(c),sorted(c)[1:]) if a<b] for n,c in cuts.items()}
 oldcalls=[x.value for x in old.body[:-1]]
 olddump=[dump(x) for x in oldcalls]
 population=shortpop=0;regions=[];shortregions=0;fallbackregions=0
 for row in itertools.product(*(intervals[n] for n in ("opcode","reg","base","d"))):
  box=dict(zip(("opcode","reg","base","d"),row));calls=[]
  need(path_calls(new.body,box,calls),"all paths explicitly return")
  pop=(1<<32)
  for lo,hi in row:pop*=hi-lo+1
  population+=pop;want=eligible(box)
  same=[dump(x) for x in calls]==olddump
  if same:
   need(not want,"every eligible RBP MOV64 must receive exact short encoding")
   fallbackregions+=1;kind="identical_original_ordered_emitter_calls"
   evidence=None
  else:
   need(want,"no shortening outside original MOV64/RBP/low-register/signed8 domain")
   need(len(calls)==4 and all(c.func.id=="emit" for c in calls),"one complete four-byte REX.W MOV64")
   env={"disp":dispbits,"d":dbits}
   for n in ("opcode","reg","base"):
    lo,hi=box[n];need(lo==hi,"short opcode/register/base are fixed per region")
    env[n]=tuple((lo>>i)&1 for i in range(64))
   emitted=[bitexpr(c.args[2],env)[:8] for c in calls]
   values=[72,box["opcode"][0],64+box["reg"][0]*8+5]
   for v,k in zip(emitted[:3],values):
    need(v==tuple((k>>i)&1 for i in range(8)),"same REX.W/opcode/register/RBP with mod01")
   lo,hi=box["d"]
   original_signed=dispbits[:32]+(dispbits[31],)*32
   candidate_signed=emitted[3]+(emitted[3][7],)*56
   need(all(simp(a,lo,hi)==simp(b,lo,hi) for a,b in zip(original_signed,candidate_signed)),"all64 effective-displacement bits agree")
   examples=[]
   for d in sorted({lo,hi,(lo+hi)//2}):
    code=bytes(values+[d&255]);oldcode=bytes([72,box["opcode"][0],128+box["reg"][0]*8+5])+d.to_bytes(4,"little")
    need(decoder(code,0,len(code))==len(code) and decoder(oldcode,0,len(oldcode))==len(oldcode),"whole original ABI3 decoder accepts each complete MOV")
    need(int.from_bytes(code[-1:],"little",signed=True)==int.from_bytes(oldcode[-4:],"little",signed=True),"independent signed-displacement values")
    examples.append({"d_low32":d,"old_bytes":oldcode.hex(),"new_bytes":code.hex()})
   shortpop+=pop;shortregions+=1;kind="MOV64_same_register_memory_flags_address_and_fault_domain"
   evidence={"signed64_bits":candidate_signed,"examples":examples}
  if collect:regions.append({"box":box,"high32_disp_free":[0,U32-1],"population":pop,"classification":kind,"evidence":evidence})
 need(population==1<<256,"full four-u64 input population")
 need(shortpop==1<<44,"all and only two opcodes/eight registers/one base/256 low displacements/all high32 bits")
 return {"full_input_population":population,"short_population":shortpop,"fallback_population":population-shortpop,"short_regions":shortregions,"fallback_regions":fallbackregions,"regions":regions,
         "memory_effect":"Same ordered 64-bit read for opcode139 or write for opcode137, at (old RBP + signextended displacement) mod2^64; load to RBP uses the same pre-instruction base.",
         "unchanged":"All other registers, flags, access width, default stack segment, alignment and data-access fault condition; sequential code address is relocated separately.",
         "scope":"64-bit mode and valid compiler emitter buffers. Instruction fetch layout, invalid-input error ordering, arbitrary o/w aliasing and full tool/native qualification are separate."}
def decoder(raw):
 text=raw.decode();nodes=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name in ("stack_modrm_size","stack_instruction")]
 need(len(nodes)==2,"complete two original decoder bodies")
 ns={"readbuf":bytes,"u64":int,"byte":lambda b,i:b[i]}
 exec(compile(ast.Module(body=nodes,type_ignores=[]),"fixed_original_ABI3_decoder","exec"),ns)
 return ns["stack_instruction"],{n.name:ast.get_source_segment(text,n) for n in nodes}
def emitter_module(fns,mem_text):
 selected=["emit","emit4","emit_bytes","state_get32","state_put32"]
 text=mem_text+"\n\n"+"\n\n".join(fns[n][1] for n in selected)+"\n"
 def store(b,i,v):
  need(type(i) is int and 0<=i<len(b),"valid exact buffer store")
  b[i]=v&255
 ns={"mutbuf":bytearray,"readbuf":bytes,"u64":int,"byte":lambda b,i:b[i],"length":len,"store":store}
 exec(compile(text,"complete_fixed_authoring_emitters","exec"),ns)
 return ns["mem"],text
def phase_runs(oldf,newf,oldtext,newtext,out,decode):
 a,atext=emitter_module(oldf,oldtext);b,btext=emitter_module(newf,newtext)
 path=out/"COMPLETE_PHASE_CASES.jsonl";count=short=fallback=0
 with path.open("xb") as f:
  def run(op,reg,base,disp,phase,label):
   nonlocal count,short,fallback
   need(all(type(x) is int and 0<=x<U64 for x in (op,reg,base,disp)),"typed complete input")
   want=base==5 and reg<=7 and op in (137,139) and ((disp&(U32-1))<128 or (disp&(U32-1))>=U32-128)
   oldcode=bytes([72,op&255,(128+reg*8+base)&255])+(disp&(U32-1)).to_bytes(4,"little")
   newcode=bytes([72,op,64+reg*8+base,disp&255]) if want else oldcode
   states=[]
   for fn,code in ((a,oldcode),(b,newcode)):
    w=bytearray([0x5a]*128);w[48]=phase;w[56:60]=(9).to_bytes(4,"little");o=bytearray([0xa5]*64)
    oldw=bytes(w);oldo=bytes(o);result=fn(o,w,op,reg,base,disp)
    need(result==0,"same complete return")
    expected_w=bytearray(oldw);expected_o=bytearray(oldo)
    if phase>0:expected_w[56:60]=(9+len(code)).to_bytes(4,"little")
    if phase==2:expected_o[9:9+len(code)]=code
    need(w==expected_w and o==expected_o,"whole phase0/1/2 buffer and cursor behavior")
    states.append({"output":pin(bytes(o)),"workspace":pin(bytes(w)),"return":result,"emitted_bytes":code.hex() if phase==2 else None,"end_cursor":int.from_bytes(w[56:60],"little")})
   if want:
    short+=1;need(decode(oldcode,0,7)==7 and decode(newcode,0,4)==4,"complete real decoder")
   else:fallback+=1;need(states[0]==states[1],"complete fallback state and bytes")
   f.write((json.dumps({"case":count,"cohort":label,"operands":[op,reg,base,disp],"phase":phase,"short":want,"old":states[0],"new":states[1]},sort_keys=True,separators=(",",":"))+"\n").encode());count+=1
  for op,reg,low,high,phase in itertools.product((137,139),range(8),range(256),(0,1,U32-1),(0,1,2)):
   d=low if low<128 else U32-256+low
   run(op,reg,5,(high<<32)|d,phase,"all4096_short_encoding_classes_three_high32_three_phases")
  for op,reg,base,disp,phase in itertools.product((0,137,139,141,255,U64-1),(0,7,8,U64-1),(0,5,7,U64-1),(0,127,128,0xffffff7f,0xffffff80,0xffffffff,0x80000000,U32+127,U64-1),(0,1,2)):
   run(op,reg,base,disp,phase,"full_fallback_boundary_controls")
 raw=path.read_bytes();compressed=gzip.compress(raw,compresslevel=9,mtime=0)
 (out/"COMPLETE_PHASE_CASES.jsonl.gz").write_bytes(compressed)
 return {"actual_cases":count,"short_cases":short,"fallback_cases":fallback,"complete_records":pin(raw),"complete_records_gzip":pin(compressed),"old_complete_executed_authoring":atext,"new_complete_executed_authoring":btext}
def layout_inventory(fns):
 callers={n:set() for n in fns};calls=[]
 for n,(node,text) in fns.items():
  for c in ast.walk(node):
   if isinstance(c,ast.Call) and isinstance(c.func,ast.Name):
    if c.func.id in callers:callers[c.func.id].add(n)
    if c.func.id=="mem":calls.append({"caller":n,"line":c.lineno,"complete_call":ast.unparse(c)})
 ancestors={"mem"};more=True
 while more:
  before=len(ancestors)
  ancestors|={c for n in tuple(ancestors) for c in callers[n]}
  more=len(ancestors)!=before
 positions=("compile","parse_function","parse_block","function_start","relocation","fix_all","owned_branch","owned_patch","elf_finish","exports_finish","module_relocations","module_symbol","stack_metadata","frame")
 for n in positions:need(n in fns,"complete position helper "+n)
 return {"direct_mem_calls":calls,"all_transitive_mem_callers":sorted(ancestors),
         "complete_position_and_layout_functions":{n:fns[n][1] for n in positions},
         "complete_transitive_mem_caller_functions":{n:fns[n][1] for n in sorted(ancestors)},
         "observed_source_design":"Phase1 and phase2 share mem predicate; output cursor56 supplies function/block/end/export/relocation addresses; variable-length regions use recorded actual cursor differences.",
         "fixed_short_jump_review":"The unchanged operation/checked_integer/signed_integer/bulk snippets contain fixed jumps inside literal instruction runs. No claim of whole machine target equivalence is made before an actual complete object relation.",
         "actual_new_native_or_relocation_proof":False}
def module(raw,path,name):
 m=importlib.util.module_from_spec(importlib.util.spec_from_loader(name,loader=None));m.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True),m.__dict__);return m
def main():
 started=time.monotonic();cpu=time.process_time()
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--parent",type=Path,required=True);p.add_argument("--candidate",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 roots={"parent":a.parent.resolve(strict=True),"candidate":a.candidate.resolve(strict=True)};out=a.output.absolute();need(not out.exists(),"fresh output identity");out.mkdir(parents=True)
 raw={};bound={};paths={}
 for name,(role,rel,n,h) in INPUTS.items():
  paths[name]=roots[role]/rel;raw[name],bound[name]=read(paths[name],(n,h))
 ownraw,own=read(Path(__file__).resolve())
 index=json.loads(raw["upstream"]);need(len(index["files"])==34,"all fixed upstream34")
 for row in index["files"]:
  k="upstream/"+row["path"];p=roots["parent"]/"fixed-upstream"/row["path"];v,q=read(p,(row["bytes"],row["sha256"]));need(q["git_blob_sha"]==row["git_blob_sha"],"complete upstream Git identity");paths[k]=p;bound[k]=q
 before=raw["old_authoring"].decode();after=raw["new_authoring"].decode();old,new=functions(before),functions(after)
 need(list(old)==list(new) and len(old)==128,"all128 ordered functions")
 need([n for n in old if old[n][1]!=new[n][1]]==["mem"],"only complete mem changed")
 need(old["instruction"][1]==new["instruction"][1],"MOV32 instruction emitter retained")
 oldmem,newmem=old["mem"][1],new["mem"][1]
 decode,decoder_bodies=decoder(raw["decoder"])
 theorem=prove(oldmem,newmem,decode)
 mutants=[
 ("shorten_plus128","d <= 127","d <= 128"),
 ("shorten_minus129","d >= 4294967168","d >= 4294967167"),
 ("omit_low32_projection","disp & 4294967295","disp"),
 ("wrong_modrm_register","64 + reg * 8 + base","65 + reg * 8 + base"),
 ("wrong_modrm_mode","64 + reg * 8 + base","0 + reg * 8 + base"),
 ("shift_displacement","d & 255","(d >> 1) & 255"),
 ("admit_register8","reg <= 7","reg <= 8"),
 ("wrong_base_domain","base == 5","base == 7"),
 ("widen_LEA_domain","opcode == 139","opcode == 139 or opcode == 141"),
 ("drop_REX_W","emit(o, w, 72)","emit(o, w, 64)"),
 ("change_fallback_width","emit4(o, w, disp)","emit(o, w, disp)"),
 ("phase_dependent_density","if d <= 127 or d >= 4294967168:","if byte(w, 48) == 2 and (d <= 127 or d >= 4294967168):"),
 ("append_original_fallback","            return 0\n",""),
 ("skip_last_short_positive","d <= 127","d < 127"),
 ]
 controls=[]
 for name,needle,replacement in mutants:
  need(newmem.count(needle)==1,"unique actual mutant "+name);changed=newmem.replace(needle,replacement)
  try:prove(oldmem,changed,decode,collect=False)
  except (ValueError,AssertionError) as e:
   controls.append({"name":name,"updated_complete_mem":changed,"updated_complete_authoring_pin":pin(after.replace(newmem,changed).encode()),"rejected":True,"reason":str(e),"hash_mismatch_was_not_rejection":True})
  else:raise ValueError("accepted real semantic/density mutant "+name)
 positive=newmem.replace("d <= 127","d < 128").replace("d >= 4294967168","d > 4294967167").replace("disp & 4294967295","(disp & 4294967295) | 0")
 positive_proof=prove(oldmem,positive,decode,collect=False)
 phases=phase_runs(old,new,oldmem,newmem,out,decode)
 relation=json.loads(raw["source_relation"])
 need(relation["old_authoring_complete"]==before and relation["new_authoring_complete"]==after,"whole authoring relation")
 need(relation["old_HIA_complete"].encode()==raw["old_HIA"] and relation["new_HIA_complete"].encode()==raw["new_HIA"],"whole HIA relation")
 edit=relation["exact_single_authoring_edit"];need(edit["function"]=="mem" and edit["occurrences"]==1,"exact source edit")
 need(oldmem.count(edit["old"])==1 and oldmem.replace(edit["old"],edit["new"])==newmem,"full forward mem")
 need(newmem.count(edit["new"])==1 and newmem.replace(edit["new"],edit["old"])==oldmem,"full reverse mem")
 need(before.replace(oldmem,newmem)==after and after.replace(newmem,oldmem)==before,"whole reversible single function")
 sys.path.insert(0,str(roots["parent"]/"fixed-upstream"))
 from tools import generate_hia_selfhost as G
 from hepta.hia_agent_assembly import render_assembly,assemble_program
 doc,names=FunctionType(G.document.__code__,dict(G.document.__globals__,source_program=lambda:after))(compact=True)
 hia=render_assembly(doc).encode();need(hia==raw["new_HIA"] and assemble_program(hia).as_dict()==doc,"independent full original HIA lowering and parser")
 need(names==json.loads(raw["names"]),"whole128 original name mapping")
 B=module(raw["builder"],paths["builder"],"fixed_original_module_parser")
 parent=B.parse_source(raw["old_HIA"]);candidate=B.parse_source(hia)
 need(parent["signatures"]==candidate["signatures"],"whole128 ABIs")
 need([n for n in parent["definitions"] if parent["definitions"][n]!=candidate["definitions"][n]]==[names["mem"]],"whole127 other HIA bodies exact")
 joined={};units=[]
 for label in ("frontend","backend"):
  unit=B.parse_source(raw[label],unit=True)
  for n,body in unit["definitions"].items():need(n not in joined and body==candidate["definitions"][n],"complete physical body join");joined[n]=body
  need(all(s==candidate["signatures"][n] for n,s in unit["signatures"].items()),"all local/import ABIs")
  units.append({"name":label,"source":pin(raw[label]),"definitions":len(unit["definitions"]),"externals":len(unit["imports"]),"all_declarations":len(unit["signatures"]),"blocks":unit["blocks"],"instructions":unit["instructions"],"all14limits":B.LIMITS})
 need(joined==candidate["definitions"],"full128 unit union")
 layout=layout_inventory(old)
 proof={"schema":"heptatorch.independent.rbp-mov64-disp8-complete-domain.v1","old_complete_mem":oldmem,"new_complete_mem":newmem,"domain":theorem,
        "all14_negative_controls":controls,"nonpinned_positive_mem":positive,"nonpinned_positive":positive_proof,"phase_tests":phases,"layout_source_inventory":layout,
        "whole_original_decoder_bodies":decoder_bodies,"all127_unchanged_authoring":[{"name":n,**pin(old[n][1].encode())} for n in old if n!="mem"],
        "all127_unchanged_HIA":[{"name":n,**pin(parent["definitions"][n])} for n in parent["definitions"] if n!=names["mem"]],"all128_ABI_signatures":{n:[[x.decode("ascii") for x in part] for part in sig] for n,sig in parent["signatures"].items()},
        "units":units,"native_executed":False,"new_compiler_qualified":False,"full_machine_relocation_equivalence":False,
        "architecture_reference":"https://cdrdv2-public.intel.com/843847/253666-sdm-vol-2a-dec-24.pdf","architecture_sections":["2.1.5 addressing-mode encoding","2.2.1.3 displacements sign-extended to64 bits","MOV r/m64,r64 and MOV r64,r/m64"]}
 pp=write(out/"COMPLETE_PROOF.json",proof)
 compressed=gzip.compress((out/"COMPLETE_PROOF.json").read_bytes(),compresslevel=9,mtime=0);(out/"COMPLETE_PROOF.json.gz").write_bytes(compressed)
 for name,q in bound.items():_,now=read(paths[name]);need(q==now,"complete fixed inputs remain byte-and-entity identical")
 _,now=read(Path(__file__).resolve());need(now==own,"checker complete identity unchanged")
 report={"schema":"heptatorch.independent.rbp-mov64-disp8-complete-result.v1","status":"PASS","checker":own,"inputs_before_after":bound,"proof":pp,"proof_gzip":pin(compressed),
         "domain_population":1<<256,"short_population":1<<44,"negative_controls_rejected":len(controls),"nonpinned_positive_passed":1,"phase_case_count":phases["actual_cases"],"phase_records":phases["complete_records"],"phase_records_gzip":phases["complete_records_gzip"],
         "complete_functions":128,"only_changed_HIA_function":names["mem"],"units":units,"independent_full_HIA_lowering_equal":True,
         "native_executed":False,"new_compiler_qualified":False,"full_machine_relocation_equivalence":False,"full_SOURCE_admission":None,"aggregate_cgroup_qualification":False,"full_pytorch_rewrite_complete":False,
         "CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-started}
 rp=write(out/"REPORT.json",report);print(json.dumps({"status":"PASS","report":rp,"proof":pp,"phase_cases":phases["actual_cases"],"negative_controls":len(controls),"native_executed":False},sort_keys=True))
if __name__=="__main__":main()
