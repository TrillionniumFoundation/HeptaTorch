import pathlib,sys
P=pathlib.Path(__file__).absolute().parent
exec(compile((P/'common.py').read_bytes(),str(P/'common.py'),'exec'),globals())

a=parser(("source","cold","output")).parse_args();C=own(a);S=pathlib.Path(a.source).absolute();D=pathlib.Path(a.cold).absolute();O=fresh(a.output,(S,D))
put(O/"INVOCATION.json",enc(dict(argv=sys.argv,python=sys.executable)))
result=dict(schema="heptatorch.cast.public-fixed534.r46.v1",status="RUNNING",cases=534,reference_reexecuted=False,full_pytorch_rewrite_complete=False)
try:
 sp,sr=source(C,S);cr=cold(C,D,sp)
 raw=read(P/"controls/PLAN.original.json",C["controls"]["plan"]);plan=json.loads(raw);before=copy.deepcopy(plan);assert len(plan["cases"])==534
 plan["owner"]["path"]=str(P/"controls/full_owner.py");inv=copy.deepcopy(plan);inv["owner"]["path"]=before["owner"]["path"];assert enc(inv)==raw
 bound=put(O/"PLAN.json",enc(plan));put(O/"PLAN_REBINDING.json",enc(dict(original=C["controls"]["plan"],changed_fields=["owner.path"],whole_file_inverse=True,cases_and_comparison_policy_unchanged=True,worker_comparator_and_owner_helpers_byte_unchanged=True)))
 for n,k in(("WORKER.py","worker"),("compare.py","compare"),("full_owner.py","owner"),("owner_client.py","owner_client"),("reference.REPORT.json","reference")):read(P/"controls"/n,C["controls"][k])
 py=sys.executable;target=pathlib.Path(py).resolve(strict=True);read(target,C["native_python"])
 put(O/"PYTHON_BINDING.json",enc(dict(path=py,target=str(target),native_isolated=True,site_disabled=True,expected=C["native_python"])))
 native=D/"native/heptatorch";argv=[py,"-I","-B","-S",str(P/"controls/WORKER.py"),"--backend","native","--plan",bound["path"],"--output",str(O/"actual"),"--client",sp["client14"],"--native",str(native),"--expected",C["native"]["sha256"]]
 env=os.environ.copy();env.pop("ATEN_CPU_CAPABILITY",None);start=time.monotonic()
 with(O/"worker.stdout").open("xb")as out,(O/"worker.stderr").open("xb")as err:p=subprocess.run(argv,stdout=out,stderr=err,env=env,timeout=1500)
 proc=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=ref(O/"worker.stdout"),stderr=ref(O/"worker.stderr"),stdout_EOF=True,stderr_EOF=True);put(O/"WORKER_PROCESS.json",enc(proc))
 actual=json.loads(read(O/"actual/REPORT.json"));assert p.returncode==0 and actual["observed"]==534 and len(actual["cases"])==534 and not actual["native_imported_oracle_modules"]
 assert all(r["audit"]is True and r["owner"]["only_descriptor_pages_remain"]is True and r["replay"]["all_wire_bytes_equal"]is True for r in actual["cases"])
 argv=[py,"-I","-B","-S",str(P/"controls/compare.py"),"--plan",bound["path"],"--reference",str(P/"controls/reference.REPORT.json"),"--native",str(O/"actual/REPORT.json"),"--output",str(O/"COMPARISON.json")]
 p=subprocess.run(argv,capture_output=True,timeout=120);comp_proc=dict(argv=argv,exit_code=p.returncode,stdout=put(O/"compare.stdout",p.stdout),stderr=put(O/"compare.stderr",p.stderr),stdout_EOF=True,stderr_EOF=True);put(O/"COMPARISON_PROCESS.json",enc(comp_proc))
 cmp=json.loads(read(O/"COMPARISON.json"));assert p.returncode==0 and cmp["cases"]==cmp["passed"]==534 and cmp["policy"]==before["comparison_policy"]and all(r["passed"]and r["first_difference"]is None for r in cmp["rows"])
 assert read(O/"COMPARISON.json",C["private_comparison"])
 stable();result.update(status="PASS_PUBLIC_FIXED534",passed=534,native=ref(native),source=ref(S/"REPORT.json"),cold=ref(D/"REPORT.json"),actual=ref(O/"actual/REPORT.json"),comparison=ref(O/"COMPARISON.json"),original_534_population_and_predicates_unchanged=True,all534_owner_audits_and_fresh_wire_replays=True,comparison_identical_to_private=True,source6_baseline_passed=234,source6_baseline_cases=534,all_bound_bytes_and_nine_fields_unchanged=True,worker_process=proc,comparison_process=comp_proc,inputs=put(O/"ALL_INPUTS.json",enc(watch)))
except BaseException as e:result.update(status="FAIL_PUBLIC_FIXED534_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,passed=result.get("passed"),error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
