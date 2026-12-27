"""Execute the published default CLI once with the original 300 s / 2 GiB bounds."""
import argparse,hashlib,json,os,pathlib,resource,signal,subprocess,sys,time
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def put(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert path.read_bytes()==b
 return {"path":str(path),**pin(b)}
def obj(path,value):return put(path,(json.dumps(value,sort_keys=True,indent=2)+"\n").encode())
def main():
 p=argparse.ArgumentParser();p.add_argument("--records",required=True,type=pathlib.Path);a=p.parse_args()
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 repo=pathlib.Path.cwd().resolve();records=a.records.resolve();assert not records.exists();records.mkdir(parents=True)
 target=pathlib.Path("tools/current_runtime/canonical_owned_graph_abi_r47_v1/materialize.py")
 output=pathlib.Path("build/canonical-owned-graph-abi-r47")
 assert target.is_file()and not output.exists()
 command=[sys.executable,"-I","-S","-B",str(target),"--output",str(output)]
 env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8"}
 request={"command":command,"cwd":str(repo),"env":env,"timeout_seconds":300,"memory_max_bytes":2147483648,"materializer":pin(target.read_bytes()),"controller":pin(pathlib.Path(__file__).read_bytes())}
 req=obj(records/"REQUEST.json",request)
 def bounds():resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
 start=time.monotonic();child=subprocess.Popen(command,cwd=repo,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=bounds,start_new_session=True)
 timed_out=False
 try:stdout,stderr=child.communicate(timeout=300)
 except subprocess.TimeoutExpired:
  timed_out=True;os.killpg(child.pid,signal.SIGKILL);stdout,stderr=child.communicate()
 out=put(records/"stdout.log",stdout);err=put(records/"stderr.log",stderr)
 result={"status":"PASS_DECLARED_CLI"if child.returncode==0 and not timed_out else"FAIL_DECLARED_CLI","request":req,"exit_code":child.returncode,"timed_out":timed_out,"elapsed_seconds":time.monotonic()-start,"stdout":out,"stderr":err,"output_complete":True,"compiler_executed":False,"native_executed":False}
 if child.returncode==0 and not timed_out:
  assert stderr==b""
  report=output/"MATERIALIZATION_REPORT.json";rb=report.read_bytes();r=json.loads(rb)
  assert r["status"]=="PASS_CANONICAL_GRAPH_ABI_SOURCE_AND_RECORDED_ORIGINAL_FOUR"
  assert r["source_files"]==82 and r["client_files"]==28 and r["counts"]["functions"]==4443
  assert r["all_source82_unchanged"] and r["matching14_unchanged"] and r["whole28_forward_inverse"]
  assert r["canonical_changed_files"]==["heptatorch/_tensor.py","heptatorch/_native.py"] and r["encoder_cases"]==63
  finite=r["recorded_original_four"]
  assert finite["original_population"]==3043 and finite["selected_ids"]==[1,19,199,217]
  assert finite["baseline"]=={"actual_exit":1,"artifacts":98,"fields":16,"frames":657,"matched":0,"owner_reads":42}
  assert finite["candidate"]=={"actual_exit":0,"artifacts":98,"fields":0,"frames":5211,"matched":4,"owner_reads":42}
  assert finite["all24_backward_calls_success"] and finite["all_non_graph_observations_identical"]
  assert r["records"]["records"]==278 and r["records"]["unique"]==250
  assert not r["compiler_executed"] and not r["native_executed"] and not r["Torch_executed"]
  assert r["full_SOURCE_admission"] is None and r["full_original3043_for_new_client"] is None and r["high_rank_matching_graph_fix"] is None
  result["materialization"]={"path":str(report),**pin(rb)}
 obj(records/"RESULT.json",result)
 sys.stdout.write(stdout.decode());sys.stderr.write(stderr.decode());print(json.dumps(result,sort_keys=True),flush=True)
 return 0 if result["status"]=="PASS_DECLARED_CLI"else 1
if __name__=="__main__":raise SystemExit(main())
