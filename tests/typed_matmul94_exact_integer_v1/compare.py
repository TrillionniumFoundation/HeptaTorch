#!/usr/bin/env python3
"""Independent exact-integer IEEE rounding model for recorded typed matmul values."""
import sys
AUDIT={"process_events":0,"torch_import_events":0}
def audit(event,args):
    if event in ("subprocess.Popen","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp","os.system","pty.spawn") or event.startswith(("os.exec","os.spawn")):
        AUDIT["process_events"]+=1
        raise RuntimeError("numeric reader creates no process")
    if event=="import" and args and (args[0]=="torch" or str(args[0]).startswith("torch.")):
        AUDIT["torch_import_events"]+=1
        raise RuntimeError("numeric reader imports no Torch")
sys.addaudithook(audit)
import argparse
from fractions import Fraction
import hashlib
import itertools
import json
import math
from pathlib import Path
import stat
import traceback

FORMAT={0:(8,23),4:(11,52),5:(5,10),6:(8,7)}
WIDTH={0:4,4:8,5:2,6:2}
CASES="7890c4c2b0e9495a254820945130894539d7f37e6da84653c8b464cf4c93cb3f"
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary whole numeric input")
    b=p.read_bytes();z=p.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")) and len(b)==a.st_size,"complete numeric input stable")
    return b
def scale(x,power):
    return x*(1<<power) if power>=0 else x/Fraction(1<<(-power))
def nearest_even(x):
    q,r=divmod(x.numerator,x.denominator)
    return q+int(2*r>x.denominator or (2*r==x.denominator and (q&1)))
def rounded(value,dtype,zero_sign=0):
    eb,fb=FORMAT[dtype];bias=(1<<(eb-1))-1
    sign=int(value<0) if value else zero_sign
    x=abs(value);head=sign<<(eb+fb)
    if not x:return head
    e=x.numerator.bit_length()-x.denominator.bit_length()
    if x<scale(Fraction(1),e):e-=1
    need(scale(Fraction(1),e)<=x<scale(Fraction(1),e+1),"exact finite exponent")
    minimum=1-bias
    if e<minimum:
        significand=nearest_even(scale(x,fb-minimum))
        need(0<=significand<=(1<<fb),"bounded rounded subnormal")
        return head|significand
    significand=nearest_even(scale(x,fb-e))
    if significand==(1<<(fb+1)):
        significand>>=1;e+=1
    if e>bias:return head|(((1<<eb)-1)<<fb)
    need((1<<fb)<=significand<(1<<(fb+1)),"bounded rounded normal")
    return head|((e+bias)<<fb)|(significand-(1<<fb))
def decoded(word,dtype):
    eb,fb=FORMAT[dtype];bias=(1<<(eb-1))-1
    sign=(word>>(eb+fb))&1;exp=(word>>fb)&((1<<eb)-1);mant=word&((1<<fb)-1)
    if exp==(1<<eb)-1:return ("nan" if mant else "inf",sign,None)
    value=scale(Fraction(mant if exp==0 else (1<<fb)+mant), (1-bias if exp==0 else exp-bias)-fb)
    return ("finite",sign,-value if sign else value)
def special(kind,sign,dtype):
    eb,fb=FORMAT[dtype]
    return (sign<<(eb+fb))|(((1<<eb)-1)<<fb)|((1<<(fb-1)) if kind=="nan" else 0)
def convert(word,source,target):
    kind,sign,value=decoded(word,source)
    return rounded(value,target,sign) if kind=="finite" else special(kind,sign,target)
def multiply(a,b,dtype):
    ka,sa,va=decoded(a,dtype);kb,sb,vb=decoded(b,dtype);sign=sa^sb
    if ka=="nan" or kb=="nan":return special("nan",0,dtype)
    if ka=="inf" or kb=="inf":
        if (ka=="finite" and va==0) or (kb=="finite" and vb==0):return special("nan",0,dtype)
        return special("inf",sign,dtype)
    return rounded(va*vb,dtype,sign)
def add(a,b,dtype):
    ka,sa,va=decoded(a,dtype);kb,sb,vb=decoded(b,dtype)
    if ka=="nan" or kb=="nan":return special("nan",0,dtype)
    if ka=="inf" and kb=="inf":
        return special("inf",sa,dtype) if sa==sb else special("nan",0,dtype)
    if ka=="inf":return special("inf",sa,dtype)
    if kb=="inf":return special("inf",sb,dtype)
    return rounded(va+vb,dtype,int(va==vb==0 and sa==sb==1))
def literal(value,dtype):
    need(math.isfinite(value),"literal corpus contains finite input numbers")
    return rounded(Fraction.from_float(float(value)),dtype,int(math.copysign(1.0,value)<0))
def raw_word(word,dtype):return word.to_bytes(WIDTH[dtype],"little")
def tuples(shape):return itertools.product(*(range(n) for n in shape))
def contiguous(shape):
    stride=1;out=[]
    for n in reversed(shape):out.append(stride);stride*=max(n,1)
    return list(reversed(out))
def input_word(spec,coordinate):
    shape=spec["shape"];need(len(shape)==len(coordinate) and all(0<=i<n for i,n in zip(coordinate,shape)),"bounded logical input coordinate")
    strides=spec.get("strides",contiguous(shape))
    offset=spec.get("offset",0)+sum(i*s for i,s in zip(coordinate,strides))
    need(0<=offset<len(spec["values"]),"whole backing storage contains input")
    return literal(spec["values"][offset],spec["dtype"])
def input_bytes(spec):
    dtype=spec["dtype"]
    logical=b"".join(raw_word(input_word(spec,c),dtype) for c in tuples(spec["shape"]))
    physical=b"".join(raw_word(literal(x,dtype),dtype) for x in spec["values"])
    return logical,physical
def contraction(a,b):
    sa,sb=a["shape"],b["shape"];dtype=a["dtype"]
    need(sa and sb and dtype==b["dtype"],"supported same-dtype product")
    lv,rv=len(sa)==1,len(sb)==1;inner=sa[-1]
    need(inner==(sb[-1] if rv else sb[-2]),"exact contraction dimension")
    ba,bb=sa[:-2],sb[:-2];width=max(len(ba),len(bb))
    aa,ab=[1]*(width-len(ba))+ba,[1]*(width-len(bb))+bb
    shape=[]
    for x,y in zip(aa,ab):
        need(x==y or x==1 or y==1,"broadcast batch dimension")
        shape.append(y if x==1 else x)
    shape+=([] if lv else [sa[-2]])+([] if rv else [sb[-1]])
    raw=bytearray();details=[];acc_dtype=0 if dtype in (5,6) else dtype
    for output in tuples(shape):
        batch=output[:width]
        ac=[0 if n==1 else batch[width-len(ba)+i] for i,n in enumerate(ba)]
        bc=[0 if n==1 else batch[width-len(bb)+i] for i,n in enumerate(bb)]
        row=None if lv else output[width];column=None if rv else output[width+int(not lv)]
        total=0;terms=[]
        for k in range(inner):
            left=input_word(a,ac+([k] if lv else [row,k]))
            right=input_word(b,bc+([k] if rv else [k,column]))
            x=convert(left,dtype,acc_dtype);y=convert(right,dtype,acc_dtype)
            product=multiply(x,y,acc_dtype);total=add(total,product,acc_dtype)
            terms.append(dict(left_word=hex(left),right_word=hex(right),product_word=hex(product),partial_sum_word=hex(total)))
        word=convert(total,acc_dtype,dtype);raw.extend(raw_word(word,dtype))
        details.append(dict(coordinate=list(output),accumulation_dtype=acc_dtype,terms=terms,output_word=hex(word)))
    need(len(raw)==math.prod(shape)*WIDTH[dtype],"all independent output bytes")
    return shape,bytes(raw),details
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated integer model")
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--cases",type=Path,required=True);p.add_argument("--native-report",type=Path,required=True)
    p.add_argument("--scope",type=Path,required=True);p.add_argument("--scope-sha256",required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.typed-matmul94.exact-integer-ieee-model.v1",status="FAIL",error=None,failures=[],rows=[],audit=AUDIT,
        processes_created=0,Torch_imported=False,raw_Owner_archives_replayed=False,complete_94_normal_gate_claimed=False,full_pytorch_rewrite_complete=False)
    inputs={}
    def bind(path):
        raw=read(path);inputs[str(path)]=pin(raw);return raw
    try:
        bind(Path(__file__).resolve())
        scope_raw=bind(a.scope);need(pin(scope_raw)["sha256"]==a.scope_sha256,"entire fixed actual execution scope")
        scope=json.loads(scope_raw);cases_raw=bind(a.cases);need(pin(cases_raw)["sha256"]==CASES,"all original literal94 unchanged")
        cases=json.loads(cases_raw)["cases"];raw=bind(a.native_report);n=json.loads(raw)
        need(pin(raw)==scope["native_report"] and n["source"]["sha256"]==scope["source_sha256"] and n["native"]["sha256"]==scope["native_sha256"],"whole exact original actual report and source/image")
        need(len(cases)==len(n["rows"])==n["cases"]==94 and n["native_executed"] and not n["Torch_executed"] and not n["predecessor"],"whole actual94 native execution")
        need(n["failed_cases"]==scope["setup_failed_cases"],"only explicitly retained observed setup failures")
        if scope["setup_failed_cases"]:need(n["status"]=="FAIL_NORMAL_CASES","original failed gate remains failed")
        else:need(n["status"]=="PASS_ALL_NORMAL_CASES_AND_COMPLETE_SELECTED_OWNER","complete actual normal gate")
        count=values=terms=refusals=0
        for index,(spec,row) in enumerate(zip(cases,n["rows"],strict=True)):
            need(row["spec"]==spec and row["name"]==spec["name"] and row["native_exit_code"]==0 and row["actual_pid"]>0,"complete actual original case identity")
            entry=dict(index=index,name=spec["name"])
            if spec["name"] in scope["setup_failed_cases"]:
                need(row["status"]=="FAIL" and row.get("observed_matmul_status") is None and "actual original typed factory" in row["error"]
                     and spec["error"]==5 and any(spec[k]["dtype"] in (5,6) and spec[k]["requires"]==1 for k in ("a","b")),"explicit original unsupported typed grad factory")
                entry.update(status="OPEN_ORIGINAL_FACTORY_REJECTION_BEFORE_MATMUL",matmul_compared=False);report["rows"].append(entry);continue
            need(row["status"]=="PASS_NORMAL_REQUEST_AND_COMPLETE_SELECTED_OWNER" and row["error"] is None and row["observed_matmul_status"]==spec["error"],"entire actual normal case")
            for key,field in (("a","input_a"),("b","input_b")):
                logical,physical=input_bytes(spec[key]);observed=row[field]
                need(observed["logical_hex"]==logical.hex() and observed["storage_hex"]==physical.hex(),"all independent logical and physical input bytes")
                need(observed["dtype"]==spec[key]["dtype"] and observed["shape"]==spec[key]["shape"] and observed["strides"]==spec[key].get("strides",contiguous(spec[key]["shape"]))
                     and observed["storage_offset"]==spec[key].get("offset",0),"all independent input geometry")
            if spec["error"]:
                refusals+=1;entry.update(status="ORIGINAL_MATMUL_REFUSAL_RETAINED",matmul_status=spec["error"])
            else:
                shape,expected,details=contraction(spec["a"],spec["b"]);got=row["result"]
                checks=dict(shape=got["shape"]==shape,dtype=got["dtype"]==spec["a"]["dtype"],numel=got["numel"]==math.prod(shape),
                    strides=got["strides"]==contiguous(shape),offset=got["storage_offset"]==0,
                    logical_bytes=got["logical_hex"]==expected.hex(),physical_bytes=got["storage_hex"]==expected.hex())
                if not all(checks.values()):report["failures"].append(dict(name=spec["name"],checks=checks,expected=expected.hex(),actual=got))
                entry.update(status="PASS_EXACT_INTEGER_ROUNDING_MODEL" if all(checks.values()) else "FAIL_NUMERIC_MODEL",checks=checks,
                    shape=shape,values=math.prod(shape),expected_hex=expected.hex(),contractions=details)
                count+=1;values+=math.prod(shape);terms+=sum(len(v["terms"]) for v in details)
            report["rows"].append(entry)
        need(count==70 and refusals+len(scope["setup_failed_cases"])==24,"every original70 output and24 explicit refusals/blockers")
        report.update(supported_cases=count,values=values,contraction_steps=terms,matmul_refusals=refusals,
            factory_setup_blockers=len(scope["setup_failed_cases"]),source_sha256=scope["source_sha256"],native_sha256=scope["native_sha256"])
        need(not report["failures"],"all complete supported output bytes match independent integer rounding")
        for path,want in inputs.items():need(pin(read(path))==want,"all entire bound inputs unchanged")
        report["status"]="PASS_ALL70_FORWARD_VALUES_WITH_EXPLICIT_FACTORY_BLOCKERS" if scope["setup_failed_cases"] else "PASS_ALL70_FORWARD_VALUES_AND_ALL94_NORMAL_CASES"
        report["complete_94_normal_gate_claimed"]=not scope["setup_failed_cases"]
    except BaseException:report["error"]=traceback.format_exc()
    report["inputs"]=inputs;report["audit"]=dict(AUDIT)
    (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:report.get(k) for k in ("status","supported_cases","values","contraction_steps","matmul_refusals","factory_setup_blockers","audit","error")}),flush=True)
    return int(report["status"]=="FAIL")
if __name__=="__main__":raise SystemExit(main())
