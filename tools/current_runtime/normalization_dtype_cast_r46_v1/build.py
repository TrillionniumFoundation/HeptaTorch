import pathlib,sys
P=pathlib.Path(__file__).absolute().parent
exec(compile((P/'common.py').read_bytes(),str(P/'common.py'),'exec'),globals())

a=parser(("source","compiler","linker","output")).parse_args();C=own(a);S=pathlib.Path(a.source).absolute();O=fresh(a.output,(S,))
put(O/"INVOCATION.json",enc(dict(argv=sys.argv,python=sys.executable)))
result=dict(schema="heptatorch.cast.public-cold.r46.v1",status="RUNNING",objects_reused=False,behavior_transferred=False,full_pytorch_rewrite_complete=False)
try:
 sp,sr=source(C,S);D=O/"native";src=pathlib.Path(sp["candidate"])
 tools={"compiler":pathlib.Path(a.compiler),"linker":pathlib.Path(a.linker)}
 for n,p in tools.items():read(p,C[n])
 argv=[sys.executable,"-I","-B","-S",str(src/"tools/current_runtime/build.py"),"--manifest",str(src/"tools/current_runtime/source/manifest.json"),"--source-root",str(src/"tools/current_runtime/source"),"--compiler",str(tools["compiler"]),"--linker",str(tools["linker"]),"--output",str(D)]
 start=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=330,env={"PATH":""})
 proc=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=put(O/"builder.stdout",p.stdout),stderr=put(O/"builder.stderr",p.stderr),stdout_EOF=True,stderr_EOF=True);put(O/"PROCESS.json",enc(proc));assert p.returncode==0 and not p.stderr
 b=json.loads(read(D/"build.json"));assert b["status"]=="PASS_NATIVE_BUILD_ONLY"and b["functions"]==4233 and b["units_planned"]==52 and b["complete_core_bodies_matched"]==4233 and b["limits"]==C["limits"]and not b["objects_reused"]and b["all_inputs_unchanged"]
 assert len(b["units"])==52 and len(b["processes"])==53 and b["link_exit"]==0
 assert b["compiler_sha256"]==C["compiler"]["sha256"]and b["linker_sha256"]==C["linker"]["sha256"]
 for path,e in b["inputs"].items():read(path,e)
 processes={p["name"]:p for p in b["processes"]};assert len(processes)==53;objs=[];relas=0
 mf=json.loads(read(src/"tools/current_runtime/source/manifest.json"));entries={x["name"]:x for x in mf["units"]}
 for u in b["units"]:
  n=u["name"];raw=read(D/(n+".hepta"));assert raw==read(src/"tools/current_runtime/source"/entries[n]["path"])
  obj=read(D/(n+".o"),C["products"][n+".o"]);objs.append(obj);rec=processes[n]
  assert rec["started"]and rec["exit_code"]==0 and rec["stdout_EOF"]and rec["stderr_EOF"]and rec["stderr_bytes"]==0 and not read(D/(n+".stderr"))
  assert pin(raw)==dict(bytes=rec["input_bytes"],sha256=rec["input_sha256"])and pin(obj)==dict(bytes=rec["stdout_bytes"],sha256=rec["stdout_sha256"])
  assert u["compiler_exit"]==0 and u["compiler_stderr_bytes"]==0 and u["source_sha256"]==pin(raw)["sha256"]and u["object_sha256"]==pin(obj)["sha256"]and u["object_bytes"]==len(obj)
  off=struct.unpack_from("<Q",obj,40)[0];esz,cnt=struct.unpack_from("<HH",obj,58)
  for i in range(cnt):
   h=struct.unpack_from("<IIQQQQIIQQ",obj,off+i*esz)
   if h[1]==4:assert h[9]==24 and h[5]%24==0;relas+=h[5]//24
 assert relas==22303
 request=b"HIACGS01"+struct.pack("<3Q",52,4,0)+b"step"+b"".join(struct.pack("<Q",len(x))+x for x in objs);assert read(D/"link.request.bin")==request
 im=read(D/"heptatorch",C["native"]);rec=processes["link"]
 assert rec["started"]and rec["exit_code"]==0 and rec["stdout_EOF"]and rec["stderr_EOF"]and not read(D/"link.stderr")
 assert pin(request)==dict(bytes=rec["input_bytes"],sha256=rec["input_sha256"])and pin(im)==dict(bytes=rec["stdout_bytes"],sha256=rec["stdout_sha256"])and rec["stderr_bytes"]==0
 for n,e in C["products"].items():read(D/n,e)
 for name,filename in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):assert read(D/"toolchain"/filename,C[name])==read(tools[name],C[name])
 assert read(D/"runtime.hepta")==read(src/"tools/current_runtime/source/runtime.hepta")and read(D/"manifest.json")==read(src/"tools/current_runtime/source/manifest.json")
 stable();result.update(status="PASS_PUBLIC_CAST_COLD53",source=ref(S/"REPORT.json"),build=ref(D/"build.json"),native=ref(D/"heptatorch"),counts=C["counts"],all53_processes_zero_full=True,all53_products_exact_private_bytes=True,complete_link_request_reconstructed=True,all22303_external_calls_counted=True,all14limits_preserved=True,all_bound_bytes_and_nine_fields_unchanged=True,process=proc,inputs=put(O/"ALL_INPUTS.json",enc(watch)))
except BaseException as e:result.update(status="FAIL_PUBLIC_CAST_COLD_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,native=result.get("native"),error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
