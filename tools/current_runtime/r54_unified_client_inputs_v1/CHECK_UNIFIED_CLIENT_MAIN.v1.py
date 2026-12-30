"""Run the unchanged production algorithms over real local files, keeping all original limits."""
import hashlib,io,json,os,pathlib,resource,subprocess,sys,time,types
P=pathlib.Path(__file__).resolve().parent;D=P/"client-inputs-v1";H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:p.write_bytes(b)
 assert p.read_bytes()==b
def child():
 case=sys.argv[2];root=pathlib.Path(sys.argv[3]);raw=(D/"MATERIALIZE_CLIENT_INPUTS.py").read_bytes()
 assert pin(raw)==dict(bytes=143545,sha256="de1a02fde3062b41377a9b9ae569579bdac5f062fab3999fdc70bccc0865545a")
 m=types.ModuleType("_production_client");exec(compile(raw,str(D/"MATERIALIZE_CLIENT_INPUTS.py"),"exec"),m.__dict__)
 qraw=(D/"CLIENT_INPUT_REQUEST.json").read_bytes();q=json.loads(qraw);fs=root/"fs"
 class MappedPath(type(pathlib.Path())):
  def __fspath__(self):
   logical=str(self)
   return str(fs/logical.lstrip("/"))if logical==H or logical.startswith(H+"/")else logical
 def mapped_open(path,*args,**kwargs):
  logical=os.fspath(path)
  return os.open(MappedPath(logical)if isinstance(logical,str)and(logical==H or logical.startswith(H+"/"))else path,*args,**kwargs)
 os_alias=types.SimpleNamespace(**dict(os.__dict__,open=mapped_open))
 original_module=m.module
 def module_with_test_aliases(name,body,path):
  result=original_module(name,body,path)
  if hasattr(result,"Reader"):
   result.Path=MappedPath;result.os=os_alias
   if case=="postwrite-final-read-change":
    original_finish=result.Reader.finish
    def finish(reader):
     p=MappedPath(q["prior_client"]["request"]["path"])
     with p.open("ab")as f:f.write(b" ");f.flush();os.fsync(f.fileno())
     return original_finish(reader)
    result.Reader.finish=finish
  return result
 m.Path=MappedPath;m.module=module_with_test_aliases
 sys.stdin=io.TextIOWrapper(io.BytesIO(qraw),encoding="utf-8")
 start=time.monotonic();m.main();usage=resource.getrusage(resource.RUSAGE_SELF)
 report=dict(schema="r54.unified-client.local-resource-observation.v1",elapsed_seconds=time.monotonic()-start,user_cpu_seconds=usage.ru_utime,system_cpu_seconds=usage.ru_stime,maxrss_kib=usage.ru_maxrss,rlimit_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),rlimit_AS=list(resource.getrlimit(resource.RLIMIT_AS)),production_source=pin(raw),H_operations=0)
 put(root/"RESOURCE_ACTUAL.json",enc(report))
def main():
 q=json.loads((D/"CLIENT_INPUT_REQUEST.json").read_bytes());registry=json.loads((D/"INPUT_REGISTRY.local.json").read_bytes());expected=json.loads((D/"EXPECTED_CLIENT_OUTPUTS.json").read_bytes());verification=json.loads((D/"DERIVATION_VERIFICATION.local.json").read_bytes())
 base=P/"client-filesystem-tests-v1";base.mkdir(exist_ok=False);fs=base/"fs"
 for logical,row in registry.items():
  b=pathlib.Path(row["local_path"]).read_bytes();assert pin(b)=={k:row["input"][k]for k in("bytes","sha256")}
  put(fs/logical.lstrip("/"),b)
 out=fs/q["output"].lstrip("/");stage=fs/q["staging"].lstrip("/");results=[]
 def execute(case):
  start=time.monotonic()
  p=subprocess.run([sys.executable,"-I","-S","-B",str(pathlib.Path(__file__).resolve()),"--child",case,str(base)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=35)
  row=dict(case=case,exit_code=p.returncode,elapsed_seconds=time.monotonic()-start,stdout=pin(p.stdout),stderr=pin(p.stderr),output_exists=out.exists(),staging_exists=stage.exists())
  put(base/(case+".stdout.log"),p.stdout);put(base/(case+".stderr.log"),p.stderr);results.append(row);return p,row
 p,row=execute("positive")
 assert p.returncode==0 and p.stderr==b""and out.is_dir()and not stage.exists(),row
 actual_raw=(out/"REPORT.json").read_bytes();actual=json.loads(actual_raw)
 assert all(actual[k]==v for k,v in verification.items())and actual["all_outputs_whole_readback"]is True
 assert len(actual["runtime_input_readback"])==2038
 versions={}
 for read in actual["runtime_input_readback"]:
  e=read["input"];assert read["result"]=={k:e[k]for k in("bytes","sha256")}
  assert e["path"]not in versions or versions[e["path"]]==read["version"];versions[e["path"]]=read["version"]
 assert len(versions)==505
 names={p.relative_to(out).as_posix()for p in out.rglob("*")if p.is_file()};assert names==set(expected)|{"REPORT.json","REQUEST.original.json","HANDOFF.json"}
 snapshot={n:pin((out/n).read_bytes())for n in names};assert all(snapshot[n]==v for n,v in expected.items())
 row.update(actual_reads=2038,stable_versions=505,published_files=20,complete_payloads=17,report=pin(actual_raw))
 p,row=execute("existing-target")
 assert p.returncode!=0 and b"create-only output and staging"in p.stderr and not stage.exists()
 assert snapshot=={n:pin((out/n).read_bytes())for n in names};row["existing_output_whole_bytes_preserved"]=True
 archived=base/"positive-published";out.rename(archived);assert not out.exists()and archived.is_dir()
 target=fs/q["prior_client"]["request"]["path"].lstrip("/");original=target.read_bytes();target.write_bytes(original+b" ")
 p,row=execute("changed-first-input")
 assert p.returncode!=0 and b"stable whole original input"in p.stderr and not out.exists()and not stage.exists();target.write_bytes(original)
 extra=fs/pathlib.Path(q["prior_client"]["report"]["path"]).parent.relative_to("/")/"unlisted-local-fixture-member";put(extra,b"fixture")
 p,row=execute("extra-historical-member")
 assert p.returncode!=0 and b"closed entire110 source membership"in p.stderr and not out.exists()and not stage.exists();extra.rename(base/"retained-extra-historical-member")
 p,row=execute("postwrite-final-read-change")
 assert p.returncode!=0 and not out.exists()and stage.is_dir()and(stage/"FAILURE.json").is_file()
 assert all(pin((stage/n).read_bytes())==v for n,v in expected.items());failure=json.loads((stage/"FAILURE.json").read_bytes())
 assert failure["status"]=="FAIL_NOT_PUBLISHED"and failure["staging_retained"]is True
 row.update(all17_staged_payloads_preserved=True,failure_report=pin((stage/"FAILURE.json").read_bytes()))
 resources=json.loads((base/"RESOURCE_ACTUAL.json").read_bytes());assert resources["rlimit_CPU"]==[15,15]and resources["rlimit_AS"]==[268435456,268435456]
 result=dict(schema="r54.unified-client.complete-local-main-filesystem-check.v1",status="PASS_ORIGINAL_BOUNDED_PRODUCTION_MAIN_AND_REFUSALS",production_source=pin((D/"MATERIALIZE_CLIENT_INPUTS.py").read_bytes()),request=pin((D/"CLIENT_INPUT_REQUEST.json").read_bytes()),cases=results,resource_observation=resources,all_five_input_directories_closed=True,input_versions=505,actual_reads=2038,actual_payloads=17,actual_published_files=20,original_resource=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456),test_only_filesystem_adapters=["logical Path.__fspath__","os.open logical strings","delegating original module() to attach only filesystem aliases"],production_bytes_and_computational_predicates_unchanged=True,H_operations=0,full_SOURCE_admission=None,model_executed=False,native_executed=False)
 put(D/"LOCAL_MAIN_FILESYSTEM_VERIFICATION.json",enc(result));print(json.dumps(dict(report=pin(enc(result)),main_calls=len(results),resources=resources),sort_keys=True))
if __name__=="__main__":
 if len(sys.argv)>1 and sys.argv[1]=="--child":child()
 else:main()

