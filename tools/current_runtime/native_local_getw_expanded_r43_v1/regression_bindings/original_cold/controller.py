import hashlib,json,os,stat,subprocess,sys,time,traceback,types
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watched={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,expected=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(expected,str):assert pin(b)["sha256"]==expected
 elif expected:assert pin(b)=={k:expected[k]for k in("bytes","sha256")}
 watched[str(p)]=dict(**pin(b),physical=ph);return b
def enc(j):return(json.dumps(j,sort_keys=True,indent=2)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q));result=dict(status="RUNNING")
try:
 composition=json.loads(read(q["composition"]["path"],q["composition"]));assert composition["status"]=="PASS_SOURCE_ONLY"and composition["functions"]==q["expected_functions"]==4041 and composition["complete60_inverse"]and composition["whole_function_inverse"]and composition["all_original_owner_positions_unchanged"]and composition["all_original_exports_unchanged"]and composition["only_new_helper_exports"]and len(composition["new_helpers"])==32
 root=Path(q["candidate"]);members={p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()};assert members==set(composition["after"])and len(members)==60
 for rel,row in composition["after"].items():
  b=read(root/rel,row);p=O/"candidate"/rel;put(p,b);os.chmod(p,stat.S_IMODE((root/rel).stat().st_mode));read(p,row)
 builder_path=O/"candidate/tools/current_runtime/build.py";raw=read(builder_path);assert pin(raw)["sha256"]=="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
 builder=types.ModuleType("fixed_complete_sgd_builder");builder.__file__=str(builder_path);exec(compile(raw,str(builder_path),"exec"),builder.__dict__)
 source=builder_path.parent/"source";manifest_raw=read(source/"manifest.json");runtime,units,summary=builder.check_sources(json.loads(manifest_raw),source,read)
 external=sum(sum(call.decode()in parsed["imports"]for call in builder.CALL.findall(raw))for _,raw,parsed in units)
 assert summary==composition["source_summary"]and pin(runtime)==composition["after"]["tools/current_runtime/source/runtime.hepta"]and external==composition["external_calls_after"]==q["expected_external"]==19986 and builder.LIMITS==q["template"]["limits"]
 after=read(q["driver"]["path"],q["driver"]);assert pin(after)["sha256"]=="1ddfda4a7e7a899b4bc8e081cbd4417796a1b58bd03bca0fbcc1e6760dd5a464"
 driver=O/"source-qualification-v1/cold-plan.py";put(driver,after);read(driver);put(driver.parent/"cold-derivation.json",enc(dict(source=q["driver"],whole_program_unchanged=True,all43_process_and14_limit_checks_unchanged=True)))
 put(O/"CONTROLLER_DERIVATION.json",enc(q["derivation"]))
 for p,row in watched.items():assert row["physical"]=={k:str(getattr(Path(p).lstat(),k))for k in F}and pin(Path(p).read_bytes())=={k:row[k]for k in("bytes","sha256")}
 src=dict(schema="heptatorch.sgd.source-qualified.r43.v1",status="PASS",source_only=True,native_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False,accepted_inputs_unchanged=True,
 source_summary=summary,external_calls=dict(union=external,headroom=32768-external),limits=builder.LIMITS,
 accepted_inputs=[dict(path=p,bytes=r["bytes"],sha256=r["sha256"],identity=[r["physical"][k]for k in F])for p,r in sorted(watched.items())])
 sp=put(driver.parent/"report.json",enc(src));d={k:q["template"][k]for k in("recovery","check","supervisor","elf_inspector","compiler","linker","limits")}
 d.update(root=str(O),source_report=sp,runtime=dict(**pin(runtime),**{k:summary[k]for k in("functions","blocks","instructions")}),manifest=pin(manifest_raw),units=42,source_external_calls=external,driver_files={str(driver):watched[str(driver)]})
 put(O/"cold-request.json",enc(d));start=time.monotonic()
 with(O/"cold.stdout").open("xb")as so,(O/"cold.stderr").open("xb")as se:
  proc=subprocess.run(["/usr/bin/python3","-I","-S","-B",str(driver)],input=enc(d),stdout=so,stderr=se,timeout=360)
  so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
 process=put(O/"cold-process.json",enc(dict(exit_code=proc.returncode,seconds=time.monotonic()-start,stdout=pin(read(O/"cold.stdout")),stderr=pin(read(O/"cold.stderr")))))
 cr=O/"cold-qualification-v1/report.json";cold=json.loads(read(cr));assert proc.returncode==0 and cold["status"]=="PASS_ONE_COLD_BUILD"and cold["native_compiler_and_linker_processes"]==43 and cold["actual_elf_external_calls"]==q["expected_external"]
 assert cold["products"]["cold1"]["whole_products"]["heptatorch"]==q["expected_image"]
 result.update(status="PASS_SGD_FRESH43_NATIVE_BUILD",cold_report=dict(path=str(cr),**pin(cr.read_bytes())),source_report=sp,process=process,products=cold["products"],functions=q["expected_functions"],units=42,external_calls=q["expected_external"])
except BaseException as e:result.update(status="FAIL",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error"),cold_report=result.get("cold_report"),products={k:{"directory":v["directory"],"image":v["whole_products"]["heptatorch"]}for k,v in result.get("products",{}).items()})),flush=True)
sys.exit(0 if result["status"].startswith("PASS_")else 2)
