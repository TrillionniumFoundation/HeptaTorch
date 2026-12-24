import pathlib,sys
P=pathlib.Path(__file__).absolute().parent
exec(compile((P/'common.py').read_bytes(),str(P/'common.py'),'exec'),globals())

a=parser(("source","cold","torch-python","torch-source","output","core-inputs-sha256")).parse_args();C=own(a);manifest(P,"CORE_INPUTS.json",a.core_inputs_sha256);S=pathlib.Path(a.source).absolute();D=pathlib.Path(a.cold).absolute();O=fresh(a.output,(S,D))
put(O/"INVOCATION.json",enc(dict(argv=sys.argv)))
result=dict(schema="heptatorch.cast.public-core60.r46.v1",status="RUNNING",actual_reference_reexecuted=True,full_pytorch_rewrite_complete=False);results={}
try:
 sp,sr=source(C,S);cr=cold(C,D,sp);py=pathlib.Path(a.torch_python);read(py.resolve(strict=True),dict(bytes=32185208,sha256="56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574"))
 for name,count,success in(("training",8,"PASS_ACTUAL_TRAINING8_AND_CHECKPOINT_RESTART"),("composition",52,"PASS_ACTUAL_NATIVE_TORCH_POPULATION")):
  T=P/"core"/name;raw=read(T/"INPUTS.json");I=json.loads(raw)
  for n,e in I["files"].items():read(T/n,e)
  E=json.loads(read(T/"EXPECTED.json"));plan=json.loads(read(T/"PLAN.json"))
  assert E["native"]==plan["native"]==C["native"]and E["client14"]==C["after_client14"]and len(plan["cases"])==count
  read(a.torch_source,E["torch_source"])
  argv=[sys.executable,"-I","-B","-S",str(T/"run.py"),"--native",str(D/"native/heptatorch"),"--client14",sp["client14"],"--torch-python",a.torch_python,"--torch-source",a.torch_source,"--output",str(O/name),"--inputs-sha256",pin(raw)["sha256"]]
  start=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=600);proc=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=put(O/(name+".stdout"),p.stdout),stderr=put(O/(name+".stderr"),p.stderr),stdout_EOF=True,stderr_EOF=True);put(O/(name+".PROCESS.json"),enc(proc))
  r=json.loads(read(O/name/"REPORT.json"));results[name]=dict(report=ref(O/name/"REPORT.json"),process=proc,cases=r["cases"],passed=r["passed"],fresh_replays=r["fresh_native_wire_replays"])
  assert p.returncode==0 and r["status"]==success and r["cases"]==r["passed"]==count and r["fresh_native_wire_replays"]==(16 if name=="training"else 52)and not r["errors"]
 stable();result.update(status="PASS_PUBLIC_TRAINING8_COMPOSITION52",results=results,native=C["native"],all_original_workers_plans_tolerances_comparers_unchanged=True,all_bound_bytes_and_nine_fields_unchanged=True,inputs=put(O/"ALL_INPUTS.json",enc(watch)))
except BaseException as e:result.update(status="FAIL_PUBLIC_CORE60_PRESERVED",results=results,error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
