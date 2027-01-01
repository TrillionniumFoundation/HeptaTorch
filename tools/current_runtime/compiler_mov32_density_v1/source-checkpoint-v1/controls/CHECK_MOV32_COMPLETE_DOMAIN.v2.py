#!/usr/bin/env python3
"""Independent complete-domain proof of the bound MOV32 constant-emission source."""
from pathlib import Path
from types import FunctionType
import argparse,ast,copy,hashlib,importlib.util,json,os,re,stat,sys,time
sys.dont_write_bytecode=True
U64=1<<64
PINS={
 "original-abi3-source-v1/compiler/authoring.txt":(100433,"27ca2a8a6da366214cd4d611f0c1aeffff993f325db87b158ca67f2916f96cfa"),
 "original-abi3-source-v1/compiler/source.hepta":(490766,"f76f619d5011f06d2503fff6c6f5433cd60f29931ba3541cc41d8f2a22832e73"),
 "mov32-source-v2/compiler/authoring.txt":(100542,"c390b9fd2d574678e092ad574ca6944e7d46ea99afb76e3792af0b9bcf6ceef3"),
 "mov32-source-v2/compiler/source.hepta":(491392,"74008f4fbdf48128788ce1403c5db5e4210c4dad349fd4cd1594ff655767dce8"),
 "mov32-source-v2/compiler/functions.json":(3225,"f2269c179e48a66d6a030ed305c9872872ad4fa6fd5d09aed1fb5a64143ae1b7"),
 "mov32-source-v2/partition/frontend.hepta":(332180,"cd4201b19d7a75e52797f73d93d1fdaf9bea641bfcb61370caf2a56391a9476c"),
 "mov32-source-v2/partition/backend.hepta":(162712,"3292b252ffa0707f535071255b075e372db5b5800a5dc153503ac50add3f7248"),
 "controls/ORIGINAL_ABI3_MACHINE_DECODER.txt":(10326,"12fbfd3747ddfd62ddec44ed24986e9db85ae8956f4456f4dc8ccbf3918b7492"),
 "fixed-heptatorch/tools/current_runtime/build.py":(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
 "controls/FIXED_UPSTREAM34.json":(8010,"5a91880c43263999099914126195d5d7959bd859a3dd40266741e4310adb1092"),
}
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def read(p,want=None):
 a=p.lstat();need(stat.S_ISREG(a.st_mode),"regular input")
 with p.open("rb") as f:b=f.read();c=os.fstat(f.fileno())
 d=p.lstat();s=lambda x:{k:getattr(x,k) for k in FIELDS}
 need(s(a)==s(c)==s(d),"whole read physical stability")
 if want:need((len(b),pin(b)["sha256"])==want,"fixed whole input "+str(p))
 return b,{"path":str(p),**pin(b),"nine_fields":s(a)}
def write_json(p,o):
 b=(json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
 with p.open("xb") as f:f.write(b)
 return pin(b)
def module(raw,path,name):
 m=importlib.util.module_from_spec(importlib.util.spec_from_loader(name,loader=None));m.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True),m.__dict__);return m
def functions(text):
 nodes=ast.parse(text).body;need(all(isinstance(n,ast.FunctionDef) for n in nodes),"complete authoring")
 return {n.name:(n,ast.get_source_segment(text,n)) for n in nodes}
def dump(node):return ast.dump(node,include_attributes=False)
def const_arm(fn):
 found=[n for n in fn.body if isinstance(n,ast.If) and isinstance(n.test,ast.Compare) and dump(n.test)==dump(ast.parse("op == 336",mode="eval").body)]
 need(len(found)==1,"unique bound constant opcode arm");return found[0]
def isolate(old_text,new_text):
 old=ast.parse(old_text).body[0];new=ast.parse(new_text).body[0]
 a=const_arm(old);b=const_arm(new)
 expected=ast.parse("emit(o, w, 72)\nemit(o, w, 184)\nemit8(o, w, x)").body
 need([dump(n) for n in a.body[-3:]]==[dump(n) for n in expected],"original exact MOV64 lowering")
 prefix=len(a.body)-3
 need([dump(n) for n in a.body[:prefix]]==[dump(n) for n in b.body[:prefix]],"all original literal/typing checks")
 tail=copy.deepcopy(b.body[prefix:]);need(tail,"nonempty emission")
 a.body=a.body[:prefix]+[ast.Pass()];b.body=b.body[:prefix]+[ast.Pass()]
 need(dump(old)==dump(new),"entire instruction function outside emission unchanged")
 return tail
def guard(node,x):
 need(isinstance(node,ast.Compare) and len(node.ops)==len(node.comparators)==1,"simple unsigned guard")
 need(isinstance(node.left,ast.Name) and node.left.id=="x","literal guard subject")
 c=node.comparators[0];need(isinstance(c,ast.Constant) and type(c.value) is int and 0<=c.value<U64,"u64 guard bound")
 k=c.value;op=node.ops[0]
 if isinstance(op,ast.Lt):return x<k
 if isinstance(op,ast.LtE):return x<=k
 if isinstance(op,ast.Gt):return x>k
 if isinstance(op,ast.GtE):return x>=k
 if isinstance(op,ast.Eq):return x==k
 if isinstance(op,ast.NotEq):return x!=k
 raise ValueError("unsupported comparison")
def bits(node):
 if isinstance(node,ast.Name):
  need(node.id=="x","only original literal is variable");return tuple("x"+str(i) for i in range(64))
 if isinstance(node,ast.Constant):
  need(type(node.value) is int and 0<=node.value<U64,"unsigned immediate");return tuple((node.value>>i)&1 for i in range(64))
 if isinstance(node,ast.BinOp) and isinstance(node.op,(ast.RShift,ast.LShift)):
  need(isinstance(node.right,ast.Constant) and type(node.right.value) is int and 0<=node.right.value<64,"bounded shift")
  a=bits(node.left);k=node.right.value
  return (a[k:]+(0,)*k) if isinstance(node.op,ast.RShift) else ((0,)*k+a[:64-k])
 if isinstance(node,ast.BinOp) and isinstance(node.op,ast.BitAnd):
  a=bits(node.left);b=bits(node.right)
  def one(x,y):
   if x==0 or y==0:return 0
   if x==1:return y
   if y==1 or x==y:return x
   return ("and",x,y)
  return tuple(one(x,y) for x,y in zip(a,b))
 raise ValueError("unsupported literal expression")
def bit_value(b,x):
 if type(b) is int:return b
 if type(b) is str:return (x>>int(b[1:]))&1
 need(b[0]=="and","known bit operator");return bit_value(b[1],x)&bit_value(b[2],x)
def simplify(b,lo,hi):
 if type(b) is int:return b
 if type(b) is str:
  i=int(b[1:])
  return (lo>>i)&1 if lo>>i==hi>>i else b
 x,y=(simplify(z,lo,hi) for z in b[1:])
 if x==0 or y==0:return 0
 if x==1:return y
 if y==1 or x==y:return x
 return ("and",x,y)
def emit_statements(nodes,lo,hi):
 emitted=[]
 for node in nodes:
  if isinstance(node,ast.If):
   left,right=guard(node.test,lo),guard(node.test,hi)
   need(left==right,"entire guard interval constant")
   emitted+=emit_statements(node.body if left else node.orelse,lo,hi)
  else:
   need(isinstance(node,ast.Expr) and isinstance(node.value,ast.Call),"only ordered emitter calls")
   call=node.value;need(isinstance(call.func,ast.Name) and call.func.id in ("emit","emit4","emit8"),"only fixed existing emitters")
   need(not call.keywords and len(call.args)==3 and dump(call.args[0])==dump(ast.Name(id="o",ctx=ast.Load())) and dump(call.args[1])==dump(ast.Name(id="w",ctx=ast.Load())),"original output/workspace emitter operands")
   width={"emit":1,"emit4":4,"emit8":8}[call.func.id];v=bits(call.args[2])
   emitted.extend(tuple(v[i*8:(i+1)*8]) for i in range(width))
 return emitted
def concrete(emitted,x):return bytes(sum(bit_value(b,x)<<i for i,b in enumerate(v)) for v in emitted)
def constant_byte(v,lo,hi):
 q=[simplify(x,lo,hi) for x in v];need(all(type(x) is int for x in q),"constant opcode")
 return sum(b<<i for i,b in enumerate(q))
def instruction_state(emitted,lo,hi):
 need(bool(emitted),"nonempty native instruction")
 first=constant_byte(emitted[0],lo,hi);at=0;rex=0
 if 0x40<=first<=0x4f:rex=first;at=1
 need(at<len(emitted),"opcode present");opcode=constant_byte(emitted[at],lo,hi);at+=1
 need(0xb8<=opcode<=0xbf,"only register-immediate MOV; flags and memory unchanged")
 reg=opcode-0xb8+(8 if rex&1 else 0)
 need(reg==0 and (rex==0 or rex==0x48),"destination must be RAX without other prefix changes")
 width=8 if rex&8 else 4
 need(len(emitted)==at+width,"single complete instruction and EOF")
 result=tuple(b for v in emitted[at:] for b in v)+(0,)*(64-8*width)
 return result,{"operation":"mov-register-immediate","destination":"RAX","operand_bits":width*8,"instruction_bytes":len(emitted),
                "flags":"unchanged","memory":"unchanged","other_registers":"unchanged","register_operand_trap":"none"}
def prove(old_text,new_text,decoder):
 tail=isolate(old_text,new_text);cuts={0,U64,1<<32}
 for node in ast.walk(ast.Module(body=tail,type_ignores=[])):
  if isinstance(node,ast.If):
   guard(node.test,0);k=node.test.comparators[0].value
   cuts.update((k,k+1))
 cuts=sorted(x for x in cuts if 0<=x<=U64)
 regions=[];population=0
 for lo,stop in zip(cuts,cuts[1:]):
  if lo==stop:continue
  hi=stop-1;emitted=emit_statements(tail,lo,hi);result,state=instruction_state(emitted,lo,hi)
  target=tuple("x"+str(i) for i in range(64))
  for i,(a,b) in enumerate(zip(result,target)):
   need(simplify(a,lo,hi)==simplify(b,lo,hi),json.dumps({"failure":"RAX bit differs","bit":i,"lo":lo,"hi":hi,"actual":a,"wanted":b}))
  want_len=5 if hi<(1<<32) else 10
  need(len(emitted)==want_len,"exact dense low32 and unchanged high64 lengths")
  examples=[]
  for x in sorted({lo,hi,(lo+hi)//2}):
   code=concrete(emitted,x);decoded=decoder(code,0,len(code))
   need(decoded==len(code),"whole original ABI3 decoder accepts exact one kind-zero MOV")
   expected=b"\xb8"+x.to_bytes(4,"little") if x<(1<<32) else b"\x48\xb8"+x.to_bytes(8,"little")
   need(code==expected,"concrete boundary agrees with symbolic result")
   examples.append({"literal":x,"bytes":code.hex(),"original_decoder_result":decoded})
  regions.append({"lo":lo,"hi":hi,"population":stop-lo,"ordered_symbolic_bytes":emitted,"result_RAX_64_bits":result,"state":state,"original_decoder_examples":examples})
  population+=stop-lo
 need(population==U64 and regions[0]["lo"]==0 and regions[-1]["hi"]==U64-1,"full u64 population")
 need(all(a["hi"]+1==b["lo"] for a,b in zip(regions,regions[1:])),"disjoint exhaustive partition")
 return {"u64_population":population,"regions":regions,"arbitrary_old_RAX_and_all_other_registers":True,"arbitrary_flags_and_memory":True,
         "architectural_basis":"Intel 64 MOV r32,imm32 zero extends to r64; MOV r64,imm64 copies all bits; either register-immediate MOV leaves flags and memory unchanged.",
         "RIP_and_branch_layout_scope":"Different sequential instruction lengths; address/relocation rebuilding and native tool qualification remain separate obligations."}
def main():
 started=time.monotonic();cpu=time.process_time();p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=a.root.resolve(strict=True);out=a.output.absolute();need(not out.exists(),"fresh output identity");out.mkdir(parents=True)
 raw={};bound={}
 for rel,want in PINS.items():raw[rel],bound[rel]=read(root/rel,want)
 own_raw,own=read(Path(__file__).resolve())
 index=json.loads(raw["controls/FIXED_UPSTREAM34.json"]);need(len(index["files"])==34,"complete fixed upstream")
 for row in index["files"]:
  rel="fixed-upstream/"+row["path"];b,q=read(root/rel,(row["bytes"],row["sha256"]));need(q["git_blob_sha"]==row["git_blob_sha"],"Git source identity");bound[rel]=q
 old_author=raw["original-abi3-source-v1/compiler/authoring.txt"].decode()
 new_author=raw["mov32-source-v2/compiler/authoring.txt"].decode()
 old,new=functions(old_author),functions(new_author);need(list(old)==list(new) and len(old)==128,"all128 functions")
 need([n for n in old if old[n][1]!=new[n][1]]==["instruction"],"only one function changed")
 oldfn,newfn=old["instruction"][1],new["instruction"][1]
 decoder_text=raw["controls/ORIGINAL_ABI3_MACHINE_DECODER.txt"].decode()
 ds=ast.parse(decoder_text);selected=[n for n in ds.body if isinstance(n,ast.FunctionDef) and n.name in ("stack_modrm_size","stack_instruction")]
 need(len(selected)==2,"both complete original decoder functions")
 ns={"readbuf":bytes,"u64":int,"byte":lambda b,i:b[i]}
 exec(compile(ast.Module(body=selected,type_ignores=[]),str(root/"controls/ORIGINAL_ABI3_MACHINE_DECODER.txt"),"exec"),ns)
 theorem=prove(oldfn,newfn,ns["stack_instruction"])
 mutants=[
 ("accept_first_high32","x <= 4294967295","x <= 4294967296"),
 ("drop_last_low32_density","x <= 4294967295","x < 4294967295"),
 ("literal_one","emit4(o, w, x)","emit4(o, w, 1)"),
 ("shift_literal","emit4(o, w, x)","emit4(o, w, x >> 1)"),
 ("erase_byte3","emit4(o, w, x)","emit4(o, w, x & 16777215)"),
 ("wrong_destination","            emit(o, w, 184)\n            emit4","            emit(o, w, 185)\n            emit4"),
 ("wrong_opcode_flags","            emit(o, w, 184)\n            emit4","            emit(o, w, 49)\n            emit4"),
 ("wide_payload_after_short_opcode","emit4(o, w, x)","emit8(o, w, x)"),
 ("REX_W_with_short_payload","            emit(o, w, 184)\n            emit4","            emit(o, w, 72)\n            emit(o, w, 184)\n            emit4"),
 ("truncate_fallback","            emit8(o, w, x)","            emit4(o, w, x)"),
 ("erase_fallback_REX","        else:\n            emit(o, w, 72)\n","        else:\n"),
 ("wrong_fallback_register","        else:\n            emit(o, w, 72)\n            emit(o, w, 184)","        else:\n            emit(o, w, 72)\n            emit(o, w, 185)"),
 ("reverse_immediate_endian","            emit4(o, w, x)","            emit(o, w, x >> 24)\n            emit(o, w, x >> 16)\n            emit(o, w, x >> 8)\n            emit(o, w, x)"),
 ("change_existing_typing_check","if n != 0:","if n != 1:"),
 ]
 controls=[]
 for name,needle,replacement in mutants:
  need(newfn.count(needle)==1,"one exact mutant "+name);changed=newfn.replace(needle,replacement)
  mutated_author=new_author.replace(newfn,changed);need(mutated_author!=new_author,"substantive updated source")
  try:prove(oldfn,changed,ns["stack_instruction"])
  except (ValueError,AssertionError) as e:
   controls.append({"name":name,"updated_complete_authoring_pin":pin(mutated_author.encode()),"updated_complete_function":changed,
                    "rejected_by_actual_semantic_checker":True,"reason":str(e),"hash_mismatch_was_not_the_rejection":True})
  else:raise ValueError("live semantic mutant accepted "+name)
 positive=newfn.replace("x <= 4294967295","x < 4294967296").replace("emit4(o, w, x)","emit4(o, w, x & 4294967295)")
 positive_theorem=prove(oldfn,positive,ns["stack_instruction"])
 sys.path.insert(0,str(root/"fixed-upstream"))
 from tools import generate_hia_selfhost as G
 from hepta.hia_agent_assembly import render_assembly,assemble_program
 document,names=FunctionType(G.document.__code__,dict(G.document.__globals__,source_program=lambda:new_author))(compact=True)
 reconstructed=render_assembly(document).encode();need(reconstructed==raw["mov32-source-v2/compiler/source.hepta"],"independent complete authoring-to-HIA reconstruction")
 need(assemble_program(reconstructed).as_dict()==document,"complete original typed HIA parser")
 need(names==json.loads(raw["mov32-source-v2/compiler/functions.json"]),"all128 complete function mappings")
 B=module(raw["fixed-heptatorch/tools/current_runtime/build.py"],root/"fixed-heptatorch/tools/current_runtime/build.py","original_unit_parser")
 parent=B.parse_source(raw["original-abi3-source-v1/compiler/source.hepta"]);candidate=B.parse_source(reconstructed)
 need(list(parent["definitions"])==list(candidate["definitions"]),"all HIA functions")
 need(parent["signatures"]==candidate["signatures"],"whole128 ABIs unchanged")
 need([n for n in parent["definitions"] if parent["definitions"][n]!=candidate["definitions"][n]]==[names["instruction"]],"all127 other HIA bodies unchanged")
 joined={};units=[]
 for label in ["frontend","backend"]:
  rel="mov32-source-v2/partition/"+label+".hepta";u=B.parse_source(raw[rel],unit=True)
  for name,body in u["definitions"].items():
   need(name not in joined and body==candidate["definitions"][name],"whole disjoint definition join");joined[name]=body
  need(all(sig==candidate["signatures"][n] for n,sig in u["signatures"].items()),"every import/local signature")
  units.append({"name":label,"source":pin(raw[rel]),"definitions":len(u["definitions"]),"imports":len(u["imports"]),
                "blocks":u["blocks"],"instructions":u["instructions"],"all_original_limits":B.LIMITS})
 need(joined==candidate["definitions"],"complete128 union")
 proof={"schema":"heptatorch.independent.mov32.u64-domain-proof.v2","old_complete_instruction":oldfn,"new_complete_instruction":newfn,
        "theorem":theorem,"negative_controls":controls,"positive_nonpinned_complete_function":positive,"positive_nonpinned_theorem":positive_theorem,
        "original_decoder_selected_complete_functions":{n.name:ast.get_source_segment(decoder_text,n) for n in selected},
        "whole127_unchanged_authoring_bodies":[{"name":n,**pin(old[n][1].encode())} for n in old if n!="instruction"],
        "whole128_ABIs":{name:[[token.decode("ascii") for token in part] for part in signature] for name,signature in parent["signatures"].items()},"whole127_unchanged_HIA":[{"name":n,**pin(parent["definitions"][n])} for n in parent["definitions"] if n!=names["instruction"]],
        "all_unit_bodies_and_imports_bound":units,"native_executed":False,"compiler_qualified":False,
        "architecture_reference":"https://cdrdv2-public.intel.com/843820/325462-sdm-vol-1-2abcd-3abcd-4-1.pdf"}
 proof_pin=write_json(out/"COMPLETE_PROOF.json",proof)
 for rel,previous in bound.items():_,now=read(root/rel);need(now==previous,"all input nine fields and complete bytes unchanged")
 _,now=read(Path(__file__).resolve());need(now==own,"checker unchanged")
 report={"schema":"heptatorch.independent.mov32.complete-source-result.v2","status":"PASS","checker":own,"inputs_before_after":bound,
         "proof":proof_pin,"u64_population":U64,"negative_controls_rejected":len(controls),"nonpinned_positive_passed":1,
         "complete_HIA_functions":128,"changed_HIA_functions":[names["instruction"]],"units":units,
         "independent_full_authoring_lowering_equal":True,"native_executed":False,"compiler_qualified":False,
         "whole_pytorch_rewrite_complete":False,"aggregate_cgroup_qualification":False,
         "elapsed_seconds":time.monotonic()-started,"process_CPU_seconds":time.process_time()-cpu}
 rp=write_json(out/"REPORT.json",report);print(json.dumps({"status":"PASS","report":rp,"proof":proof_pin,"negative_controls":len(controls)},sort_keys=True))
if __name__=="__main__":main()
