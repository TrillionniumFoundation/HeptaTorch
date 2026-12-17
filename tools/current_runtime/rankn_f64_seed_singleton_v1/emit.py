#!/usr/bin/env python3
"""Repair only singleton-axis metadata of an independent private elementary F64 seed."""
import hashlib,importlib.util,re
from pathlib import Path
PREFIX="f64seedstride_"
DSL="tools/current_runtime/f64_unary_autograd_v1/emit.py"
DSL_IDENTITY=dict(bytes=37691,sha256="67ac190c307b1cd251f3739571d533bfbe50aac197fd1066718297449f8e1aa1")
PARENTS={
 "768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b":
 dict(bytes=9219023,functions=2812,target="f64savedfix_backward",name="original_saved105"),
 "c141ca5a04e48b3e8cafdaefbb32b7dca699d319b05fa136c5f4ba4161f53393":
 dict(bytes=10020515,functions=3061,target="f64savedjoin_canonical_backward",name="unified_saved105")}
FUNCTION=re.compile(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def functions(raw):
 rows=list(FUNCTION.finditer(raw));result={m[1].decode():m[0] for m in rows}
 need(len(rows)==len(result)==len(re.findall(rb"^fn ",raw,re.M)),"complete unique function inventory")
 return result
def helper(repository):
 path=Path(repository).resolve(strict=True)/DSL;raw=path.read_bytes()
 need(identity(raw)==DSL_IDENTITY,"entire original native DSL")
 spec=importlib.util.spec_from_file_location("f64seedstride_fixed_native_DSL",path)
 d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);d.PREFIX=PREFIX
 F,A=d.Function,d.args
 def all_of(f,checks):
  value=checks[0]
  for q in checks[1:]:value=f.op("bool.and",value,q)
  return value
 f=F("seed",A("s","target","seed"));s,target,seed=f.start
 result=f.call("f64ad_seed",s,target,seed)
 clean=all_of(f,[f.op("compare.ne",result,f.const(0)),
                 f.op("compare.ne",seed,f.const(0)),
                 f.op("compare.eq",f.call("getw",s,f.const(0)),f.const(0))])
 f.branch(clean,"bounds",[s,target,seed,result],"done",[result])
 s,target,seed,result=f.block("bounds",A("s","target","seed","result"))
 bound=f.call("getw",s,f.const(8))
 checks=[f.op("compare.gt",target,f.const(0)),f.op("compare.lt",target,bound),
  f.op("compare.lt",seed,bound),f.op("compare.lt",result,bound),
  f.op("compare.ne",result,seed),f.op("compare.ne",result,target)]
 f.branch(all_of(f,checks),"fields",[s,target,seed,result],"done",[result])
 s,target,seed,result=f.block("fields",A("s","target","seed","result"))
 tp=f.call("dptr",s,target);sp=f.call("dptr",s,seed);rp=f.call("dptr",s,result)
 op=f.load(s,tp,40);selected=f.op("bool.or",f.op("compare.eq",op,f.const(3)),f.op("compare.eq",op,f.const(6)))
 selected=f.op("bool.or",selected,f.op("compare.eq",op,f.const(51)))
 rank=f.load(s,sp);count=f.load(s,sp,8)
 storage=f.load(s,rp,216);version=f.load(s,rp,224)
 checks=[selected,f.op("compare.eq",f.load(s,tp,576),f.const(4)),
  f.op("compare.eq",f.load(s,tp,32),f.const(1)),
  f.op("compare.eq",f.load(s,sp,576),f.const(4)),f.op("compare.eq",f.load(s,rp,576),f.const(4)),
  f.op("compare.eq",f.load(s,sp,32),f.const(0)),f.op("compare.eq",f.load(s,rp,32),f.const(0)),
  f.op("compare.eq",f.load(s,sp,304),f.const(1)),f.op("compare.eq",f.load(s,rp,304),f.const(1)),
  f.op("compare.eq",f.load(s,rp,240),f.const(1)),
  f.op("compare.le",rank,f.const(4)),f.op("compare.eq",rank,f.load(s,rp)),
  f.op("compare.gt",count,f.const(0)),f.op("compare.le",count,f.const(256)),
  f.op("compare.eq",count,f.load(s,rp,8)),
  f.op("compare.gt",storage,f.const(0)),f.op("compare.gt",version,f.const(0)),
  f.op("compare.ne",storage,f.load(s,sp,216)),f.op("compare.ne",storage,f.load(s,tp,216)),
  f.op("compare.ne",version,f.load(s,sp,224)),f.op("compare.ne",version,f.load(s,tp,224))]
 f.branch(all_of(f,checks),"dense",[s,seed,result,sp,rp,rank],"done",[result])
 s,seed,result,sp,rp,rank=f.block("dense",A("s","seed","result","sp","rp","rank"))
 checks=[f.op("compare.eq",f.call("is_dense",s,seed),f.const(1)),
         f.op("compare.eq",f.call("is_dense",s,result),f.const(1))]
 f.branch(all_of(f,checks),"verify",[s,result,sp,rp,rank,f.const(0)],"done",[result])
 s,result,sp,rp,rank,axis=f.block("verify",A("s","result","sp","rp","rank","axis"))
 f.branch(f.op("compare.lt",axis,rank),"verify_axis",[s,result,sp,rp,rank,axis],
          "write",[s,result,sp,rp,rank,f.const(0)])
 s,result,sp,rp,rank,axis=f.block("verify_axis",A("s","result","sp","rp","rank","axis"))
 off=f.op("int.mul.wrap",axis,f.const(8));sa=f.op("int.add.wrap",sp,off);ra=f.op("int.add.wrap",rp,off)
 size=f.load(s,sa,96);same_shape=f.op("compare.eq",size,f.load(s,ra,96))
 singleton=f.op("compare.eq",size,f.const(1))
 same_stride=f.op("compare.eq",f.load(s,sa,128),f.load(s,ra,128))
 good=f.op("bool.and",same_shape,f.op("bool.or",singleton,same_stride))
 f.branch(good,"verify_next",[s,result,sp,rp,rank,axis],"done",[result])
 s,result,sp,rp,rank,axis=f.block("verify_next",A("s","result","sp","rp","rank","axis"))
 f.jump("verify",[s,result,sp,rp,rank,f.op("int.add.wrap",axis,f.const(1))])
 s,result,sp,rp,rank,axis=f.block("write",A("s","result","sp","rp","rank","axis"))
 f.branch(f.op("compare.lt",axis,rank),"write_axis",[s,result,sp,rp,rank,axis],"done",[result])
 s,result,sp,rp,rank,axis=f.block("write_axis",A("s","result","sp","rp","rank","axis"))
 off=f.op("int.mul.wrap",axis,f.const(8));sa=f.op("int.add.wrap",sp,off);ra=f.op("int.add.wrap",rp,off)
 f.branch(f.op("compare.eq",f.load(s,sa,96),f.const(1)),
          "copy",[s,result,sp,rp,rank,axis,sa,ra],"write_next",[s,result,sp,rp,rank,axis])
 s,result,sp,rp,rank,axis,sa,ra=f.block("copy",A("s","result","sp","rp","rank","axis","sa","ra"))
 f.put(s,ra,128,f.load(s,sa,128))
 f.jump("write_next",[s,result,sp,rp,rank,axis])
 s,result,sp,rp,rank,axis=f.block("write_next",A("s","result","sp","rp","rank","axis"))
 f.jump("write",[s,result,sp,rp,rank,f.op("int.add.wrap",axis,f.const(1))])
 result,=f.block("done",A("result"));f.ret(result)
 raw_helper=f.done().encode()
 need(raw_helper.count(b'{"function":"putw"}')==1,"one direct metadata write only")
 need(path.read_bytes()==raw,"complete original DSL unchanged")
 return raw_helper
def generate(parent,repository):
 pin=identity(parent);need(pin["sha256"] in PARENTS,"one entire fixed allowed parent")
 profile=PARENTS[pin["sha256"]];need(pin["bytes"]==profile["bytes"],"complete parent size")
 old=functions(parent);need(len(old)==profile["functions"] and PREFIX.encode() not in parent,"whole parent census and fresh private namespace")
 target=profile["target"];body=old[target]
 before=b'{"function":"f64ad_seed"}';after=b'{"function":"f64seedstride_seed"}'
 need(body.count(before)==1 and after not in body,"only one complete original seed call")
 replacement=body.replace(before,after,1)
 need(replacement.replace(after,before,1)==body,"whole private loop inverse")
 alias=PREFIX+"previous_backward"
 alias_body=body.replace(("fn "+target+"(").encode(),("fn "+alias+"(").encode(),1)
 need(alias_body.replace(("fn "+alias+"(").encode(),("fn "+target+"(").encode(),1)==body,"whole declaration-only old loop alias")
 additions={alias:alias_body,PREFIX+"seed":helper(repository)}
 suffix=b"".join(additions[name] for name in sorted(additions))
 need(parent.count(body)==1,"unique whole selected private loop")
 source=parent.replace(body,replacement,1)+suffix
 inverse=source[:-len(suffix)].replace(replacement,body,1)
 need(inverse==parent,"every original parent byte restored")
 current=functions(source)
 need(set(current)==set(old)|set(additions) and all(current[n]==v for n,v in old.items() if n!=target),"all other complete old functions unchanged")
 kernels=replacement+suffix
 return source,kernels,dict(schema="heptatorch.f64-seed-singleton.emission.v1",parent=pin,profile=profile,source=identity(source),kernels=identity(kernels),functions=len(current),
  changed_functions=[target],added_functions=sorted(additions),original_body=identity(body),replacement_body=identity(replacement),
  original_public_seed=identity(old["f64ad_seed"]),complete_parent_inverse=True,complete_loop_inverse=True,complete_declaration_only_alias=True,
  all_other_original_functions_unchanged=True,entire_original_DSL=DSL_IDENTITY,
  scope=dict(dtype="F64",root_operations=[3,6,51],rank_min=0,rank_max=4,max_elements=256,
   old_seed_is_called_first=True,implicit_and_empty_return_complete_old_result=True,
   explicit_seed_requires_independent_Tensor_Storage_Version=True,selected_seed_and_result_dense=True,
   all_shapes_and_non_singleton_strides_checked_before_writes=True,only_size_one_axis_strides_written=True,
   public_seed_matmul_owner_and_other_root_bodies_unchanged=True,no_data_or_Version_or_refcount_writes_added=True),
  native_executed=False,numerical_qualification_transferred=False)
