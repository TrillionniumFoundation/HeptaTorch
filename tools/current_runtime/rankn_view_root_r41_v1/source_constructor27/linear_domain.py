"""Whole-body source inverse and actual control path for the frozen MLP linear calls."""
import hashlib
import re

def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError("original35 rank2 linear source domain: "+m)

def prove(a,h,G):
 original=h["linear"];current=a["linear"]
 start=current.index(b"block b0(")
 vector=current.index(b"block b15(",start)
 prior=current.index(b"block linear_original(",vector)
 tail=current.index(b"block b16(",prior)
 old_header=original.split(b"\n",1)[0]+b"\n"
 core=current[start:vector]
 renamed=current[prior:tail]
 pairs=[(b"block linear_original(",b"block b15("),
        (b"lo_s",b"v134"),(b"lo_x",b"v135"),(b"lo_w",b"v136"),(b"lo_b",b"v137")]
 restored_piece=renamed
 for old,new in pairs:
  need(old in restored_piece,"explicit whole SSA/declaration rename")
  restored_piece=restored_piece.replace(old,new)
 restored=old_header+core+restored_piece+current[tail:]
 need(restored==original,"entire canonical800 linear body recovered")
 forward_piece=restored_piece
 for old,new in reversed(pairs):forward_piece=forward_piece.replace(new,old)
 need(forward_piece==renamed,"complete four-SSA inverse")
 need(current[:start]+core+current[vector:prior]+forward_piece+current[tail:]==current,
      "whole forward round trip")
 for name in ("valid_f32","tensor_dtype","vector_shape","dptr","getw"):
  need(a[name]==h[name],"unchanged entire primitive "+name)
 prior_valid=a["rankn_previous_valid"];decl=b"fn rankn_previous_valid("
 need(prior_valid.startswith(decl) and b"fn valid("+prior_valid[len(decl):]==h["valid"],"entire original valid alias")
 rows=[]
 for dimensions in ((6,2,4),(6,4,1)):
  batch,inner,out=dimensions
  state=G.Symbol("complete-original-state")
  x,w,b=[G.Symbol(n,minimum=1,maximum=65535) for n in ("input-node","weight-node","bias-node")]
  nodes=(x,w,b)
  ptrs={n:G.Symbol(n.name+"-complete-descriptor",minimum=1,maximum=G.U64_MAX-672) for n in nodes}
  shapes={x:(batch,inner),w:(out,inner),b:(out,)}
  transposed=G.Symbol("same-old-weight-transpose",minimum=1)
  product=G.Symbol("same-old-matmul-output",minimum=1)
  biased=G.Symbol("same-old-bias-add-output",minimum=1)
  result=G.Symbol("same-old-version-adjusted-output",minimum=1)
  wanted=[("transpose",(state,w,0,1)),("matmul",(state,x,transposed)),
          ("binary",(state,1,product,b)),("linear_bias_output_version",(state,biased,x,b))]
  def execute(bodies):
   work=[];reads=[]
   def dptr(args):
    need(args[0]==state and args[1] in ptrs,"one of the exact three original nodes")
    return ptrs[args[1]]
   def getw(args):
    need(args[0]==state,"same original state")
    at=args[1]
    if type(at)is int:
     need(at in(0,8),"only original error/count header fields")
     value=0 if at==0 else 65536
    else:
     found=[n for n,p in ptrs.items() if at.name==p.name]
     need(len(found)==1,"complete original descriptor address")
     shape=shapes[found[0]]
     fields={0:len(shape),8:__import__("math").prod(shape),304:1,576:0}
     fields.update({96+8*i:v for i,v in enumerate(shape)})
     need(at.offset in fields,"only original live/rank/dtype/shape/numel fields: "+str(at.offset))
     value=fields[at.offset]
    reads.append(dict(address=repr(at),value=value));return value
   def worker(name,value):
    def call(args):
     work.append((name,args));return value
    return call
   vm=G.GuardVM(bodies,readers={"dptr":dptr,"getw":getw},
    inline={"linear","valid_f32","valid","rankn_previous_valid","tensor_dtype",
            "resize_inplace_geometry_admit_v1","vector_shape"} & set(bodies),
    delegates={n:worker(n,v) for n,v in (("transpose",transposed),("matmul",product),
     ("binary",biased),("linear_bias_output_version",result))},max_steps=8192)
   value=vm.run("linear",(state,x,w,b))
   need(value==result and work==wanted,"all original work calls, arguments, order and return retained")
   need(not any(c["function"] in("view","putw","memory_fill","is_contiguous","terror") for c in vm.calls),
        "no added allocation/view/error/state-writing branch reached")
   return dict(result=repr(value),work=[dict(function=n,arguments=list(map(repr,args))) for n,args in work],
               reads=reads,whole_control_path=vm.evidence())
  old=execute(h);new=execute(a)
  need(old["work"]==new["work"] and old["result"]==new["result"],"complete old/current trace equivalence")
  rows.append(dict(source_shapes=dict(input=list(shapes[x]),weight=list(shapes[w]),bias=list(shapes[b])),
                   original=old,current=new,extra_views=0,original_constructor_count=3))
 return dict(schema="heptatorch.original35.rank2-linear-source-domain.v1",
   actual_sha256=sha(current),canonical_sha256=sha(original),
   whole_body_inverse_exact=True,whole_forward_roundtrip_exact=True,
   inverse=dict(current_header_and_f64_prefix=current[:start].decode(),
                removed_rank1_extension=current[vector:prior].decode(),
                renamed_block_before=renamed.decode(),renamed_block_after=restored_piece.decode(),
                canonical_header=old_header.decode(),all_other_bytes_equal=True),
   complete_source_paths=rows,all_original_math_lifetime_and_version_calls_retained=True,
   scope=dict(dtype=0,rank=2,live=True,initial_error=0,public_input_nodes_valid=True),
   original_source_registration_and_geometry_census_still_required=True,
   original_actual35_numeric_owner_and_journal_gate_still_required=True,
   native_execution_performed=False,numerical_qualification_transferred=False)
