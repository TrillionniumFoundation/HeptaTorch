#!/usr/bin/env python3
"""Compose the bounded public CPU Float32 slice_scatter60007 successor.
Only HIA source is generated; no compiler, native product, or Torch is run.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

PARENT={"bytes":7420722,"sha256":"741f0cba373884735f6324eac63e0288c57783d8df207b858312662baf735d5b","git_blob_sha1":"17a1ae4f7099c4878c27105e604e8715aa3c6bff"}
WIRE=60007
P="rankn_slice_scatter60007_"
I64_MAX=9223372036854775807
UPSTREAM_COMMIT="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
FUN = re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n", re.M)

def pin(raw):
    if isinstance(raw,str): raw=raw.encode()
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
            "git_blob_sha1":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}

def need(ok,message):
    if not ok: raise ValueError(message)

def functions(text):
    ms=list(FUN.finditer(text)); d={m[1]:m[0] for m in ms}
    need(len(ms)==len(d)==len(re.findall(r"^fn ",text,re.M)),"complete unique function census")
    header=text[:ms[0].start()]
    need(header+"".join(m[0] for m in ms)==text,"whole source function segmentation")
    return header,d,list(d)

class Fn:
    def __init__(self,name,params):
        self.name=P+name; self.lines=[]; self.counter=0
        self.params=params; args=",".join(n+":"+t for n,t in params)
        self.lines.append(f"fn {self.name}({args}) -> (u64) effects(read,write,trap) entry(start)")
        self.block("start",params)
    def block(self,name,params):
        need(len(params)<=16,"block parameter bound")
        self.lines.append("block "+name+"("+",".join(n+":"+t for n,t in params)+")")
        return tuple(n for n,t in params)
    def v(self,op,args=(),attrs=None,typ="u64"):
        self.counter+=1; v="v"+str(self.counter)
        tail="" if attrs is None else " "+json.dumps(attrs,separators=(",",":"))
        self.lines.append("  "+v+":"+typ+" = "+op+"("+",".join(args)+")"+tail)
        return v
    def c(self,n): return self.v("const",attrs={"value":n})
    def call(self,name,*args): return self.v("call",args,{"function":name})
    def calc(self,op,a,b): return self.v(op,(a,b))
    def cmp(self,op,a,b): return self.v("compare."+op,(a,b),typ="bool")
    def both(self,a,b): return self.v("bool.and",(a,b),typ="bool")
    def select(self,c,a,b): return self.v("select",(c,a,b))
    def get(self,s,p,off):
        return self.call("getw",s,p) if off==0 else self.call("getw",s,self.calc("int.add.wrap",p,self.c(off)))
    def jump(self,label,*args): self.lines.append("  jump "+label+"("+",".join(args)+")")
    def branch(self,c,yes,ya,no,na):
        self.lines.append("  branch "+c+" "+yes+"("+",".join(ya)+") "+no+"("+",".join(na)+")")
    def ret(self,v): self.lines.append("  ret("+v+")")
    def error(self,label,code):
        s=label+"_s"; self.block(label,[(s,"mutbuf")]); self.ret(self.call("terror",s,self.c(code)))
    def failed(self):
        self.block("failed",[]); self.ret(self.c(0))
    def text(self): return "\n".join(self.lines)+"\nend\n"

def u(*names): return [(n,"u64") for n in names]
def state(s,*names): return [(s,"mutbuf")]+u(*names)


def make_shape_match():
    f=Fn("shape_match",state("s","base","src","axis","length"))
    bp=f.call("dptr","s","base");sp=f.call("dptr","s","src")
    br=f.get("s",bp,0);sr=f.get("s",sp,0)
    bs=f.call("rankn_shape_base","s","base");ss=f.call("rankn_shape_base","s","src")
    f.branch(f.cmp("eq",br,sr),"loop",("s",bs,ss,br,"axis","length",f.c(0)),"shape_error",("s",))
    s,bs,ss,rank,axis,length,i=f.block("loop",state("lo_s","lo_bs","lo_ss","lo_rank","lo_axis","lo_length","lo_i"))
    f.branch(f.cmp("lt",i,rank),"axis",(s,bs,ss,rank,axis,length,i),"done",())
    s,bs,ss,rank,axis,length,i=f.block("axis",state("ax_s","ax_bs","ax_ss","ax_rank","ax_axis","ax_length","ax_i"))
    delta=f.calc("int.mul.wrap",i,f.c(8))
    bv=f.call("getw",s,f.calc("int.add.wrap",bs,delta))
    sv=f.call("getw",s,f.calc("int.add.wrap",ss,delta))
    expected=f.select(f.cmp("eq",i,axis),length,bv)
    ni=f.calc("int.add.wrap",i,f.c(1))
    f.branch(f.cmp("eq",expected,sv),"loop",(s,bs,ss,rank,axis,length,ni),"shape_error",(s,))
    f.block("done",[]);f.ret(f.c(1));f.error("shape_error",2)
    return f.text()

def make_fill():
    """Overwrite only selected elements; never clear the copied base."""
    f=Fn("fill",state("s","src","out","axis","start","step","length"))
    p=f.call("dptr","s","out");count=f.get("s",p,8)
    empty=f.v("bool.or",(f.cmp("eq",count,f.c(0)),f.cmp("eq","length",f.c(0))),typ="bool")
    f.branch(empty,"done",(),"prepare",("s","src","out","axis","start","step","length",count))
    s,src,out,axis,start,step,length,count=f.block("prepare",state("pr_s","pr_src","pr_out","pr_axis","pr_start","pr_step","pr_length","pr_count"))
    shape=f.call("rankn_shape_base",s,out)
    size=f.call("getw",s,f.calc("int.add.wrap",shape,f.calc("int.mul.wrap",axis,f.c(8))))
    f.branch(f.cmp("gt",size,f.c(0)),"available",(s,src,out,axis,start,step,length,count,size),"corrupt",(s,))
    s,src,out,axis,start,step,length,count,size=f.block("available",state("av_s","av_src","av_out","av_axis","av_start","av_step","av_length","av_count","av_size"))
    iterations=f.calc("int.mul.wrap",f.calc("int.div.checked",count,size),length)
    available=f.call("rankn_clone_common_available",s,src)
    f.branch(f.cmp("ne",available,f.c(0)),"loop",(s,src,out,axis,start,step,length,iterations,available,f.c(0)),"failed",())
    s,src,out,axis,start,step,length,total,available,i=f.block("loop",state("lo_s","lo_src","lo_out","lo_axis","lo_start","lo_step","lo_length","lo_total","lo_available","lo_i"))
    f.branch(f.cmp("lt",i,total),"copy",(s,src,out,axis,start,step,length,total,available,i),"done",())
    s,src,out,axis,start,step,length,total,available,i=f.block("copy",state("cp_s","cp_src","cp_out","cp_axis","cp_start","cp_step","cp_length","cp_total","cp_available","cp_i"))
    copied=f.call("rankn_slice_backward60004_scatter_element",s,src,out,axis,start,step,length,i,available)
    ni=f.calc("int.add.wrap",i,f.c(1))
    f.branch(f.cmp("eq",copied,f.c(1)),"loop",(s,src,out,axis,start,step,length,total,available,ni),"failed",())
    f.block("done",[]);f.ret(f.c(1));f.error("corrupt",9);f.failed()
    return f.text()

def make_tensor():
    f=Fn("tensor",state("s","base","src","dim","start","end","step"))
    bp=f.call("dptr","s","base");rank=f.get("s",bp,0)
    f.branch(f.cmp("gt",rank,f.c(0)),"dtype",("s","base","src","dim","start","end","step",rank),"shape_error",("s",))
    s,base,src,dim,start,end,step,rank=f.block("dtype",state("dt_s","dt_base","dt_src","dt_dim","dt_start","dt_end","dt_step","dt_rank"))
    bd=f.call("tensor_dtype",s,base);sd=f.call("tensor_dtype",s,src)
    supported=f.both(f.cmp("eq",bd,f.c(0)),f.cmp("eq",sd,f.c(0)))
    f.branch(supported,"base_domain",(s,base,src,dim,start,end,step,rank),"unsupported",(s,))
    s,base,src,dim,start,end,step,rank=f.block("base_domain",state("ba_s","ba_base","ba_src","ba_dim","ba_start","ba_end","ba_step","ba_rank"))
    okay=f.call("rankn_select_scatter60006_base_admit",s,base)
    f.branch(f.cmp("eq",okay,f.c(1)),"dimension",(s,base,src,dim,start,end,step,rank),"failed",())
    s,base,src,dim,start,end,step,rank=f.block("dimension",state("di_s","di_base","di_src","di_dim","di_start","di_end","di_step","di_rank"))
    axis1=f.call("rankn_i64_dim_normalize",s,rank,dim)
    f.branch(f.cmp("ne",axis1,f.c(0)),"step",(s,base,src,start,end,step,axis1),"failed",())
    s,base,src,start,end,step,axis1=f.block("step",state("st_s","st_base","st_src","st_start","st_end","st_step","st_axis1"))
    positive=f.both(f.cmp("gt",step,f.c(0)),f.cmp("le",step,f.c(I64_MAX)))
    f.branch(positive,"geometry",(s,base,src,start,end,step,axis1),"shape_error",(s,))
    s,base,src,start,end,step,axis1=f.block("geometry",state("ge_s","ge_base","ge_src","ge_start","ge_end","ge_step","ge_axis1"))
    axis=f.calc("int.sub.wrap",axis1,f.c(1));delta=f.calc("int.mul.wrap",axis,f.c(8))
    shape=f.call("rankn_shape_base",s,base);strides=f.call("rankn_stride_base",s,base)
    size=f.call("getw",s,f.calc("int.add.wrap",shape,delta))
    stride=f.call("getw",s,f.calc("int.add.wrap",strides,delta))
    begin=f.call("rankn_slice_backward60004_clip",start,size)
    stop=f.call("rankn_slice_backward60004_clip",end,size)
    stop=f.select(f.cmp("lt",stop,begin),begin,stop)
    span=f.calc("int.sub.wrap",stop,begin)
    f.branch(f.cmp("gt",stride,f.c(0)),"finite",(s,base,src,axis,begin,step,span,stride),"corrupt",(s,))
    s,base,src,axis,start,step,span,stride=f.block("finite",state("fi_s","fi_base","fi_src","fi_axis","fi_start","fi_step","fi_span","fi_stride"))
    limit=f.calc("int.div.checked",f.c(I64_MAX),stride)
    remainder=f.calc("int.sub.wrap",step,f.c(1))
    round_limit=f.calc("int.sub.wrap",f.c(I64_MAX),remainder)
    bounded=f.both(f.cmp("le",step,limit),f.cmp("le",start,limit))
    bounded=f.both(bounded,f.cmp("le",span,round_limit))
    f.branch(bounded,"length",(s,base,src,axis,start,step,span,remainder),"unsupported",(s,))
    s,base,src,axis,start,step,span,remainder=f.block("length",state("le_s","le_base","le_src","le_axis","le_start","le_step","le_span","le_remainder"))
    length=f.calc("int.div.checked",f.calc("int.add.wrap",span,remainder),step)
    matched=f.call(P+"shape_match",s,base,src,axis,length)
    f.branch(f.cmp("eq",matched,f.c(1)),"clone",(s,base,src,axis,start,step,length),"failed",())
    s,base,src,axis,start,step,length=f.block("clone",state("cl_s","cl_base","cl_src","cl_axis","cl_start","cl_step","cl_length"))
    out=f.call("rankn_copy_contiguous",s,base)
    f.branch(f.cmp("ne",out,f.c(0)),"fill",(s,src,out,axis,start,step,length),"failed",())
    s,src,out,axis,start,step,length=f.block("fill",state("fl_s","fl_src","fl_out","fl_axis","fl_start","fl_step","fl_length"))
    copied=f.call(P+"fill",s,src,out,axis,start,step,length)
    f.branch(f.cmp("eq",copied,f.c(1)),"validate",(s,out),"failed",())
    s,out=f.block("validate",state("va_s","va_out"))
    okay=f.call("rankn_descriptor_valid",s,out)
    f.branch(f.cmp("eq",okay,f.c(1)),"done",(out,),"corrupt",(s,))
    out,=f.block("done",u("do_out"));f.ret(out)
    f.error("shape_error",2);f.error("unsupported",7);f.error("corrupt",9);f.failed()
    return f.text()


def make_command():
    """Wire8 record plus four-word optional-bound payload."""
    f=Fn("command",[("r","readbuf"),("o","mutbuf"),("s","mutbuf")]+u("rec","at","floor"))
    fields=[]
    for off in range(8,64,8):
        fields.append(f.call("getr","r",f.calc("int.add.wrap","rec",f.c(off))))
    schema,action,bh,sh,dim,position,payload_bytes=fields
    valid=f.both(f.cmp("eq",schema,f.c(1)),f.cmp("eq",action,f.c(1)))
    valid=f.both(valid,f.cmp("eq",payload_bytes,f.c(32)))
    f.branch(valid,"extent",("r","o","s","at",bh,sh,dim,position,"floor"),"format",("o","s","at"))
    r,o,s,at,bh,sh,dim,pos,floor=f.block("extent",[("ex_r","readbuf"),("ex_o","mutbuf"),("ex_s","mutbuf")]+u("ex_at","ex_bh","ex_sh","ex_dim","ex_pos","ex_floor"))
    n=f.v("buffer.len",(r,),typ="usize");length=f.v("int.cast",(n,),{"mode":"wrap"})
    bounded=f.both(f.cmp("ge",pos,floor),f.cmp("le",pos,length))
    bounded=f.both(bounded,f.cmp("ge",f.calc("int.sub.wrap",length,pos),f.c(32)))
    f.branch(bounded,"payload",(r,o,s,at,bh,sh,dim,pos),"format",(o,s,at))
    r,o,s,at,bh,sh,dim,pos=f.block("payload",[("pa_r","readbuf"),("pa_o","mutbuf"),("pa_s","mutbuf")]+u("pa_at","pa_bh","pa_sh","pa_dim","pa_pos"))
    flags=f.call("getr",r,pos)
    start=f.call("getr",r,f.calc("int.add.wrap",pos,f.c(8)))
    end=f.call("getr",r,f.calc("int.add.wrap",pos,f.c(16)))
    step=f.call("getr",r,f.calc("int.add.wrap",pos,f.c(24)))
    start_present=f.cmp("ne",f.calc("bit.and",flags,f.c(1)),f.c(0))
    end_present=f.cmp("ne",f.calc("bit.and",flags,f.c(2)),f.c(0))
    start=f.select(start_present,start,f.c(0));end=f.select(end_present,end,f.c(I64_MAX))
    f.branch(f.cmp("le",flags,f.c(3)),"base",(o,s,at,bh,sh,dim,start,end,step),"format",(o,s,at))
    o,s,at,bh,sh,dim,start,end,step=f.block("base",[("ba_o","mutbuf"),("ba_s","mutbuf")]+u("ba_at","ba_bh","ba_sh","ba_dim","ba_start","ba_end","ba_step"))
    first=f.call("getw",s,f.c(8));base=f.call("rankn_select_scatter60006_lookup",s,bh)
    f.branch(f.cmp("ne",base,f.c(0)),"source",(o,s,at,base,sh,dim,start,end,step,first),"failed",(o,s,at))
    o,s,at,base,sh,dim,start,end,step,first=f.block("source",[("sr_o","mutbuf"),("sr_s","mutbuf")]+u("sr_at","sr_base","sr_sh","sr_dim","sr_start","sr_end","sr_step","sr_first"))
    src=f.call("rankn_select_scatter60006_lookup",s,sh)
    f.branch(f.cmp("ne",src,f.c(0)),"tensor",(o,s,at,base,src,dim,start,end,step,first),"failed",(o,s,at))
    o,s,at,base,src,dim,start,end,step,first=f.block("tensor",[("te_o","mutbuf"),("te_s","mutbuf")]+u("te_at","te_base","te_src","te_dim","te_start","te_end","te_step","te_first"))
    node=f.call(P+"tensor",s,base,src,dim,start,end,step)
    handle=f.call("rankn_created_result",s,node,first)
    f.ret(f.call(P+"emit_response",s,o,at,handle,f.c(0)))
    o,s,at=f.block("format",[("fo_o","mutbuf"),("fo_s","mutbuf")]+u("fo_at"))
    f.call("terror",s,f.c(7));f.jump("failed",o,s,at)
    o,s,at=f.block("failed",[("fa_o","mutbuf"),("fa_s","mutbuf")]+u("fa_at"))
    zero=f.c(0);f.ret(f.call(P+"emit_response",s,o,at,zero,zero))
    return f.text()


def replace_once(text,before,after):
    need(text.count(before)==1,"exact one source anchor: "+before)
    return text.replace(before,after,1)

def compose(parent):
    need(pin(parent)==PARENT,"whole fixed2387 parent identity")
    text=parent.decode();header,old,order=functions(text)
    need(len(old)==2387 and "60007" not in text and "slice_scatter" not in text,"fresh opcode, namespace, and public operation in fixed2387")
    new={}
    for maker in (make_shape_match,make_fill,make_tensor,make_command):
        body=maker();matches=list(FUN.finditer(body))
        need(len(matches)==1,"one authored function")
        new[matches[0][1]]=body
    emit=replace_once(old["rankn_select_scatter60006_emit_response"],"fn rankn_select_scatter60006_emit_response(","fn "+P+"emit_response(")
    emit=replace_once(emit,'{"value":60006}','{"value":60007}')
    new[P+"emit_response"]=emit
    previous=replace_once(old["command"],"fn command(","fn "+P+"previous_command(")
    new[P+"previous_command"]=previous
    current=replace_once(old["command"],'{"value":60006}','{"value":60007}')
    current=replace_once(current,'"function":"rankn_select_scatter60006_command"','"function":"'+P+'command"')
    current=replace_once(current,'"function":"rankn_select_scatter60006_previous_command"','"function":"'+P+'previous_command"')
    candidate=header+"".join(current if n=="command" else old[n] for n in order)+"".join(new.values())
    _,allfn,allorder=functions(candidate)
    need(len(allfn)==2393 and len(new)==6,"own2393 complete function count")
    need(all(allfn[n]==v for n,v in old.items() if n!="command"),"all2386 old noncommand bodies unchanged")
    restored=header+"".join(old["command"] if n=="command" else allfn[n] for n in order)
    need(restored.encode()==parent and pin(restored)==PARENT,"entire fixed parent restored")
    need(replace_once(previous,"fn "+P+"previous_command(","fn command(")==old["command"],"full old dispatch retained")
    need(all(allfn[n]==v for n,v in old.items() if n.startswith("rankn_select_scatter60006_")),"all60006 bodies unchanged")
    affected={"command":current,**new}
    for name,body in affected.items():
        blocks=re.findall(r"^block \w+\(([^\n]*)\)$",body,re.M)
        need(blocks and all(not p or len(p.split(","))<=16 for p in blocks),"16-parameter bound: "+name)
        need('{"function":"bump_version"}' not in body,"no added internal Version update")
        need('{"function":"memory_fill"}' not in body,"no clearing of copied base")
    shared=[
        "rankn_select_scatter60006_lookup","rankn_select_scatter60006_base_admit",
        "rankn_copy_contiguous","rankn_make_descriptor","rankn_created_result",
        "rankn_slice_backward60004_clip","rankn_slice_backward60004_grad_offset",
        "rankn_slice_backward60004_scatter_element","rankn_clone_common_available",
        "rankn_i64_dim_normalize","rankn_descriptor_valid"
    ]
    proof={"schema":"heptatorch.slice-scatter60007.complete-parent-inverse.v1",
           "parent":PARENT,"candidate":pin(candidate),"parent_order":order,"parent_header":header,
           "removed_full_bodies":new,"replacement":{"name":"command","before":old["command"],"after":current},
           "unchanged_full_body_pins":{n:pin(v) for n,v in old.items() if n!="command"},
           "whole_parent_inverse":True,"old_dispatch_preserved_as":P+"previous_command",
           "all60006_bodies_unchanged":True,"shared_helper_pins":{n:pin(old[n]) for n in shared}}
    report={"schema":"heptatorch.slice-scatter60007.composition.v1","status":"COMPOSED_NOT_EXECUTED",
            "parent":PARENT,"candidate":pin(candidate),"functions":2393,"parent_functions":2387,
            "unchanged_noncommand_bodies":2386,"added_functions":list(new),"changed_functions":["command"],
            "wire":60007,"whole_parent_inverse":True,"all60006_bodies_unchanged":True,
            "upstream":{"repository":"pytorch/pytorch","commit":UPSTREAM_COMMIT,
                        "native_schema":"slice_scatter(Tensor self, Tensor src, int dim=0, SymInt? start=None, SymInt? end=None, SymInt step=1) -> Tensor",
                        "schema_path":"aten/src/ATen/native/native_functions.yaml",
                        "implementation_path":"aten/src/ATen/native/TensorShape.cpp",
                        "dispatch":"CompositeExplicitAutogradNonFunctional",
                        "implementation_order":["clone_preserve_strides(self)","output.slice(dim,start,end,step)","exact slice/src sizes check","slice.copy_(src)"]},
            "domain":{"device":"CPU","dtype":"Float32 (wire0)","base_rank":[1,64],
                      "base":"exact canonical strides, storage_offset0, full storage exactly numel*4, numel<=262144",
                      "src":"Float32, identical rank and exact slice shape; ordinary nonnegative-stride public views, zero stride, and shared input Storage allowed by unchanged lookup",
                      "autograd":"both inputs pass unchanged rankn_select_scatter60006_lookup/rankn_views_admit; no AD",
                      "dimension":"negative dimensions normalized by unchanged rankn_i64_dim_normalize",
                      "bounds":"signed int64 optional start/end; defaults 0/INT64_MAX; negative relative to axis size; clamp to [0,size]; end below start gives empty",
                      "step":"signed positive int64",
                      "arithmetic_domain":["step*canonical_stride<=INT64_MAX","clamped_start*canonical_stride<=INT64_MAX","clamped_span+step-1<=INT64_MAX"],
                      "not_implemented":["noncanonical or partial-storage base","other dtypes or dtype conversion","src broadcasting","AD","out overload","other devices","signed arithmetic outside the stated domain"]},
            "wire_layout":{"record":["60007","schema=1","action=1","base_handle","src_handle","signed_dim","payload_offset","payload_bytes=32"],
                           "payload_u64":["presence_flags (bit0=start, bit1=end)","signed_start","signed_end","positive_step"],
                           "unknown_presence_bits":"refused","absent_start":0,"absent_end":9223372036854775807,
                           "default_step":"caller serializes 1","signed_encoding":"two's-complement int64 in u64 words"},
            "implementation":{"base_copy":"unchanged rankn_copy_contiguous after full canonical-storage admission",
                              "slice_write":"new overwrite-only fill loop calls unchanged rankn_slice_backward60004_scatter_element",
                              "broadcast_prevented":"new exact-rank/every-axis shape match before clone",
                              "inputs_not_written":"only the newly allocated output is passed to typed_store",
                              "empty_slice":"clone remains unchanged; overwrite loop exits without reading src values",
                              "version_and_view_metadata":"inherited from unchanged rankn_copy_contiguous/rankn_make_descriptor; no new Version or view claim"},
            "source_errors":{"2":"rank0, invalid dimension via existing helper, nonpositive signed step, or src shape mismatch",
                             "7":"unsupported finite domain or wire format","9":"inherited internal consistency failure"},
            "shared_helper_pins":{n:pin(old[n]) for n in shared},
            "qualification":{"typed_source":None,"source_parse":None,"cold":None,"native":None,"pure":None,"official":None},
            "official_output_version":None,"official_output_is_view":None}
    return candidate,affected,proof,report

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--parent",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args();parent=a.parent.read_bytes();candidate,bodies,proof,report=compose(parent)
    need(not a.output.exists(),"new independent output");a.output.mkdir(parents=False);(a.output/"authored").mkdir()
    out={"aggregate.hepta":candidate,"whole-inverse.json":json.dumps(proof,sort_keys=True,indent=2)+"\n",
         "source-report.json":json.dumps(report,sort_keys=True,indent=2)+"\n"}
    for name,body in bodies.items():out["authored/"+name+".hepta"]=body
    for name,body in out.items():
        raw=body.encode();p=a.output/name
        with p.open("xb") as f:f.write(raw)
        need(p.read_bytes()==raw,"complete generated readback")
    print(json.dumps({"status":report["status"],"candidate":report["candidate"],
                      "functions":report["functions"],"whole_parent_inverse":True,"new_functions":6},sort_keys=True))
if __name__=="__main__":main()
