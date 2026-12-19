"""Original complete HIA module/SSA checks and one pinned-compiler compilation of private VJP source."""
from pathlib import Path
import hashlib,importlib.util,json,os,re,stat,subprocess,sys,time
ROOT=Path("/tmp/HeptaTorch-scanad3920-common-module-check-H-v1")
GENERATED=Path("/tmp/HeptaTorch-scanad3920-common-graph-H-v1/generated")
BASIS=Path("/tmp/HeptaTorch-float-cumprod3844-paired-native-H-v1/package/expected-projection-package")
PARENT=Path("/tmp/HeptaTorch-root-scanad3845-source-view-v1")
TOOL=Path("/tmp/HeptaTorch-primary-offline-recovery-v1/shared/build-basis/inputs/toolchain/stack-module-compiler")
PINS={"basis-build-portable.py":(18770,"46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"),"basis-source-checker.py":(9493,"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"),"basis-ssa-slot-checker.py":(3762,"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7")}
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def ident(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
INPUTS={}
def read(p,want=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1,"ordinary immutable input")
 b=p.read_bytes();need(ident(s)==ident(p.lstat()) and len(b)==s.st_size,"whole stable input")
 if want is not None:need((len(b),hashlib.sha256(b).hexdigest())==tuple(want),"exact input "+str(p))
 row=dict(path=str(p),**pin(b),identity=ident(s));need(str(p)not in INPUTS or INPUTS[str(p)]==row,"same complete input")
 INPUTS[str(p)]=row;return b
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(mode);need(p.read_bytes()==b,"output byte readback")
def module(p,name):
 sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"checked original interpreter");os.umask(0o022);ROOT.mkdir(parents=True,exist_ok=False)
 report=dict(schema="heptatorch.scan3920.original-module-check.v1",status="CHECKING",native_runtime_executed=False,Torch_executed=False,full_graph_qualified=False)
 try:
  for n,p in PINS.items():save(ROOT/"checker"/n,read(BASIS/n,p))
  P=module(ROOT/"checker/basis-build-portable.py","cumprod_original_module_parser")
  C=module(ROOT/"checker/basis-source-checker.py","cumprod_original_source_checker")
  S=module(ROOT/"checker/basis-ssa-slot-checker.py","cumprod_original_ssa_checker")
  common=read(GENERATED/"functions.hepta",(191850,"13818f79ea09f6da86050509298c7736fbc4a83d7ced1632c800ecd174d1e7e0"))
  raw=read(Path("/tmp/HeptaTorch-cumsum63321-private-source-H-v1/generated/functions.hepta"),(61645,"8acffd7fbfb36d776fe89aa83f53fe5adb27f7da38c965baa16ac152665ccc33"))+common
  aggregate=read(GENERATED/"aggregate.hepta",(12840896,"ad05696fb4ec1e0f7908d2d8a9eb7c8f62d7a8c353a3b96df90000f8cc2c2588"));all_functions=C.functions(aggregate)
  functions=C.functions(raw);need(len(functions)==90 and b"".join(functions.values())==raw,"exact changed/authored90")
  need(len(all_functions)==3920 and all(all_functions[n]==b for n,b in functions.items()),"complete successor inventory and bodies");contract={"external_dependencies":sorted(C.external(functions))}
  imports=[];dependencies={}
  for n in contract["external_dependencies"]:
   b=all_functions[n];need(list(C.functions(b))==[n],"whole successor dependency")
   head=P.HEADER.match(b);need(head is not None,"original complete function header");sig=b[:head.end()];sig=re.sub(rb"entry\("+P.NAME+rb"\)\n$",b"external()\n",sig)
   imports.append(sig);dependencies[n]=pin(b);save(ROOT/"basis-functions"/(n+".hepta"),b)
  unit=b"hia-asm.v1 hepta.hia.program.v8 scan3920_common_graph\nexports("+",".join(functions).encode()+b")\n"+b"".join(imports)+raw
  parsed=P.parse_source(unit,unit=True);rows=[]
  for n,b in functions.items():
   C.check_function(n,b);slot=S.highest_slot(b);need(slot<=S.LIMIT,"original SSA2047 bound");rows.append(dict(function=n,source=pin(b),highest_ssa_slot=slot))
  need(set(parsed["imports"])==set(contract["external_dependencies"]),"exact original-signature imports")
  pending=set(functions);done=set(parsed["imports"])
  while pending:
   ready={n for n in pending if parsed["calls"][n]<=done};need(ready,"private call DAG");pending-=ready;done|=ready
  controls=[]
  def refuses(label,fn):
   try:fn()
   except (ValueError,KeyError,AssertionError):controls.append(label);return
   raise ValueError("negative control accepted: "+label)
  refuses("unexpected_top_level_bytes",lambda:P.parse_source(unit+b"\n",unit=True))
  refuses("duplicate_complete_function",lambda:P.parse_source(unit+next(iter(functions.values())),unit=True))
  refuses("undeclared_direct_callee",lambda:P.parse_source(unit.replace(b'"function":"divf"',b'"function":"missing_cumprod_math_dependency"',1),unit=True))
  first=next(iter(functions.values()))
  refuses("duplicate_ssa_definition",lambda:C.check_function(next(iter(functions)),first.replace(b"  q1:",b"  q0:",1)))
  refuses("declared_edge_arity",lambda:C.check_function(next(iter(functions)),first.replace(b"zero()",b"zero(s)",1)))
  too_many=first.replace(b"block zero()",("block zero("+",".join("z"+str(i)+":u64"for i in range(17))+")").encode(),1)
  refuses("block_parameter17",lambda:C.check_function(next(iter(functions)),too_many))
  overflow=first.replace(b"  q0:",b"".join(("  extra"+str(i)+':u64 = const() {"value":0}\n').encode()for i in range(2048))+b"  q0:",1)
  refuses("highest_ssa_slot2047",lambda:need(S.highest_slot(overflow)<=S.LIMIT,"original slot limit"))
  save(ROOT/"module.hepta",unit)
  report.update(status="PASS_ORIGINAL_MODULE_SOURCE_ONLY",source=pin(raw),module=pin(unit),functions=90,imports=len(imports),blocks=parsed["blocks"],instructions=parsed["instructions"],ssa=rows,negative_controls=controls,parent_dependency_bodies=dependencies,original_limits=P.LIMITS)
  save(ROOT/"source-report.json",encode(report))
  compiler=read(TOOL,(729088,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"));save(ROOT/"toolchain/stack-module-compiler",compiler,0o500)
  start=time.monotonic();p=subprocess.run([str(ROOT/"toolchain/stack-module-compiler")],input=unit,capture_output=True,timeout=120,cwd=ROOT,env={"PATH":""});elapsed=time.monotonic()-start
  save(ROOT/"module.o",p.stdout);save(ROOT/"compile.stderr",p.stderr)
  report["compile"]=dict(argv=[str(ROOT/"toolchain/stack-module-compiler")],timeout_seconds=120,elapsed_seconds=elapsed,exit_code=p.returncode,stdin=pin(unit),stdout=pin(p.stdout),stderr=pin(p.stderr),stdout_EOF=True,stderr_EOF=True)
  need(p.returncode==0 and not p.stderr,"pinned compiler accepted private module");need(len(p.stdout)<=P.LIMITS["object_bytes"] and p.stdout[:6]==b"\x7fELF\x02\x01","bounded original object envelope")
  for path,row in list(INPUTS.items()):read(path,(row["bytes"],row["sha256"]))
  report.update(status="PASS_ORIGINAL_MODULE_SOURCE_AND_PINNED_COMPILER",inputs=INPUTS,all_inputs_unchanged=True,compiler=pin(compiler),maximum_highest_ssa_slot=max(r["highest_ssa_slot"]for r in rows))
 except Exception as e:
  report.update(status="FAIL",error=type(e).__name__+": "+str(e),inputs=INPUTS)
  save(ROOT/"report.json",encode(report));raise
 save(ROOT/"report.json",encode(report));print(json.dumps({k:report[k]for k in("status","functions","imports","blocks","instructions","maximum_highest_ssa_slot","compile")},sort_keys=True),flush=True)
if __name__=="__main__":main()
