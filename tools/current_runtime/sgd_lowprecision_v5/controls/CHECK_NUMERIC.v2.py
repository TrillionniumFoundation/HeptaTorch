#!/usr/bin/env python3
"""Actual unchanged HIA VM versus the complete fixed Torch primitive rows."""
import argparse,collections,gzip,hashlib,json,os,resource,signal,time,traceback,types
from pathlib import Path
CLOSURE=(408306,"fffa2b97bf1fecb7e1390b4dd73a98ab4e98f7277edc78a86fd697cae69f3b16")
REFERENCE=(963619,"6c6fc08ed2e3c284293b6a9a8b254b50cb28b9202aa6af88efa7201f771b64b6")
VM=(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def read(p,w):
 need(not p.is_symlink(),"nonsymlink fixed input");a=p.stat();b=p.read_bytes();z=p.stat();need(a==z and (len(b),pin(b)["sha256"])==w,"whole stable fixed input")
 return b
def enc(v):return(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("closure","reference","vm","output"):ap.add_argument("--"+k,type=Path,required=True)
 for k in("dtype","op","flags"):ap.add_argument("--"+k,type=int,required=True)
 a=ap.parse_args();need(a.dtype in (5,6)and(a.op,a.flags)in[(0,0),(0,1),(0,2),(0,3),(1,0),(2,0),(3,0)],"one predeclared complete subgroup");a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);os.nice(max(0,19-os.nice(0)))
 start,cpu=time.monotonic(),time.process_time();report=dict(schema="heptatorch.lowprecision-SGD.actual-numeric-source.v1",status="FAIL",source_VM_executed=False,native_HIA_executed=False,Torch_reexecuted=False,host_numeric_substitutions=False,whole_optimizer_contract_qualified=False,new_declaration_qualification=False,aggregate_cgroup_qualification=False,selection=dict(dtype=a.dtype,op=a.op,flags=a.flags),limits=dict(CPU=90,wall=120,AS=2147483648,nice=19,VM_steps=20000000))
 proof=a.output/"COMPLETE_PROOF.jsonl.gz";decoded=hashlib.sha256();decoded_size=0;lines=0;bad=[];rowcount=0;values=0
 vm=None
 try:
  cb=read(a.closure,CLOSURE);rb=read(a.reference,REFERENCE);vb=read(a.vm,VM);C=json.loads(cb);R=json.loads(rb);texts={n:v["source"]for n,v in C["functions"].items()}
  for n,v in C["functions"].items():need(pin(v["source"].encode())==v["content"]and set(v["callees"])<=set(texts),"complete immutable source closure")
  M=types.ModuleType("original_source_VM");exec(compile(vb,str(a.vm),"exec"),M.__dict__);vm=M.VM(texts,maximum_steps=20000000)
  rows=[r for r in R["rows"]if(r["dtype"],r["op"],r["flags"])==(a.dtype,a.op,a.flags)]
  need(len(rows)==40 and {r["length"]for r in rows}=={1,33},"all 20 alphas and both original lengths")
  with proof.open("xb")as f:
   with gzip.GzipFile(fileobj=f,mode="wb",mtime=0)as gz:
    def emit(v):
     nonlocal decoded_size,lines
     b=enc(v);gz.write(b);decoded.update(b);decoded_size+=len(b);lines+=1
    emit(dict(kind="binding",closure=pin(cb),reference=pin(rb),original_VM=pin(vb),source=C["source"],profile=C["profile"],selection=report["selection"],case_ids=[r["case"]for r in rows]))
    for row in rows:
     rowcount+=1;before=vm.steps;d=row["dtype"];op=row["op"];flags=row["flags"];alpha64=row["alpha64_bits"]
     alpha32=vm.run("r57_sgd_lowp_coefficient_v5",[d,alpha64])
     active=op in(1,2,3)or(op==0 and flags&2)
     over=vm.run("r57_sgd_lowp_alpha_overflow_v5",[d,alpha64,1 if op==1 else 0])if active else 0
     expected_error=row["status"]=="ERROR";guard_equal=bool(over)==expected_error
     if not guard_equal:bad.append(dict(case=row["case"],kind="scalar-conversion-guard",actual_overflow=over,expected_status=row["status"]))
     emit(dict(kind="row",reference=row,alpha32=alpha32,overflow=over,guard_equal=guard_equal,complete_returns=vm.returns));vm.returns.clear()
     result=[]
     if row["status"]=="RETURN":
      for i,(left,right)in enumerate(zip(row["left_bits"],row["right_bits"])):
       got=vm.run("r57_sgd_lowp_element_v5",[d,left,right,alpha32,flags,op,i,row["length"],i,row["length"]]);want=row["result_bits"][i];values+=1;result.append(got)
       same=type(got)is int and got==want
       if not same:bad.append(dict(case=row["case"],kind="result-bit-pattern",lane=i,actual=got,expected=want))
       emit(dict(kind="element",case=row["case"],lane=i,actual=got,expected=want,equal=same,complete_returns=vm.returns));vm.returns.clear()
     emit(dict(kind="row-end",case=row["case"],all_actual_result_words=result,steps=vm.steps-before,cumulative_steps=vm.steps))
    emit(dict(kind="complete",rows=rowcount,elements=values,mismatches=bad,VM_steps=vm.steps,calls=dict(vm.calls),blocks=[dict(function=n,block=b,count=k)for(n,b),k in sorted(vm.blocks.items())],stores=vm.stores))
   f.flush();os.fsync(f.fileno())
  need(read(a.closure,CLOSURE)==cb and read(a.reference,REFERENCE)==rb and read(a.vm,VM)==vb,"whole input after-read")
  report.update(status="PASS_ALL_SELECTED_ACTUAL_REFERENCE_BITS_AND_GUARDS"if not bad else"FAIL_ACTUAL_REFERENCE_SEMANTIC_MISMATCH",source_VM_executed=True,rows=rowcount,elements=values,mismatches=bad,VM_steps=vm.steps,static_closure=len(texts),closure=pin(cb),reference=pin(rb),original_VM=pin(vb))
 except BaseException as e:report.update(exception_type=type(e).__name__,exception=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,"hia_stack",None))
 if proof.exists():
  packed=proof.read_bytes();report["proof"]=dict(compressed=pin(packed),decoded_bytes=decoded_size,decoded_sha256=decoded.hexdigest(),lines=lines,complete_gzip_closed=True)
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 (a.output/"REPORT.json").write_bytes((json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
 print(json.dumps({k:report.get(k)for k in("status","rows","elements","VM_steps","CPU_seconds","wall_seconds")}),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())

