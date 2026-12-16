#!/usr/bin/env python3
"""Shared native tanh: complete public glibc/SVML table and compensated Horner.
LGPL-2.1-or-later coefficient provenance and full upstream source are retained.
No test inputs or expected outputs are consulted; every runtime operation is HIA.
"""
from pathlib import Path
import hashlib,json,re
HERE=Path(__file__).resolve().parent
PARENT_SHA256="ca7535e6fd73852217afca625a49c5dba183f2ddee771592d436b41eccb2f33f"
PARENT_BYTES=7866878
PARENT_FUNCTIONS=2475
NAME="f64ad_precise_tanh_word"
ORIGINAL_SHA256="1de52ec18005027a6da71d8363701e983bcbaf5351277a9d3897a36e07d285c2"
PUBLIC_FILE="glibc-2.41-svml_d_tanh4_core_avx2.S"
PUBLIC_SHA256="3f8c441da5cc86a18e3ea530ff72e03ba001ce862f1fa8eb1fa3b9b6787523ab"
PUBLIC_GIT_BLOB="989a5e018e423d7a846047c6d6c7a8e2576fd650"
PATTERN=rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n"
def need(value,message):
    if not value:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def functions(raw):
    matches=list(re.finditer(PATTERN,raw,re.M));result={m[1].decode():m[0] for m in matches}
    need(len(matches)==len(result)==len(re.findall(rb"^fn ",raw,re.M)),"all complete unique functions")
    return result
class Function:
    def __init__(self):self.lines=[];self.labels={};self.edges=[];self.counter=0
    def block(self,label,names):
        need(label not in self.labels,"unique block");self.labels[label]=len(names)
        args=[label+"_"+name for name in names]
        self.lines.append("block "+label+"("+",".join(x+":u64" for x in args)+")");return args
    def emit(self,operation,values=(),attrs=None,kind="u64"):
        self.counter+=1;name="vp"+str(self.counter)
        text="  "+name+":"+kind+" = "+operation+"("+",".join(values)+")"
        if attrs is not None:text+=" "+json.dumps(attrs,separators=(",",":"))
        self.lines.append(text);return name
    def const(self,value):return self.emit("const",attrs={"value":value})
    def call(self,name,*args):return self.emit("call",args,{"function":name})
    def op(self,name,*args):return self.emit(name,args,kind="bool" if name.startswith("compare.") else "u64")
    def branch(self,condition,left,lv,right,rv):
        self.edges.extend([(left,len(lv)),(right,len(rv))])
        self.lines.append("  branch "+condition+" "+left+"("+",".join(lv)+") "+right+"("+",".join(rv)+")")
    def jump(self,label,values):
        self.edges.append((label,len(values)));self.lines.append("  jump "+label+"("+",".join(values)+")")
    def ret(self,value):self.lines.append("  ret("+value+")")
    def done(self):
        need(all(self.labels.get(name)==count for name,count in self.edges),"all block arities")
        return ("fn "+NAME+"(start_x:u64) -> (u64) effects(read,write,trap) entry(start)\n"+"\n".join(self.lines)+"\nend\n").encode()
def coefficients():
    raw=(HERE/PUBLIC_FILE).read_bytes()
    need(identity(raw)["sha256"]==PUBLIC_SHA256,"entire fixed public source")
    need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==PUBLIC_GIT_BLOB,"upstream Git object")
    marker="__svml_dtanh_data_internal:";need(raw.count(marker.encode())==1,"one public table")
    table=[int(x,16) for x in re.findall(r"^\s*\.quad\s+0x([0-9A-Fa-f]+)",raw.decode().split(marker,1)[1],re.M)][:960]
    need(len(table)==60*16,"complete sixty public intervals")
    need(all(table[i*16+14:i*16+16]==[0,0] for i in range(60)),"public padding")
    return table,identity(raw)
def kernel(table):
    f=Function();x,=f.block("start",["x"])
    a=f.op("bit.and",x,f.const(0x7fffffffffffffff))
    f.branch(f.op("compare.gt",a,f.const(0x7ff0000000000000)),"nan",[x],"infinity_test",[x,a])
    x,=f.block("nan",["x"]);f.ret(f.call("add64",x,x))
    x,a=f.block("infinity_test",["x","magnitude"])
    f.branch(f.op("compare.eq",a,f.const(0x7ff0000000000000)),"infinity",[x],"interval",[x,a])
    x,=f.block("infinity",["x"])
    f.ret(f.op("bit.or",f.op("bit.and",x,f.const(1<<63)),f.const(0x3ff0000000000000)))
    x,a=f.block("interval",["x","magnitude"])
    high=f.op("bit.and",f.op("int.shr.checked",a,f.const(32)),f.const(0x7ffe0000))
    minimum,maximum=f.const(0x3fbe0000),f.const(0x760000)
    below=f.op("compare.lt",high,minimum);delta=f.op("int.sub.wrap",high,minimum)
    delta=f.emit("select",(below,f.const(0),delta))
    delta=f.emit("select",(f.op("compare.gt",delta,maximum),maximum,delta))
    index=f.op("int.shr.checked",delta,f.const(17));f.jump("range_0_59",[x,a,index])
    def selection(low,high):
        label="range_"+str(low)+"_"+str(high);x,a,i=f.block(label,["x","magnitude","index"])
        if low==high:
            f.jump("evaluate",[x,a]+[f.const(w) for w in table[16*low:16*low+13]]);return
        middle=(low+high)//2
        f.branch(f.op("compare.le",i,f.const(middle)),"range_"+str(low)+"_"+str(middle),[x,a,i],
                 "range_"+str(middle+1)+"_"+str(high),[x,a,i])
        selection(low,middle);selection(middle+1,high)
    selection(0,59)
    args=f.block("evaluate",["x","magnitude","p0low","p0high"]+["p"+str(i) for i in range(1,11)]+["shift"])
    x,a,lo,hi=args[:4];terms,shift=args[4:14],args[14]
    add=lambda a,b:f.call("add64",a,b);sub=lambda a,b:f.call("sub64",a,b)
    mul=lambda a,b:f.call("mul64",a,b);fma=lambda a,b,c:f.call("native_elu_fma64",a,b,c)
    signmask=f.const(1<<63);r=add(a,shift);p=terms[9]
    for term in reversed(terms[1:9]):p=fma(p,r,term)
    p=mul(p,r);p=fma(p,r,lo)
    linear=mul(r,terms[0]);residual=fma(r,terms[0],f.op("bit.xor",linear,signmask))
    tail=add(p,residual);summed=add(linear,hi);virtual=sub(linear,summed)
    low_sum=add(add(hi,virtual),sub(linear,add(summed,virtual)))
    result=add(summed,add(low_sum,tail))
    f.ret(f.op("bit.or",result,f.op("bit.and",x,signmask)));return f.done()
def generate(raw):
    need(identity(raw)==dict(bytes=PARENT_BYTES,sha256=PARENT_SHA256),"exact shared DD2475 parent")
    before=functions(raw);need(len(before)==PARENT_FUNCTIONS,"full parent function census")
    original=before[NAME]
    need(identity(original)==dict(bytes=24715,sha256=ORIGINAL_SHA256),"whole original DD function")
    table,upstream=coefficients();replacement=kernel(table)
    need(raw.count(original)==1 and replacement not in raw,"one whole function replacement")
    source=raw.replace(original,replacement,1)
    need(source.count(replacement)==1 and source.replace(replacement,original,1)==raw,"entire parent inverse")
    after=functions(source);need(list(before)==list(after),"same complete function inventory and order")
    changed=[name for name in before if before[name]!=after[name]]
    need(changed==[NAME],"only generic shared tanh changed")
    names=("trans64_2448_tanh","f64ad_compute","f64ad_vjp_word","trans64_2448_sigmoid")
    need(all(before[name]==after[name] for name in names),"whole dispatch backward sigmoid unchanged")
    packed=b"".join(word.to_bytes(8,"little") for word in table)
    proof=dict(status="PASS_COMPLETE_SOURCE_INVERSE",complete_parent_inverse=True,parent=identity(raw),
        source=identity(source),parent_functions=len(before),functions=len(after),changed_functions=changed,
        added_functions=[],removed_functions=[],original_kernel=identity(original),shared_kernel=identity(replacement),
        unchanged_functions={name:identity(after[name]) for name in names},all_other_functions_byte_identical=True,
        entire_parent_inverse=identity(raw),complete_public_source=upstream,public_source_git_blob=PUBLIC_GIT_BLOB,
        public_source_license="LGPL-2.1-or-later",complete_public_coefficients=identity(packed),
        public_intervals=60,public_coefficient_qwords=960,input_lookup_corrections=False,
        observed_test_results_used_by_producer=False,AD_noAD_shared_kernel=True,
        default_sigmoid_compatibility_unchanged=True,mathematical_contract_changed=False,
        native_numerical_qualification_transferred=False,original_image_preserved=True,
        original_strict_parity_status="FAIL",host_runtime_arithmetic=False,
        scope="Generic public interval polynomial with compensated summation for shared F64 tanh",
        edits=[dict(name=NAME,before=original.decode(),after=replacement.decode(),occurrences=1)])
    return source,replacement,proof
