#!/usr/bin/env python3
"""Execute exact parent/new logarithm words against fixed libtorch SLEEF."""
import argparse,hashlib,importlib.util,json,re,struct,subprocess,sys,time,traceback
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
def load(p,n):
 raw=p.read_bytes();s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);exec(compile(raw,str(p),"exec"),m.__dict__);return m,raw
DRIVER='''fn step(s:readbuf,o:mutbuf,st:buffer,e:readbuf) -> (buffer,u32) effects(alloc,read,write,trap) entry(b0)
block b0(s:readbuf,o:mutbuf,st:buffer,e:readbuf)
  z:u64 = const() {"value":0}
  a:u64 = call(s,z) {"function":"read4"}
  r:u64 = call(a) {"function":"TARGET"}
  a8:u64 = const() {"value":8}
  a16:u64 = const() {"value":16}
  a24:u64 = const() {"value":24}
  w0:u64 = call(o,z,r) {"function":"putw"}
  w1:u64 = call(o,a8,z) {"function":"putw"}
  w2:u64 = call(o,a16,z) {"function":"putw"}
  w3:u64 = call(o,a24,z) {"function":"putw"}
  count:u32 = const() {"value":32}
  ret(st,count)
end
fn close(state:buffer) -> () effects(alloc,trap) entry(b0)
block b0(state:buffer)
  _ = owner.drop(state)
  ret()
end
'''
def main():
 a=argparse.ArgumentParser()
 for k in ("workspace","parent-source","reference","output"):a.add_argument("--"+k,type=Path,required=True)
 args=a.parse_args();assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules
 B=args.workspace.resolve();R=B/"HeptaTorch";H=Path(__file__).resolve().parent;O=args.output.resolve();O.mkdir(exist_ok=False)
 self_raw=Path(__file__).read_bytes();report=dict(status="PREPARING",full_pytorch_rewrite_complete=False)
 try:
  p,pr=load(H/"project.py","positive_log_project");parent=p.read(args.parent_source,p.PARENT);candidate=p.construct(parent);assert p.recover_parent(candidate)==parent
  raw=args.reference.read_bytes();ref=json.loads(raw)
  assert ref["status"]=="PREPARED_ACTUAL_PINNED_SLEEF_LOG_POSITIVE_WORDS" and ref["installation_unchanged"] and ref["installed_members_checked_before_and_after"]==12567
  assert ref["torch_git_version"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and ref["cpu_capability"]=="AVX2"
  assert ref["library_sha256"]=="afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170" and ref["generic_and_avx2_words_identical"] is True
  assert ref["symbols"]==["Sleef_logf8_u10","Sleef_logf8_u10avx2"]
  inputs=ref["input_words"];expected=ref["expected_words"];assert len(inputs)==len(expected)==ref["cases"] and len(inputs)%32==0
  assert all(0x3f800000<=w<0x7f800000 for w in inputs)
  frames=(args.reference.parent/"requests.frames.bin").read_bytes()
  assert sha(frames)==ref["requests_sha256"] and len(frames)==ref["requests_bytes"]
  assert frames==b"".join(b"HTOWNR01"+struct.pack("<Q",4)+struct.pack("<I",w) for w in inputs)
  build,br=load(R/"tools/current_runtime/build.py","raw_log_builder");assert sha(br)=="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
  home=B/"integrated-view-saved1177/cold-v1/two-cold/native-1/toolchain"
  tools={"compiler":(home/"stack-module-compiler","b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),"linker":(home/"stack-linker-session","761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")}
  snapshots={k:p.read(path,pin) for k,(path,pin) in tools.items()}
  calls=lambda x:set(v.decode() for v in re.findall(rb'"function":"([^"]+)"',x));versions={}
  for label,source,target in (("parent",parent,"logf"),("candidate",candidate,"native_logsoftmax_log_positive")):
   V=O/label;V.mkdir();defs=p.bodies(source);driver=DRIVER.replace("TARGET",target).encode()
   selected=calls(driver);pending=set(selected)
   while pending:
    name=pending.pop();assert name in defs,name
    extra=calls(defs[name])-selected;selected|=extra;pending|=extra
   unit=b"hia-asm.v1 hepta.hia.program.v8 positive_log_fixture\nexports(step,close)\n"+driver+b"".join(body for name,body in defs.items() if name in selected)
   assert calls(unit)<=selected;build.parse_source(unit,unit=True);(V/"kernel.hepta").write_bytes(unit);receipts=[]
   def execute(exe,data,name,timeout):
    start=time.monotonic();result=subprocess.run([str(exe)],input=data,capture_output=True,env={"PATH":""},cwd=V,timeout=timeout)
    (V/(name+".stdout")).write_bytes(result.stdout);(V/(name+".stderr")).write_bytes(result.stderr)
    rec=dict(argv=[str(exe)],exit_code=result.returncode,environment={"PATH":""},stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(result.stdout),stderr_bytes=len(result.stderr),stdout_sha256=sha(result.stdout),stderr_sha256=sha(result.stderr),elapsed_seconds=time.monotonic()-start)
    dump(V/(name+".json"),rec);receipts.append(rec);assert result.returncode==0 and not result.stderr,rec
    return result.stdout
   obj=execute(tools["compiler"][0],unit,"compile",180);assert obj[:4]==b"\x7fELF";(V/"kernel.o").write_bytes(obj)
   link=b"HIACGS01"+struct.pack("<3Q",1,4,0)+b"step"+struct.pack("<Q",len(obj))+obj;(V/"link.request.bin").write_bytes(link)
   image=execute(tools["linker"][0],link,"link",180);assert image[:4]==b"\x7fELF"
   exe=V/"log-kernel";exe.write_bytes(image);exe.chmod(0o500)
   output=execute(exe,frames,"execute",240);assert len(output)==48*len(inputs)
   values=[]
   for i in range(len(inputs)):
    frame=output[48*i:48*(i+1)];assert frame[:8]==b"HTOWNS01" and struct.unpack_from("<Q",frame,8)[0]==32 and frame[20:]==b"\0"*28
    values.append(struct.unpack_from("<I",frame,16)[0])
   differences=[{"index":i,"input_word":inputs[i],"actual_word":x,"expected_word":y} for i,(x,y) in enumerate(zip(values,expected)) if x!=y]
   result=dict(source_sha256=sha(source),native_sha256=sha(image),native_bytes=len(image),production_functions={n:sha(defs[n]) for n in sorted(selected)},unit_sha256=sha(unit),object_sha256=sha(obj),actual_words=values,cases=len(inputs),bit_exact_cases=len(inputs)-len(differences),differences=differences,processes=receipts)
   dump(V/"report.json",result);versions[label]=result
  for k,(path,pin) in tools.items():assert p.read(path,pin)==snapshots[k]
  assert p.construct(parent)==candidate and args.reference.read_bytes()==raw and (args.reference.parent/"requests.frames.bin").read_bytes()==frames
  assert Path(__file__).read_bytes()==self_raw and (R/"tools/current_runtime/build.py").read_bytes()==br and (H/"project.py").read_bytes()==pr
  passed=not versions["candidate"]["differences"]
  report.update(status="PASS_NATIVE_POSITIVE_LOG_WORD_MATRIX_AGAINST_DIRECT_SLEEF_ONLY" if passed else "FAIL_NATIVE_POSITIVE_LOG_WORD_MATRIX_AGAINST_DIRECT_SLEEF",source_sha256=sha(candidate),parent_source_sha256=sha(parent),reference_report_sha256=sha(raw),cases=len(inputs),candidate_exact=versions["candidate"]["bit_exact_cases"],parent_exact=versions["parent"]["bit_exact_cases"],candidate_native_sha256=versions["candidate"]["native_sha256"],script_sha256=sha(self_raw),all_inputs_unchanged=True,native_executed=True,full_runtime_executed=False,source800_complete_inverse_rerun=False)
  dump(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True);assert passed,"actual positive log word mismatch"
 except BaseException:
  dump(O/"failure.json",dict(status="FAILED",traceback=traceback.format_exc()));raise
if __name__=="__main__":main()
