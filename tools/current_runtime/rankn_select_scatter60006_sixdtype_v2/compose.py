#!/usr/bin/env python3
"""Emit the six-dtype canonical-base select_scatter60006 successor of frozen2387.
Only base_admit and tensor change. No compiler, runtime, native, or Torch runs here.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

PARENT = {"bytes":7420722,"sha256":"741f0cba373884735f6324eac63e0288c57783d8df207b858312662baf735d5b","git_blob_sha1":"17a1ae4f7099c4878c27105e604e8715aa3c6bff"}
WIRE = 60006
P = "rankn_select_scatter60006_"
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

def make_lookup():
    f=Fn("lookup",state("s","handle"))
    n=f.call("rankn_previous_public_node","s","handle")
    f.branch(f.cmp("ne",n,f.c(0)),"valid",("s","handle",n),"failed",())
    s,h,n=f.block("valid",state("va_s","va_handle","va_node"))
    good=f.call("u1542_rankn_adview_or_original_descriptor_valid",s,n)
    f.branch(f.cmp("eq",good,f.c(1)),"admit",(s,h,n),"original",(s,h))
    s,h,n=f.block("admit",state("ad_s","ad_handle","ad_node"))
    good=f.call("rankn_views_admit",s,n)
    f.branch(f.cmp("eq",good,f.c(1)),"original",(s,h),"failed",())
    s,h=f.block("original",state("or_s","or_handle"))
    f.ret(f.call("rankn_lookup",s,h)); f.failed()
    return f.text()

def make_base_admit():
    f=Fn("base_admit",state("s","base"))
    p=f.call("dptr","s","base"); rank=f.get("s",p,0); count=f.get("s",p,8)
    offset=f.get("s",p,232); dtype=f.call("tensor_dtype","s","base")
    legal=f.both(f.cmp("le",dtype,f.c(6)),f.cmp("ne",dtype,f.c(3)))
    okay=f.both(legal,f.cmp("eq",offset,f.c(0)))
    okay=f.both(okay,f.cmp("gt",rank,f.c(0)))
    okay=f.both(okay,f.cmp("le",rank,f.c(64)))
    okay=f.both(okay,f.cmp("le",count,f.c(262144)))
    f.branch(okay,"storage",("s","base",p,rank,count),"unsupported",("s",))
    s,n,p,rank,count=f.block("storage",state("st_s","st_base","st_p","st_rank","st_count"))
    storage=f.get(s,p,216); row=f.call("so_storage_live",s,storage)
    f.branch(f.cmp("ne",row,f.c(0)),"capacity",(s,n,rank,count,row),"corrupt",(s,))
    s,n,rank,count,row=f.block("capacity",state("ca_s","ca_base","ca_rank","ca_count","ca_row"))
    length=f.call("so_uget",s,f.calc("int.add.wrap",row,f.c(24)))
    width=f.call("dtype_width",f.call("tensor_dtype",s,n))
    expected=f.calc("int.mul.wrap",count,width)
    f.branch(f.cmp("eq",length,expected),"geometry",(s,n,rank),"unsupported",(s,))
    s,n,rank=f.block("geometry",state("ge_s","ge_base","ge_rank"))
    shape=f.call("rankn_shape_base",s,n); strides=f.call("rankn_stride_base",s,n)
    f.jump("loop",s,shape,strides,rank,f.c(1))
    s,shape,strides,left,step=f.block("loop",state("lo_s","lo_shape","lo_strides","lo_left","lo_step"))
    f.branch(f.cmp("gt",left,f.c(0)),"axis",(s,shape,strides,left,step),"done",())
    s,shape,strides,left,step=f.block("axis",state("ax_s","ax_shape","ax_strides","ax_left","ax_step"))
    i=f.calc("int.sub.wrap",left,f.c(1)); delta=f.calc("int.mul.wrap",i,f.c(8))
    stride=f.call("getw",s,f.calc("int.add.wrap",strides,delta))
    size=f.call("getw",s,f.calc("int.add.wrap",shape,delta))
    f.branch(f.cmp("eq",stride,step),"next",(s,shape,strides,i,step,size),"unsupported",(s,))
    s,shape,strides,i,step,size=f.block("next",state("ne_s","ne_shape","ne_strides","ne_i","ne_step","ne_size"))
    f.branch(f.cmp("eq",i,f.c(0)),"done",(),"advance",(s,shape,strides,i,step,size))
    s,shape,strides,i,step,size=f.block("advance",state("av_s","av_shape","av_strides","av_i","av_step","av_size"))
    factor=f.select(f.cmp("eq",size,f.c(0)),f.c(1),size)
    limit=f.calc("int.div.checked",f.c(9223372036854775807),factor)
    f.branch(f.cmp("le",step,limit),"multiply",(s,shape,strides,i,step,factor),"unsupported",(s,))
    s,shape,strides,i,step,factor=f.block("multiply",state("mu_s","mu_shape","mu_strides","mu_i","mu_step","mu_factor"))
    f.jump("loop",s,shape,strides,i,f.calc("int.mul.wrap",step,factor))
    f.block("done",[]);f.ret(f.c(1));f.error("unsupported",7);f.error("corrupt",9)
    return f.text()

def make_shape_match():
    f=Fn("shape_match",state("s","base","src","axis"))
    bp=f.call("dptr","s","base");sp=f.call("dptr","s","src")
    br=f.get("s",bp,0);sr=f.get("s",sp,0)
    bs=f.call("rankn_shape_base","s","base");ss=f.call("rankn_shape_base","s","src")
    f.branch(f.cmp("eq",br,f.calc("int.add.wrap",sr,f.c(1))),"loop",("s",bs,ss,br,"axis",f.c(0),f.c(0)),"shape_error",("s",))
    s,bs,ss,rank,axis,i,j=f.block("loop",state("lo_s","lo_bs","lo_ss","lo_rank","lo_axis","lo_i","lo_j"))
    f.branch(f.cmp("lt",i,rank),"axis",(s,bs,ss,rank,axis,i,j),"done",())
    s,bs,ss,rank,axis,i,j=f.block("axis",state("ax_s","ax_bs","ax_ss","ax_rank","ax_axis","ax_i","ax_j"))
    ni=f.calc("int.add.wrap",i,f.c(1))
    f.branch(f.cmp("eq",i,axis),"loop",(s,bs,ss,rank,axis,ni,j),"compare",(s,bs,ss,rank,axis,i,j))
    s,bs,ss,rank,axis,i,j=f.block("compare",state("co_s","co_bs","co_ss","co_rank","co_axis","co_i","co_j"))
    bv=f.call("getw",s,f.calc("int.add.wrap",bs,f.calc("int.mul.wrap",i,f.c(8))))
    sv=f.call("getw",s,f.calc("int.add.wrap",ss,f.calc("int.mul.wrap",j,f.c(8))))
    ni=f.calc("int.add.wrap",i,f.c(1));nj=f.calc("int.add.wrap",j,f.c(1))
    f.branch(f.cmp("eq",bv,sv),"loop",(s,bs,ss,rank,axis,ni,nj),"shape_error",(s,))
    f.block("done",[]);f.ret(f.c(1));f.error("shape_error",2)
    return f.text()

def make_fill():
    f=Fn("fill",state("s","src","out","axis","selected"))
    p=f.call("dptr","s","out");count=f.get("s",p,8)
    f.branch(f.cmp("eq",count,f.c(0)),"done",(),"prepare",("s","src","out","axis","selected",count))
    s,src,out,axis,index,count=f.block("prepare",state("pr_s","pr_src","pr_out","pr_axis","pr_index","pr_count"))
    shape=f.call("rankn_shape_base",s,out)
    size=f.call("getw",s,f.calc("int.add.wrap",shape,f.calc("int.mul.wrap",axis,f.c(8))))
    f.branch(f.cmp("gt",size,f.c(0)),"available",(s,src,out,axis,index,count,size),"corrupt",(s,))
    s,src,out,axis,index,count,size=f.block("available",state("av_s","av_src","av_out","av_axis","av_index","av_count","av_size"))
    iterations=f.calc("int.div.checked",count,size);available=f.call("rankn_clone_common_available",s,src)
    f.branch(f.cmp("ne",available,f.c(0)),"loop",(s,src,out,axis,index,iterations,available,f.c(0)),"failed",())
    s,src,out,axis,index,total,available,i=f.block("loop",state("lo_s","lo_src","lo_out","lo_axis","lo_index","lo_total","lo_available","lo_i"))
    f.branch(f.cmp("lt",i,total),"copy",(s,src,out,axis,index,total,available,i),"done",())
    s,src,out,axis,index,total,available,i=f.block("copy",state("cp_s","cp_src","cp_out","cp_axis","cp_index","cp_total","cp_available","cp_i"))
    copied=f.call("rankn_select_backward60003_scatter_element",s,src,out,axis,index,i,available)
    ni=f.calc("int.add.wrap",i,f.c(1))
    f.branch(f.cmp("eq",copied,f.c(1)),"loop",(s,src,out,axis,index,total,available,ni),"failed",())
    f.block("done",[]);f.ret(f.c(1));f.error("corrupt",9);f.failed()
    return f.text()

def make_tensor():
    f=Fn("tensor",state("s","base","src","dim","index"))
    bp=f.call("dptr","s","base");rank=f.get("s",bp,0)
    f.branch(f.cmp("gt",rank,f.c(0)),"dtype",("s","base","src","dim","index",rank),"shape_error",("s",))
    s,base,src,dim,index,rank=f.block("dtype",state("dt_s","dt_base","dt_src","dt_dim","dt_index","dt_rank"))
    bd=f.call("tensor_dtype",s,base);sd=f.call("tensor_dtype",s,src)
    legal=f.both(f.cmp("le",bd,f.c(6)),f.cmp("ne",bd,f.c(3)))
    same=f.both(f.cmp("eq",bd,sd),legal)
    f.branch(same,"base_domain",(s,base,src,dim,index,rank),"unsupported",(s,))
    s,base,src,dim,index,rank=f.block("base_domain",state("ba_s","ba_base","ba_src","ba_dim","ba_index","ba_rank"))
    okay=f.call(P+"base_admit",s,base)
    f.branch(f.cmp("eq",okay,f.c(1)),"dimension",(s,base,src,dim,index,rank),"failed",())
    s,base,src,dim,index,rank=f.block("dimension",state("di_s","di_base","di_src","di_dim","di_index","di_rank"))
    axis1=f.call("rankn_i64_dim_normalize",s,rank,dim)
    f.branch(f.cmp("ne",axis1,f.c(0)),"index",(s,base,src,index,axis1),"failed",())
    s,base,src,index,axis1=f.block("index",state("in_s","in_base","in_src","in_index","in_axis1"))
    axis=f.calc("int.sub.wrap",axis1,f.c(1));shape=f.call("rankn_shape_base",s,base)
    size=f.call("getw",s,f.calc("int.add.wrap",shape,f.calc("int.mul.wrap",axis,f.c(8))))
    negative=f.cmp("ge",index,f.c(9223372036854775808))
    chosen=f.select(negative,f.calc("int.add.wrap",index,size),index)
    f.branch(f.cmp("lt",chosen,size),"shape",(s,base,src,axis,chosen),"shape_error",(s,))
    s,base,src,axis,index=f.block("shape",state("sh_s","sh_base","sh_src","sh_axis","sh_index"))
    matched=f.call(P+"shape_match",s,base,src,axis)
    f.branch(f.cmp("eq",matched,f.c(1)),"clone",(s,base,src,axis,index),"failed",())
    s,base,src,axis,index=f.block("clone",state("cl_s","cl_base","cl_src","cl_axis","cl_index"))
    out=f.call("rankn_copy_contiguous",s,base)
    f.branch(f.cmp("ne",out,f.c(0)),"fill",(s,src,out,axis,index),"failed",())
    s,src,out,axis,index=f.block("fill",state("fi_s","fi_src","fi_out","fi_axis","fi_index"))
    copied=f.call(P+"fill",s,src,out,axis,index)
    f.branch(f.cmp("eq",copied,f.c(1)),"validate",(s,out),"failed",())
    s,out=f.block("validate",state("va_s","va_out"))
    okay=f.call("rankn_descriptor_valid",s,out)
    f.branch(f.cmp("eq",okay,f.c(1)),"done",(out,),"corrupt",(s,))
    out,=f.block("done",u("do_out"));f.ret(out)
    f.error("shape_error",2);f.error("unsupported",7);f.error("corrupt",9);f.failed()
    return f.text()

def make_command():
    f=Fn("command",[("r","readbuf"),("o","mutbuf"),("s","mutbuf")]+u("rec","at","floor"))
    fields=[]
    for off in range(8,64,8): fields.append(f.call("getr","r",f.calc("int.add.wrap","rec",f.c(off))))
    schema,action,bh,sh,dim,index,reserved=fields
    valid=f.both(f.cmp("eq",schema,f.c(1)),f.cmp("eq",action,f.c(1)))
    valid=f.both(valid,f.cmp("eq",reserved,f.c(0)))
    f.branch(valid,"base",("o","s","at",bh,sh,dim,index),"format",("o","s","at"))
    o,s,at,bh,sh,dim,index=f.block("base",[("ba_o","mutbuf"),("ba_s","mutbuf")]+u("ba_at","ba_bh","ba_sh","ba_dim","ba_index"))
    first=f.call("getw",s,f.c(8));base=f.call(P+"lookup",s,bh)
    f.branch(f.cmp("ne",base,f.c(0)),"source",(o,s,at,base,sh,dim,index,first),"failed",(o,s,at))
    o,s,at,base,sh,dim,index,first=f.block("source",[("sr_o","mutbuf"),("sr_s","mutbuf")]+u("sr_at","sr_base","sr_sh","sr_dim","sr_index","sr_first"))
    src=f.call(P+"lookup",s,sh)
    f.branch(f.cmp("ne",src,f.c(0)),"tensor",(o,s,at,base,src,dim,index,first),"failed",(o,s,at))
    o,s,at,base,src,dim,index,first=f.block("tensor",[("te_o","mutbuf"),("te_s","mutbuf")]+u("te_at","te_base","te_src","te_dim","te_index","te_first"))
    node=f.call(P+"tensor",s,base,src,dim,index);handle=f.call("rankn_created_result",s,node,first)
    f.ret(f.call(P+"emit_response",s,o,at,handle,f.c(0)))
    o,s,at=f.block("format",[("fo_o","mutbuf"),("fo_s","mutbuf")]+u("fo_at"))
    f.call("terror",s,f.c(7));f.jump("failed",o,s,at)
    o,s,at=f.block("failed",[("fa_o","mutbuf"),("fa_s","mutbuf")]+u("fa_at"))
    zero=f.c(0);f.ret(f.call(P+"emit_response",s,o,at,zero,zero))
    return f.text()

def compose(parent):
    need(pin(parent)==PARENT,"whole frozen F32 parent identity")
    text=parent.decode();header,old,order=functions(text)
    need(len(old)==2387 and P+"previous_command" in old,"complete frozen2387 domain")
    affected={P+"base_admit":make_base_admit(),P+"tensor":make_tensor()}
    need(set(affected)<=set(old),"only two existing bodies replaced")
    for name,body in affected.items():
        need(body.splitlines()[0]==old[name].splitlines()[0],"exact declaration "+name)
        blocks=re.findall(r"^block \w+\(([^\n]*)\)$",body,re.M)
        need(blocks and all(not p or len(p.split(","))<=16 for p in blocks),"16-parameter bound "+name)
        need('{"function":"bump_version"}' not in body,"no new output Version bump")
    candidate=header+"".join(affected.get(n,old[n]) for n in order)
    new_header,allfn,allorder=functions(candidate)
    need(len(allfn)==2387 and allorder==order and new_header==header,"complete function order retained")
    unchanged={n:body for n,body in old.items() if n not in affected}
    need(len(unchanged)==2385 and all(allfn[n]==body for n,body in unchanged.items()),"all2385 other bodies unchanged")
    restored=header+"".join(old[n] if n in affected else allfn[n] for n in order)
    need(restored.encode()==parent,"entire frozen F32 source restored")
    need(allfn["command"]==old["command"] and allfn[P+"previous_command"]==old[P+"previous_command"],"complete route unchanged")
    def calls(b):return set(re.findall(r'"function":"([A-Za-z_][A-Za-z0-9_]*)"',b))
    need(calls(candidate)-set(allfn)==calls(text)-set(old),"no new external calls")
    proof={"schema":"heptatorch.select-scatter60006.sixdtype-whole-inverse.v2",
           "parent":PARENT,"candidate":pin(candidate),"parent_header":header,"parent_order":order,
           "replacements":[{"name":n,"before":old[n],"after":affected[n]} for n in affected],
           "unchanged_full_body_pins":{n:pin(b) for n,b in unchanged.items()},
           "whole_parent_inverse":True,"whole_dispatch_unchanged":True,"added_functions":[]}
    report={"schema":"heptatorch.select-scatter60006.sixdtype-composition.v2","status":"COMPOSED_NOT_EXECUTED",
            "parent":PARENT,"candidate":pin(candidate),"functions":2387,"parent_functions":2387,
            "unchanged_full_bodies":2385,"added_functions":[],"changed_functions":list(affected),
            "wire":60006,"public_schema":"select_scatter(Tensor self, Tensor src, int dim, SymInt index) -> Tensor",
            "domain":{"device":"CPU","dtypes":{"0":"Float32","1":"Bool","2":"Int64","4":"Float64","5":"Float16","6":"BFloat16"},
                      "same_dtype":True,"base_rank":[1,64],"base":"exact canonical strides, storage_offset0, full storage exactly numel*dtype_width, numel<=262144",
                      "src":"exact selected shape; legal nonnegative strides and offset; scalar, zero strides, holes, and shared input Storage allowed",
                      "autograd":"both inputs pass unchanged rankn_views_admit; no AD",
                      "not_implemented":["noncanonical base","dtype conversion","AD","out overload","other devices"]},
            "copy_semantics":{"base":"unchanged rankn_copy_contiguous copies all logical base bytes",
                              "selected":"unchanged rankn_select_backward60003_scatter_element overwrites selected output elements",
                              "bool":"selected Bool values use the parent's 0/1 normalization; nonselected base bytes are copied unchanged",
                              "inputs":"neither input is written; the returned descriptor owns independent Storage and Version"},
            "version_source_inference":{"initial":0,"basis":"locked functional non-view wrapper; no new official observation"},
            "unobserved_official_boundaries":["output Version","output _is_view","Bool noncanonical raw-byte copy semantics"],
            "qualification":{"source_parse":None,"cold":None,"native":None,"pure":None,"official":None}}
    return candidate,affected,proof,report

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--parent",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args();parent=a.parent.read_bytes();candidate,bodies,proof,report=compose(parent)
    need(not a.output.exists(),"new independent output");a.output.mkdir(parents=False);(a.output/"authored").mkdir()
    out={"aggregate.hepta":candidate,"whole-inverse.json":json.dumps(proof,sort_keys=True,indent=2)+"\n",
         "source-report.json":json.dumps(report,sort_keys=True,indent=2)+"\n"}
    for name,body in bodies.items():out["authored/"+name+".hepta"]=body
    for name,body in out.items():
        raw=body.encode();p=a.output/name
        with p.open("xb") as f:f.write(raw)
        need(p.read_bytes()==raw,"complete generated readback")
    print(json.dumps({"status":report["status"],"candidate":report["candidate"],"functions":report["functions"],
                      "outputs":{n:pin(v) for n,v in out.items()}},sort_keys=True))
if __name__=="__main__":main()
