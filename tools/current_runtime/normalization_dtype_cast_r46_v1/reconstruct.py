import pathlib,sys
P=pathlib.Path(__file__).absolute().parent
exec(compile((P/'common.py').read_bytes(),str(P/'common.py'),'exec'),globals())

a=parser(("parent-package","parent","output")).parse_args();C=own(a);PP=pathlib.Path(a.parent_package).absolute();S=pathlib.Path(a.parent).absolute();O=fresh(a.output,(PP,S))
put(O/"INVOCATION.json",enc(dict(argv=sys.argv,python=sys.executable)))
result=dict(schema="heptatorch.cast.public-source.r46.v1",status="RUNNING",behavior_transferred=False,full_pytorch_rewrite_complete=False)
try:
 manifest(PP,"INPUTS.json",C["parent"]["inputs"],True)
 assert json.loads(read(PP/"CONTRACT.json"))["counts"]==C["parent"]["counts"]
 pr=json.loads(read(S/"REPORT.json"));assert pr["status"]=="PASS_PUBLIC_SOURCE67_PARENT67_INVERSE"and pr["complete67_parent_and14_client_inverse"]and pr["all4194_other_native_bodies_unchanged"]and pr["all49_owners_ABIs_and14limits_unchanged"]
 ps=json.loads(read(pr["source"]["path"],pr["source"]));private=json.loads(read(P/"transform/PARENT.private.json",C["parent_private"]))
 assert maps(ps["after"])==C["before_source67"]==maps(private["after"])and maps(ps["client_after"])==C["before_client14"]==maps(private["client_after"])
 assert maps(ps["before"])==maps(private["before"])and maps(ps["client_before"])==maps(private["client_before"])and ps["limits"]==private["limits"]==C["limits"]
 assert all(ps[k]is True for k in("complete67_parent_inverse","complete14_client_inverse","all_existing_ABIs_preserved","all14limits_unchanged"))
 parent_sources=tree(pathlib.Path(ps["candidate"]),C["before_source67"]);parent_clients=tree(pathlib.Path(ps["client14"]),C["before_client14"])
 assert tree(S/"generated/reverse-parent67",private["before"])and tree(S/"generated/reverse-client-parent14",private["client_before"])
 gp=pr["generator_process"];assert gp["exit_code"]==0 and gp["stdout_EOF"]and gp["stderr_EOF"];read(gp["stdout"]["path"],gp["stdout"]);assert not read(gp["stderr"]["path"],gp["stderr"])
 for path,e in json.loads(read(pr["inputs"]["path"],pr["inputs"])).items():read(path,e);assert watch[path]["physical"]==e["physical"]
 for rel,b in parent_sources.items():put(O/"base/candidate"/rel,b)
 for rel,b in parent_clients.items():put(O/"base/client14"/rel,b)
 put(O/"base/SOURCE_PROOF.json",read(P/"transform/PARENT.private.json",C["parent_private"]))
 raw=read(P/"source/REQUEST.private.json",C["generator_request"]);q=json.loads(raw);prior=copy.deepcopy(q)
 q["base"]=str(O/"base");q["output"]=str(O/"generated");q["previous_generator"]=str(P/"source/PREVIOUS_GENERATOR.py")
 inv=copy.deepcopy(q)
 for k in("base","output","previous_generator"):inv[k]=prior[k]
 assert enc(inv)==raw
 q["program"]=read(P/"source/GENERATE.py",C["generator"]).decode()
 put(O/"REQUEST_REBINDING.json",enc(dict(original=C["generator_request"],changed_fields=["base","output","previous_generator"],complete_request_inverse=True,generator_byte_unchanged=True,parent_source_complete67=True,parent_client_complete14=True,parent_public_report=ref(S/"REPORT.json"))))
 put(O/"GENERATOR_REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
 argv=[sys.executable,"-I","-B","-S",str(P/"source/GENERATE.py")];start=time.monotonic();p=subprocess.run(argv,input=enc(q),capture_output=True,timeout=240)
 proc=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=put(O/"generator.stdout",p.stdout),stderr=put(O/"generator.stderr",p.stderr),stdout_EOF=True,stderr_EOF=True);put(O/"PROCESS.json",enc(proc));assert p.returncode==0 and not p.stderr
 sp=json.loads(read(O/"generated/SOURCE_PROOF.json"));frozen=json.loads(read(P/"transform/SOURCE_PROOF.private.json",C["private_source"]))
 assert maps(sp["after"])==C["after_source70"]and maps(sp["client_after"])==C["after_client14"]and maps(sp["before"])==C["before_source67"]and maps(sp["client_before"])==C["before_client14"]
 assert(sp["functions"],sp["unit_count"],sp["source_files"],sp["cold_processes_expected"],sp["external_calls_after"])==(4233,52,70,53,22303)
 for k in("limits","summary","old_owner_moves"):assert sp[k]==frozen[k],k
 assert set(sp["changed_functions"])==set(C["changed_functions"])and set(sp["new_functions"])==set(C["new_functions"])
 for n,e in sp["changed_functions"].items():
  expected=C["changed_functions"][n];assert e["owner"]==expected["owner"]and e["whole_inverse"]
  for stage in("before","after"):assert norm(e[stage])==expected[stage];read(e[stage]["path"],expected[stage])
 for n,e in sp["new_functions"].items():assert e["owner"]==C["new_functions"][n]["owner"]and norm(e["body"])==C["new_functions"][n]["body"];read(e["body"]["path"],e["body"])
 tree(O/"generated/candidate",C["after_source70"]);tree(O/"generated/client14",C["after_client14"])
 assert tree(O/"generated/reverse-parent67",C["before_source67"])==parent_sources
 assert tree(O/"generated/reverse-client14",C["before_client14"])==parent_clients
 for k in("complete67_parent_inverse","complete14_client_inverse","whole_runtime_inverse","whole_manifest_inverse","whole_function_inverse","all4195_parent_functions_accounted","all_existing_owners_unchanged","all_existing_ABIs_preserved","all14limits_unchanged"):assert sp[k]is True,k
 stable();result.update(status="PASS_PUBLIC_CAST_SOURCE70",source=ref(O/"generated/SOURCE_PROOF.json"),candidate=sp["candidate"],client14=sp["client14"],parent_report=ref(S/"REPORT.json"),parent_package=C["parent"],process=proc,counts=C["counts"],all70_and14_exact_private_source_bytes=True,complete67_and14_parent_inverse=True,all4195_owners_ABIs_and14limits_preserved=True,original_generator_byte_unchanged=True,all_bound_bytes_and_nine_fields_unchanged=True,inputs=put(O/"ALL_INPUTS.json",enc(watch)))
except BaseException as e:result.update(status="FAIL_PUBLIC_CAST_SOURCE_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
