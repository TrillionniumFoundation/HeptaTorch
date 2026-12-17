import hashlib,json,pathlib,sys,types
payload=json.loads(sys.stdin.read())
R=pathlib.Path("/data/heptatorch-generator24-fixed215-r3-v1/source-preflight")
R.mkdir(parents=True,exist_ok=False)
plan=payload["plan"];raw=(json.dumps(plan,sort_keys=True,indent=2)+"\n").encode();(R/"execution-plan.json").write_bytes(raw)
source=pathlib.Path(plan["source_root"])/"source.py";body=source.read_bytes();assert hashlib.sha256(body).hexdigest()=="f8d0a65398a8562a736351b160bcdaa51d583b25a04fe4622526634a37e28f1f"
B=types.ModuleType("explicit_original24_binding");B.__file__=str(source);exec(compile(body,str(source),"exec",dont_inherit=True,optimize=0),B.__dict__)
args=types.SimpleNamespace(**{k:pathlib.Path(v) for k,v in plan["paths"].items()},environment_sha256=plan["environment_sha256"],source_manifest_sha256=plan["source_manifest_sha256"])
B.paths(args)
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
attempts={"process":0,"Torch":0}
def audit(event,values):
 if event in {"subprocess.Popen","os.system","os.exec","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp"}:
  attempts["process"]+=1;raise RuntimeError("source preflight never starts an actual reference or native child")
 if event=="import" and (values[0]=="torch" or str(values[0]).startswith("torch.")):
  attempts["Torch"]+=1;raise RuntimeError("source preflight never imports Torch")
sys.addaudithook(audit)
with B.bindings(args) as (C,F,S,T,modules,inputs,pins,environment,torch_sources,stage,metadata):
 prefix=pathlib.Path(environment["private_prefix"]);python=prefix/pins["python"]["path"]
 identity=T.identity(python);assert T.simple(identity)==T.simple(pins["python"])
 inputs.bind(python,pins["python"]["sha256"])
 originals=B.original_reference_files(S,T,args,pins,environment,inputs)
 assert len(originals)==5
 T.unchanged(torch_sources);inputs.finish()
 result=dict(schema="heptatorch.generator24.actual-fixed215-source-preflight.v1",status="PASS_COMPLETE_ORIGINAL24_SOURCES_ORIGINAL14_COPY207_AND_FIXED_ENVIRONMENT_IDENTITY",plan=plan,metadata=metadata,physical_python=identity,original_collector_files={k:dict(S.pin(v[0]),mode=v[1]) for k,v in originals.items()},inputs=inputs.rows,attempts=attempts,actual_private_custody_not_yet_run=True,reference_lock_acquired=False,native_executed=False,Torch_executed=False,original24_qualified=False,original131_qualified=False,original35_qualified=False)
 (R/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
 print(json.dumps(dict(status=result["status"],inputs=len(inputs.rows),native_executed=False,Torch_executed=False,output=str(R)),sort_keys=True))
