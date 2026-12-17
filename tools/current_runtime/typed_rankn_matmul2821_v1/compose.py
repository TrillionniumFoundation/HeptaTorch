#!/usr/bin/env python3
"""Native rank-N Half/BFloat16 forward matmul, preserving every F32/F64 and AD path."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT="5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e"
PARENT_BYTES=9324076
PREFIX="typedmm_rankn2821_"
DSL="22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary complete source")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable complete source");return b
def functions(s):
 m=list(re.finditer(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",s,re.M));d={x[1]:x[0] for x in m}
 need(len(d)==len(m),"unique complete functions");return d
def generate(parent_raw):
 need(pin(parent_raw)==dict(bytes=PARENT_BYTES,sha256=PARENT),"exact entire combined2806 parent")
 parent=parent_raw.decode();old=functions(parent);need(len(old)==2806 and PREFIX not in parent,"whole2806 census and new namespace")
 basis=json.loads(read(HERE/"original-functions.json"))
 for name,body in basis.items():need(old[name]==body,"entire original function "+name)
 need(pin(read(HERE/"basis-hia-dsl.py"))["sha256"]==DSL,"fixed complete original HIA DSL")
 spec=importlib.util.spec_from_file_location("typed_rankn_fixed_hia_authoring",HERE/"basis-hia-dsl.py")
 M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M);M.PREFIX=PREFIX;F,A=M.Function,M.args
 emitted=[];inverse=[]
 def add(f):emitted.append(f.done())
 def clone(name,suffix,changes=(),rewrite_rankn_calls=False):
  before=old[name];body=before;edits=[]
  def replace(a,b,count=1):
   nonlocal body
   need(a!=b and body.count(a)==count,"counted complete specialization "+name+" "+a)
   at=body.index(a) if count==1 else None
   body=body.replace(a,b);edits.append(dict(before=a,after=b,count=count,at=at))
  replace("fn "+name+"(","fn "+PREFIX+suffix+"(")
  if rewrite_rankn_calls:
   for helper in ("available","store","admit","offset_add","value","point","fill","tensor"):
    a='"function":"matmulrankn2791_'+helper+'"';b='"function":"'+PREFIX+helper+'"'
    if a in body:replace(a,b,body.count(a))
  for a,b in changes:replace(a,b)
  back=body
  for e in reversed(edits):
   need(back.count(e["after"])==e["count"],"complete counted specialization inverse")
   back=back.replace(e["after"],e["before"])
  need(back==before,"whole original function reconstructed "+name)
  emitted.append(body);inverse.append(dict(original_name=name,new_name=PREFIX+suffix,before=pin(before),after=pin(body),edits=edits,whole_original_inverse=True))
  return body
 clone("matmul","previous")
 clone("matmulrankn2791_publish","previous_publish")
 clone("rankn_f32_binary_available","capacity",(
  ('width:u64 = const() {"value":4}','width:u64 = const() {"value":2}'),))
 clone("rankn_f32_binary_store","store_word",(
  ('"function":"rankn_f32_binary_available"','"function":"'+PREFIX+'capacity"'),
  ('width:u64 = const() {"value":4}','width:u64 = const() {"value":2}')))
 for label,dtype in (("half",5),("bf16",6)):
  clone("rankn_f32_binary_admit",label+"_admit",(
   ('f32_dtype:u64 = const() {"value":0}','f32_dtype:u64 = const() {"value":'+str(dtype)+'}'),))
 # Physical capacity is measured in two-byte elements; original checked bounds remain.
 f=F("available",A("s","node","dtype"));s,node,dtype=f.start;f.ret(f.own("capacity",s,node));add(f)
 # The only narrowing happens after the complete F32 contraction.
 f=F("store",A("s","node","index","word","dtype"));s,node,index,word,dtype=f.start
 encoded=f.call("half_mul_cast",word,f.const(0),dtype,f.const(32704))
 f.ret(f.own("store_word",s,node,index,encoded));add(f)
 clone("matmulrankn2791_admit","admit",(
  ('v4:u64 = const() {"value":4}','v4:u64 = const() {"value":5}'),
  ('"function":"rankn_f64_binary_admit"','"function":"'+PREFIX+'half_admit"'),
  ('"function":"rankn_f32_binary_admit"','"function":"'+PREFIX+'bf16_admit"')))
 clone("matmulrankn2791_offset_add","offset_add",rewrite_rankn_calls=True)
 clone("matmulrankn2791_value","value",(
  ('  ret(v49)','  typed_float_word:u64 = call(v49,read_dtype) {"function":"half_mul_to_f32"}\n  ret(typed_float_word)'),),rewrite_rankn_calls=True)
 # The preserved dtype==4 branch is unreachable after the explicit dtype5/6 admission.
 # Actual values use the unchanged native mulf/addf branch, never intermediate F16/BF16 rounding.
 clone("matmulrankn2791_point","point",rewrite_rankn_calls=True)
 clone("matmulrankn2791_fill","fill",rewrite_rankn_calls=True)
 clone("matmulrankn2791_tensor","tensor",(
  ('v10:u64 = const() {"value":0}','v10:u64 = const() {"value":5}'),
  ('v12:u64 = const() {"value":4}','v12:u64 = const() {"value":6}')),rewrite_rankn_calls=True)
 clone("matmulrankn2791_publish","publish_typed",(
  ('v20:u64 = const() {"value":0}','v20:u64 = const() {"value":5}'),
  ('v22:u64 = const() {"value":4}','v22:u64 = const() {"value":6}')))
 # Dispatch only typed high ranks to new code. All F32/F64 and low-rank typed routes
 # call the whole retained parent function. In particular, either operand may carry rank>4.
 f=F("dispatch",A("s","a","b"));s,a,b=f.start
 valid=f.call("rankn_previous_valid",s,a)
 f.branch(f.op("compare.eq",valid,f.const(1)),"dtype",[s,a,b],"zero",[])
 s,a,b=f.block("dtype",A("s","a","b"));dtype=f.call("tensor_dtype",s,a)
 typed=f.op("bool.or",f.op("compare.eq",dtype,f.const(5)),f.op("compare.eq",dtype,f.const(6)))
 f.branch(typed,"right",[s,a,b],"previous",[s,a,b])
 s,a,b=f.block("right",A("s","a","b"));valid=f.call("rankn_previous_valid",s,b)
 f.branch(f.op("compare.eq",valid,f.const(1)),"rank",[s,a,b],"zero",[])
 s,a,b=f.block("rank",A("s","a","b"));ra=f.load(s,f.call("dptr",s,a));rb=f.load(s,f.call("dptr",s,b))
 high=f.op("bool.or",f.op("compare.gt",ra,f.const(4)),f.op("compare.gt",rb,f.const(4)))
 f.branch(high,"typed",[s,a,b],"previous",[s,a,b])
 s,a,b=f.block("typed",A("s","a","b"));f.ret(f.own("tensor",s,a,b))
 s,a,b=f.block("previous",A("s","a","b"));f.ret(f.own("previous",s,a,b));M.result(f,"zero",0)
 wrapper=f.done().replace("fn "+PREFIX+"dispatch(","fn matmul(",1)
 # Preserve the exact opcode32/fresh Tensor publication proof, selecting the typed
 # specialization only for a live dtype5/6 result with rank>4.
 f=F("publish",A("s","node","opcode"));s,node,opcode=f.start
 f.branch(f.op("compare.eq",opcode,f.const(32)),"inspect",[s,node,opcode],"previous",[s,node,opcode])
 s,node,opcode=f.block("inspect",A("s","node","opcode"));valid=f.call("rankn_previous_valid",s,node)
 f.branch(f.op("compare.eq",valid,f.const(1)),"rank",[s,node,opcode],"zero",[])
 s,node,opcode=f.block("rank",A("s","node","opcode"));p=f.call("dptr",s,node);rank=f.load(s,p);dtype=f.load(s,p,576)
 typed=f.op("bool.or",f.op("compare.eq",dtype,f.const(5)),f.op("compare.eq",dtype,f.const(6)))
 choose=f.op("bool.and",f.op("compare.gt",rank,f.const(4)),typed)
 f.branch(choose,"typed",[s,node,opcode],"previous",[s,node,opcode])
 s,node,opcode=f.block("typed",A("s","node","opcode"));f.ret(f.own("publish_typed",s,node,opcode))
 s,node,opcode=f.block("previous",A("s","node","opcode"));f.ret(f.own("previous_publish",s,node,opcode));M.result(f,"zero",0)
 publisher=f.done().replace("fn "+PREFIX+"publish(","fn matmulrankn2791_publish(",1)
 need(len(emitted)==15,"fifteen explicitly added complete functions")
 suffix="".join(emitted);complete=parent.replace(old["matmul"],wrapper,1).replace(old["matmulrankn2791_publish"],publisher,1)+suffix
 recovered=complete[:-len(suffix)].replace(wrapper,old["matmul"],1).replace(publisher,old["matmulrankn2791_publish"],1)
 need(recovered.encode()==parent_raw,"whole exact2806 parent inverse")
 current=functions(complete);need(len(current)==2821 and len(set(current)-set(old))==15,"all2821 unique functions")
 need(all(current[k]==v for k,v in old.items() if k not in ("matmul","matmulrankn2791_publish")),"all2804 other original functions unchanged")
 need(all(current[k]==v for k,v in old.items() if k.startswith("f64matmul2781_")),"all seven F64 helpers unchanged")
 need(current["command_argument"]==old["command_argument"],"entire public argument admission unchanged")
 need(all(current[k]==v for k,v in old.items() if k.startswith("matmulrankn2791_") and k!="matmulrankn2791_publish"),"all original F32/F64 rankN kernels unchanged")
 need(all(current[k]==v for k,v in old.items() if k.startswith("typedmm_lowrank_")),"all low-rank typed kernels unchanged")
 old_calls=set(re.findall(r'"function":"([^"]+)"',parent));new_calls=set(re.findall(r'"function":"([^"]+)"',complete))
 need(new_calls-old_calls<=set(current)-set(old),"no new undeclared HIA callee")
 report=dict(schema="heptatorch.typed-rankn-matmul2821.source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",parent=dict(**pin(parent_raw),functions=2806),source=pin(complete),functions=2821,added_functions=15,
  complete_parent_inverse=True,original_functions_unchanged=2804,whole_function_specializations=inverse,
  all_seven_F64_helpers_unchanged=True,all_original_F32_F64_rankN_kernels_unchanged=True,all_low_rank_typed_kernels_unchanged=True,whole_argument_admission_unchanged=True,
  dtype_codes=[5,6],maximum_rank=64,high_rank_requires_grad_supported=False,forward_work_limit=16777216,
  original_broadcast_geometry_and_offsets_preserved=True,all_original_fresh_Tensor_publication_predicates_preserved=True,
  native_F32_each_product_and_each_sum=True,one_final_dtype_cast=True,universal_BLAS_rounding_equivalence_claimed=False,
  new_descriptor_fields=False,new_opcode=False,complete_native_build=False,numeric_or_Torch_qualification=False,full_pytorch_rewrite_complete=False)
 return complete,wrapper+publisher+suffix,report
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"true -I -S -B")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 raw=read(a.parent);complete,kernels,report=generate(raw);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 (out/"aggregate.hepta").write_text(complete);(out/"kernels.hepta").write_text(kernels);report["parent"]["path"]=str(a.parent)
 report["source_inputs"]={str(x):pin(read(x)) for x in sorted(HERE.iterdir()) if x.is_file()}
 (out/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","source","functions","complete_parent_inverse","complete_native_build","numeric_or_Torch_qualification")}),flush=True)
if __name__=="__main__":main()
