#!/usr/bin/env python3
"""Execute the frozen two-function IEEE comparison component through the production HIA session ABI."""
import hashlib,json,math,os,resource,stat,struct,subprocess,time,traceback
from pathlib import Path
ROOT=Path("/run/heptatorch-optimizer-successor-recovery-v2/adam-f64-parameter")
SOURCE=ROOT/"order-component-prepared-v1"
OUT=ROOT/"order-component-native-v1"
TOOLS=Path("/run/heptatorch-integration-workbench/exact-toolchain-from-fixed-Git-v1/toolchain")
PINS={"stack-module-compiler":{"bytes":729088,"sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"},
      "stack-linker-session":{"bytes":450560,"sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}}
SOURCE_PIN={"bytes":4182,"sha256":"9b098801f1f031088ceb6da3ff443518c3591bd6a7c684350b905546ff68c725"}
CASES_PIN={"bytes":74076,"sha256":"2930da326cd53ad957564e520912d867f8f22f64760fae8cfab53b89e67be78c"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"complete ordinary input")
 b=p.read_bytes();c=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(c,k) for k in ("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")),"stable complete input")
 return b
def save(n,b):
 p=OUT/n
 with p.open("xb") as f:f.write(b)
 p.chmod(0o644)
def limits():
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 resource.setrlimit(resource.RLIMIT_STACK,(32768,32768))
def main():
 os.umask(0o022);OUT.mkdir(parents=True,exist_ok=False)
 report=dict(schema="heptatorch.adam-f64-comparison.component-native.v1",status="FAIL",whole_optimizer_qualified=False,fixed_Torch_semantics_qualified=False,full_PyTorch_rewrite_complete=False)
 captured={};phases=[]
 try:
  for n,want in PINS.items():
   p=TOOLS/n;b=read(p);need(pin(b)==want and stat.S_IMODE(p.stat().st_mode)==0o500,"whole fixed production tool");captured[str(p)]=b
  source=read(SOURCE/"source.hepta");cases_raw=read(SOURCE/"cases.json")
  need(pin(source)==SOURCE_PIN and pin(cases_raw)==CASES_PIN,"complete predeclared source and independent oracle")
  captured[str(SOURCE/"source.hepta")]=source;captured[str(SOURCE/"cases.json")]=cases_raw
  plan=json.loads(cases_raw);need(plan["cases"]==len(plan["rows"])==576,"complete predeclared cartesian comparison population")
  def execute(name,path,payload,native=False):
   save(name+".input",payload)
   save(name+".request.json",enc(dict(argv=[str(path)],cwd=str(OUT),env={"PATH":""},timeout_seconds=120,input=pin(payload),RLIMIT_STACK_bytes=32768 if native else None)))
   started=time.monotonic()
   p=subprocess.run([str(path)],input=payload,capture_output=True,cwd=OUT,env={"PATH":""},timeout=120,preexec_fn=limits if native else None)
   row=dict(name=name,started=True,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,timed_out=False,elapsed_seconds=time.monotonic()-started,stdout=pin(p.stdout),stderr=pin(p.stderr))
   save(name+".stdout",p.stdout);save(name+".stderr",p.stderr);save(name+".terminal.json",enc(row));phases.append(row)
   need(p.returncode==0 and not p.stderr,"complete actual native phase "+name)
   return p.stdout
  obj=execute("compile",TOOLS/"stack-module-compiler",source)
  need(len(obj)>=64 and obj[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<HH",obj,16)==(1,62),"complete x86-64 relocatable")
  link=b"HIACGS01"+struct.pack("<3Q",1,4,0)+b"step"+struct.pack("<Q",len(obj))+obj
  image=execute("link",TOOLS/"stack-linker-session",link)
  need(image[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<HH",image,16)==(2,62),"complete x86-64 native image")
  executable=OUT/"comparison-native";executable.write_bytes(image);executable.chmod(0o500)
  packets=b"";expected=b"";rows=[]
  for ordinal,wanted in enumerate(plan["rows"]):
   a,b=[int(wanted[k],16) for k in ("a","b")]
   af,bf=[struct.unpack("<d",struct.pack("<Q",v))[0] for v in (a,b)]
   less=int(af<bf);maximum=a if math.isnan(af) else b if math.isnan(bf) else b if af<bf else a
   need(wanted["less"]==less and wanted["maximum"]==f"{maximum:016x}","independent Python IEEE oracle and unchanged payload choice")
   packets+=b"HTOWNR01"+struct.pack("<Q",16)+struct.pack("<QQ",a,b)
   expected+=b"HTOWNS01"+struct.pack("<Q",32)+struct.pack("<4Q",less,maximum,a,b)
   rows.append(dict(index=ordinal,**wanted))
  save("expected.stdout",expected)
  observed=execute("observe",executable,packets,native=True)
  need(observed==expected,"all 576 complete native frames equal including signed zero and NaN payloads")
  need(read(executable)==image,"actual image unchanged")
  for p,b in captured.items():need(read(Path(p))==b,"all whole frozen inputs unchanged")
  report.update(status="PASS_F64_COMPARISON_COMPONENT_NATIVE_ONLY",cases=576,word_comparisons=2304,word_differences=0,
   exact_original_two_helpers=True,source=pin(source),oracle=pin(cases_raw),compiler=PINS["stack-module-compiler"],linker=PINS["stack-linker-session"],
   object=pin(obj),image=pin(image),native_request=pin(packets),native_stdout=pin(observed),expected_stdout=pin(expected),
   private_descriptor_ABI=3,actual_session_frame_magic="HTOWNR01",original_stack_budget_admission_executed=True,
   process_RLIMIT_STACK_bytes=32768,all_inputs_unchanged=True,inputs={p:pin(b) for p,b in captured.items()},rows=rows)
 except BaseException:report["error"]=traceback.format_exc()
 report["phases"]=phases;save("report.json",enc(report))
 print(json.dumps({k:report.get(k) for k in ("status","cases","word_comparisons","word_differences","image","error")}),flush=True)
 return int(report["status"]!="PASS_F64_COMPARISON_COMPONENT_NATIVE_ONLY")
if __name__=="__main__":raise SystemExit(main())
